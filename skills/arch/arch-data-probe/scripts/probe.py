#!/usr/bin/env python3
"""Probe a data store with approved, aggregate-only queries built from a structured plan.

    probe.py check  <round-NN.plan.json>                       validate; print each query's SQL for approval
    probe.py run    <round-NN.plan.json> --approve Q1,Q2 [--confirm-large Q3]
                    (--conn-env NAME | --conn-stdin)            run only the approved queries
    probe.py render <probe-folder>                              write probe.md from the rounds

The agent never writes SQL. A plan names tables, foreign keys and columns that the data store's
ontology (schema.json) declares; this script builds the SQL from them, quotes every identifier,
passes every literal as a parameter, and runs it in a read-only session that it rolls back.

What a query may return, enforced here:
  - count, distinct count, and min / max of a date, time or numeric column;
  - grouped only by a boolean column, a date bucket (day, month, year), or a code column: a
    text column of at most 50 characters in a lookup table, or a foreign key to such a table.
    A lookup table has no foreign keys of its own, at most 200 estimated rows, and is referenced
    by at least one foreign key.
  - at most 50 groups per query; never row values, never text from other columns.

The connection string follows the rules of arch-ontology-data-store: an environment variable or
standard input, never stored, scrubbed from every error. Standard library plus one driver.

Exit codes: 0 done, 1 database error, 2 plan or usage error, 3 driver missing,
            4 a result would contain a connection-string value (nothing written),
            5 the connected database is not the plan's data store.
"""

import argparse
import datetime
import decimal
import importlib.util
import json
import pathlib
import re
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
DATA_STORE_SCRIPTS = HERE.parent.parent / "arch-ontology-data-store" / "scripts"

MAX_GROUPS = 50
MAX_QUERIES = 8
TIMEOUT_S = 30
LARGE_ROWS = 10_000_000
LOOKUP_MAX_ROWS = 200
CODE_MAX_LEN = 50
OPS = {"=", "<>", "<", "<=", ">", ">=", "in", "not in", "is null", "is not null", "between"}
AGGS = {"count", "count_distinct", "min", "max"}
BUCKETS = {"day", "month", "year"}
PLAN_KEYS = {"question", "environment", "data_store", "round", "hypotheses", "queries", "conclusions"}
QUERY_KEYS = {"id", "hypothesis", "purpose", "from", "joins", "where", "exists", "not_exists", "select", "group_by"}


class PlanError(Exception):
    pass


