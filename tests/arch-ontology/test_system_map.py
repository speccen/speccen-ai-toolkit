"""Tests for the map of the complete system (skills/arch/arch-ontology-system-map).

Run: python -I -m unittest discover -s tests/arch-ontology -p test_system_map.py

The repository of the tests has two small codebases and one database. The components layers are built with the real command.
"""

import contextlib
import html.parser
import importlib.util
import io
import json
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCH = ROOT / "skills" / "arch"
SKILL = ARCH / "arch-ontology-system-map"
FILES = ("system-map.md", "system-map.html", "system-map.json", "system-map.jsonld", "sources.json")
SOURCES = {
    "src/Shop/OrderManager.cs": "namespace Shop;\npublic class OrderManager\n{\n    public void Send() { client.PostAsync(\"stock\"); bus.Publish(new OrderPlaced()); }\n}\n",
    "src/Shop/Startup.cs": "namespace Shop;\npublic class Startup\n{\n    public void Run() { services.AddDbContext<ShopContext>(); services.AddHttpClient(\"payments\"); }\n}\n",
    "src/Stock/StockManager.cs": "namespace Stock;\npublic class StockManager\n{\n    public void Take() { bus.Subscribe<OrderPlaced>(); db.Execute(\"update Item\"); }\n}\n",
    "src/Shop/appsettings.json": '{"ConnectionStrings": {"Main": "Server=prodsql77;Password=Zx9-secret-word"}}\n',
}
MODEL = """# The parts of the system
title | Shop system
node | buyer | Buyer | person | - | active | - | - | Buys things in the shop. | document: User guide
node | shop | Shop | application | ASP.NET Core | being replaced | IIS site | Sales team | The web shop. | src/Shop/OrderManager.cs ~ class OrderManager | layer: components/shop
node | stock | Stock | service | ASP.NET Core | active | Container | to confirm | Keeps the stock. | src/Stock/StockManager.cs ~ class StockManager | layer: components/stock
node | db | Shop database | database | SQL Server | active | Database server | Sales team | The data of both codebases. | src/Shop/Startup.cs ~ AddDbContext<ShopContext>
node | bus | Message bus | queue | - | active, to confirm | - | Platform team | Passes messages. | src/Shop/OrderManager.cs ~ bus.Publish
node | pay | Payments | external system | - | active | - | to confirm | Takes the payments. | document: Contract with the payment company

# The relations
link | buyer | uses | shop | Orders things | document: User guide
link | shop | calls | stock | The stock of a product | src/Shop/OrderManager.cs ~ client.PostAsync("stock")
link | shop | calls | stock | A new order | src/Shop/OrderManager.cs ~ bus.Publish | via: bus
link | shop | reads | db | - | src/Shop/Startup.cs ~ AddDbContext<ShopContext>
link | stock | writes | db | The stock | src/Stock/StockManager.cs ~ update Item
link | shop | calls | pay | - | document: Contract with the payment company
"""


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUILD = load(SKILL / "scripts" / "build_map.py", "build_map_t")
COMPONENTS = load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_map_t")
NEXT = load(ARCH / "arch-governing-workflow" / "scripts" / "next_step.py", "next_step_map_t")
UPDATE, START, STATUS = NEXT.UPDATE, NEXT.START, NEXT.STATUS


