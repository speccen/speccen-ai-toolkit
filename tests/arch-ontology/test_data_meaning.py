"""Tests for the data meaning layer: what each table is for, and who owns its content.

Run: python -I -m unittest discover -s tests/arch-ontology -p test_data_meaning.py
"""

import contextlib
import importlib.util
import io
import json
import pathlib
import shutil
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parents[1] / "skills" / "arch"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUILD = load(ARCH / "arch-ontology-data-meaning" / "scripts" / "build_meaning.py", "build_meaning_t")
UPDATE = load(ARCH / "update_architecture.py", "update_architecture_meaning_t")
NEXT = load(ARCH / "arch-governing-workflow" / "scripts" / "next_step.py", "next_step_meaning_t")
STORE = load(ARCH / "arch-ontology-data-store" / "scripts" / "inspect_datastore.py", "inspect_datastore_meaning_t")
TABLES = {"dbo.Customer": [], "dbo.Order": ["dbo.Customer"], "dbo.OrderLine": ["dbo.Order"], "dbo.OrderStatus": [], "log.Order": [], "log.Mail": []}
AREAS = """# written by an agent
## sales | Sales | What a customer buys.
dbo.Order | One order of a customer.
Order* | A part of an order.
## people | People | Who buys.
Customer | A person or a company.
## technical | Technical | No business data.
log.* | A line of the log.
"""
OWNERS = """## shop | The shop | The sales team | inferred | A user saves an order.
tables | Customer, dbo.Order*
proof | The program stores the order. | src/Orders.cs ~ db.SaveChanges()
note | An import can replace a customer. | document: Import guide
## unknown | - | - | not known | -
tables | log.*
note | No code was found that writes these tables. | -
"""


def quiet(call, argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = call([str(x) for x in argv])
    return code, out.getvalue()


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name) / "repo"
        self.onto = self.root / ".speccen" / "architecture" / "ontology"
        self.folder = self.onto / "data-meaning" / "shop_db"
        self.folder.mkdir(parents=True)
        self.source("db.SaveChanges();")
        self.store(TABLES)

    def source(self, line):
        (self.root / "src").mkdir(exist_ok=True)
        (self.root / "src" / "Orders.cs").write_bytes(f"class Orders\n{{\n    {line}\n}}\n".encode())

    def store(self, tables):
        split = lambda t: dict(zip(("schema", "name"), t.split(".")))
        rows = [{**split(t), "kind": "table", "row_estimate": 1200, "columns": [{"name": "Id", "position": 1, "type": "int", "nullable": False}],
                 "foreign_keys": [{"name": f"FK_{t}_{to}", "columns": ["Id"], "references": {"schema": to.split(".")[0], "table": to.split(".")[1], "columns": ["Id"]}, "on_delete": "NO ACTION", "on_update": "NO ACTION"} for to in links]}
                for t, links in tables.items()]
        STORE.write_outputs(self.root, STORE.build_document("sqlserver", "SQL Server", "shop_db", STORE.normalise(rows), []), {})

    def write(self, **files):
        for name, text in files.items():
            (self.folder / f"{name}.txt").write_bytes(text.encode())

    def build(self, *more, want=0):
        code, said = quiet(BUILD.main, ["shop_db", "--root", self.root, *more])
        self.assertEqual(code, want, said)
        return said

    def text(self, name):
        return (self.folder / name).read_text(encoding="utf-8")

    def doc(self):
        return json.loads(self.text("data-meaning.json"))

    def files(self):
        return {p.name: p.read_bytes() for p in self.folder.iterdir()}


