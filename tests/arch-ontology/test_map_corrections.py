"""Tests for the database of a table on the system map, and for a layer that is written but not built yet.

Run: python -I -m unittest discover -s tests/arch-ontology -p test_map_corrections.py
"""

import contextlib
import importlib.util
import io
import json
import pathlib
import re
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


UPDATE = load(ARCH / "update_architecture.py", "update_architecture_corrections_t")
NEXT = load(ARCH / "arch-governing-workflow" / "scripts" / "next_step.py", "next_step_corrections_t")
STORE = load(ARCH / "arch-ontology-data-store" / "scripts" / "inspect_datastore.py", "inspect_datastore_corrections_t")
BUILD = load(ARCH / "arch-ontology-system-map" / "scripts" / "build_map.py", "build_map_corrections_t")
COMPONENTS = load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_corrections_t")
LONG = "Company.Product.Access.BackOffice.Persistence.SqlServerModule"
MODEL = """title | Shop system
node | shop | Shop | application | - | active | - | - | The shop. | document: Guide
node | db | Shop database | database | - | active | - | - | The data. | document: Guide
link | shop | uses | db | - | document: Guide
"""
RULES = "## Orders\n\nrule | An order is stored at once. | src/Access/Orders.cs ~ db.SaveChanges()\n"
CONTEXT = """using Microsoft.EntityFrameworkCore;
namespace {space};
{classes}
public class {name}Context : DbContext {{ {sets} }}
public class {name}Access
{{
    private readonly {name}Context db;
{methods}
}}
"""


def access(space, name, tables, method):
    """A context with a class for each (class, schema, table), and a component with one method for each."""
    return CONTEXT.format(space=space, name=name, classes="\n".join(f'[Table("{t}", Schema = "{s}")] public class {c} {{ public int Id {{ get; set; }} }}' for c, s, t in tables),
                          sets=" ".join(f"public DbSet<{c}> {c}s {{ get; set; }}" for c, _, _ in tables), methods="\n".join("    " + method.replace("X", c) for c, _, _ in tables))


SOURCES = {
    "Access/Access.csproj": "<Project />\n",
    "Access/Orders.cs": access("Shop.Access", "Order", [("Order", "dbo", "Orders")], "public void PutX(X o) { db.Xs.Add(o); db.SaveChanges(); }"),
    "Jobs/Jobs.csproj": "<Project />\n",
    "Jobs/Jobs.cs": access("Shop.Jobs", "Job", [("Job", "state", "Jobs"), ("Lost", "dbo", "Lost"), ("Twice", "dbo", "Twice"), ("Case", "STATE", "RUNS")], "public object GetX() { return db.Xs.ToList(); }"),
    "Web/Web.csproj": "<Project />\n",
    "Web/OrderManager.cs": "namespace Shop.Web;\npublic class OrderManager { private readonly OrderAccess a; public void Go() { a.PutOrder(null); } }\n",
    f"{LONG}/{LONG}.csproj": "<Project />\n",
    f"{LONG}/MailEngine.cs": "namespace Mail;\npublic class MailEngine { public void Send() { } }\n",
}
STORES = {"shop_db": ["dbo.Orders", "dbo.Old"], "platform_db": ["state.Jobs", "state.Runs", "state.Quiet", "dbo.Twice"], "other_db": ["dbo.Twice", "dbo.Else"]}