def quiet(call, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = call(argv)
    return code, out.getvalue(), err.getvalue()


class Page(html.parser.HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links, self.tags = [], [], []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        self.ids += [attrs["id"]] if "id" in attrs else []
        self.links += [attrs[k] for k in ("href", "src") if k in attrs]


def setUpModule():
    tmp = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(tmp.cleanup)
    root = Case.built = pathlib.Path(tmp.name) / "repo"
    for path, text in SOURCES.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_bytes(text.encode())
    for name in ("Shop", "Stock"):
        code, _, err = quiet(COMPONENTS.main, [str(root / "src" / name), "--name", name.lower(), "--root", str(root)])
        if code:
            raise AssertionError(err)


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name) / "repo"
        shutil.copytree(self.built, self.root)
        self.onto = self.root / ".speccen" / "architecture" / "ontology"
        self.folder = self.onto / "system-map"
        self.folder.mkdir()
        self.write(MODEL)

    def write(self, text):
        (self.folder / "model.txt").write_bytes(text.encode("utf-8"))

    def build(self, *more, want=0):
        code, out, err = quiet(BUILD.main, ["--root", str(self.root), *more])
        self.assertEqual(code, want, out + err)
        return out + err

    def doc(self):
        return json.loads((self.folder / "system-map.json").read_text(encoding="utf-8"))

    def text(self, name):
        return (self.folder / name).read_text(encoding="utf-8")

    def refused(self, old, new, says, want=1, *more):
        """The build stops, names the line, and writes nothing."""
        self.assertIn(old, MODEL)
        self.write(MODEL.replace(old, new, 1))
        said = self.build(*more, want=want)
        self.assertRegex(said, r"model\.txt:\d+: .*" + says)
        self.assertEqual([p.name for p in self.folder.iterdir()], ["model.txt"])
        return said

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false", *args], check=True, capture_output=True)


class MapTests(Case):
    def test_two_codebases_and_a_database_are_one_map(self):
        self.build()
        doc = self.doc()
        self.assertEqual(doc["format"], "speccen.ontology.system-map/2")
        self.assertEqual([n["id"] for n in doc["nodes"]], ["buyer", "shop", "stock", "db", "bus", "pay"])
        links = {(r["source"], r["verb"], r["target"], r["via"], r["evidence"]["kind"]) for r in doc["relations"]}
        self.assertLessEqual({("shop", "reads", "db", None, "code"), ("stock", "writes", "db", None, "code"), ("shop", "calls", "stock", "bus", "code")}, links)
        self.assertEqual(doc["relations"][4]["evidence"], {"kind": "code", "proof": "src/Stock/StockManager.cs ~ update Item", "path": "src/Stock/StockManager.cs", "line": 4, "gone": None})
        self.assertEqual({p.name for p in self.folder.iterdir()}, {"model.txt", "lineage.json", "lineage.md", *FILES})

    def test_the_json_has_what_the_start_page_needs(self):
        self.build()
        doc, page = self.doc(), Page(self.text("system-map.html"))
        self.assertEqual((doc["system"], doc["counts"]["nodes"], doc["counts"]["relations"], doc["counts"]["check_again"]), ("Shop system", 6, 6, 0))
        self.assertEqual((doc["counts"]["from_code"], doc["counts"]["from_document"], doc["counts"]["to_confirm"]), (4, 2, 3))
        for n in doc["nodes"]:
            self.assertEqual(n["anchor"], f"n={n['id']}")
            self.assertIn(n["anchor"], page.ids)

    def test_the_page_is_one_file_without_a_network_and_links_to_the_component_views(self):
        self.build()
        page = Page(self.text("system-map.html"))
        self.assertEqual(len(page.ids), len(set(page.ids)))
        self.assertIn("../components/shop/view.html", page.links)
        self.assertIn("../components/stock/view.html", page.links)
        for link in page.links:
            self.assertNotRegex(link, r"^(\w+:|//)")
            if link.startswith("#"):
                self.assertIn(link[1:], page.ids)
            else:
                self.assertTrue((self.folder / link.partition("#")[0]).is_file(), link)
        self.assertIn("prefers-color-scheme:dark", self.text("system-map.html").replace(" ", ""))

    def test_a_relation_of_a_document_is_not_shown_as_found_in_the_code(self):
        self.build()
        for name in ("system-map.md", "system-map.html"):
            self.assertIn("documented, not found in the code", self.text(name))
        row = next(x for x in self.text("system-map.md").splitlines() if "Payments" in x and "calls" in x)
        self.assertIn("documented, not found in the code", row)
        self.assertNotIn("not found in the code", next(x for x in self.text("system-map.md").splitlines() if "writes" in x and "The stock" in x))

    def test_what_a_person_must_confirm_is_a_list(self):
        self.build()
        part = self.text("system-map.md").partition("## To confirm")[2].partition("\n## ")[0]
        self.assertEqual(re.findall(r"^- (.+?): (.+)$", part, re.M), [("Stock", "the owner"), ("Message bus", "the lifecycle"), ("Payments", "the owner")])

    def test_the_same_input_gives_the_same_files(self):
        self.build()
        before = {f: (self.folder / f).read_bytes() for f in FILES}
        self.build()
        self.assertEqual(before, {f: (self.folder / f).read_bytes() for f in FILES})
        self.assertNotIn(b"\r", b"".join(before.values()))

    def test_the_json_ld_has_each_node_and_relation(self):
        self.build()
        graph = {x["@id"]: x for x in json.loads(self.text("system-map.jsonld"))["@graph"]}
        self.assertIn("node:db", graph["node:stock"]["writes"])
        self.assertEqual(sum(x["@type"] == "v:Relation" for x in graph.values()), 6)


class StopTests(Case):
    def test_evidence_that_is_gone_stops(self):
        self.refused("~ update Item", "~ update Product", "gone")

    def test_an_unknown_id_stops(self):
        self.refused("link | stock | writes | db", "link | stock | writes | database", "`database`")
        self.refused("via: bus", "via: tube", "`tube`")

    def test_a_node_without_a_relation_stops(self):
        self.refused("link | shop | calls | pay |", "link | shop | calls | stock |", "pay.*no relation")

    def test_a_mistake_in_a_line_stops(self):
        for old, new, says in (("| writes |", "| changes |", "verb"), ("| queue |", "| pipe |", "type"), ("| being replaced |", "| old |", "lifecycle"),
                               ("node | stock |", "node | shop |", "two times"), ("title |", "name |", "unknown line"), ("| Buys things in the shop. |", "|", "parts"),
                               ("layer: components/shop", "layer: parts/shop", "layer"), ("layer: components/stock", "at: x", "at: <column>,<row>")):
            with self.subTest(new=new):
                self.refused(old, new, says)

    def test_all_mistakes_are_in_one_list(self):
        self.write(MODEL.replace("| writes |", "| changes |").replace("~ class OrderManager", "~ class Gone"))
        self.assertEqual(len(re.findall(r"^model\.txt:\d+: ", self.build(want=1), re.M)), 2)

    def test_there_is_no_model(self):
        (self.folder / "model.txt").unlink()
        self.assertIn("model.txt", self.build(want=2))


class PrivateTextTests(Case):
    def test_an_address_of_an_environment_stops_and_is_not_repeated(self):
        for value in ("https://shop.example.org/api", "10.20.30.40", "sql01.corp.local", "shop.example.com", "\\\\files01\\share"):
            with self.subTest(value=value):
                self.assertNotIn(value, self.refused("Keeps the stock.", f"Runs on {value} now.", "address", 4))

    def test_a_configuration_value_stops_and_is_not_repeated(self):
        self.assertNotIn("Zx9-secret-word", self.refused("Keeps the stock.", "Uses Zx9-secret-word now.", "configuration value", 4))

    def test_names_of_code_and_technology_are_no_address(self):
        self.write(MODEL.replace("Keeps the stock.", "ASP.NET 4.8 with Node.js, System.Net.Http, socket.io and Shop.Access.Internal, Version=4.0.0.0."))
        self.build()


class UpdateTests(Case):
    def test_gone_evidence_stays_with_a_mark_and_the_rest_is_up_to_date(self):
        self.build()
        path = self.root / "src" / "Stock" / "StockManager.cs"
        path.write_bytes(b"// new line\n" + path.read_bytes().replace(b"update Item", b"update Product"))
        self.build("--update", want=3)
        doc = self.doc()
        self.assertEqual([r["id"] for r in doc["relations"] if r["evidence"].get("gone")], [doc["relations"][4]["id"]])
        self.assertEqual((doc["counts"]["check_again"], doc["nodes"][2]["evidence"]["line"]), (1, 3))
        for name in ("system-map.md", "system-map.html"):
            self.assertIn("check again", self.text(name))
        self.build(want=1)
        self.assertEqual(doc, self.doc())

    def test_an_update_still_stops_on_a_mistake(self):
        self.refused("| writes | db |", "| writes | database |", "`database`", 1, "--update")
        self.refused("link | shop | calls | pay |", "link | shop | calls | stock |", "no relation", 1, "--update")

    def test_the_update_of_all_layers_has_the_map(self):
        self.build()
        self.assertEqual(quiet(UPDATE.main, ["--root", str(self.root), "--init"])[0], 0)
        path = self.root / "src" / "Stock" / "StockManager.cs"
        path.write_bytes(path.read_bytes().replace(b"update Item", b"update Product"))
        code, out, err = quiet(UPDATE.main, ["--root", str(self.root)])
        self.assertEqual(code, 3, out + err)
        self.assertRegex(out, r"Relation to check again, in the \[system map\]\(\.speccen/architecture/ontology/system-map/system-map\.md\): Stock writes Shop database")
        self.assertRegex(out, r"\| System map \| .*check again 0 -> 1")
        self.assertEqual(self.doc()["counts"]["check_again"], 1)
        self.assertIn("Components stock", out.replace("| ", "").replace(" |", ""))

    def test_a_changed_model_makes_the_map_old(self):
        self.build()
        row = lambda: next(r for r in STATUS.check(self.root)["layers"] if r["layer"] == "system-map")
        self.assertEqual(row()["result"], "current")
        self.write(MODEL.replace("The web shop.", "The web shop of the company."))
        self.assertEqual((row()["result"], row()["files"]["first"][0]["path"]), ("source changed", ".speccen/architecture/ontology/system-map/model.txt"))
        self.assertIn({"skill": "/speccen:arch-ontology-system-map", "name": "system", "why": "source changed"}, STATUS.check(self.root)["next"])


class BranchTests(Case):
    NEW = MODEL.replace("src/Stock/StockManager.cs ~ update Item", "branch feature/new-stock: src/Stock/NewStock.cs ~ insert Item")

    def setUp(self):
        super().setUp()
        self.git("init", "-q", "-b", "main")
        self.git("add", "src")
        self.git("commit", "-q", "-m", "one")
        self.git("switch", "-q", "-c", "feature/new-stock")
        (self.root / "src" / "Stock" / "NewStock.cs").write_bytes(b"// new\nclass NewStock { string sql = \"insert Item\"; }\n")
        self.git("add", "src")
        self.git("commit", "-q", "-m", "two")
        self.git("switch", "-q", "main")
        self.write(self.NEW)

    def test_evidence_of_a_branch_is_marked_and_the_page_names_the_branch(self):
        self.build()
        self.assertEqual(self.doc()["relations"][4]["evidence"], {"kind": "branch", "branch": "feature/new-stock", "proof": "src/Stock/NewStock.cs ~ insert Item",
                                                                  "path": "src/Stock/NewStock.cs", "line": 2, "gone": None})
        for name in ("system-map.md", "system-map.html"):
            self.assertRegex(self.text(name), r"on the branch\W+(<code>)?feature/new-stock")
        self.assertEqual(next(r for r in STATUS.check(self.root)["layers"] if r["layer"] == "system-map")["result"], "current")

    def test_a_branch_that_is_not_there(self):
        self.git("branch", "-D", "feature/new-stock")
        self.assertRegex(self.build(want=1), r"model\.txt:\d+: .*the branch feature/new-stock is not in this clone")
        self.build("--update", want=3)
        self.assertIn("branch", self.doc()["relations"][4]["evidence"]["gone"])

    def test_a_branch_name_is_no_option_of_git(self):
        self.write(self.NEW.replace("feature/new-stock", "--output=x"))
        self.assertRegex(self.build(want=1), r"model\.txt:\d+: .*branch")


class PictureTests(Case):
    def boxes(self):
        return {a["data-node"]: (float(a["data-x"]), float(a["data-y"])) for t, a in Page(self.text("system-map.html")).tags if t == "g" and "data-node" in a}

    def test_no_two_nodes_have_one_place_and_a_place_of_the_person_holds(self):
        self.write(MODEL.replace("| document: User guide\nnode", "| document: User guide | at: 3,2\nnode", 1))
        self.build()
        boxes = self.boxes()
        self.assertEqual(len(set(boxes.values())), 6)
        self.assertEqual(boxes["buyer"], BUILD.RENDER.place(3, 2))

    def test_two_nodes_on_one_place_stop(self):
        self.write(MODEL.replace("layer: components/shop", "at: 1,1").replace("layer: components/stock", "at: 1,1"))
        self.assertRegex(self.build(want=1), r"model\.txt:\d+: .*place")

    def test_a_large_system_has_a_picture_of_30_nodes_and_a_page_with_all(self):
        more = "".join(f"node | lib{i} | Library {i} | library | C# | active | - | Sales team | Code. | src/Shop/Startup.cs ~ class Startup\n" for i in range(40))
        self.write(MODEL + more + "".join(f"link | shop | uses | lib{i} | - | src/Shop/Startup.cs ~ class Startup\n" for i in range(40)))
        self.build()
        self.assertEqual(len(self.boxes()), 30)
        self.assertIn("shop", self.boxes())
        self.assertIn("30 of 46", self.text("system-map.html"))
        self.assertIn("n=lib39", Page(self.text("system-map.html")).ids)


class OtherPageTests(Case):
    def test_the_index_and_the_start_page_have_the_map(self):
        self.build()
        index = (self.onto / "index.md").read_text(encoding="utf-8")
        self.assertIn("[system map](system-map/system-map.md)", index)
        START.build(self.root)
        page = (self.root / ".speccen" / "architecture" / "index.html").read_text(encoding="utf-8")
        self.assertIn("ontology/system-map/system-map.html", Page(page).links)
        self.assertIn('"Shop database"', page)
        self.assertIn("ontology/system-map/system-map.md", (self.root / ".speccen" / "architecture" / "index.md").read_text(encoding="utf-8"))

    def test_the_next_step_proposes_a_map_that_is_not_there(self):
        runs = lambda: [s["run"] for s in NEXT.look(self.root)["next"]]
        model = self.folder / "model.txt"
        text = model.read_bytes()
        model.unlink()
        self.assertIn("/speccen:arch-ontology-system-map", runs())
        model.write_bytes(text)  # written, and not built yet: that is work for the update
        self.assertNotIn("/speccen:arch-ontology-system-map", runs())
        self.build()
        self.assertNotIn("/speccen:arch-ontology-system-map", runs())

    def test_the_example_of_the_skill_is_a_correct_model(self):
        text = re.search(r"```text\n(title \|.*?)```", (SKILL / "SKILL.md").read_text(encoding="utf-8"), re.S)[1]
        said = BUILD.read_model(text, lambda evidence: None)[1]
        self.assertEqual(said, [])


if __name__ == "__main__":
    unittest.main()