def load_sibling(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ds():
    return load_sibling(DATA_STORE_SCRIPTS / "inspect_datastore.py", "inspect_datastore")


# ---------------------------------------------------------------------------------------- ontology

class Ontology:
    def __init__(self, doc):
        self.doc = doc
        self.engine = doc["engine"]
        self.tables = {}
        for kind in ("tables", "views"):
            for t in doc.get(kind, []):
                self.tables[f"{t['schema']}.{t['name']}"] = t
        self.fks = {}         # "schema.table.fk_name" -> (owner id, fk)
        self.referenced = set()
        for tid, t in self.tables.items():
            for f in t.get("foreign_keys", []):
                self.fks[f"{tid}.{f['name']}"] = (tid, f)
                self.referenced.add(f"{f['references']['schema']}.{f['references']['table']}")

    @classmethod
    def load(cls, folder):
        path = pathlib.Path(folder) / "schema.json"
        try:
            return cls(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError) as e:
            raise PlanError(f"cannot read the ontology at {path}: {e}")

    def table(self, tid):
        if tid not in self.tables:
            raise PlanError(f"unknown table {tid!r}: not in the data store's ontology")
        return self.tables[tid]

    def column(self, ref, allowed_tables):
        if not isinstance(ref, str) or ref.count(".") < 2:
            raise PlanError(f"column {ref!r} must be written as schema.table.column")
        tid, col = ref.rsplit(".", 1)
        if tid not in allowed_tables:
            raise PlanError(f"column {ref!r}: table {tid} is not part of this query")
        for c in self.table(tid)["columns"]:
            if c["name"] == col:
                return tid, c
        raise PlanError(f"unknown column {ref!r}")

    def is_lookup(self, tid):
        t = self.tables[tid]
        est = t.get("row_estimate")
        return (not t.get("foreign_keys") and est is not None and est <= LOOKUP_MAX_ROWS
                and tid in self.referenced)


def type_class(sql_type):
    t = sql_type.lower()
    if re.match(r"^(date|time|timestamp|datetime|smalldatetime|datetime2|datetimeoffset)\b", t):
        return "temporal"
    if re.match(r"^(smallint|integer|int|bigint|tinyint|numeric|decimal|real|double precision|float|money|smallmoney)\b", t):
        return "numeric"
    if t in ("boolean", "bit"):
        return "boolean"
    m = re.match(r"^(char|nchar|varchar|nvarchar|character varying|character)\((\d+)\)$", t)
    if m:
        return "code" if int(m.group(2)) <= CODE_MAX_LEN else "text"
    return "other"


# ---------------------------------------------------------------------------------------- SQL

class Dialect:
    def __init__(self, engine, placeholder="%s"):
        self.engine = engine
        self.ph = placeholder

    def ident(self, name):
        if self.engine == "sqlserver":
            return "[" + name.replace("]", "]]") + "]"
        return '"' + name.replace('"', '""') + '"'

    def table(self, tid):
        schema, name = tid.split(".", 1)
        return f"{self.ident(schema)}.{self.ident(name)}"

    def bucket(self, expr, unit):
        if self.engine == "sqlserver":
            return {"day": f"CAST({expr} AS date)",
                    "month": f"DATEFROMPARTS(YEAR({expr}), MONTH({expr}), 1)",
                    "year": f"DATEFROMPARTS(YEAR({expr}), 1, 1)"}[unit]
        return f"CAST(date_trunc('{unit}', {expr}) AS date)"

    def limit(self, select_sql, n):
        if self.engine == "sqlserver":
            return select_sql.replace("SELECT ", f"SELECT TOP {n} ", 1)
        return select_sql + f"\nLIMIT {n}"


def build_query(q, onto, d):
    """Validate one query against the ontology and return (sql, params, columns, tables)."""
    unknown = set(q) - QUERY_KEYS
    if unknown:
        raise PlanError(f"{q.get('id', '?')}: unknown keys {sorted(unknown)} (free SQL is not accepted)")
    qid = q.get("id")
    if not isinstance(qid, str) or not re.fullmatch(r"Q\d+", qid):
        raise PlanError(f"query id {qid!r} must look like Q1, Q2, ...")

    base = q.get("from")
    onto.table(base)
    aliases = {base: "t0"}
    joins_sql = []
    for j in q.get("joins", []):
        ref = j.get("fk")
        if ref not in onto.fks:
            raise PlanError(f"{qid}: unknown foreign key {ref!r} (write it as schema.table.constraint_name)")
        owner, f = onto.fks[ref]
        target = f"{f['references']['schema']}.{f['references']['table']}"
        if owner in aliases and target not in aliases:
            new, known = target, owner
        elif target in aliases and owner not in aliases:
            new, known = owner, target
        else:
            raise PlanError(f"{qid}: foreign key {ref} must connect a table already in the query to a new one")
        kind = j.get("type", "inner")
        if kind not in ("inner", "left"):
            raise PlanError(f"{qid}: join type must be inner or left")
        aliases[new] = f"t{len(aliases)}"
        cond = " AND ".join(
            f"{aliases[owner]}.{d.ident(fc)} = {aliases[target]}.{d.ident(rc)}"
            for fc, rc in zip(f["columns"], f["references"]["columns"]))
        joins_sql.append(f"{'LEFT JOIN' if kind == 'left' else 'JOIN'} {d.table(new)} {aliases[new]} ON {cond}")

    params = []

    def predicates(items, allowed, alias_of):
        out = []
        for w in items:
            tid, col = onto.column(w.get("column"), allowed)
            expr = f"{alias_of[tid]}.{d.ident(col['name'])}"
            op = str(w.get("op", "")).lower()
            if op not in OPS:
                raise PlanError(f"{qid}: operator {w.get('op')!r} is not allowed")
            v = w.get("value")
            if op in ("is null", "is not null"):
                out.append(f"{expr} {op.upper()}")
            elif op in ("in", "not in"):
                if not isinstance(v, list) or not v or len(v) > 100:
                    raise PlanError(f"{qid}: {op} needs a list of 1 to 100 values")
                out.append(f"{expr} {op.upper()} ({', '.join([d.ph] * len(v))})")
                params.extend(_literal(x, qid) for x in v)
            elif op == "between":
                if not isinstance(v, list) or len(v) != 2:
                    raise PlanError(f"{qid}: between needs [low, high]")
                out.append(f"{expr} BETWEEN {d.ph} AND {d.ph}")
                params.extend(_literal(x, qid) for x in v)
            else:
                out.append(f"{expr} {op} {d.ph}")
                params.append(_literal(v, qid))
        return out

    conds = predicates(q.get("where", []), set(aliases), aliases)
    for key, neg in (("exists", ""), ("not_exists", "NOT ")):
        for e in q.get(key, []):
            ref = e.get("fk")
            if ref not in onto.fks:
                raise PlanError(f"{qid}: unknown foreign key {ref!r} in {key}")
            owner, f = onto.fks[ref]
            target = f"{f['references']['schema']}.{f['references']['table']}"
            if owner in aliases and target not in aliases:
                other, mine = target, owner
            elif target in aliases and owner not in aliases:
                other, mine = owner, target
            else:
                raise PlanError(f"{qid}: {key} foreign key {ref} must lead from a table in the query to another table")
            sub_alias = f"s{len(conds)}"
            link = " AND ".join(
                f"{sub_alias if owner == other else aliases[owner]}.{d.ident(fc)} = "
                f"{sub_alias if target == other else aliases[target]}.{d.ident(rc)}"
                for fc, rc in zip(f["columns"], f["references"]["columns"]))
            extra = predicates(e.get("where", []), {other}, {other: sub_alias})
            conds.append(f"{neg}EXISTS (SELECT 1 FROM {d.table(other)} {sub_alias} WHERE "
                         + " AND ".join([link] + extra) + ")")

    selects, columns = [], []
    for g in q.get("group_by", []):
        tid, col = onto.column(g.get("column"), set(aliases))
        expr = f"{aliases[tid]}.{d.ident(col['name'])}"
        cls = type_class(col["type"])
        name = f"{tid}.{col['name']}"
        if "bucket" in g:
            if cls != "temporal" or g["bucket"] not in BUCKETS:
                raise PlanError(f"{qid}: a bucket (day, month, year) needs a date or time column; {name} is {col['type']}")
            expr, name = d.bucket(expr, g["bucket"]), f"{name} ({g['bucket']})"
        elif cls == "boolean":
            pass
        elif cls == "code" and onto.is_lookup(tid):
            pass
        elif _fk_to_lookup(onto, tid, col["name"]):
            pass
        else:
            raise PlanError(f"{qid}: cannot group by {name} ({col['type']}): only booleans, date buckets, "
                            "and code columns of lookup tables or foreign keys to them")
        selects.append(expr)
        columns.append(name)
    group_exprs = list(selects)

    aggs = q.get("select") or [{"agg": "count"}]
    for a in aggs:
        agg = a.get("agg")
        if agg not in AGGS:
            raise PlanError(f"{qid}: aggregate {agg!r} is not allowed")
        if agg == "count":
            selects.append("COUNT(*)")
            columns.append("count")
            continue
        tid, col = onto.column(a.get("column"), set(aliases))
        expr = f"{aliases[tid]}.{d.ident(col['name'])}"
        if agg == "count_distinct":
            selects.append(f"COUNT(DISTINCT {expr})")
        else:
            if type_class(col["type"]) not in ("temporal", "numeric"):
                raise PlanError(f"{qid}: {agg} is allowed only on date, time or numeric columns; "
                                f"{tid}.{col['name']} is {col['type']}")
            selects.append(f"{agg.upper()}({expr})")
        columns.append(f"{agg}({tid}.{col['name']})")

    sql = f"SELECT {', '.join(selects)}\nFROM {d.table(base)} t0"
    if joins_sql:
        sql += "\n" + "\n".join(joins_sql)
    if conds:
        sql += "\nWHERE " + "\n  AND ".join(conds)
    if group_exprs:
        sql += "\nGROUP BY " + ", ".join(group_exprs)
        sql += f"\nORDER BY {len(group_exprs) + 1} DESC"
        sql = d.limit(sql, MAX_GROUPS + 1)
    tables = sorted(set(aliases) | {t for t in _subquery_tables(q, onto)})
    return sql, params, columns, tables


def _subquery_tables(q, onto):
    for key in ("exists", "not_exists"):
        for e in q.get(key, []):
            if e.get("fk") in onto.fks:
                owner, f = onto.fks[e["fk"]]
                yield owner
                yield f"{f['references']['schema']}.{f['references']['table']}"


def _fk_to_lookup(onto, tid, col):
    for f in onto.tables[tid].get("foreign_keys", []):
        target = f"{f['references']['schema']}.{f['references']['table']}"
        if f["columns"] == [col] and onto.is_lookup(target):
            return True
    return False


def _literal(v, qid):
    if v is None or isinstance(v, (bool, int, float)):
        return v
    if isinstance(v, str) and len(v) <= 200:
        return v
    raise PlanError(f"{qid}: values must be numbers, booleans or strings of at most 200 characters")


# ---------------------------------------------------------------------------------------- plan

def load_plan(path):
    path = pathlib.Path(path)
    try:
        plan = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise PlanError(f"cannot read the plan {path}: {e}")
    unknown = set(plan) - PLAN_KEYS
    if unknown:
        raise PlanError(f"unknown plan keys {sorted(unknown)}")
    for key in ("question", "environment", "data_store", "round", "hypotheses", "queries"):
        if key not in plan:
            raise PlanError(f"the plan lacks {key!r}")
    hyp = {h.get("id") for h in plan["hypotheses"]}
    if not all(isinstance(h, str) and re.fullmatch(r"H\d+", h) for h in hyp):
        raise PlanError("hypothesis ids must look like H1, H2, ...")
    if not 1 <= len(plan["queries"]) <= MAX_QUERIES:
        raise PlanError(f"a round has 1 to {MAX_QUERIES} queries")
    ids = [q.get("id") for q in plan["queries"]]
    if len(ids) != len(set(ids)):
        raise PlanError("query ids must be unique")
    for q in plan["queries"]:
        if q.get("hypothesis") not in hyp:
            raise PlanError(f"{q.get('id')}: hypothesis {q.get('hypothesis')!r} is not in the plan")
    return plan


def ontology_folder(plan, plan_path):
    folder = pathlib.Path(plan["data_store"])
    if not folder.is_absolute():
        root = _repo_root(pathlib.Path(plan_path).resolve().parent)
        folder = root / folder
    return folder


def _repo_root(start):
    for p in [start, *start.parents]:
        if (p / ".speccen").is_dir():
            return p
    return pathlib.Path.cwd()


def compile_plan(plan, onto, placeholder="%s"):
    d = Dialect(onto.engine, placeholder)
    out = []
    for q in plan["queries"]:
        sql, params, cols, tables = build_query(q, onto, d)
        est = {t: onto.tables[t].get("row_estimate") for t in tables}
        large = [t for t, n in est.items() if n is not None and n > LARGE_ROWS]
        out.append({"id": q["id"], "hypothesis": q["hypothesis"], "purpose": q.get("purpose", ""),
                    "sql": sql, "params": params, "columns": cols, "estimates": est, "large": large})
    return out


def show(plan, compiled):
    lines = [f"Round {plan['round']} · {len(compiled)} queries · data store {plan['data_store']}", ""]
    for c in compiled:
        est = ", ".join(f"{t} ~{n if n is not None else '?'} rows" for t, n in c["estimates"].items())
        lines += [f"{c['id']} ({c['hypothesis']}) — {c['purpose']}", f"   tables: {est}"]
        if c["large"]:
            lines.append(f"   LARGE: {', '.join(c['large'])} above {LARGE_ROWS:,} rows: needs --confirm-large {c['id']}")
        lines += ["   " + l for l in c["sql"].splitlines()]
        if c["params"]:
            lines.append(f"   parameters: {json.dumps(c['params'], ensure_ascii=False)}")
        lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------------------- run

def _plain(v):
    if isinstance(v, (datetime.datetime, datetime.date, datetime.time)):
        return v.isoformat()
    if isinstance(v, decimal.Decimal):
        return int(v) if v == v.to_integral_value() else str(v)
    if isinstance(v, (bytes, bytearray, memoryview)):
        return "<binary>"
    return v


def run(plan_path, approve, confirm_large, conn_args):
    m = ds()
    plan = load_plan(plan_path)
    onto = Ontology.load(ontology_folder(plan, plan_path))
    compiled = {c["id"]: c for c in compile_plan(plan, onto)}
    approved = [a for a in approve if a]
    missing = [a for a in approved if a not in compiled]
    if not approved or missing:
        raise PlanError(f"--approve must list query ids from the plan; unknown: {missing}" if missing
                        else "--approve lists no query")
    for qid in approved:
        if compiled[qid]["large"] and qid not in confirm_large:
            raise PlanError(f"{qid} reads {', '.join(compiled[qid]['large'])} (above {LARGE_ROWS:,} estimated rows): "
                            f"run it only with --confirm-large {qid}, after the person confirms it")

    conn = m.read_connection(conn_args)
    pairs = m.parse_conn(conn)
    hide = m.scrub_values(conn, pairs)
    try:
        if onto.engine == "postgresql":
            c, driver = m.connect_postgresql(conn)
        else:
            c, driver = m.connect_sqlserver(conn, pairs, query_timeout=TIMEOUT_S)
        ph = "?" if driver == "pyodbc" else "%s"
        compiled = {x["id"]: x for x in compile_plan(plan, onto, ph)}
        results = {}
        try:
            cur = c.cursor()
            if onto.engine == "postgresql":
                cur.execute("SHOW transaction_read_only")
                if cur.fetchone()[0] != "on":
                    raise m.Fail("could not open a read-only session")
                cur.execute(f"SET LOCAL statement_timeout = '{TIMEOUT_S}s'")
                cur.execute("SELECT current_database(), current_setting('server_version')")
            else:
                cur.execute("SET LOCK_TIMEOUT 10000")
                cur.execute("SELECT DB_NAME(), CAST(SERVERPROPERTY('ProductVersion') AS nvarchar(64))")
            database, version = cur.fetchone()
            if database != onto.doc["database"]:
                raise m.Fail(f"connected to a different database than the plan's data store "
                             f"({onto.doc['database']}); nothing was run", 5)
            version_note = None
            if str(version).split(" ")[0] not in onto.doc.get("engine_version", ""):
                version_note = "the server version differs from the ontology's: the ontology may be stale"
            for qid in approved:
                q = compiled[qid]
                t0 = time.monotonic()
                cur.execute(q["sql"], tuple(q["params"]))
                fetched = [[_plain(v) for v in row] for row in cur.fetchall()]
                results[qid] = {"columns": q["columns"], "rows": fetched[:MAX_GROUPS],
                                "truncated": len(fetched) > MAX_GROUPS,
                                "elapsed_ms": int((time.monotonic() - t0) * 1000)}
        finally:
            try:
                c.rollback()
            except Exception:
                pass
            c.close()
        record = {"round": plan["round"], "database": database, "engine": onto.engine,
                  "server_version": str(version), "driver": driver,
                  "notes": [version_note] if version_note else [], "results": results}
        text = json.dumps(record, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
        hits = m.find_secrets(text, m.secret_values(conn, pairs, database))
        if hits:
            raise m.Fail(f"nothing written: a result would contain the value of the connection string's "
                         f"{', '.join(sorted(hits))} field", 4)
        out = pathlib.Path(str(plan_path).replace(".plan.json", ".results.json"))
        out.write_text(text, encoding="utf-8")
        return out, record
    except m.Fail:
        raise
    except Exception as e:
        raise m.Fail(f"{type(e).__name__}: {m.scrub(' '.join(m.error_text(e).split()), hide)}", 1)


# ---------------------------------------------------------------------------------------- render

def _cell(v):
    return "—" if v is None else str(v).replace("|", "\\|").replace("\n", " ")


def render(folder):
    folder = pathlib.Path(folder)
    plans = sorted(folder.glob("round-*.plan.json"))
    if not plans:
        raise PlanError(f"no round-NN.plan.json in {folder}")
    first = load_plan(plans[0])
    lines = ["---", "type: Probe", "kind: data-probe",
             f"question: {json.dumps(first['question'], ensure_ascii=False)}",
             f"environment: {json.dumps(first['environment'], ensure_ascii=False)}",
             f"data_store: {json.dumps(first['data_store'], ensure_ascii=False)}",
             f"rounds: {len(plans)}",
             f"description: {json.dumps('Data probe: ' + first['question'], ensure_ascii=False)}",
             "---", "", f"# Data probe — {first['question']}", "",
             f"Environment: **{_cell(first['environment'])}** · data store ontology: `{first['data_store']}`.",
             "Every query was built from the ontology by `probe.py`, approved before it ran, and run "
             "read-only. Results are aggregates only; no row data is recorded.", ""]
    for p in plans:
        plan = load_plan(p)
        res_path = pathlib.Path(str(p).replace(".plan.json", ".results.json"))
        res = json.loads(res_path.read_text(encoding="utf-8")) if res_path.exists() else None
        lines += [f"## Round {plan['round']}", ""]
        if res:
            lines += [f"Database `{res['database']}` · {res['engine']} {res['server_version']}"
                      + "".join(f" · note: {n}" for n in res.get("notes", [])), ""]
        lines += ["### Hypotheses", "", "| # | Hypothesis | Basis | Conclusion |", "|---|---|---|---|"]
        concl = plan.get("conclusions", {})
        for h in plan["hypotheses"]:
            lines.append(f"| {h['id']} | {_cell(h.get('text'))} | {_cell(h.get('basis'))} | {_cell(concl.get(h['id'], 'open'))} |")
        lines += ["", "### Queries", ""]
        for q in plan["queries"]:
            r = (res or {}).get("results", {}).get(q["id"])
            lines += [f"**{q['id']}** ({q['hypothesis']}) — {_cell(q.get('purpose', ''))}", ""]
            if r is None:
                lines += ["Not run.", ""]
                continue
            lines += ["| " + " | ".join(_cell(c) for c in r["columns"]) + " |",
                      "|" + "---|" * len(r["columns"])]
            lines += ["| " + " | ".join(_cell(v) for v in row) + " |" for row in r["rows"]] or []
            if not r["rows"]:
                lines.append("| " + " | ".join("—" for _ in r["columns"]) + " |")
            if r["truncated"]:
                lines.append(f"\nOnly the first {MAX_GROUPS} groups are shown.")
            lines.append("")
    (folder / "probe.md").write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")
    return folder / "probe.md"


# ---------------------------------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("plan")
    r = sub.add_parser("run")
    r.add_argument("plan")
    r.add_argument("--approve", required=True, help="comma-separated query ids the person approved")
    r.add_argument("--confirm-large", default="", help="comma-separated query ids confirmed for large tables")
    src = r.add_mutually_exclusive_group(required=True)
    src.add_argument("--conn-env", metavar="NAME")
    src.add_argument("--conn-stdin", action="store_true")
    g = sub.add_parser("render")
    g.add_argument("folder")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "check":
            plan = load_plan(args.plan)
            onto = Ontology.load(ontology_folder(plan, args.plan))
            print(show(plan, compile_plan(plan, onto)))
            return 0
        if args.cmd == "run":
            out, record = run(args.plan, args.approve.split(","), set(filter(None, args.confirm_large.split(","))), args)
            for qid, res in record["results"].items():
                print(f"{qid}: {len(res['rows'])} row(s){' (truncated)' if res['truncated'] else ''} in {res['elapsed_ms']} ms")
            for n in record["notes"]:
                print(f"note: {n}")
            print(f"wrote {out}")
            return 0
        print(f"wrote {render(args.folder)}")
        return 0
    except PlanError as e:
        print(f"plan error: {e}", file=sys.stderr)
        return 2
    except Exception as e:
        code = getattr(e, "code", None)
        if isinstance(code, int):
            print(f"error: {e}", file=sys.stderr)
            return code
        raise


if __name__ == "__main__":
    sys.exit(main())
