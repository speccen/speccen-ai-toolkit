"""Offline tests for arch-ontology-data-store: no database, no driver, standard library only.

Run: python -I -m unittest discover -s tests/arch-ontology
"""

import copy
import importlib.util
import json
import pathlib
import re
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "arch" / "arch-ontology-data-store"
FIXTURE = pathlib.Path(__file__).resolve().parent / "fixtures" / "schema.json"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


inspect = load("inspect_datastore")
files = load("ontology_files")
view = load("render_view")


def fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class ConnectionStringTests(unittest.TestCase):
    def test_ado_braces_and_host_port(self):
        pairs = dict(inspect.parse_conn("Server=tcp:db,1433;Database=Venue;User Id=reader;Password={p;w}}x};Encrypt=yes"))
        self.assertEqual(pairs["password"], "p;w}x")
        self.assertEqual(pairs["server"], "tcp:db,1433")
        self.assertEqual(pairs["encrypt"], "yes")

    def test_libpq_quoted(self):
        pairs = dict(inspect.parse_conn("host=localhost dbname=venue user=reader password='a b\\'c'"))
        self.assertEqual(pairs["password"], "a b'c")

    def test_url_keeps_encoded_password_secret(self):
        conn = "postgresql://reader:p%40ss@localhost:5432/venue"
        secrets = inspect.secret_values(conn, inspect.parse_conn(conn))
        self.assertIn("p@ss", secrets)
        self.assertIn("p%40ss", secrets)

    def test_database_name_is_allowed_even_as_user(self):
        conn = "host=h1.example dbname=postgres user=postgres password=Secret99"
        secrets = inspect.secret_values(conn, inspect.parse_conn(conn), "postgres")
        self.assertNotIn("postgres", secrets)
        self.assertIn("Secret99", secrets)
        self.assertIn("h1.example", secrets)

    def test_errors_are_scrubbed_including_host_part(self):
        conn = "Server=dbhost,1433;Database=Venue;User Id=reader;Password=Secret99"
        hide = inspect.scrub_values(conn, inspect.parse_conn(conn))
        msg = inspect.scrub("Login failed for user 'reader' on dbhost with Secret99", hide)
        for value in ("reader", "dbhost", "Secret99"):
            self.assertNotIn(value, msg)

    def test_pymssql_error_tuple_is_one_line(self):
        err = Exception((18456, b"Login failed for user 'x'.DB-Lib error message 20018, severity 14"))
        self.assertEqual(inspect.error_text(err), "18456: Login failed for user 'x'.")


class TypeFormattingTests(unittest.TestCase):
    def test_sqlserver_types(self):
        t = inspect.mssql_type
        self.assertEqual(t("nvarchar", "sys", False, -1, 0, 0), "nvarchar(max)")
        self.assertEqual(t("nvarchar", "sys", False, 100, 0, 0), "nvarchar(50)")
        self.assertEqual(t("decimal", "sys", False, 9, 18, 2), "decimal(18,2)")
        self.assertEqual(t("datetime2", "sys", False, 8, 27, 3), "datetime2(3)")
        self.assertEqual(t("float", "sys", False, 8, 53, 0), "float")
        self.assertEqual(t("ShortName", "dbo", True, 100, 0, 0), "dbo.ShortName")


class OutputTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.doc = fixture()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, doc=None, secrets=None):
        return inspect.write_outputs(self.root, doc or self.doc, secrets or {})

    def test_layout_and_index(self):
        folder, _ = self.write()
        onto = self.root / ".speccen" / "architecture" / "ontology"
        self.assertEqual(folder, onto / "data-stores" / "ontology_fixture")
        for name in ("schema.json", "summary.md", "view.html"):
            self.assertTrue((folder / name).is_file(), name)
        pages = sorted(p.name for p in (folder / "tables").glob("*.md"))
        self.assertEqual(pages, ["dbo.Room.md", "dbo.Venue.md", "sales.Booking.md", "sales.OpenBookings.md"])
        index = (onto / "index.md").read_text(encoding="utf-8")
        self.assertIn("data-stores/ontology_fixture/summary.md", index)

    def test_deterministic(self):
        folder, _ = self.write()
        first = {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}
        self.write()
        second = {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}
        self.assertEqual(first, second)

    def test_leak_writes_nothing(self):
        with self.assertRaises(inspect.Fail) as ctx:
            self.write(secrets={"Booking": "user id"})
        self.assertEqual(ctx.exception.code, 4)
        self.assertNotIn("Booking", str(ctx.exception))
        self.assertFalse((self.root / ".speccen").exists())

    def test_dropped_table_page_is_removed(self):
        folder, _ = self.write()
        smaller = copy.deepcopy(self.doc)
        smaller["tables"] = [t for t in smaller["tables"] if t["name"] != "Room"]
        for t in smaller["tables"]:
            t["foreign_keys"] = [f for f in t.get("foreign_keys", []) if f["references"]["table"] != "Room"]
        self.write(smaller)
        self.assertFalse((folder / "tables" / "dbo.Room.md").exists())

    def test_table_page_relations_and_frontmatter(self):
        pages = files.table_pages(self.doc, "data-stores/ontology_fixture")
        venue = pages["dbo.Venue.md"]
        self.assertTrue(venue.startswith("---\n"))
        self.assertIn('kind: "table"', venue)
        self.assertIn("## Referenced by", venue)
        self.assertIn("[`sales.Booking`](sales.Booking.md)", venue)
        booking = pages["sales.Booking.md"]
        self.assertRegex(booking, r"`VenueId, RoomNo` → \[`dbo.Room`\]\(dbo.Room.md\)")
        self.assertIn("on delete NO ACTION, on update CASCADE", booking)

    def test_summary_links_every_table_page(self):
        summary = files.build_summary(self.doc, "data-stores/ontology_fixture")
        for name in files.table_pages(self.doc, "x"):
            self.assertIn(f"(tables/{name})", summary)


