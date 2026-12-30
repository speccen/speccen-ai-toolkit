"""Tests for the versions and the code lists of the data meaning layer, and for a schema name that is also a value of a settings file.

Run: python -I -m unittest discover -s tests/arch-ontology -p test_data_versions.py
"""

import importlib.util
import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("test_data_meaning_base", HERE / "test_data_meaning.py")
BASE = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(BASE)
VERSIONS = r"""# written by an agent
## status | Status of an order | Can a user change the order?
stored | OrderStatus | Id, *Name
stored | jobs_db: Run | *
value | 1 Open | A user can change it.
rule | An order is stored at once. | src/Orders.cs ~ db.SaveChanges()
note | no effect | No code reads the end date. | -
note | watch | A script can change the status. | document: Import guide
absent | ValidUntil *[<>] | [<>] *ValidUntil | src/*.cs !*Tests*
"""
CODELISTS = """OrderStatus | OrderState |
Customer | - | the code uses texts
dbo.Order.Kind | Shop.Kind | also in a report | compare: name
"""
NOTES = "OrderStatus | watch | A cast by number would give another state.\n"
ENUMS = """namespace Shop
{
    /// <summary>enum Wrong { A }</summary>
    public enum OrderState
#pragma warning restore CA1008 // a line of the compiler, with a {
    { None, Open = 5, [Old("x, y")] Closed, /* gone, */ Lost = 0x10 }
    public enum Kind : byte { Web = 1 << 1, Phone = Web | 4, Desk }
}
"""


class Case(BASE.Case):
    def setUp(self):
        super().setUp()
        self.code("Enums.cs", ENUMS)
        self.stores()

    def code(self, path, text):
        file = self.root / "src" / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(text.encode())

    def stores(self, *more):
        column = lambda n, name: {"name": name, "position": n, "type": "int", "nullable": False}
        for store, tables in (("jobs_db", {"job.Run": ["Id", "Version"]}), ("shop_db", {"dbo.Customer": ["Id"], "dbo.Order": ["Id", "Kind"], "dbo.OrderStatus": ["Id", "ShortName", "LongName", *more]})):
            rows = [{"schema": t.split(".")[0], "name": t.split(".")[1], "kind": "table", "columns": [column(n, c) for n, c in enumerate(cs, 1)]} for t, cs in tables.items()]
            BASE.STORE.write_outputs(self.root, BASE.STORE.build_document("sqlserver", "SQL Server", store, BASE.STORE.normalise(rows), []), {})

    def update(self, *more, want=0):
        code, said = BASE.quiet(BASE.UPDATE.main, ["--root", self.root, *more])
        self.assertEqual(code, want, said)
        return said


class VersionTests(Case):
    def test_the_page_shows_each_subject_with_its_tables_values_rules_and_searches(self):
        self.write(versions=VERSIONS)
        self.build()
        page = self.text("versions.md")
        self.assertIn("| [Status of an order](#status) | Can a user change the order? | [`dbo.OrderStatus`](../../data-stores/shop_db/tables/dbo.OrderStatus.md), "
                      "[`job.Run`](../../data-stores/jobs_db/tables/job.Run.md) |", page)
        for text in ("`Id`, `ShortName`, `LongName`", "`Id`, `Version`", "| 1 Open | A user can change it. |", "[`Orders.cs:3`](../../../../../src/Orders.cs#L3)", "document: Import guide"):
            self.assertIn(text, page)
        self.assertLess(page.index("| watch |"), page.index("| no effect |"))
        self.assertEqual(self.doc()["versions"][0]["absent"], [{"search": "ValidUntil *[<>] | [<>] *ValidUntil", "paths": "src/*.cs !*Tests*", "found": None}])

    def test_a_mistake_stops_the_build(self):
        self.code("Late.cs", "if (x.ValidUntil   < now) { }\n")
        for change, said in ((VERSIONS, r"versions\.txt:9: .*finds src/Late\.cs:1"),
                             (VERSIONS.replace("src/*.cs", "source/*.cs"), r"versions\.txt:9: .*no file"),
                             (VERSIONS.replace("ValidUntil *[<>] |", "(ValidUntil |"), r"versions\.txt:9: .*not a correct search"),
                             (VERSIONS.replace("OrderStatus | Id, *Name", "OrderStatus | Id, State"), r"versions\.txt:3: .*dbo\.OrderStatus has no column `State`"),
                             (VERSIONS.replace("OrderStatus |", "Status |"), r"versions\.txt:3: `Status` is no table"),
                             (VERSIONS.replace("jobs_db:", "other_db:"), r"versions\.txt:4: .*no data store `other_db`"),
                             (VERSIONS.replace("| watch |", "| bad |"), r"versions\.txt:8: .*no effect, watch, known issue"),
                             (VERSIONS.replace("db.SaveChanges()", "db.Save()"), r"versions\.txt:6: .*gone")):
            with self.subTest(said):
                self.write(versions=change)
                self.assertRegex(self.build(want=1), said)
                self.assertEqual(set(self.files()), {"versions.txt"})

    def test_a_file_that_the_paths_leave_out_does_not_count(self):
        self.code("Shop.Tests/Late.cs", "if (x.ValidUntil < now) { }\n")
        self.write(versions=VERSIONS)
        self.build()

    def test_an_update_marks_a_search_that_finds_a_line_until_it_is_correct(self):
        self.write(versions=VERSIONS)
        self.assertEqual(BASE.quiet(BASE.UPDATE.main, ["--root", self.root, "--init"])[0], 0)
        self.update()
        self.update("--check")
        self.code("Late.cs", "if (x.ValidUntil < now) { }\n")
        self.assertRegex(self.update("--check", want=3), r"finds src/Late\.cs:1")
        self.assertRegex(self.update(want=3), r"finds src/Late")
        self.assertRegex(self.text("versions.md"), r"## Check again\n[\s\S]*src/Late\.cs:1")
        self.update("--check", want=3)
        self.code("Late.cs", "\n")
        self.update()
        self.assertNotIn("Check again", self.text("versions.md"))
        self.update("--check")


