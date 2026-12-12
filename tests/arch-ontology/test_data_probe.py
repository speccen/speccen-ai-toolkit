"""Offline tests for arch-data-probe: plan validation, SQL generation and the record. No database.

Run: python -I -m unittest discover -s tests/arch-ontology
"""

import copy
import importlib.util
import json
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "examples" / "data-store-ontology" / "ontology" / "data-stores" / "harbour_events"

spec = importlib.util.spec_from_file_location("probe", ROOT / "skills" / "arch" / "arch-data-probe" / "scripts" / "probe.py")
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


def onto(engine=None):
    doc = json.loads((SAMPLE / "schema.json").read_text(encoding="utf-8"))
    if engine:
        doc["engine"] = engine
    return probe.Ontology(doc)


def build(q, engine=None, ph="%s"):
    o = onto(engine)
    q = {"id": "Q1", **q}
    return probe.build_query(q, o, probe.Dialect(o.engine, ph))


def refused(test, q, fragment):
    with test.assertRaises(probe.PlanError) as ctx:
        build(q)
    test.assertIn(fragment, str(ctx.exception))


class AllowedQueries(unittest.TestCase):
    def test_not_exists_along_a_declared_fk_grouped_by_month_and_lookup(self):
        sql, params, cols, tables = build({
            "from": "booking.booking", "not_exists": [{"fk": "billing.invoice.invoice_booking_id_fkey"}],
            "group_by": [{"column": "booking.booking.booked_at", "bucket": "month"},
                         {"column": "booking.booking.status_code"}]})
        self.assertIn('NOT EXISTS (SELECT 1 FROM "billing"."invoice" s0 WHERE s0."booking_id" = t0."id")', sql)
        self.assertIn("date_trunc('month', t0.\"booked_at\")", sql)
        self.assertTrue(sql.endswith("LIMIT 51"))
        self.assertEqual(cols[-1], "count")
        self.assertEqual(tables, ["billing.invoice", "booking.booking"])

    def test_values_are_parameters_never_text(self):
        sql, params, _, _ = build({"from": "core.person",
                                   "where": [{"column": "core.person.email", "op": "=", "value": "x'; drop table t; --"}]})
        self.assertNotIn("drop table", sql)
        self.assertEqual(params, ["x'; drop table t; --"])

    def test_sqlserver_dialect(self):
        sql, params, _, _ = build({
            "from": "booking.booking", "joins": [{"fk": "booking.booking.booking_person_id_fkey"}],
            "where": [{"column": "booking.booking.status_code", "op": "in", "value": ["open", "confirmed"]}],
            "group_by": [{"column": "booking.booking.booked_at", "bucket": "year"}]}, engine="sqlserver", ph="?")
        self.assertTrue(sql.startswith("SELECT TOP 51 DATEFROMPARTS(YEAR(t0.[booked_at]), 1, 1)"))
        self.assertIn("JOIN [core].[person] t1 ON t0.[person_id] = t1.[id]", sql)
        self.assertIn("IN (?, ?)", sql)
        self.assertNotIn("LIMIT", sql)

    def test_identifier_quoting_escapes(self):
        d = probe.Dialect("sqlserver")
        self.assertEqual(d.ident("a]b"), "[a]]b]")
        self.assertEqual(probe.Dialect("postgresql").ident('a"b'), '"a""b"')

    def test_min_max_of_dates_and_distinct_count(self):
        sql, _, cols, _ = build({"from": "billing.invoice", "select": [
            {"agg": "count_distinct", "column": "billing.invoice.booking_id"},
            {"agg": "max", "column": "billing.invoice.issued_on"}]})
        self.assertIn('COUNT(DISTINCT t0."booking_id")', sql)
        self.assertEqual(cols, ["count_distinct(billing.invoice.booking_id)", "max(billing.invoice.issued_on)"])