class SplitTests(unittest.TestCase):
    """A large multi-schema store is summarised per schema; a small one keeps one summary."""

    @staticmethod
    def large(copies=40):
        doc = fixture()
        tables = []
        for t in doc["tables"]:
            for k in range(copies):
                c = copy.deepcopy(t)
                c["name"] = f"{t['name']}_{k:02d}"
                for f in c.get("foreign_keys", []):
                    f["name"] += f"_{k:02d}"
                    f["references"]["table"] += f"_{k:02d}"
                tables.append(c)
        doc["tables"] = tables
        return doc

    def test_small_store_is_not_split(self):
        out = files.store_files(fixture(), "data-stores/x")
        self.assertEqual([k for k in out if not k.startswith("tables/")], ["summary.md"])

    def test_large_store_is_split_and_overview_stays_small(self):
        doc = self.large()
        out = files.store_files(doc, "data-stores/x")
        self.assertIn('split: "by-schema"', out["summary.md"])
        self.assertEqual(sorted(k for k in out if k.startswith("summary-")), ["summary-dbo.md", "summary-sales.md"])
        self.assertLess(len(out["summary.md"].encode()), files.SPLIT_BYTES // 4)
        self.assertIn("| `sales` | `dbo` |", out["summary.md"])
        dbo = out["summary-dbo.md"]
        self.assertIn("## Foreign keys into this schema", dbo)
        self.assertIn("[Schema sales](../summary-sales.md)", out["tables/sales.Booking_00.md"])
        for k in out:
            if k.startswith("tables/dbo."):
                self.assertIn(f"({k})", dbo)

    def test_shrinking_removes_stale_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            big = self.large()
            big["database"] = "OntologyFixture"
            folder, _ = inspect.write_outputs(root, big, {})
            self.assertTrue((folder / "summary-dbo.md").exists())
            inspect.write_outputs(root, fixture(), {})
            self.assertEqual(sorted(p.name for p in folder.glob("summary*.md")), ["summary.md"])
            self.assertEqual(len(list((folder / "tables").glob("*.md"))), 4)


class ViewerTests(unittest.TestCase):
    def test_single_self_contained_page(self):
        html = view.render(fixture())
        self.assertNotIn("{{", html)
        self.assertNotRegex(html, r"<(script|link|img)[^>]+(src|href)=\"?https?:")
        self.assertEqual(len(re.findall(r"<script", html)), 2)

    def test_data_cannot_close_the_script(self):
        doc = fixture()
        doc["tables"][0]["description"] = "</script><script>alert(1)</script> & <!--"
        html = view.render(doc)
        data = html.split('id="schema-data">', 1)[1].split("</script>", 1)[0]
        self.assertNotIn("<", data)
        self.assertEqual(json.loads(data)["tables"][0]["description"], doc["tables"][0]["description"])

    def test_viewer_sets_data_as_text_only(self):
        for js in (SKILL / "viewer").glob("*.js"):
            src = js.read_text(encoding="utf-8")
            self.assertNotIn("innerHTML", src, js.name)
            self.assertNotIn("insertAdjacentHTML", src, js.name)
            self.assertNotIn("eval(", src, js.name)


class ExampleTests(unittest.TestCase):
    def test_committed_sample_is_current(self):
        spec = importlib.util.spec_from_file_location("make_sample", ROOT / "examples" / "data-store-ontology" / "make_sample.py")
        sample = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sample)
        committed = ROOT / "examples" / "data-store-ontology" / "ontology"
        with tempfile.TemporaryDirectory() as tmp:
            sample.build(tmp)
            fresh = {p.relative_to(tmp).as_posix(): p.read_bytes() for p in pathlib.Path(tmp).rglob("*") if p.is_file()}
        have = {p.relative_to(committed).as_posix(): p.read_bytes() for p in committed.rglob("*") if p.is_file()}
        self.assertEqual(sorted(fresh), sorted(have), "rerun examples/data-store-ontology/make_sample.py")
        for rel in fresh:
            self.assertEqual(fresh[rel], have[rel], f"{rel} is out of date: rerun examples/data-store-ontology/make_sample.py")


class SkillTextTests(unittest.TestCase):
    def test_connection_string_rules(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("--conn-env", text)
        self.assertIn("<<'SPECCEN_CONN_END'", text)
        self.assertIn("never repeat it in a reply", text)

    def test_governing_skill_wires_the_ontology(self):
        gov = (ROOT / "skills" / "sdd" / "sdd-governing-workflow" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/system-ontology.md", gov)
        self.assertIn("15. The system ontology", gov)
        for phase in ("sdd-code-analysis", "sdd-compliance-review", "sdd-specification", "sdd-implementation"):
            text = (ROOT / "skills" / "sdd" / phase / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("references/system-ontology.md", text, phase)


if __name__ == "__main__":
    unittest.main()
