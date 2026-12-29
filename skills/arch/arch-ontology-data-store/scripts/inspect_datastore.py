#!/usr/bin/env python3
"""Inspect a relational data store's catalog and write its structure as plain files.

Engines: SQL Server and PostgreSQL. Standard library plus one driver:

  SQL Server   pyodbc (with a "SQL Server" ODBC driver installed) or pymssql
  PostgreSQL   psycopg (3) or psycopg2

The connection string reaches the script only through an environment variable
(--conn-env NAME) or standard input (--conn-stdin; a hidden prompt on a terminal).
It is never accepted as an argument, never printed, scrubbed from every error
message, and any output file that contains one of its values is deleted.

Read-only and metadata only: the script reads catalog views, never table data, and
never counts rows; row counts are the engine's own estimates.

Output (derived, never asked), under <root>/.speccen/architecture/ontology/:
  index.md                                         entry point, regenerated from every data store
  data-stores/<database_snake_case>/schema.json    full structure
  data-stores/<database_snake_case>/summary.md     counts, tables, foreign keys
  data-stores/<database_snake_case>/tables/*.md    one page per table or view
  data-stores/<database_snake_case>/view.html      browsable diagram (render_view.py)
  data-stores/<database_snake_case>/ossie.json     Apache Ossie semantic model (ossie_export.py)
and the data store is added to ../settings.json when it is not there yet: its name, its engine and the NAME of the variable.

Exit codes: 0 written, 1 connection or catalog error, 2 usage error,
            3 driver missing, 4 output contained a connection-string value (deleted).
"""

import argparse
import getpass
import json
import os
import pathlib
import re
import subprocess
import sys

FORMAT = "speccen.ontology.data-store/1"
ENGINES = ("sqlserver", "postgresql")
SQLSERVER_SYSTEM_DATABASES = {"master", "model", "msdb", "tempdb"}


class Fail(Exception):
    def __init__(self, message, code=1):
        super().__init__(message)
        self.code = code


# --------------------------------------------------------------------------------------
# Connection string: parsing and secrets
# --------------------------------------------------------------------------------------

def parse_keyvalue(text):
    """Parse 'k=v;k2={v;2}' (ADO.NET / ODBC) or "k=v k2='v 2'" (libpq) into ordered pairs."""
    pairs = []
    if ";" in text or "=" in text and " " not in text.strip():
        # ADO.NET / ODBC: semicolon separated, values may be {braced} or "quoted".
        i, n = 0, len(text)
        while i < n:
            j = text.find("=", i)
            if j < 0:
                break
            key = text[i:j].strip().strip(";").strip()
            i = j + 1
            if i < n and text[i] == "{":
                end = i + 1
                buf = []
                while end < n:
                    if text[end] == "}" and end + 1 < n and text[end + 1] == "}":
                        buf.append("}")
                        end += 2
                        continue
                    if text[end] == "}":
                        break
                    buf.append(text[end])
                    end += 1
                value = "".join(buf)
                i = text.find(";", end)
                i = n if i < 0 else i + 1
            elif i < n and text[i] in "\"'":
                q = text[i]
                end = text.find(q, i + 1)
                end = n if end < 0 else end
                value = text[i + 1:end]
                i = text.find(";", end)
                i = n if i < 0 else i + 1
            else:
                end = text.find(";", i)
                end = n if end < 0 else end
                value = text[i:end].strip()
                i = end + 1
            if key:
                pairs.append((key.lower(), value))
        return pairs
    # libpq: space separated, values may be 'quoted' with \' escapes.
    for m in re.finditer(r"(\w+)\s*=\s*('(?:\\.|[^'])*'|\S*)", text):
        value = m.group(2)
        if value.startswith("'"):
            value = re.sub(r"\\(.)", r"\1", value[1:-1])
        pairs.append((m.group(1).lower(), value))
    return pairs


def parse_url(text):
    from urllib.parse import urlsplit, unquote, parse_qsl
    u = urlsplit(text)
    pairs = []
    if u.username:
        pairs.append(("user", unquote(u.username)))
    if u.password:
        pairs.append(("password", unquote(u.password)))
        if unquote(u.password) != u.password:
            pairs.append(("password", u.password))  # the encoded form is just as secret
    if u.hostname:
        pairs.append(("host", u.hostname))
    if u.port:
        pairs.append(("port", str(u.port)))
    if u.path.strip("/"):
        pairs.append(("database", unquote(u.path.strip("/"))))
    pairs.extend((k.lower(), v) for k, v in parse_qsl(u.query))
    return pairs