class RefusedQueries(unittest.TestCase):
    def test_free_sql(self):
        refused(self, {"from": "core.person", "sql": "select * from core.person"}, "free SQL")

    def test_unknown_table_and_column(self):
        refused(self, {"from": "core.nope"}, "unknown table")
        refused(self, {"from": "core.person", "where": [{"column": "core.person.nope", "op": "is null"}]}, "unknown column")

    def test_group_by_personal_text(self):
        refused(self, {"from": "core.person", "group_by": [{"column": "core.person.email"}]}, "cannot group by")

    def test_group_by_fk_to_a_non_lookup(self):
        refused(self, {"from": "booking.booking", "group_by": [{"column": "booking.booking.person_id"}]}, "cannot group by")

    def test_min_of_text(self):
        refused(self, {"from": "core.person", "select": [{"agg": "min", "column": "core.person.family_name"}]}, "only on date")

    def test_join_not_along_a_declared_fk(self):
        refused(self, {"from": "core.person", "joins": [{"fk": "billing.invoice.invoice_booking_id_fkey"}]}, "must connect")

    def test_operator_and_value(self):
        refused(self, {"from": "core.person", "where": [{"column": "core.person.email", "op": "like", "value": "%"}]}, "not allowed")
        refused(self, {"from": "core.person", "where": [{"column": "core.person.email", "op": "=", "value": {"a": 1}}]}, "values must")

    def test_bucket_on_a_non_date(self):
        refused(self, {"from": "core.person", "group_by": [{"column": "core.person.email", "bucket": "month"}]}, "bucket")


class Plans(unittest.TestCase):
    def plan(self, **over):
        p = {"question": "q", "environment": "test", "data_store": str(SAMPLE), "round": 1,
             "hypotheses": [{"id": "H1", "text": "t", "basis": "b"}],
             "queries": [{"id": "Q1", "hypothesis": "H1", "purpose": "p", "from": "billing.invoice"}]}
        p.update(over)
        return p

    def write(self, folder, plan, n=1):
        path = pathlib.Path(folder) / f"round-{n:02d}.plan.json"
        path.write_text(json.dumps(plan), encoding="utf-8")
        return path

    def test_large_tables_need_confirmation(self):
        o = onto()
        o.tables["billing.invoice"]["row_estimate"] = probe.LARGE_ROWS + 1
        compiled = probe.compile_plan(self.plan(), o)
        self.assertEqual(compiled[0]["large"], ["billing.invoice"])
        self.assertIn("--confirm-large Q1", probe.show(self.plan(), compiled))

    def test_plan_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            too_many = self.plan(queries=[{"id": f"Q{i}", "hypothesis": "H1", "from": "billing.invoice"} for i in range(1, 10)])
            with self.assertRaises(probe.PlanError):
                probe.load_plan(self.write(tmp, too_many))
            orphan = self.plan(queries=[{"id": "Q1", "hypothesis": "H9", "from": "billing.invoice"}])
            with self.assertRaises(probe.PlanError):
                probe.load_plan(self.write(tmp, orphan))

    def test_render_records_counts_and_conclusions(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = self.plan(conclusions={"H1": "Confirmed: Q1 counts 3."})
            path = self.write(tmp, plan)
            results = {"round": 1, "database": "harbour_events", "engine": "postgresql", "server_version": "17.2",
                       "driver": "psycopg", "notes": [],
                       "results": {"Q1": {"columns": ["count"], "rows": [[3]], "truncated": False, "elapsed_ms": 1}}}
            pathlib.Path(str(path).replace(".plan.json", ".results.json")).write_text(json.dumps(results))
            text = probe.render(tmp).read_text(encoding="utf-8")
            self.assertIn("type: Probe", text)
            self.assertIn("| H1 | t | b | Confirmed: Q1 counts 3. |", text)
            self.assertIn("| 3 |", text)

    def test_run_refuses_unapproved_and_unconfirmed_before_connecting(self):
        with tempfile.TemporaryDirectory() as tmp:
            o = json.loads((SAMPLE / "schema.json").read_text())
            for t in o["tables"]:
                if t["name"] == "invoice":
                    t["row_estimate"] = probe.LARGE_ROWS + 1
            store = pathlib.Path(tmp) / "store"
            store.mkdir()
            (store / "schema.json").write_text(json.dumps(o))
            path = self.write(tmp, self.plan(data_store=str(store)))
            with self.assertRaises(probe.PlanError):
                probe.run(path, ["Q9"], set(), None)
            with self.assertRaises(probe.PlanError) as ctx:
                probe.run(path, ["Q1"], set(), None)
            self.assertIn("--confirm-large Q1", str(ctx.exception))


class SharedSecrets(unittest.TestCase):
    def test_user_name_inside_a_word_is_not_a_leak(self):
        m = probe.ds()
        conn = "host=db1.internal dbname=shop user=postgres password=Secret99"
        secrets = m.secret_values(conn, m.parse_conn(conn), "shop")
        self.assertEqual(m.find_secrets('"engine": "postgresql"', secrets), set())
        self.assertEqual(m.find_secrets("owner: postgres", secrets), {"user"})
        self.assertEqual(m.find_secrets("xSecret99x", secrets), {"password"})


if __name__ == "__main__":
    unittest.main()
