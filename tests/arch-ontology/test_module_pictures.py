"""Tests for the picture of the modules of a codebase (skills/arch/arch-ontology-system-map, scripts/modules.py).

Run: python -I -m unittest discover -s tests/arch-ontology -p test_module_pictures.py
"""

import contextlib
import importlib.util
import io
import json
import pathlib
import re
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parents[1] / "skills" / "arch"
MODEL = """title | Shop system
node | shop | Shop | application | - | active | - | - | The shop. | document: Guide | layer: components/shop
node | db | Shop database | database | - | active | - | - | The data. | document: Guide
link | shop | uses | db | - | document: Guide
"""
PROJECT = "<Project />\n"
SOURCES = {
    "Shop.Web/Shop.Web.csproj": PROJECT,
    "Shop.Web/Pages/OrderPage.cs": "namespace Shop.Web;\npublic class OrderPage\n{\n    private readonly OrderManager m;\n    public void Open() { m.Get(); }\n    public void Save() { m.Put(); }\n}\n",
    "Shop.Business/Shop.Business.csproj": PROJECT,
    "Shop.Business/OrderManager.cs": "namespace Shop.Business;\npublic class OrderManager\n{\n    private readonly OrderAccess a;\n    private readonly PriceEngine p;\n    public void Get() { a.Read(); }\n    public void Put() { p.Price(); }\n}\n",
    "Shop.Business/PriceEngine.cs": "namespace Shop.Business;\npublic class PriceEngine { public void Price() { } }\n",
    "Shop.Access/Shop.Access.csproj": PROJECT,
    "Shop.Access/OrderAccess.cs": "namespace Shop.Access;\npublic class Order { public int Id { get; set; } }\npublic class ShopContext : DbContext { public DbSet<Order> Orders { get; set; } }\n"
                                  "public class OrderAccess\n{\n    private readonly ShopContext db;\n    public object Read() { return db.Orders.ToList(); }\n}\n",
    "Shop.Mail/Shop.Mail.csproj": PROJECT,
    "Shop.Mail/MailEngine.cs": "namespace Shop.Mail;\npublic class MailEngine { public void Send() { } }\n",
}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUILD = load(ARCH / "arch-ontology-system-map" / "scripts" / "build_map.py", "build_map_modules_t")
COMPONENTS = load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_modules_t")