def parse_conn(text):
    text = text.strip()
    if re.match(r"^[a-z][a-z0-9+.-]*://", text, re.I):
        return parse_url(text)
    return parse_keyvalue(text)


PASSWORD_KEYS = {"password", "pwd", "sslpassword", "accesstoken", "access token", "token", "secret"}
DATABASE_KEYS = {"database", "dbname", "initial catalog"}
HARMLESS = re.compile(r"^(\d+|true|false|yes|no|on|off|0|1|require|required|prefer|allow|disable|"
                      r"verify-ca|verify-full|mandatory|optional|strict|readonly|readwrite|sspi)$", re.I)


def secret_values(conn, pairs, database=None):
    """{value: key} for values that must never appear in output.

    The database name is the subject of the output, so it is allowed — also when another
    non-password field (typically the user) has the same value. A password never is.
    """
    allowed = {v for k, v in pairs if k in DATABASE_KEYS}
    if database:
        allowed.add(database)
    vals = {conn.strip(): "the whole connection string"}
    for key, value in pairs:
        if not value:
            continue
        if key in PASSWORD_KEYS:
            if len(value) >= 3:
                vals[value] = key
        elif key in DATABASE_KEYS or HARMLESS.match(value) or value in allowed:
            continue
        elif len(value) >= 4:
            vals.setdefault(value, key)
    return {v: k for v, k in vals.items() if v}


def find_secrets(text, secrets):
    """Fields whose value appears in text. A password, a token or the whole string counts anywhere
    (a substring); a user or host name only as a whole word, so the user `postgres` is not found
    inside the engine name `postgresql`."""
    hits = set()
    for value, key in secrets.items():
        if key in PASSWORD_KEYS or key == "the whole connection string":
            found = value in text
        else:
            found = re.search(r"(?<![A-Za-z0-9_])" + re.escape(value) + r"(?![A-Za-z0-9_])", text) is not None
        if found:
            hits.add(key)
    return hits


def scrub_values(conn, pairs):
    """Values hidden in error messages: everything but numbers and switches."""
    vals = {conn.strip()}
    for _, value in pairs:
        if value and len(value) >= 2 and not HARMLESS.match(value):
            vals.add(value)
            # Server=tcp:host\\instance,port — its parts show up on their own in driver messages.
            for part in re.split(r"[,\\\\]|^tcp:", value):
                if len(part.strip()) >= 2 and not HARMLESS.match(part.strip()):
                    vals.add(part.strip())
    return sorted(vals, key=len, reverse=True)


def error_text(e):
    """A driver error as one readable line (pymssql gives (code, b'message...'))."""
    args = getattr(e, "args", ())
    if len(args) == 1 and isinstance(args[0], tuple):
        args = args[0]
    if len(args) == 2 and isinstance(args[1], (bytes, bytearray)):
        text = args[1].decode("utf-8", "replace").split("DB-Lib error message")[0]
        return f"{args[0]}: {text}"
    return str(e)


def scrub(message, values):
    for v in values:
        message = message.replace(v, "***")
    return message


def read_connection(args):
    if args.conn_env:
        value = os.environ.get(args.conn_env, "")
        if not value.strip():
            raise Fail(f"environment variable {args.conn_env} is not set or is empty", 2)
        return value.strip()
    if sys.stdin.isatty():
        value = getpass.getpass("Connection string (hidden): ")
    else:
        value = sys.stdin.read()
    if not value.strip():
        raise Fail("no connection string on standard input", 2)
    return value.strip()


# --------------------------------------------------------------------------------------
# Drivers
# --------------------------------------------------------------------------------------

def connect_postgresql(conn):
    try:
        import psycopg  # type: ignore
        c = psycopg.connect(conn, autocommit=False, connect_timeout=15)
        c.read_only = True
        return c, "psycopg"
    except ImportError:
        pass
    try:
        import psycopg2  # type: ignore
    except ImportError:
        raise Fail("no PostgreSQL driver: install psycopg (pip install --user 'psycopg[binary]') "
                   "or psycopg2-binary", 3)
    c = psycopg2.connect(conn, connect_timeout=15)
    c.set_session(readonly=True, autocommit=False)
    return c, "psycopg2"