class CodeListTests(Case):
    def test_the_page_shows_the_enum_of_each_list_and_says_that_the_rows_were_not_read(self):
        self.write(codelists=CODELISTS, notes=NOTES)
        self.build()
        page, lists = self.text("codelists.md"), self.doc()["code_lists"]
        self.assertEqual([(x["table"], x["column"], x["enum"], x["members"], x["compare"]) for x in lists],
                         [("dbo.OrderStatus", None, "Shop.OrderState", [["None", 0], ["Open", 5], ["Closed", 6], ["Lost", 16]], "number"), ("dbo.Customer", None, None, None, "number"),
                          ("dbo.Order", "Kind", "Shop.Kind", [["Web", 2], ["Phone", "Web | 4"], ["Desk", None]], "name")])
        self.assertIn("rows were not read", page)
        self.assertIn("None = 0, Open = 5, Closed = 6, Lost = 16", page)
        self.assertRegex(page, r"\| watch \| A cast by number")

    def test_the_catalog_says_which_table_is_a_code_list(self):
        self.write(codelists=CODELISTS, areas="## all | All | Everything.\nOrderStatus | A state.\nOrder | An order.\nCustomer | A person.\n")
        self.build()
        page = self.text("catalog.md")
        self.assertIn("A state. [Code list](codelists.md)", page)
        self.assertNotIn("An order. [Code list]", page)

    def test_copies_of_an_enum_must_be_the_same_or_the_file_says_which_one(self):
        self.code("Copy.cs", "namespace Report { enum OrderState { None, Open = 5, Closed, Lost = 16 } }\n")
        self.write(codelists=CODELISTS)
        self.build()
        self.code("Copy.cs", "namespace Report { enum OrderState { None, Open = 4, Closed = 6, New = 7, Lost = 16 } }\n")
        self.assertRegex(self.build(want=1), r"codelists\.txt:1: .*Report\.OrderState, Shop\.OrderState")
        self.write(codelists=CODELISTS.replace("| OrderState", "| Shop.OrderState"))
        self.build()
        self.assertRegex(self.text("codelists.md"), r"`Report\.OrderState`[^|]*\|[^\n]*\+ Open = 4[^\n]*\+ New = 7")

    def test_a_mistake_stops_the_build(self):
        for lists, notes, said in ((CODELISTS.replace("OrderState |", "OrderStates |"), NOTES, r"codelists\.txt:1: .*no enum `OrderStates`"),
                                   (CODELISTS.replace("Order.Kind", "Order.Sort"), NOTES, r"codelists\.txt:3: `dbo\.Order\.Sort`"),
                                   (CODELISTS + "OrderStatus | - |\n", NOTES, r"codelists\.txt:4: .*two times"),
                                   (CODELISTS.replace("compare: name", "compare: text"), NOTES, r"codelists\.txt:3: .*number, name"),
                                   (CODELISTS, NOTES.replace("| watch |", "| fine |"), r"notes\.txt:1: .*no effect, correct, watch"),
                                   (CODELISTS, NOTES.replace("OrderStatus", "Order"), r"notes\.txt:1: .*not in codelists\.txt")):
            with self.subTest(said):
                self.write(codelists=lists, notes=notes)
                self.assertRegex(self.build(want=1), said)

    def test_a_changed_enum_makes_the_layer_old(self):
        self.write(codelists=CODELISTS)
        self.assertEqual(BASE.quiet(BASE.UPDATE.main, ["--root", self.root, "--init"])[0], 0)
        self.update()
        self.update("--check")
        self.code("Enums.cs", ENUMS.replace("Lost = 0x10", "Lost = 0x10, New"))
        self.assertRegex(self.update("--check", want=3), "source changed")
        self.update()
        self.assertIn("New = 17", self.text("codelists.md"))
        self.code("Enums.cs", ENUMS.replace("OrderState", "OrderStep"))
        self.assertRegex(self.update(want=3), r"no enum \W*OrderState")


class SchemaNameTests(BASE.Case):
    def test_a_name_of_the_data_store_in_brackets_is_no_configuration_value(self):
        self.store({"MIGRATION_LOG.Script": []})
        (self.root / "src" / "appsettings.json").write_text(json.dumps({"History": "[MIGRATION_LOG]", "Quoted": '"MIGRATION_LOG"', "Both": "[MIGRATION_LOG].[Script]", "Key": "Hunter2-Secret"}))
        self.source("INSERT INTO [MIGRATION_LOG].[Script] \"MIGRATION_LOG\" Hunter2-Secret")
        owners = "## tool | The tool | The team | inferred | A script.\ntables | Script\nproof | It writes the rows. | src/Orders.cs ~ X\n"
        for text, code in (("[MIGRATION_LOG].[Script]", 0), ('"MIGRATION_LOG"', 0), ("Hunter2-Secret", 4)):
            with self.subTest(text):
                self.write(owners=owners.replace("~ X", f"~ {text}"))
                self.build(want=code)


if __name__ == "__main__":
    unittest.main()