class AreaTests(Case):
    def test_each_table_gets_the_area_of_its_own_line_or_of_the_longest_prefix(self):
        self.write(areas=AREAS)
        self.build()
        self.assertEqual({t["table"]: (t["area"], t["meaning"]) for t in self.doc()["tables"]},
                         {"dbo.Customer": ("people", "A person or a company."), "dbo.Order": ("sales", "One order of a customer."), "dbo.OrderLine": ("sales", "A part of an order."),
                          "dbo.OrderStatus": ("sales", "A part of an order."), "log.Mail": ("technical", "A line of the log."), "log.Order": ("technical", "A line of the log.")})

    def test_the_page_shows_the_areas_their_links_and_the_tables(self):
        self.write(areas=AREAS)
        self.build()
        page = self.text("catalog.md")
        self.assertIn("| [Sales](#sales) | What a customer buys. | 3 | People (1) |", page)
        self.assertIn("| [`dbo.Customer`](../../data-stores/shop_db/tables/dbo.Customer.md) | A person or a company. | 1,200 | 1 |", page)
        self.assertIn("6 of 6 tables", page)
        self.assertFalse((self.folder / "ownership.md").exists())

    def test_a_mistake_stops_the_build_and_changes_nothing(self):
        self.write(areas=AREAS)
        self.build()
        before = self.files()
        for change, said in (((AREAS.replace("Customer |", "Client |")), r"areas\.txt:6: .*Client.*no table[\s\S]*dbo\.Customer has no line"),
                             (AREAS.replace("log.* |", "Mail |").replace("Order* |", "dbo.Order* |"), r"log\.Order has no line"),
                             (AREAS + "Customer | Again.\n", r"areas\.txt:9: .*two lines"),
                             (AREAS.replace("dbo.Order |", "Order |"), r"Order.*dbo\.Order, log\.Order"),
                             (AREAS.replace("## people | People |", "## sales | People |"), r"areas\.txt:5: .*sales.*two times"),
                             ("Customer | First.\n" + AREAS, r"areas\.txt:1: .*below an area")):
            with self.subTest(said):
                self.write(areas=change)
                self.assertRegex(self.build(want=1), said)
                self.assertEqual({**self.files(), "areas.txt": b""}, {**before, "areas.txt": b""})

    def test_a_table_for_later_is_counted_and_does_not_stop(self):
        self.write(areas=AREAS.replace("log.* | A line of the log.", "log.Mail | A mail.") + "later | log.*\n")
        self.build()
        self.assertEqual(self.doc()["counts"]["with_area"], 5)
        self.assertRegex(self.text("catalog.md"), r"5 of 6 tables[\s\S]*## Not done yet\n[\s\S]*log\.Order")


class OwnerTests(Case):
    def test_the_page_shows_each_group_with_its_evidence(self):
        self.write(owners=OWNERS)
        self.build()
        page = self.text("ownership.md")
        self.assertIn("| [The shop](#shop) | 4 | The sales team | inferred | A user saves an order. |", page)
        self.assertIn("| [Not known](#unknown) | 2 | Not known | not known | — |", page)
        self.assertIn("[`Orders.cs:3`](../../../../../src/Orders.cs#L3)", page)
        self.assertIn("document: Import guide", page)
        self.assertEqual({t["owner_group"] for t in self.doc()["tables"]}, {"shop", "unknown"})
        self.assertFalse((self.folder / "catalog.md").exists())

    def test_a_mistake_stops_the_build(self):
        for change, said in ((OWNERS.replace("tables | log.*", "tables | log.*, Customer"), r"owners\.txt:6: .*dbo\.Customer.*two groups.*2"),
                             (OWNERS.replace("tables | log.*", "tables | log.Mail"), r"log\.Order has no line"),
                             (OWNERS.replace("db.SaveChanges()", "db.Save()"), r"owners\.txt:3: .*gone"),
                             (OWNERS.replace("| inferred |", "| guessed |"), r"owners\.txt:1: .*documented, inferred, not known"),
                             (OWNERS.replace("| - | - | not known", "| - | The team | not known"), r"owners\.txt:5: .*`-`.*not known"),
                             (OWNERS.replace("| inferred |", "| not known |"), r"owners\.txt:1: .*`-`.*not known"),
                             (OWNERS + "owner | The team\n", r"owners\.txt:8: unknown line")):
            with self.subTest(said):
                self.write(owners=change)
                self.assertRegex(self.build(want=1), said)
                self.assertEqual(set(self.files()), {"owners.txt"})

    def test_no_page_has_an_address_or_a_configuration_value(self):
        (self.root / "src" / "appsettings.json").write_text(json.dumps({"ConnectionStrings": {"Shop": "Server=sql77-shop;Database=x;Password=Hunter2Secret"}}))
        for bad in ("sql77-shop", "https://wiki.example.com/x"):
            with self.subTest(bad):
                self.write(owners=OWNERS.replace("The sales team", bad))
                said = self.build(want=4)
                self.assertNotIn(bad, said)
                self.assertEqual(set(self.files()), {"owners.txt"})