def _get(pairs, *keys):
    for k, v in pairs:
        if k in keys:
            return v
    return None


def connect_sqlserver(conn, pairs, query_timeout=120):
    keys = {k for k, _ in pairs}
    try:
        import pyodbc  # type: ignore
        drivers = [d for d in pyodbc.drivers() if "SQL Server" in d]
    except ImportError:
        pyodbc, drivers = None, []
    if pyodbc and (drivers or "driver" in keys):
        odbc = conn
        if "driver" not in keys:
            odbc = "Driver={%s};" % sorted(drivers)[-1] + odbc
        if "applicationintent" not in keys:
            odbc = odbc.rstrip(";") + ";ApplicationIntent=ReadOnly"
        c = pyodbc.connect(odbc, autocommit=False, timeout=15)
        c.timeout = query_timeout
        return c, "pyodbc"
    try:
        import pymssql  # type: ignore
    except ImportError:
        raise Fail("no SQL Server driver: install pymssql (pip install --user pymssql), "
                   "or pyodbc with Microsoft's ODBC Driver for SQL Server", 3)
    server = _get(pairs, "server", "data source", "address", "addr", "network address", "host") or ""
    port = _get(pairs, "port")
    server = re.sub(r"^tcp:", "", server, flags=re.I)
    if "," in server:  # Server=host,port
        server, port = [p.strip() for p in server.split(",", 1)]
    kwargs = {
        "server": server or "localhost",
        "user": _get(pairs, "user id", "uid", "user", "username"),
        "password": _get(pairs, "password", "pwd"),
        "database": _get(pairs, "database", "initial catalog") or "",
        "login_timeout": 15,
        "timeout": query_timeout,
        "autocommit": False,
    }
    if port:
        kwargs["port"] = str(port)
    kwargs = {k: v for k, v in kwargs.items() if v is not None}
    try:
        c = pymssql.connect(read_only=True, **kwargs)
    except TypeError:  # an older pymssql without read_only
        c = pymssql.connect(**kwargs)
    return c, "pymssql"


def rows(cur, sql, params=None):
    cur.execute(sql, params) if params is not None else cur.execute(sql)
    return [tuple(r) for r in cur.fetchall()]


# --------------------------------------------------------------------------------------
# SQL Server catalog
# --------------------------------------------------------------------------------------

MSSQL_FK_ACTION = {"NO_ACTION": "NO ACTION", "CASCADE": "CASCADE",
                   "SET_NULL": "SET NULL", "SET_DEFAULT": "SET DEFAULT"}


def mssql_type(name, type_schema, user_defined, max_length, precision, scale):
    if user_defined:
        return f"{type_schema}.{name}"
    if name in ("varchar", "char", "varbinary", "binary"):
        return f"{name}(max)" if max_length == -1 else f"{name}({max_length})"
    if name in ("nvarchar", "nchar"):
        return f"{name}(max)" if max_length == -1 else f"{name}({max_length // 2})"
    if name in ("decimal", "numeric"):
        return f"{name}({precision},{scale})"
    if name in ("datetime2", "time", "datetimeoffset"):
        return f"{name}({scale})"
    if name == "float" and precision != 53:
        return f"float({precision})"
    return name


