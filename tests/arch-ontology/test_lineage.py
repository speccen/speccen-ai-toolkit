"""Tests for the lineage from a table to the components that use it (skills/arch/arch-ontology-system-map, lineage.md and lineage.json).

Run: python -I -m unittest discover -s tests/arch-ontology -p test_lineage.py

The repository of the tests has two small codebases over one database: `shop` fills the caches, and `web` reads them.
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
SKILL = ARCH / "arch-ontology-system-map"
SOURCES = {
    "src/Shop/Model.cs": """using Microsoft.EntityFrameworkCore;
namespace Shop;
public class Product { public int Id { get; set; } public Category Category { get; set; } }
public class Category { public int Id { get; set; } public List<Tax> Taxes { get; set; } }
public class Tax { public int Id { get; set; } }
public class Order { public int Id { get; set; } }
public class ShopContext : DbContext
{
    public DbSet<Product> Products { get; set; }
    public DbSet<Category> Categories { get; set; }
    public DbSet<Tax> Taxes { get; set; }
    public DbSet<Order> Orders { get; set; }
}
""",
    "src/Shop/Import/Category.cs": "namespace Shop.Import;\npublic class Category { public int Id { get; set; } }\npublic class Product { public Category Category { get; set; } }\npublic class ImportContext : DbContext { public DbSet<Product> Products { get; set; } public DbSet<Category> Categories { get; set; } }\n",
    "src/Shop/OrderAccess.cs": "namespace Shop;\npublic class OrderAccess\n{\n    private readonly ShopContext db;\n    public void Put(Order o) { db.Orders.Add(o); db.SaveChanges(); }\n}\n",
    "src/Shop/CatalogData.cs": "namespace Shop;\npublic class CatalogData\n{\n    private readonly ShopContext db;\n    public List<Product> Products => this.db.Products.Include(\"Category.Taxes\").ToList();\n}\n",
    "src/Shop/Caches/ProductsCache.cs": "namespace Shop.Caches;\npublic class ProductsCache\n{\n    // this.CacheFactory.Orders is only a comment\n    protected object Fetch() { return this.Context.Products; }\n}\n",
    "src/Shop/Caches/ProductByNameCache.cs": "namespace Shop.Caches;\npublic class ProductByNameCache\n{\n    protected object Fetch() { return this.CacheFactory.Products; }\n}\n",
    "src/Web/PriceManager.cs": "namespace Web;\npublic class PriceManager\n{\n    private readonly ICacheFactory caches;\n    public object Price() { return caches\n        .ProductByName; }\n}\n",
    "src/Web/Web.csproj": "<Project />\n",
}
ADAPTER = r"""# How the caches work
adapter | Product caches
caches | shop | src/Shop/Caches/*.cs | class (\w+Cache)\b
name | *Cache
fill | \bContext\s*\.\s*(\w+) | through: CatalogData
related | "([\w.]+)"
from | \bCacheFactory\s*\.\s*(\w+)
read | web | src/Web/** | \b{ICacheFactory}\s*\.\s*(\w+)
"""
MODEL = """title | Shop system
node | shop | Shop | application | - | active | - | - | The shop. | document: Guide
node | db | Shop database | database | - | active | - | - | The data. | document: Guide
link | shop | uses | db | - | document: Guide
"""


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUILD = load(SKILL / "scripts" / "build_map.py", "build_map_lineage_t")
COMPONENTS = load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_lineage_t")
STORE = load(ARCH / "arch-ontology-data-store" / "scripts" / "inspect_datastore.py", "inspect_datastore_lineage_t")
UPDATE = load(ARCH / "update_architecture.py", "update_architecture_lineage_t")


def quiet(call, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = call(argv)
    return code, out.getvalue(), err.getvalue()


def setUpModule():
    tmp = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(tmp.cleanup)
    root = Case.built = pathlib.Path(tmp.name) / "repo"
    for path, text in SOURCES.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_bytes(text.encode())
    table = lambda name: {"schema": "dbo", "name": name, "kind": "table", "columns": [{"name": "Id", "position": 1, "type": "int", "nullable": False}]}
    tables = [table(x) for x in ("Products", "Categories", "Taxes", "Orders", "OLD_ORDERS")]
    STORE.write_outputs(root, STORE.build_document("sqlserver", "SQL Server", "shop_db", STORE.normalise(tables), []), {})
    for name in ("Shop", "Web"):
        code, _, err = quiet(COMPONENTS.main, [str(root / "src" / name), "--name", name.lower(), "--root", str(root), "--data-store", "shop_db"])
        if code:
            raise AssertionError(err)
    folder = root / ".speccen" / "architecture" / "ontology" / "system-map"
    folder.mkdir()
    (folder / "model.txt").write_bytes(MODEL.encode())
    (folder / "caches.txt").write_bytes(ADAPTER.encode())


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name) / "repo"
        shutil.copytree(self.built, self.root)
        self.folder = self.root / ".speccen" / "architecture" / "ontology" / "system-map"

    def build(self, *more, want=0):
        code, out, err = quiet(BUILD.main, ["--root", str(self.root), *more])
        self.assertEqual(code, want, out + err)
        return out + err

    def adapter(self, old, new):
        self.assertIn(old, ADAPTER)
        (self.folder / "caches.txt").write_bytes(ADAPTER.replace(old, new, 1).encode())

    def tables(self):
        self.doc = json.loads((self.folder / "lineage.json").read_text(encoding="utf-8"))
        return {t["table"]: t for t in self.doc["tables"]}


class LineageTests(Case):
    def test_a_table_that_a_component_uses_directly(self):
        self.build()
        orders = self.tables()["dbo.Orders"]
        self.assertEqual([(d["codebase"], d["component"], d["verbs"], d["file"], d["line"]) for d in orders["direct"]], [("shop", "OrderAccess", ["writes"], "src/Shop/OrderAccess.cs", 5)])
        self.assertEqual(orders["through_caches"], [])

    def test_a_table_that_a_component_uses_through_a_cache(self):
        self.build()
        products = self.tables()["dbo.Products"]
        self.assertEqual(products["caches"], ["ProductsCache"])
        self.assertEqual(products["through_caches"], [{"codebase": "web", "component": "PriceManager", "caches": ["ProductByNameCache"], "file": "src/Web/PriceManager.cs", "line": 6}])
        self.assertEqual(products["direct"], [])  # the loader of the caches is no user of its own

    def test_a_related_table_arrives_with_the_cache(self):
        self.build()
        tables = self.tables()
        for name in ("dbo.Categories", "dbo.Taxes"):
            self.assertEqual((tables[name]["caches"], [u["component"] for u in tables[name]["through_caches"]]), (["ProductsCache"], ["PriceManager"]))

    def test_the_counts_and_a_table_without_a_known_user(self):
        self.build()
        self.assertEqual(self.tables()["dbo.OLD_ORDERS"]["caches"], [])
        self.assertEqual(self.doc["format"], "speccen.ontology.lineage/1")
        self.assertEqual(self.doc["counts"], {"tables": 5, "used_directly": 1, "in_caches": 3, "used_through_caches": 3, "without_known_user": 1, "caches": 2, "caches_with_reader": 1})

    def test_the_page_names_the_users_and_what_is_not_seen(self):
        self.build()
        page = (self.folder / "lineage.md").read_text(encoding="utf-8")
        self.assertRegex(page, r"dbo\.Orders.*OrderAccess.*writes")
        self.assertRegex(page, r"dbo\.Products.*ProductsCache.*PriceManager")
        for what in ("reflection", "dynamic key", "stored procedure", "raw SQL"):
            self.assertIn(what, page)
        self.assertIn("(lineage.md)", (self.folder / "system-map.md").read_text(encoding="utf-8"))
        self.assertIn("(system-map/lineage.md)", (self.folder.parent / "index.md").read_text(encoding="utf-8"))
        self.assertIn('href="lineage.md"', (self.folder / "system-map.html").read_text(encoding="utf-8"))

    def test_the_same_input_gives_the_same_files(self):
        self.build()
        read = lambda: {n: (self.folder / n).read_bytes() for n in ("lineage.md", "lineage.json", "sources.json")}
        before = read()
        self.build()
        self.assertEqual(before, read())

    def test_a_table_name_in_a_settings_file_is_still_a_public_name(self):
        """The data store layer shows it already. Another value still stops the build."""
        settings = self.root / "src/Web/appsettings.json"
        settings.write_text('{"History": {"Table": "OLD_ORDERS"}}', encoding="utf-8")
        self.build()
        self.assertIn("dbo.OLD_ORDERS", self.tables())
        settings.write_text('{"Key": "Product_ByName9"}', encoding="utf-8")
        path = self.root / "src/Web/PriceManager.cs"
        path.rename(path.with_name("Product_ByName9.cs"))
        self.adapter("read | web | src/Web/**", "read | web | src/Web/*.cs")
        self.assertIn("configuration value", self.build(want=4))

    def test_without_the_adapter_only_the_direct_use_is_there(self):
        (self.folder / "caches.txt").unlink()
        self.build()
        self.assertEqual([d["component"] for d in self.tables()["dbo.Products"]["direct"]], ["CatalogData"])
        self.assertEqual(self.doc["counts"]["caches"], 0)
        self.assertIn("caches.txt", (self.folder / "lineage.md").read_text(encoding="utf-8"))


class AdapterTests(Case):
    def test_a_mistake_stops_and_names_the_line(self):
        for old, new, says in (("adapter |", "adapters |", "unknown line"), (r"class (\w+Cache)\b", r"class (\w+Cache", "pattern"), (r"class (\w+Cache)\b", r"class \w+Cache", "one group"),
                               ("caches | shop |", "caches | store |", "`store`"), ("through: CatalogData", "through: Catalog", "`Catalog`"), ("name | *Cache", "name | Cache", r"\*")):
            with self.subTest(new=new):
                self.adapter(old, new)
                self.assertRegex(self.build(want=1), r"caches\.txt:\d+: .*" + says)
                self.assertFalse((self.folder / "system-map.json").exists())

    def test_a_pattern_that_finds_nothing_gives_a_warning(self):
        self.adapter("src/Web/**", "src/Site/**")
        self.assertRegex(self.build(), r"warning: caches\.txt:8: .*nothing")
        self.assertIn("nothing", (self.folder / "lineage.md").read_text(encoding="utf-8").partition("## Needs attention")[2])

    def test_a_pattern_with_two_ways_finds_a_file_that_has_only_one(self):
        (self.root / "src/Web/Offer.cs").write_text("namespace Web;\npublic class Offer { object Go() { return CacheFactory.Instance.Products; } }\n")
        self.adapter(r"\b{ICacheFactory}\s*\.\s*", r"\b(?:{ICacheFactory}|CacheFactory\.Instance)\s*\.\s*")
        self.build()
        self.assertEqual([u["component"] for u in self.tables()["dbo.Products"]["through_caches"]], ["Offer", "PriceManager"])

    def test_a_name_that_is_not_known_is_a_point_of_attention(self):
        path = self.root / "src/Shop/Caches/ProductByNameCache.cs"
        path.write_bytes(path.read_bytes().replace(b"CacheFactory.Products", b"CacheFactory.Offers"))
        self.build()
        self.assertRegex((self.folder / "lineage.md").read_text(encoding="utf-8").partition("## Needs attention")[2], r"ProductByNameCache.*Offers")


    def test_a_member_can_have_another_name_than_its_cache(self):
        (self.root / "src/Shop/Caches/Builders.cs").write_text('namespace Shop.Caches;\npublic static class Builders { static object Of(string n) => n switch { "Offers" => new ProductByNameCache(), _ => null }; }\n')
        path = self.root / "src/Web/PriceManager.cs"
        path.write_bytes(path.read_bytes().replace(b".ProductByName", b".Offers"))
        line = 'member | shop | src/Shop/Caches/Builders.cs | "(?P<member>\\w+)" => new (?P<cache>\\w+)\\('
        self.adapter("name | *Cache", "name | *Cache\n" + line)
        self.build()
        self.assertEqual([u["component"] for u in self.tables()["dbo.Products"]["through_caches"]], ["PriceManager"])
        self.adapter("name | *Cache", line.replace("?P<cache>", "?:"))
        self.assertRegex(self.build(want=1), r"caches\.txt:4: .*`cache`")


class UpdateTests(Case):
    def test_an_update_builds_the_lineage_after_the_components(self):
        self.build()
        self.assertEqual(quiet(UPDATE.main, ["--root", str(self.root), "--init"])[0], 0)
        path = self.root / "src/Web/PriceManager.cs"
        path.write_bytes(path.read_bytes() + b"public class OfferManager { private readonly ICacheFactory f; public object Go() { return f.Products; } }\n")
        code, out, err = quiet(UPDATE.main, ["--root", str(self.root)])
        self.assertEqual(code, 0, out + err)
        self.assertEqual([u["component"] for u in self.tables()["dbo.Products"]["through_caches"]], ["OfferManager", "PriceManager"])
        self.assertTrue(UPDATE.STATUS.check(self.root)["current"])
        self.assertIn("No layer has new files", quiet(UPDATE.main, ["--root", str(self.root)])[1])

    def test_a_new_codebase_makes_the_map_old(self):
        self.build()
        self.assertTrue(UPDATE.STATUS.check(self.root)["current"])
        shutil.copytree(self.folder.parent / "components" / "web", self.folder.parent / "components" / "site")
        status = UPDATE.STATUS.check(self.root)
        row = next(r for r in status["layers"] if r["layer"] == "system-map")
        self.assertIn("components/site/components.json is new", row["reasons"])
        self.assertEqual([x["name"] for x in status["next"]], ["system"])


if __name__ == "__main__":
    unittest.main()