def quiet(call, argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = call([str(x) for x in argv])
    return code, out.getvalue()


def setUpModule():
    tmp = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(tmp.cleanup)
    root = Case.built = pathlib.Path(tmp.name) / "repo"
    for path, text in SOURCES.items():
        (root / "src" / path).parent.mkdir(parents=True, exist_ok=True)
        (root / "src" / path).write_bytes(text.encode())
    for name, tables in STORES.items():
        rows = [{"schema": t.split(".")[0], "name": t.split(".")[1], "kind": "table", "columns": [{"name": "Id", "position": 1, "type": "int", "nullable": False}]} for t in tables]
        STORE.write_outputs(root, STORE.build_document("sqlserver", "SQL Server", name, STORE.normalise(rows), []), {})
    code, said = quiet(COMPONENTS.main, [root / "src", "--name", "shop", "--root", root, "--data-store", "shop_db"])
    code = code or quiet(UPDATE.main, ["--root", root, "--init"])[0] or quiet(UPDATE.main, ["--root", root, "--accept-version"])[0]
    if code:
        raise AssertionError(said)


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name) / "repo"
        shutil.copytree(self.built, self.root)
        self.onto = self.root / ".speccen" / "architecture" / "ontology"
        self.folder = self.onto / "system-map"

    def write(self, layer, file, text):
        (self.onto / layer).mkdir(parents=True, exist_ok=True)
        (self.onto / layer / file).write_bytes(text.encode())

    def update(self, *more, want=0):
        code, said = quiet(UPDATE.main, ["--root", self.root, *more])
        self.assertEqual(code, want, said)
        return said

    def map(self):
        self.write("system-map", "model.txt", MODEL)
        code, said = quiet(BUILD.main, ["--root", self.root])
        self.assertEqual(code, 0, said)
        self.doc = json.loads((self.folder / "system-map.json").read_text(encoding="utf-8"))
        self.lineage = json.loads((self.folder / "lineage.json").read_text(encoding="utf-8"))
        self.page = (self.folder / "system-map.html").read_text(encoding="utf-8")
        self.part = re.search(r"<section id='modules=shop'>.*?</section>", self.page, re.S)[0]


class DatabaseTests(Case):
    def test_each_table_is_under_its_own_data_store(self):
        self.map()
        at = {t["table"]: (t["data_store"], [d["component"] for d in t["direct"]]) for t in self.lineage["tables"] if t["direct"]}
        self.assertEqual(at, {"dbo.Orders": ("shop_db", ["OrderAccess"]), "state.Jobs": ("platform_db", ["JobAccess"]), "state.Runs": ("platform_db", ["JobAccess"]),
                              "dbo.Lost": (None, ["JobAccess"]), "dbo.Twice": (None, ["JobAccess"])})

    def test_the_tables_of_a_found_data_store_are_in_the_list_and_those_of_another_one_are_not(self):
        self.map()
        names = {(t["data_store"], t["table"]) for t in self.lineage["tables"] if not t["direct"]}
        self.assertEqual(names, {("shop_db", "dbo.Old"), ("platform_db", "state.Quiet"), ("platform_db", "dbo.Twice")})
        self.assertEqual((self.lineage["counts"]["tables"], self.lineage["counts"]["without_known_user"]), (8, 3))

    def test_a_table_that_is_not_known_needs_attention(self):
        self.map()
        said = (self.folder / "lineage.md").read_text(encoding="utf-8").partition("## Needs attention")[2]
        self.assertRegex(said, r"dbo\.Lost.*in no data store")
        self.assertRegex(said, r"dbo\.Twice.*other_db.*platform_db")
        self.assertNotIn("Jobs`", said)

    def test_the_picture_has_a_box_for_each_database_with_the_correct_arrow(self):
        self.map()
        data = [(r["source"], r["data_store"], r["verb"], r["count"]) for r in self.doc["modules"][0]["relations"] if r["target"] is None]
        self.assertEqual(data, [("Access", "shop_db", "writes", 1), ("Jobs", None, "reads", 2), ("Jobs", "platform_db", "reads", 2)])
        ends = re.findall(r"data-from='([^']+)' data-to='([^']+)'", self.part)
        boxes = dict(re.findall(r"data-node='([^']+)'.*?<title>([^:<]+):", self.part))
        self.assertEqual({(a, boxes[b]) for a, b in ends}, {("Web", "Access"), ("Access", "shop_db"), ("Jobs", "platform_db"), ("Jobs", "database not known")})
        self.assertRegex((self.folder / "system-map.md").read_text(encoding="utf-8"), r"\| Jobs \| \d+ \| — \| .*reads 2 tables of platform\\?_db")

    def test_without_the_file_of_the_data_store_there_is_one_line_for_the_codebase(self):
        shutil.rmtree(self.onto / "data-stores")
        self.map()
        self.assertEqual({t["data_store"] for t in self.lineage["tables"]}, {None})
        self.assertEqual(len([x for x in self.lineage["needs_attention"] if "data store" in x]), 1)

    def test_the_new_form_has_a_new_number(self):
        self.map()
        self.assertEqual((self.doc["format"], self.lineage["format"]), ("speccen.ontology.system-map/2", "speccen.ontology.lineage/2"))