def inspect_sqlserver(c):
    cur = c.cursor()
    notes = []
    cur.execute("SET LOCK_TIMEOUT 10000")
    (database, version), = rows(cur, "SELECT DB_NAME(), CAST(SERVERPROPERTY('ProductVersion') AS nvarchar(64))")
    if database.lower() in SQLSERVER_SYSTEM_DATABASES:
        raise Fail("connected to a system database (master, model, msdb or tempdb): set Database= (or Initial Catalog=) "
                   "in the connection string", 2)

    objs = {}
    for oid, schema, name, kind in rows(cur, """
        SELECT o.object_id, s.name, o.name, o.type
        FROM sys.objects o JOIN sys.schemas s ON s.schema_id = o.schema_id
        WHERE o.type IN ('U', 'V') AND o.is_ms_shipped = 0"""):
        objs[oid] = {"schema": schema, "name": name, "kind": "table" if kind.strip() == "U" else "view",
                     "columns": []}

    for (oid, colid, name, tname, tschema, udt, maxlen, prec, scale, nullable, is_ident, is_comp,
         comp_def, persisted, default_def, seed, incr) in rows(cur, """
        SELECT c.object_id, c.column_id, c.name, ty.name, SCHEMA_NAME(ty.schema_id), ty.is_user_defined,
               c.max_length, c.precision, c.scale, c.is_nullable, c.is_identity, c.is_computed,
               cc.definition, cc.is_persisted, dc.definition,
               CAST(ic.seed_value AS nvarchar(64)), CAST(ic.increment_value AS nvarchar(64))
        FROM sys.columns c
        JOIN sys.objects o ON o.object_id = c.object_id
        JOIN sys.types ty ON ty.user_type_id = c.user_type_id
        LEFT JOIN sys.computed_columns cc ON cc.object_id = c.object_id AND cc.column_id = c.column_id
        LEFT JOIN sys.default_constraints dc ON dc.object_id = c.default_object_id
        LEFT JOIN sys.identity_columns ic ON ic.object_id = c.object_id AND ic.column_id = c.column_id
        WHERE o.type IN ('U', 'V') AND o.is_ms_shipped = 0"""):
        if oid not in objs:
            continue
        col = {"name": name, "position": colid,
               "type": mssql_type(tname, tschema, bool(udt), maxlen, prec, scale),
               "nullable": bool(nullable)}
        if default_def is not None:
            col["default"] = default_def
        if is_ident:
            col["identity"] = {"seed": seed, "increment": incr}
        if is_comp:
            col["computed"] = {"expression": comp_def, "stored": bool(persisted)}
        objs[oid]["columns"].append(col)

    # Row estimates: sys.partitions is metadata, readable without VIEW DATABASE STATE.
    try:
        for oid, n in rows(cur, """
            SELECT p.object_id, SUM(p.rows) FROM sys.partitions p
            WHERE p.index_id IN (0, 1) GROUP BY p.object_id"""):
            if oid in objs and objs[oid]["kind"] == "table":
                objs[oid]["row_estimate"] = int(n)
    except Exception:
        notes.append("row estimates unavailable: sys.partitions could not be read")

    for oid, minor, text in rows(cur, """
        SELECT ep.major_id, ep.minor_id, CAST(ep.value AS nvarchar(4000))
        FROM sys.extended_properties ep WHERE ep.class = 1 AND ep.name = 'MS_Description'"""):
        if oid not in objs or text is None:
            continue
        if minor == 0:
            objs[oid]["description"] = text
        else:
            for col in objs[oid]["columns"]:
                if col["position"] == minor:
                    col["description"] = text

    keys = {}
    for oid, cname, ctype, colname, ordinal in rows(cur, """
        SELECT kc.parent_object_id, kc.name, kc.type, c.name, ic.key_ordinal
        FROM sys.key_constraints kc
        JOIN sys.index_columns ic ON ic.object_id = kc.parent_object_id AND ic.index_id = kc.unique_index_id
        JOIN sys.columns c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
        WHERE ic.key_ordinal > 0"""):
        keys.setdefault((oid, cname, ctype.strip()), []).append((ordinal, colname))
    for (oid, cname, ctype), cols in keys.items():
        if oid not in objs:
            continue
        entry = {"name": cname, "columns": [n for _, n in sorted(cols)]}
        if ctype == "PK":
            objs[oid]["primary_key"] = entry
        else:
            objs[oid].setdefault("unique_constraints", []).append(entry)

    fks = {}
    for (oid, fkname, rschema, rtable, on_del, on_upd, disabled, untrusted, ordinal, col, rcol) in rows(cur, """
        SELECT fk.parent_object_id, fk.name, SCHEMA_NAME(ro.schema_id), ro.name,
               fk.delete_referential_action_desc, fk.update_referential_action_desc,
               fk.is_disabled, fk.is_not_trusted, fkc.constraint_column_id,
               COL_NAME(fkc.parent_object_id, fkc.parent_column_id),
               COL_NAME(fkc.referenced_object_id, fkc.referenced_column_id)
        FROM sys.foreign_keys fk
        JOIN sys.objects ro ON ro.object_id = fk.referenced_object_id
        JOIN sys.foreign_key_columns fkc ON fkc.constraint_object_id = fk.object_id"""):
        fk = fks.setdefault((oid, fkname), {
            "name": fkname, "cols": [],
            "references": {"schema": rschema, "table": rtable},
            "on_delete": MSSQL_FK_ACTION.get(on_del, on_del),
            "on_update": MSSQL_FK_ACTION.get(on_upd, on_upd),
            "enforced": not disabled, "trusted": not untrusted})
        fk["cols"].append((ordinal, col, rcol))
    for (oid, _), fk in fks.items():
        if oid not in objs:
            continue
        cols = sorted(fk.pop("cols"))
        fk["columns"] = [c_ for _, c_, _ in cols]
        fk["references"]["columns"] = [r for _, _, r in cols]
        objs[oid].setdefault("foreign_keys", []).append(fk)

    for oid, name, definition, disabled in rows(cur, """
        SELECT cc.parent_object_id, cc.name, cc.definition, cc.is_disabled FROM sys.check_constraints cc"""):
        if oid in objs:
            objs[oid].setdefault("check_constraints", []).append(
                {"name": name, "expression": definition, "enforced": not disabled})

    idx = {}
    for (oid, iname, itype, unique, filt, ordinal, colname, included, desc, colpos) in rows(cur, """
        SELECT i.object_id, i.name, i.type_desc, i.is_unique, i.filter_definition,
               ic.key_ordinal, c.name, ic.is_included_column, ic.is_descending_key, ic.index_column_id
        FROM sys.indexes i
        JOIN sys.index_columns ic ON ic.object_id = i.object_id AND ic.index_id = i.index_id
        JOIN sys.columns c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
        WHERE i.type > 0 AND i.is_primary_key = 0 AND i.is_unique_constraint = 0
          AND i.is_hypothetical = 0"""):
        e = idx.setdefault((oid, iname), {"name": iname, "unique": bool(unique),
                                          "method": itype.lower(), "keys": [], "incl": []})
        if filt:
            e["filter"] = filt
        if included:
            e["incl"].append((colpos, colname))
        else:
            e["keys"].append((ordinal or colpos, colname, bool(desc)))
    for (oid, _), e in idx.items():
        if oid not in objs:
            continue
        keys_ = sorted(e.pop("keys"))
        incl = sorted(e.pop("incl"))
        e["columns"] = [n for _, n, _ in keys_]
        desc = [n for _, n, d in keys_ if d]
        if desc:
            e["descending"] = desc
        if incl:
            e["include"] = [n for _, n in incl]
        objs[oid].setdefault("indexes", []).append(e)

    c.rollback()
    return database, f"SQL Server {version}", list(objs.values()), notes