class LayerTests(Case):
    def setUp(self):
        super().setUp()
        self.write(areas=AREAS, owners=OWNERS)
        code, said = quiet(UPDATE.main, ["--root", self.root, "--init"])
        self.assertEqual(code, 0, said)

    def update(self, *more, want=0):
        code, said = quiet(UPDATE.main, ["--root", self.root, *more])
        self.assertEqual(code, want, said)
        return said

    def test_the_update_builds_a_new_layer_and_the_same_input_gives_the_same_files(self):
        self.assertRegex(self.update("--check", want=3), r"Data meaning shop.*db: not built yet")
        self.update()
        self.update("--check")
        before = self.files()
        self.build()
        self.assertEqual(self.files(), before)
        self.assertRegex((self.onto / "index.md").read_text(encoding="utf-8"), r"## Data meaning\n[\s\S]*data-meaning/shop_db/catalog\.md[\s\S]*ownership\.md")
        start = (self.root / ".speccen/architecture/index.html").read_text(encoding="utf-8")
        self.assertIn("Meaning of the data", start)
        self.assertIn("1 database and 6 tables.", start)
        self.assertIn("One order of a customer.", start)

    def test_a_change_gives_a_mark_until_a_person_corrects_it(self):
        self.update()
        self.source("db.Store();")
        self.store({**{t: [] for t in TABLES if t != "log.Mail"}, "dbo.Invoice": []})
        self.write(areas=AREAS + "log.Mail | A mail.\n")
        said = self.update(want=3)
        for what in (r"dbo\.Invoice", r"log\.Mail", r"db\.SaveChanges\(\)"):
            self.assertRegex(said, what)
        self.assertRegex(self.text("catalog.md"), r"## Check again\n[\s\S]*log\.Mail[\s\S]*dbo\.Invoice")
        self.assertRegex(self.text("ownership.md"), r"## Check again\n[\s\S]*db\.SaveChanges[\s\S]*dbo\.Invoice")
        self.update("--check", want=3)
        self.update(want=3)
        self.write(areas=AREAS + "Invoice | A bill.\n", owners=OWNERS.replace("Customer,", "Customer, Invoice,").replace("db.SaveChanges()", "db.Store()"))
        self.update()
        self.assertNotIn("Check again", self.text("catalog.md") + self.text("ownership.md"))
        self.update("--check")

    def test_a_mistake_in_the_file_still_stops_an_update(self):
        self.update()
        before = self.files()
        self.write(owners=OWNERS.replace("tables | log.*", "tables | log.*, Customer"))
        self.assertRegex(self.update(want=1), r"Data meaning shop.*db: .*two groups")
        self.assertEqual({**self.files(), "owners.txt": b""}, {**before, "owners.txt": b""})

    def test_the_next_step_names_what_is_not_done(self):
        shutil.rmtree(self.folder)
        steps = lambda: {s["for"]: s for s in NEXT.look(self.root)["next"]}
        self.assertEqual(steps()["data-meaning shop_db"]["run"], "/speccen:arch-ontology-data-meaning")
        self.folder.mkdir()
        self.write(areas=AREAS.replace("log.* | A line of the log.", "log.Mail | A mail.") + "later | log.Order\n")
        self.update()
        self.assertNotIn("data-meaning shop_db", steps())
        self.assertRegex(steps()["owners of shop_db"]["why"], "no owner")
        self.assertRegex(steps()["areas of shop_db"]["why"], "1 of 6 tables")


if __name__ == "__main__":
    unittest.main()
