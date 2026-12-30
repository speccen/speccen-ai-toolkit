"""Tests for the versions and the code lists of the data meaning layer, and for a schema name that is also a value of a settings file.

Run: python -I -m unittest discover -s tests/arch-ontology -p test_data_versions.py
"""

import importlib.util
import json
import os
import pathlib
import re
import unittest

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("test_data_meaning_base", HERE / "test_data_meaning.py")
BASE = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(BASE)
ROWS = BASE.load(BASE.ARCH / "arch-ontology-data-meaning" / "scripts" / "read_rows.py", "read_rows_t")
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

    def test_code_in_a_text_is_shown_as_code(self):
        self.write(codelists="OrderStatus | OrderState | read with `(OrderState)x[0]`\nCustomer | - | see `a_b*`, and one ` alone\n", notes="OrderStatus | watch | Only `Lost` and `A<B>`, not *Open*.\n")
        self.build()
        page = self.text("codelists.md")
        for text in ("| read with `(OrderState)x[0]` |", "| see `a_b*`, and one \\` alone |", "| Only `Lost` and `A<B>`, not \\*Open\\*. |"):
            self.assertIn(text, page)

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


class RowTests(Case):
    LISTS = "OrderStatus | OrderState | | columns: Id, ShortName\nCustomer | - |\n"
    ROWS = [(5, "open"), (6, "Done"), (7, "New")]

    def setUp(self):
        super().setUp()
        self.write(codelists=self.LISTS)
        self.asked, self.rows, self.database = [], self.ROWS, "shop_db"
        test, os.environ["SHOP_T"] = self, "Server=sql77-shop;User Id=reader77;Password=Hunter2-Secret;Database=shop_db"
        self.addCleanup(os.environ.pop, "SHOP_T")

        class Cursor:
            def execute(self, sql, *_):
                test.asked.append(sql)

            def fetchone(self):
                return (test.database,)

            def fetchall(self):
                return test.rows

        class Connection:
            cursor, rollback, close = (lambda self: Cursor()), (lambda self: None), (lambda self: None)

        real = ROWS.STORE.connect_sqlserver
        ROWS.STORE.connect_sqlserver = lambda *a, **k: (Connection(), "test")
        self.addCleanup(setattr, ROWS.STORE, "connect_sqlserver", real)

    def call(self, *more, want=0):
        code, said = BASE.quiet(ROWS.main, ["shop_db", "--root", self.root, *more])
        self.assertEqual(code, want, said)
        self.assertNotRegex(said, "sql77|reader77|Hunter2")
        return said

    def read(self, want=0):
        code = re.search(r"--approve (\w+)", self.call())[1]
        self.assertEqual(self.asked, [])  # to show the list is not to run it
        return self.call("--approve", code, "--conn-env", "SHOP_T", want=want)

    def test_only_the_approved_query_runs_and_the_page_shows_the_differences(self):
        self.assertRegex(self.call(), r"SELECT TOP \(201\) \[Id\], \[ShortName\] FROM \[dbo\]\.\[OrderStatus\] ORDER BY \[Id\]")
        self.read()
        self.assertEqual([x for x in self.asked if "FROM" in x], ["SELECT TOP (201) [Id], [ShortName] FROM [dbo].[OrderStatus] ORDER BY [Id]"])
        self.build()
        one = self.doc()["code_lists"][0]
        self.assertEqual((one["rows"], one["only_in_table"], one["only_in_enum"], one["other_name"]), ([["5", "open"], ["6", "Done"], ["7", "New"]], ["7 = New"], ["Lost = 16"], ["6: `Done` and `Closed`"]))
        page = self.text("codelists.md")
        self.assertRegex(page, r"\| 3 \| 7 = New \| Lost = 16 \| 6: ")
        self.assertRegex(page, r"1 of 2 code lists")
        self.assertNotRegex(json.dumps({k: v.decode() for k, v in self.files().items()}), "sql77|reader77|Hunter2")
        before = self.files()
        self.build()
        self.assertEqual(self.files(), before)

    def test_no_query_runs_without_the_approval_of_this_list(self):
        self.call("--conn-env", "SHOP_T", want=2)
        code = re.search(r"--approve (\w+)", self.call())[1]
        self.write(codelists=self.LISTS.replace("ShortName", "LongName"))
        self.assertIn("changed", self.call("--approve", code, "--conn-env", "SHOP_T", want=2))
        self.assertEqual(self.asked, [])

    def test_a_table_that_is_no_code_list_is_refused(self):
        self.rows = [(n, "x") for n in range(201)]
        self.assertIn("more than 200 rows", self.read(want=1))
        self.asked, self.rows = [], [(1, "x" * 201)]
        self.assertIn("no name", self.read(want=1))
        self.asked, self.database = [], "other_db"
        self.read(want=5)
        self.assertFalse(any("FROM [" in x for x in self.asked))
        self.asked, self.database, self.rows = [], "shop_db", [(1, "reader77")]
        self.read(want=4)
        self.assertEqual(set(self.files()), {"codelists.txt"})

    def test_an_update_keeps_the_rows_and_reads_no_database(self):
        self.read()
        self.asked = []
        self.assertEqual(BASE.quiet(BASE.UPDATE.main, ["--root", self.root, "--init"])[0], 0)
        self.update()
        self.update("--check")
        self.stores("Extra")
        self.update()
        self.assertEqual((self.asked, self.doc()["code_lists"][0]["only_in_table"]), ([], ["7 = New"]))

    def test_a_comparison_by_name(self):
        self.write(codelists=self.LISTS.replace("| columns", "| compare: name | columns"))
        self.rows = [(1, "OPEN"), (2, "closed"), (3, "Sent")]
        self.read()
        self.build()
        one = self.doc()["code_lists"][0]
        self.assertEqual((one["only_in_table"], one["only_in_enum"], one["other_name"]), (["3 = Sent"], ["Lost = 16"], []))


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