# --------------------------------------------------------------------------------------
# PostgreSQL catalog
# --------------------------------------------------------------------------------------

PG_FK_ACTION = {"a": "NO ACTION", "r": "RESTRICT", "c": "CASCADE", "n": "SET NULL", "d": "SET DEFAULT"}
PG_KIND = {"r": "table", "p": "table", "f": "table", "v": "view", "m": "view"}

PG_RELS = """
    SELECT c.oid FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE c.relkind IN ('r', 'p', 'v', 'm', 'f') AND NOT c.relispartition
      AND n.nspname NOT IN ('pg_catalog', 'information_schema') AND n.nspname NOT LIKE 'pg\\_%'
      AND NOT EXISTS (SELECT 1 FROM pg_depend d WHERE d.classid = 'pg_class'::regclass
                      AND d.objid = c.oid AND d.deptype = 'e')"""


def inspect_postgresql(c):
    cur = c.cursor()
    notes = []
    (ro,), = rows(cur, "SHOW transaction_read_only")
    if ro != "on":
        raise Fail("could not open a read-only session")
    cur.execute("SET LOCAL statement_timeout = '120s'")
    (database, version), = rows(cur, "SELECT current_database(), current_setting('server_version')")

    objs = {}
    for oid, schema, name, relkind, reltuples, descr, leaf_tuples in rows(cur, f"""
        SELECT c.oid, n.nspname, c.relname, c.relkind, c.reltuples, obj_description(c.oid, 'pg_class'),
               CASE WHEN c.relkind = 'p' THEN (SELECT sum(GREATEST(lc.reltuples, 0))
                    FROM pg_partition_tree(c.oid) pt JOIN pg_class lc ON lc.oid = pt.relid
                    WHERE pt.isleaf) END
        FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE c.oid IN ({PG_RELS})"""):
        o = {"schema": schema, "name": name, "kind": PG_KIND[relkind], "columns": []}
        if relkind == "p":
            o["partitioned"] = True
        if relkind == "m":
            o["materialized"] = True
        if relkind == "f":
            o["foreign"] = True
        if relkind == "p":
            if leaf_tuples is not None:
                o["row_estimate"] = int(round(float(leaf_tuples)))
        elif relkind in ("r", "m") and reltuples is not None and reltuples >= 0:
            o["row_estimate"] = int(round(reltuples))
        if descr is not None:
            o["description"] = descr
        objs[oid] = o

    for oid, num, name, typ, nullable, ident, gen, expr, descr in rows(cur, f"""
        SELECT a.attrelid, a.attnum, a.attname, format_type(a.atttypid, a.atttypmod), NOT a.attnotnull,
               a.attidentity, a.attgenerated, pg_get_expr(ad.adbin, ad.adrelid),
               col_description(a.attrelid, a.attnum)
        FROM pg_attribute a LEFT JOIN pg_attrdef ad ON ad.adrelid = a.attrelid AND ad.adnum = a.attnum
        WHERE a.attnum > 0 AND NOT a.attisdropped AND a.attrelid IN ({PG_RELS})"""):
        col = {"name": name, "position": num, "type": typ, "nullable": bool(nullable)}
        if gen == "s":
            col["computed"] = {"expression": expr, "stored": True}
        elif expr is not None:
            col["default"] = expr
        if ident in ("a", "d"):
            col["identity"] = {"generated": "ALWAYS" if ident == "a" else "BY DEFAULT"}
        if descr is not None:
            col["description"] = descr
        objs[oid]["columns"].append(col)

    for (oid, name, ctype, cols, rschema, rtable, rcols, on_del, on_upd, definition, validated) in rows(cur, f"""
        SELECT con.conrelid, con.conname, con.contype,
               ARRAY(SELECT a.attname::text FROM unnest(con.conkey) WITH ORDINALITY k(n, o)
                     JOIN pg_attribute a ON a.attrelid = con.conrelid AND a.attnum = k.n ORDER BY k.o),
               rn.nspname, rc.relname,
               ARRAY(SELECT a.attname::text FROM unnest(con.confkey) WITH ORDINALITY k(n, o)
                     JOIN pg_attribute a ON a.attrelid = con.confrelid AND a.attnum = k.n ORDER BY k.o),
               con.confdeltype, con.confupdtype, pg_get_constraintdef(con.oid, true), con.convalidated
        FROM pg_constraint con
        LEFT JOIN pg_class rc ON rc.oid = con.confrelid
        LEFT JOIN pg_namespace rn ON rn.oid = rc.relnamespace
        WHERE con.contype IN ('p', 'u', 'f', 'c') AND con.conrelid IN ({PG_RELS})"""):
        o = objs[oid]
        if ctype == "p":
            o["primary_key"] = {"name": name, "columns": list(cols)}
        elif ctype == "u":
            o.setdefault("unique_constraints", []).append({"name": name, "columns": list(cols)})
        elif ctype == "f":
            o.setdefault("foreign_keys", []).append({
                "name": name, "columns": list(cols),
                "references": {"schema": rschema, "table": rtable, "columns": list(rcols)},
                "on_delete": PG_FK_ACTION.get(on_del, on_del), "on_update": PG_FK_ACTION.get(on_upd, on_upd),
                "enforced": True, "trusted": bool(validated)})
        else:
            expr = re.sub(r"^CHECK\s*", "", definition)
            o.setdefault("check_constraints", []).append(
                {"name": name, "expression": expr, "enforced": bool(validated)})

    for oid, name, unique, method, nkey, cols, desc, pred in rows(cur, f"""
        SELECT i.indrelid, ic.relname, i.indisunique, am.amname, i.indnkeyatts,
               ARRAY(SELECT pg_get_indexdef(i.indexrelid, k, true) FROM generate_series(1, i.indnatts) k ORDER BY k),
               ARRAY(SELECT (i.indoption[k - 1] & 1) = 1 FROM generate_series(1, i.indnkeyatts) k ORDER BY k),
               pg_get_expr(i.indpred, i.indrelid)
        FROM pg_index i
        JOIN pg_class ic ON ic.oid = i.indexrelid
        JOIN pg_am am ON am.oid = ic.relam
        WHERE i.indrelid IN ({PG_RELS})
          AND NOT EXISTS (SELECT 1 FROM pg_constraint con WHERE con.conindid = i.indexrelid
                          AND con.conrelid = i.indrelid AND con.contype IN ('p', 'u'))"""):
        cols = list(cols)
        e = {"name": name, "unique": bool(unique), "method": method, "columns": cols[:nkey]}
        d = [cols[k] for k, flag in enumerate(desc) if flag]
        if d:
            e["descending"] = d
        if cols[nkey:]:
            e["include"] = cols[nkey:]
        if pred:
            e["filter"] = pred
        objs[oid].setdefault("indexes", []).append(e)

    c.rollback()
    return database, f"PostgreSQL {version}", list(objs.values()), notes