class ModuleTests(unittest.TestCase):
    def build(self, sources, want=0):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = pathlib.Path(tmp.name) / "repo"
        for path, text in sources.items():
            (root / "src" / path).parent.mkdir(parents=True, exist_ok=True)
            (root / "src" / path).write_bytes(text.encode())
        folder = self.folder = root / ".speccen" / "architecture" / "ontology" / "system-map"
        folder.mkdir(parents=True)
        (folder / "model.txt").write_bytes(MODEL.encode())
        for call, argv in ((COMPONENTS.main, [str(root / "src"), "--name", "shop", "--root", str(root)]), (BUILD.main, ["--root", str(root)])):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = call(argv)
            self.assertEqual(code, want if call is BUILD.main else 0, out.getvalue())
        if want:
            return out.getvalue()
        self.root = root
        self.doc = json.loads((folder / "system-map.json").read_text(encoding="utf-8"))
        self.page = (folder / "system-map.html").read_text(encoding="utf-8")
        return self.doc["modules"]

    def test_a_module_is_a_project_and_its_relations_come_from_the_calls(self):
        shop = self.build(SOURCES)[0]
        self.assertEqual((shop["codebase"], [(m["name"], m["components"]) for m in shop["modules"]]), ("shop", [("Shop.Access", 2), ("Shop.Business", 2), ("Shop.Mail", 1), ("Shop.Web", 1)]))
        self.assertEqual([(r["source"], r["verb"], r["target"], r["count"], r["path"], r["line"]) for r in shop["relations"]],
                         [("Shop.Access", "reads", None, 1, "src/Shop.Access/OrderAccess.cs", 7), ("Shop.Business", "calls", "Shop.Access", 1, "src/Shop.Business/OrderManager.cs", 6),
                          ("Shop.Web", "calls", "Shop.Business", 2, "src/Shop.Web/Pages/OrderPage.cs", 5)])

    def test_the_picture_goes_from_the_caller_down_to_the_database(self):
        self.build(SOURCES)
        svg = re.search(r"<section id='modules=shop'>.*?</section>", self.page, re.S)[0]
        height = {name: float(y) for name, y in re.findall(r"data-node='([^']+)' data-x='[\d.]+' data-y='([\d.]+)'", svg)}
        self.assertEqual(sorted(height, key=height.get), ["Shop.Web", "Shop.Business", "Shop.Access", "database="])
        self.assertIn("Shop.Mail", svg)  # without a relation: only below the picture
        self.assertEqual(len(re.findall(r"id=['\"]m=shop=", svg)), 5)
        self.assertIn('href="../components/shop/view.html"', svg)
        self.assertIn("href='#modules=shop'", self.page.partition("<section id='modules=shop'>")[0])

    def test_the_markdown_page_has_the_modules_too(self):
        self.build(SOURCES)
        text = (self.folder / "system-map.md").read_text(encoding="utf-8").partition("## Modules of shop")[2]
        self.assertRegex(text, r"Shop\.Web \| 1 \| Shop\.Business \(2\) \| — \|")
        self.assertRegex(text, r"Shop\.Access \| 2 \| — \| reads 1 table \|")

    def test_a_card_and_the_table_have_the_references_of_the_project_file(self):
        text = '<Project>\n  <ItemGroup>\n    <ProjectReference Include="..\\Shop.Business\\Shop.Business.csproj" />\n    <!-- <ProjectReference Include="..\\Shop.Web\\Shop.Web.csproj" /> -->\n    <ProjectReference Include="..\\Other\\Other.csproj" />\n  </ItemGroup>\n</Project>\n'
        shop = self.build({**SOURCES, "Shop.Mail/Shop.Mail.csproj": text})[0]
        self.assertEqual([m["references"] for m in shop["modules"]], [[], [], ["Shop.Business"], []])
        self.assertRegex(self.page, r"id='m=shop=Shop\.Mail'>.*?References: <a href='#m=shop=Shop\.Business'>")
        self.assertRegex((self.folder / "system-map.md").read_text(encoding="utf-8"), r"Shop\.Mail \| 1 \| — \| — \| Shop\.Business \|")

    def test_a_circle_of_calls_still_gives_a_picture(self):
        back = {**SOURCES, "Shop.Access/Back.cs": "namespace Shop.Access;\npublic class BackAccess { private readonly OrderManager m; public void Go() { m.Get(); } }\n"}
        pairs = {(r["source"], r["target"]) for r in self.build(back)[0]["relations"]}
        self.assertLessEqual({("Shop.Access", "Shop.Business"), ("Shop.Business", "Shop.Access")}, pairs)
        self.assertIn("<section id='modules=shop'>", self.page)

    def test_a_large_codebase_has_at_most_30_boxes_and_a_card_for_each_module(self):
        many = {}
        for n in range(34):
            many[f"Shop.M{n:02}/Shop.M{n:02}.csproj"] = PROJECT
            many[f"Shop.M{n:02}/E{n:02}Engine.cs"] = f"namespace Shop.M{n:02};\npublic class E{n:02}Engine {{ private readonly E{n + 1:02}Engine next; public void Go() {{ next.Go(); }} }}\n"
        self.build(many)
        part = re.search(r"<section id='modules=shop'>.*?</section>", self.page, re.S)[0]
        self.assertEqual((len(re.findall("data-node=", part)), len(re.findall(r"id=['\"]m=shop=", part))), (30, 34))
        self.assertIn("30 of 34", part)

    def test_a_small_codebase_has_no_picture(self):
        small = {k: v for k, v in SOURCES.items() if not k.startswith(("Shop.Mail", "Shop.Web"))}
        self.assertEqual(self.build(small), [])
        self.assertNotIn("id='modules=", self.page)

    def test_the_name_of_a_module_can_be_in_a_settings_file_but_another_value_not(self):
        self.build({**SOURCES, "Shop.Web/appsettings.json": '{"Logging": {"Source": "Shop.Business"}}'})
        self.assertIn("Shop.Business", self.page)
        wrong = {k.replace("Shop.Mail.csproj", "Mail_Secret9.csproj"): v for k, v in SOURCES.items()}
        self.assertIn("configuration value", self.build({**wrong, "Shop.Web/appsettings.json": '{"Key": "Mail_Secret9"}'}, want=4))


if __name__ == "__main__":
    unittest.main()