class PageTests(Case):
    def test_the_names_without_a_call_are_in_a_closed_block_below_the_picture(self):
        self.map()
        above, _, below = self.part.partition("<svg")
        self.assertIn("1 module has no known call or table, and is not in the picture", above)
        self.assertNotIn(LONG, above)
        self.assertRegex(below, rf"</svg>.*<details><summary>[^<]*</summary><p>{re.escape(LONG)}</p></details>")

    def test_a_long_name_can_break(self):
        self.map()
        self.assertRegex(self.page, r"section\[id\^='modules='\]\{[^}]*overflow-wrap:anywhere")


class NotBuiltTests(Case):
    def status(self):
        return NEXT.look(self.root)

    def start_page(self):
        code, said = quiet(NEXT.START.main, ["--root", self.root])
        self.assertEqual(code, 0, said)
        return (self.root / ".speccen/architecture/index.html").read_text(encoding="utf-8")

    def test_a_new_model_is_not_built_yet_and_the_update_builds_it(self):
        self.assertIn("All layers are current", self.update("--check"))
        self.write("system-map", "model.txt", MODEL)
        self.assertRegex(self.update("--check", want=3), r"System map system: not built yet")
        self.assertRegex(self.start_page(), r"System map</a>[\s\S]*?not built yet")
        steps = [(s["do"], s["for"]) for s in self.status()["next"] if "map" in s["for"]]
        self.assertEqual(steps, [("script", "system-map system")])
        self.assertIn("1 layer has new files", self.update())
        self.assertEqual((self.folder / "model.txt").read_bytes(), MODEL.encode())
        self.assertIn("All layers are current", self.update("--check"))
        self.assertNotIn("not built yet</em>", self.start_page())

    def test_the_new_version_also_builds_it(self):
        self.write("system-map", "model.txt", MODEL)
        self.update("--accept-version")
        self.assertTrue((self.folder / "system-map.json").is_file())

    def test_an_error_in_the_model_does_not_stop_the_other_layers(self):
        self.write("system-map", "model.txt", MODEL.replace("| application |", "| program |"))
        path = self.root / "src/Web/OrderManager.cs"
        path.write_bytes(path.read_bytes() + b"public class NewManager { public void Go() { } }\n")
        self.assertRegex(self.update(want=1), r"## Failed\n\n- System map system: .*model\.txt:2")
        self.assertIn("NewManager", (self.onto / "components/shop/components.json").read_text(encoding="utf-8"))
        self.assertEqual([p.name for p in self.folder.iterdir()], ["model.txt"])
        self.assertIn("not built yet", self.update("--check", want=3))

    def test_new_rules_are_not_built_yet_and_the_update_builds_them(self):
        self.write("rules/shop", "rules.txt", RULES)
        self.assertRegex(self.update("--check", want=3), r"Rules shop: not built yet")
        self.assertEqual([s["for"] for s in self.status()["next"] if "rules" in s["for"]], ["rules shop"])
        self.update()
        self.assertTrue((self.onto / "rules/shop/rules.json").is_file())
        self.assertIn("All layers are current", self.update("--check"))

    def test_an_error_in_new_rules_fails_only_that_layer(self):
        self.write("rules/shop", "rules.txt", RULES.replace("rule |", "rules |"))
        self.write("system-map", "model.txt", MODEL)
        self.assertRegex(self.update(want=1), r"## Failed\n\n- Rules shop: ")
        self.assertTrue((self.folder / "system-map.json").is_file())


if __name__ == "__main__":
    unittest.main()