# --------------------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------------------

def normalise(objs):
    fk_order = ("name", "columns", "references", "on_delete", "on_update", "enforced", "trusted")
    ix_order = ("name", "unique", "method", "columns", "descending", "include", "filter")
    for o in objs:
        o["columns"].sort(key=lambda c: c["position"])
        if "foreign_keys" in o:
            o["foreign_keys"] = [{k: f[k] for k in fk_order if k in f} for f in o["foreign_keys"]]
            for f in o["foreign_keys"]:
                r = f["references"]
                f["references"] = {"schema": r["schema"], "table": r["table"], "columns": r["columns"]}
        if "indexes" in o:
            o["indexes"] = [{k: e[k] for k in ix_order if k in e} for e in o["indexes"]]
        for k in ("unique_constraints", "foreign_keys", "check_constraints", "indexes"):
            if k in o:
                o[k].sort(key=lambda e: e["name"])
    order = ("schema", "name", "kind", "partitioned", "materialized", "foreign", "description",
             "row_estimate", "columns", "primary_key", "unique_constraints", "foreign_keys",
             "check_constraints", "indexes")
    out = [{k: o[k] for k in order if k in o} for o in objs]
    return sorted(out, key=lambda o: (o["schema"], o["name"]))


def build_document(engine, version, database, objs, notes):
    tables = [o for o in objs if o["kind"] == "table"]
    views = [o for o in objs if o["kind"] == "view"]
    for o in objs:
        o.pop("kind")
    if not objs:
        notes = notes + ["no tables or views visible: the database is empty, or the login lacks "
                         "VIEW DEFINITION (SQL Server) or USAGE on the schemas (PostgreSQL)"]
    fk_count = sum(len(t.get("foreign_keys", [])) for t in tables)
    return {
        "format": FORMAT,
        "engine": engine,
        "engine_version": version,
        "database": database,
        "source": "catalog metadata only; row_estimate values are engine statistics, not counts",
        "counts": {
            "schemas": len({o["schema"] for o in objs}),
            "tables": len(tables),
            "views": len(views),
            "columns": sum(len(o["columns"]) for o in objs),
            "primary_keys": sum(1 for t in tables if "primary_key" in t),
            "foreign_keys": fk_count,
            "unique_constraints": sum(len(t.get("unique_constraints", [])) for t in tables),
            "check_constraints": sum(len(t.get("check_constraints", [])) for t in tables),
            "indexes": sum(len(o.get("indexes", [])) for o in objs),
        },
        "notes": sorted(notes),
        "tables": tables,
        "views": views,
    }


