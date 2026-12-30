#!/usr/bin/env python3
"""Read the id and the name of each row of the code lists that a person approved. It is the only script of this skill that connects to a database.

    python read_rows.py <data-store> [--root <repo-root>]                                         show the queries and their approval code; nothing runs
    python read_rows.py <data-store> [--root <repo-root>] --approve <code> (--conn-env NAME | --conn-stdin)      run exactly these queries

A list of codelists.txt is read only when its line has `columns: <id>, <name>`. The code belongs to the queries: when a list, a column or the database
changes, the old code is refused. Each query is one SELECT of two columns with a limit, in a read-only session. A table with more than 200 rows, or
with a text of more than 200 characters, is no code list: then nothing is written.

It writes codelist-values.json beside codelists.txt. build_meaning.py reads that file, and no other script changes it.

Exit codes: 0 written or shown, 1 the connection, a query or a table is refused, 2 usage error or no approval, 3 no driver, 4 a row has a part of the
connection string, 5 another database. After an error nothing is written. The connection string is never stored and never shown.
"""

import argparse
import datetime
import hashlib
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MEANING = _load(HERE / "build_meaning.py", "build_meaning_for_rows")
STORE = _load(HERE.parent.parent / "arch-ontology-data-store" / "scripts" / "inspect_datastore.py", "inspect_datastore_for_rows")
MOST_ROWS, MOST_TEXT, SECONDS = 200, 200, 30


def plan(onto, name):
    """(the document of the data store, [(table, id column, name column, estimate, query)], the approval code)"""
    folder = onto / MEANING.LAYER / name
    try:
        doc = json.loads((onto / "data-stores" / name / "schema.json").read_text(encoding="utf-8"))
        text = (folder / "codelists.txt").read_text(encoding="utf-8-sig")
    except (OSError, ValueError):
        raise STORE.Fail(f"there is no codelists.txt or no data store with the name {name}", 2)
    tables = {f"{t['schema']}.{t['name']}": t for t in doc["tables"]}
    part = MEANING.Part("codelists.txt", tables, None, False)
    lists = MEANING.read_codelists(text, "", part, part, None)
    if part.problems:
        raise STORE.Fail("; ".join(f"codelists.txt:{n}: {x}" for n, x in part.problems), 2)
    sqlserver, out = doc["engine"] == "sqlserver", []
    quote = (lambda x: "[" + x.replace("]", "]]") + "]") if sqlserver else (lambda x: '"' + x.replace('"', '""') + '"')
    for x in lists:
        if x["columns"]:
            a, b = map(quote, x["columns"])
            t = tables[x["table"]]
            query = f"SELECT {f'TOP ({MOST_ROWS + 1}) ' if sqlserver else ''}{a}, {b} FROM {quote(t['schema'])}.{quote(t['name'])} ORDER BY {a}" + ("" if sqlserver else f" LIMIT {MOST_ROWS + 1}")
            out.append((x["table"], *x["columns"], t.get("row_estimate"), query))
            if (t.get("row_estimate") or 0) > MOST_ROWS:
                raise STORE.Fail(f"{x['table']} has about {t['row_estimate']:,} rows, more than {MOST_ROWS} rows is no code list; remove its `columns`", 1)
    code = hashlib.sha256("\n".join([doc["engine"], doc["database"], *(x[-1] for x in out)]).encode("utf-8")).hexdigest()[:10]
    return doc, out, code


def show(doc, queries, code):
    if not queries:
        return "No line of codelists.txt has `columns: <id>, <name>`, so there is nothing to read."
    lines = [f"Database {doc['database']}: {len(queries)} {'query' if len(queries) == 1 else 'queries'}, each with two columns and at most {MOST_ROWS} rows. Nothing ran.", ""]
    for table, a, b, estimate, query in queries:
        lines += [f"{table} ({a}, {b}), about {'?' if estimate is None else estimate} rows", f"    {query}"]
    return "\n".join(lines + ["", f"After the person approves this list: --approve {code}"])


