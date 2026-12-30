"""Components in different namespaces that have the same short name: each has its own name in every layer."""
import contextlib
import importlib.util
import io
import json
import pathlib
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


LINKS = _load(HERE / "test_table_links.py", "table_links_for_one_name")
Code, COMMANDS = LINKS.Code, LINKS.COMMANDS
ENGINE = """namespace Shop.%s;
public class PriceEngine
{
    public PriceEngine() { }
    public int %s(int x) { if (x < 0) throw new BadPriceException(); return x; }
}
"""
FILES = {
    "Retail.cs": ENGINE % ("Retail.Engines", "Retail"), "Whole.cs": ENGINE % ("Whole.Engines", "Whole"),
    "One.cs": """using Shop.Retail.Engines;
namespace Shop.Managers;
public class RetailManager
{
    private readonly PriceEngine _engine;
    public RetailManager(PriceEngine engine) { _engine = engine; }
    public int Price(int x) { if (x > 9) { return _engine.Retail(x); } return 0; }
}
""",
    # the property has the name of the class, and the class has its full name
    "Two.cs": """namespace Shop.Managers;
public class WholeManager
{
    private Shop.Whole.Engines.PriceEngine PriceEngine { get; } = new Shop.Whole.Engines.PriceEngine();
    public int Price(int x) { if (x > 8) { return PriceEngine.Whole(x); } return this.PriceEngine.Whole(1); }
}
""",
    # in its own namespace a class needs no `using`
    "Three.cs": """namespace Shop.Whole.Engines { public class SumEngine { private readonly PriceEngine a; public int Sum() { return a.Whole(2); } } }
""",
}


class OneNameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code = Code(FILES, layers=("components", "domain", "behaviour"))

    def test_each_class_is_a_component(self):
        found = {c["name"]: c["full_name"] for c in self.code.model["components"]}
        self.assertEqual(found, {"Retail_PriceEngine": "Shop.Retail.Engines.PriceEngine", "Whole_PriceEngine": "Shop.Whole.Engines.PriceEngine",
                                 "RetailManager": "Shop.Managers.RetailManager", "WholeManager": "Shop.Managers.WholeManager",
                                 "SumEngine": "Shop.Whole.Engines.SumEngine"})
        self.assertEqual({c["role"] for c in self.code.model["components"] if "PriceEngine" in c["name"]}, {"Engine"})
        self.assertIn("components/code/components/Retail_PriceEngine.md", self.code.files)

    def test_a_call_goes_to_the_class_that_the_code_means(self):
        self.assertEqual(sorted(c["id"] for c in self.code.model["calls"]), [
            "call:RetailManager.Price->Retail_PriceEngine.Retail", "call:SumEngine.Sum->Whole_PriceEngine.Whole",
            "call:WholeManager.Price->Whole_PriceEngine.Whole"])

    def test_the_other_layers_have_the_same_names(self):
        rules = json.loads(self.code.files["behaviour/code/behaviour.json"])["rules"]
        text = " ".join(r["id"] for r in rules)
        for part in ("gate:RetailManager.Price->Retail_PriceEngine.Retail", "gate:WholeManager.Price->Whole_PriceEngine.Whole"):
            self.assertIn(part, text)
        gate = next(r for r in rules if r["id"].startswith("gate:RetailManager"))
        self.assertEqual((gate["enforced_at"][0]["file"], gate["enforced_at"][0]["line"]), ("One.cs", 7))
        self.assertEqual({f for f in self.code.files if "/PriceEngine" in f}, set())

    def test_interfaces_with_one_name(self):
        part = """namespace Shop.%s;
public interface ISumEngine { int Sum(int x); }
public class SumEngine : ISumEngine { public int Sum(int x) { return x; } }
public class %sManager { private readonly ISumEngine _sum; public %sManager(ISumEngine sum) { _sum = sum; } public int Run() { return _sum.Sum(1); } }
"""
        code = Code({"A.cs": part % ("Retail", "Shelf", "Shelf"), "B.cs": part % ("Whole", "Bulk", "Bulk")})
        self.assertEqual(sorted(c["id"] for c in code.model["calls"]), ["call:BulkManager.Run->Whole_SumEngine.Sum", "call:ShelfManager.Run->Retail_SumEngine.Sum"])

    def test_a_components_layer_with_the_old_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "src").mkdir()
            for name, text in FILES.items():
                (root / "src" / name).write_text(text, encoding="utf-8")
            args, said = [str(root / "src"), "--name", "code", "--root", str(root)], io.StringIO()
            with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
                self.assertEqual(COMMANDS["components"].main(args), 0)
                layer = root / ".speccen" / "architecture" / "ontology" / "components" / "code" / "components.json"
                layer.write_text(layer.read_text(encoding="utf-8").replace("Retail_PriceEngine", "PriceEngine"), encoding="utf-8")
                codes = [COMMANDS[x].main(args) for x in ("domain", "behaviour")]
            self.assertEqual(codes, [2, 2], said.getvalue())
            self.assertIn("Shop.Retail.Engines.PriceEngine", said.getvalue().split("error:", 1)[1])

    def test_names_that_are_unique_stay(self):
        entity = """using Microsoft.EntityFrameworkCore;
namespace Shop.Data;
public class ShopContext : DbContext { public DbSet<Order> Orders { get; set; } }
[Table("orders", Schema = "sales")]
public class Order { public int Id { get; set; } public int Total() { return 1; } }
"""
        one = Code({"Data.cs": entity, "Engine.cs": "namespace Shop.Work;\npublic class Order { public int Count() { return 1; } }\n"})
        self.assertEqual([m["name"] for m in one.model["models"]], ["Shop.Data.Order", "Shop.Work.Order"])  # the name of an entity: both are models
        self.assertEqual([c["name"] for c in one.model["components"]], ["ShopContext"])
        # one component and one class with only data: the component keeps its name
        two = Code({"A.cs": "namespace Shop.A;\npublic class Price { public int Id { get; set; } }\n", "B.cs": "namespace Shop.B;\npublic class Price { public int Count() { return 1; } }\n"})
        self.assertEqual([c["name"] for c in two.model["components"]], ["Price"])

    def test_namespaces_that_give_no_difference(self):
        source = "namespace %s;\npublic class Mapper { public int Run() { return 1; } }\n"
        found = [c["name"] for c in Code({"A.cs": source % "Shop", "B.cs": source % "Shop.Sub", "C.cs": source % "Sub"}).model["components"]]
        self.assertEqual(sorted(found), ["Shop_Mapper", "Shop_Sub_Mapper", "Sub_Mapper"])
        found = [c["name"] for c in Code({f"{x}.cs": source % f"Shop.{x}.Setup" for x in ("One.Access", "Two.Access", "One.Engine")}).model["components"]]
        self.assertEqual(sorted(found), ["Engine_Mapper", "One_Access_Setup_Mapper", "Two_Mapper"])


if __name__ == "__main__":
    unittest.main()