def repo_root():
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True)
        return pathlib.Path(out.stdout.strip())
    except Exception:
        return pathlib.Path.cwd()


def load_sibling(name):
    """Load a module that sits next to this script, by path (python -I drops the script dir)."""
    import importlib.util
    path = pathlib.Path(__file__).resolve().parent / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_outputs(root, doc, secrets):
    files_mod, view_mod, ossie_mod = load_sibling("ontology_files"), load_sibling("render_view"), load_sibling("ossie_export")
    ontology = root / ".speccen" / "architecture" / "ontology"
    folder = ontology / "data-stores" / files_mod.snake(doc["database"])
    store_id = f"data-stores/{folder.name}"
    markdown = files_mod.store_files(doc, store_id)
    files = {
        folder / "schema.json": json.dumps(doc, indent=2, ensure_ascii=False) + "\n",
        folder / "view.html": view_mod.render(doc),
    }
    files.update({folder / rel: text for rel, text in markdown.items()})
    ossie = ossie_mod.render(doc)  # None when there is no table or view: Ossie needs one dataset
    if ossie is not None:
        files[folder / ossie_mod.OSSIE_FILE] = ossie
    # Check every file before anything is written: a leak leaves nothing behind. Of the view, only what comes from the
    # database: the viewer's own source has words such as `host`, which can also be the name of a server.
    checked = {**files, folder / "view.html": view_mod.dynamic(doc)}
    hits = set().union(*(find_secrets(text, secrets) for text in checked.values()))
    if hits:
        raise Fail(f"nothing written: the output would contain the value of the connection string's "
                   f"{', '.join(sorted(hits))} field. Check whether that value is also an object, column "
                   "or type name in the database", 4)
    (folder / "tables").mkdir(parents=True, exist_ok=True)
    files_mod.remove_stale(folder, markdown)  # a dropped table or schema, or a store no longer split
    if ossie is None:
        (folder / ossie_mod.OSSIE_FILE).unlink(missing_ok=True)
    for path, text in files.items():
        path.write_bytes(text.encode("utf-8"))  # the same bytes on each computer
    index = ontology / "index.md"
    index.write_bytes(files_mod.build_index(ontology).encode("utf-8"))
    summaries = sorted(folder / rel for rel in markdown if not rel.startswith("tables/"))
    exported = [folder / ossie_mod.OSSIE_FILE] if ossie is not None else []
    return folder, [folder / "schema.json", *summaries, folder / "view.html", *exported, folder / "tables", index]