def run(doc, queries, args):
    conn, hide = STORE.read_connection(args), None
    try:
        pairs = STORE.parse_conn(conn)
        hide = STORE.scrub_values(conn, pairs)
        c, _ = STORE.connect_postgresql(conn) if doc["engine"] == "postgresql" else STORE.connect_sqlserver(conn, pairs, query_timeout=SECONDS)
        try:
            cur = c.cursor()
            if doc["engine"] == "postgresql":
                cur.execute("SHOW transaction_read_only")
                if cur.fetchone()[0] != "on":
                    raise STORE.Fail("could not open a read-only session")
                cur.execute(f"SET LOCAL statement_timeout = '{SECONDS}s'")
                cur.execute("SELECT current_database()")
            else:
                cur.execute("SET LOCK_TIMEOUT 10000")
                cur.execute("SELECT DB_NAME()")
            if cur.fetchone()[0] != doc["database"]:
                raise STORE.Fail(f"this is another database than {doc['database']}; no table was read", 5)
            lists = {}
            for table, a, b, _, query in queries:
                rows = [["" if v is None else " ".join(str(v).split()) for v in r] for r in STORE.rows(cur, query)]
                if len(rows) > MOST_ROWS:
                    raise STORE.Fail(f"{table} has more than {MOST_ROWS} rows, so it is no code list; remove its `columns`")
                if any(len(v) > MOST_TEXT for r in rows for v in r):
                    raise STORE.Fail(f"{table}.{b} has a text of more than {MOST_TEXT} characters, so it is no name; choose another column")
                lists[table] = {"columns": [a, b], "rows": rows}
        finally:
            try:
                c.rollback()
            except Exception:
                pass
            c.close()
    except STORE.Fail:
        raise
    except Exception as e:  # an error of the driver can have a part of the connection string
        raise STORE.Fail(type(e).__name__ if hide is None else f"{type(e).__name__}: {STORE.scrub(' '.join(STORE.error_text(e).split()), hide)}")
    text = json.dumps({"format": MEANING.VALUES_FORMAT, "database": doc["database"], "read_on": datetime.date.today().isoformat(), "lists": lists}, indent=1, ensure_ascii=False) + "\n"
    hits = STORE.find_secrets(text, STORE.secret_values(conn, pairs, doc["database"]))
    if hits:
        raise STORE.Fail(f"a row has the value of the {', '.join(sorted(hits))} of the connection string", 4)
    return text, lists


def main(argv=None):
    ap = argparse.ArgumentParser(description="Read the id and the name of the rows of approved code lists. Without --approve it only shows the queries.")
    ap.add_argument("data_store", help="the name of the folder under .speccen/architecture/ontology/data-stores/")
    ap.add_argument("--root", default=".", help="the root of the repository (default: this folder)")
    ap.add_argument("--approve", metavar="CODE", help="the code of the list that the person approved")
    source = ap.add_mutually_exclusive_group()
    source.add_argument("--conn-env", metavar="NAME", help="name of the environment variable holding the connection string")
    source.add_argument("--conn-stdin", action="store_true", help="read the connection string from standard input")
    args = ap.parse_args(argv)
    onto = pathlib.Path(args.root) / ".speccen" / "architecture" / "ontology"
    try:
        doc, queries, code = plan(onto, args.data_store)
        if not args.approve:
            print(show(doc, queries, code))
            if args.conn_env or args.conn_stdin:
                raise STORE.Fail("nothing ran: a person approves the list first, and then its code goes in --approve", 2)
            return 0
        if args.approve != code:
            raise STORE.Fail("this code is not of this list: the list changed after the approval. Show the new list to the person", 2)
        if not queries or not (args.conn_env or args.conn_stdin):
            raise STORE.Fail("there is nothing to read" if not queries else "give the connection with --conn-env or --conn-stdin", 2)
        text, lists = run(doc, queries, args)
    except STORE.Fail as e:
        print(f"error: {e}; nothing was written", file=sys.stderr)
        return e.code
    path = onto / MEANING.LAYER / args.data_store / MEANING.VALUES_FILE
    path.write_bytes(text.encode("utf-8"))
    print(f"{len(lists)} code lists, {sum(len(x['rows']) for x in lists.values())} rows\n{path}\nNow run build_meaning.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