# --------------------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--engine", required=True, choices=ENGINES)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--conn-env", metavar="NAME", help="name of the environment variable holding the string")
    src.add_argument("--conn-stdin", action="store_true", help="read the string from standard input")
    ap.add_argument("--root", type=pathlib.Path, help="repository root (default: the git top level)")
    ap.add_argument("--no-settings", action="store_true", help="for update_architecture.py: do not add the data store to settings.json")
    args = ap.parse_args(argv)

    conn, pairs, hide = "", [], []
    try:
        conn = read_connection(args)
        pairs = parse_conn(conn)
        hide = scrub_values(conn, pairs)
        if args.engine == "postgresql":
            c, driver = connect_postgresql(conn)
            inspect = inspect_postgresql
        else:
            c, driver = connect_sqlserver(conn, pairs)
            inspect = inspect_sqlserver
        try:
            database, version, objs, notes = inspect(c)
        finally:
            try:
                c.rollback()
            except Exception:
                pass
            c.close()
        doc = build_document(args.engine, version, database, normalise(objs), notes)
        root = (args.root or repo_root()).resolve()
        folder, files = write_outputs(root, doc, secret_values(conn, pairs, database))
        cnt = doc["counts"]
        print(f"database: {database} ({version}, driver {driver})")
        print(f"tables: {cnt['tables']}  views: {cnt['views']}  columns: {cnt['columns']}  "
              f"foreign keys: {cnt['foreign_keys']}  indexes: {cnt['indexes']}")
        for n in doc["notes"]:
            print(f"note: {n}")
        for f in files:
            shown = f.relative_to(root) if f.is_relative_to(root) else f
            print(f"wrote {shown}" + (f"/ ({len(list(f.glob('*.md')))} pages)" if f.is_dir() else ""))
        if not args.no_settings:
            store = {"name": folder.name, "engine": args.engine, "connection_env": args.conn_env}
            for line in load_sibling("../../architecture_settings").after_build(root, store=store):
                print(f"warning: {line}", file=sys.stderr)
        return 0
    except Fail as e:
        print(f"error: {scrub(str(e), hide)}", file=sys.stderr)
        return e.code
    except KeyboardInterrupt:
        print("error: interrupted", file=sys.stderr)
        return 1
    except Exception as e:  # driver and catalog errors: scrubbed, no traceback
        msg = scrub(" ".join(error_text(e).split()), hide) or "(no message)"
        print(f"error: {type(e).__name__}: {msg}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
