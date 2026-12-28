"""Tests for three things that a large codebase needs from the ontology skills: calls through `Lazy<T>`, sources that a
person leaves out, and test doubles that are no target of a call.

Run: python -I -m unittest discover -s tests/arch-ontology -p "test_lazy_and_excluded.py"

Each test writes a small invented codebase and runs the commands of the skills on it.
"""

import importlib.util
import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
_SPEC = importlib.util.spec_from_file_location("table_links_for_lazy", HERE / "test_table_links.py")
_TABLES = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_TABLES)
Code = _TABLES.Code
ALL = ("components", "domain", "behaviour")

SHARED = """
namespace Shop;
public class Order { public int Id { get; set; } }
public interface IPricingEngine { decimal Price(Order order); T Read<T>(int id); }
public class PricingEngine : IPricingEngine
{
    public decimal Price(Order order) { return 1; }
    public T Read<T>(int id) { return default; }
}
"""


def calls(code):
    """call → (provenance, reason) for each call between components."""
    return {f"{c['from']}->{c['to']}": (c["provenance"], c["reason"]) for c in code.model["calls"]}


class LazyCallTests(unittest.TestCase):
    def one(self, members, extra=""):
        """The calls of an OrderManager with these members, and what is not resolved."""
        code = Code(SHARED + extra + "public class OrderManager\n{\n" + members + "\n}\n")
        return sorted(calls(code)), code.model["unresolved"]

    def test_each_form_of_the_dependency(self):
        price = "public decimal Place(Order order) { return PLACE; }"
        for form, members in {
            "field": "private readonly Lazy<IPricingEngine> pricing; " + price.replace("PLACE", "pricing.Value.Price(order)"),
            "property": "private Lazy<IPricingEngine> Pricing { get; } " + price.replace("PLACE", "Pricing.Value.Price(order)"),
            "constructor": "public OrderManager(Lazy<IPricingEngine> pricing) { } " + price.replace("PLACE", "pricing.Value.Price(order)"),
            "full name": "private readonly System.Lazy<IPricingEngine> pricing; " + price.replace("PLACE", "pricing.Value.Price(order)"),
            "nullable": "private readonly Lazy<IPricingEngine>? pricing; " + price.replace("PLACE", "pricing!.Value.Price(order)"),
        }.items():
            with self.subTest(form):
                self.assertEqual(self.one(members), (["OrderManager.Place->PricingEngine.Price"], []))
        code = Code(SHARED + "public class OrderManager(Lazy<IPricingEngine> pricing) { " + price.replace("PLACE", "this.pricing.Value.Price(order)") + " }")
        self.assertEqual(list(calls(code)), ["OrderManager.Place->PricingEngine.Price"])
        self.assertEqual(code.component("OrderManager")["dependencies"], ["IPricingEngine"])

    def test_each_form_of_the_call(self):
        for form, body, member in (
            ("this", "this.pricing.Value.Price(order);", "Price"),
            ("null-conditional", "pricing.Value?.Price(order);", "Price"),
            ("line breaks", "this.pricing\n            .Value\n            .Price(order);", "Price"),
            ("generic method", "pricing.Value.Read<Order>(1);", "Read"),
            ("local variable", "var engine = this.pricing.Value; engine.Price(order);", "Price"),
            ("typed local variable", "IPricingEngine engine = pricing.Value; engine?.Price(order);", "Price"),
            ("local with the name of the field", "var pricing = this.pricing.Value; pricing.Price(order);", "Price"),
        ):
            with self.subTest(form):
                self.assertEqual(self.one("private readonly Lazy<IPricingEngine> pricing; public void Place(Order order) { " + body + " }"),
                                 ([f"OrderManager.Place->PricingEngine.{member}"], []))

    def test_what_is_no_call_on_the_dependency(self):
        for form, body in (("no method", "var x = pricing.IsValueCreated; var y = pricing.Value;"),
                           ("another variable", "Other pricing = Make(); pricing.Value.Price(order);"),
                           ("after its block", "{ var engine = this.pricing.Value; } { var other = Make(); other.Price(order); }")):
            with self.subTest(form):
                self.assertEqual(self.one("private readonly Lazy<IPricingEngine> pricing; public void Place(Order order) { " + body + " }"), ([], []))

    def test_the_same_as_without_lazy(self):
        text = SHARED + """
public interface IOrderManager { decimal Place(Order order); }
public class OrderManager(DEPENDENCY pricing) : IOrderManager
{
    public decimal Place(Order order) { pricingVALUE?.Read<Order>(1); return pricingVALUE.Price(order); }
}
"""
        for registered in ("", "public static class Setup { public static void Add(IServiceCollection s) { s.AddScoped<IPricingEngine, PricingEngine>(); } }"):
            lazy = Code(text.replace("DEPENDENCY", "Lazy<IPricingEngine>").replace("VALUE", ".Value") + registered)
            direct = Code(text.replace("DEPENDENCY", "IPricingEngine").replace("VALUE", "") + registered)
            self.assertEqual(len(calls(direct)), 2)
            for call, (provenance, reason) in calls(direct).items():
                self.assertEqual(calls(lazy)[call], (provenance, reason + ", through Lazy<IPricingEngine>"))
            self.assertEqual(calls(lazy).keys(), calls(direct).keys())
            self.assertEqual(lazy.model["method_chains"], direct.model["method_chains"])
            self.assertEqual(lazy.component("OrderManager")["dependencies"], direct.component("OrderManager")["dependencies"])

    def test_a_call_that_is_not_resolved_is_reported(self):
        place = "private readonly Lazy<TYPE> it; public void Place(Order order) { it.Value.Price(order); }"
        second = "public class OtherPricingEngine : IPricingEngine { public decimal Price(Order order) { return 2; } }\n"
        found, unresolved = self.one(place.replace("TYPE", "IPricingEngine"), second)
        self.assertEqual((found, [(u["from"], u["member"], u["type"], u["reason"]) for u in unresolved]),
                         ([], [("OrderManager.Place", "Price", "IPricingEngine", "2 implementers of IPricingEngine, none registered, through Lazy<IPricingEngine>")]))
        found, unresolved = self.one(place.replace("TYPE", "ITaxEngine"), "public interface ITaxEngine { void Price(Order order); }\n")
        self.assertEqual((found, [(u["type"], u["reason"]) for u in unresolved]), ([], [("ITaxEngine", "ITaxEngine is not a component, through Lazy<ITaxEngine>")]))

    def test_a_private_cache_is_no_dependency(self):
        found = self.one("private static readonly Lazy<Dictionary<string, int>> cache = new Lazy<Dictionary<string, int>>(Load); "
                         "public int Read() { var all = cache.Value; all.Clear(); return cache.Value.Count(); } static Dictionary<string, int> Load() { return null; }")
        self.assertEqual(found, ([], []))

    def test_a_context_gives_the_same_data_links(self):
        text = """
namespace Shop;
[Table("orders", Schema = "sales")] public class Order { public int Id { get; set; } }
public class ShopContext : DbContext { public DbSet<Order> Orders { get; set; } }
public class OrderAccess(DEPENDENCY db)
{
    public object Read() { return dbVALUE.Orders.First(); }
    public object All() { var here = dbVALUE; return here.Set<Order>(); }
}
"""
        lazy = Code(text.replace("DEPENDENCY", "Lazy<ShopContext>").replace("VALUE", ".Value"))
        direct = Code(text.replace("DEPENDENCY", "ShopContext").replace("VALUE", "").replace("var here", "ShopContext here"))
        self.assertEqual(lazy.links()["OrderAccess"][0][4], ["Read", "All"])
        self.assertEqual(lazy.links(), direct.links())
        self.assertEqual(calls(lazy), {})


class LazyBehaviourTests(unittest.TestCase):
    TEXT = SHARED + """
public interface IAuditEngine { void Note(int id); }
public class AuditEngine : IAuditEngine { public void Note(int id) { } }
public interface IOrderManager { void Place(Order order); void Move(Order order); void Try(Order order); }
public class OrderManager(DEPENDENCY pricing, IAuditEngine audit) : IOrderManager
{
    public void Place(Order order) { if (order.Id > 0) { pricingVALUE.Price(order); } audit.Note(1); }
    public void Move(Order order) { LOCAL if (order.Id > 0) { engine.Price(order); } }
    public void Try(Order order) { pricingVALUE?.Price(order); }
}
"""

    def of(self, dependency, value, local):
        code = Code(self.TEXT.replace("DEPENDENCY", dependency).replace("VALUE", value).replace("LOCAL", local), layers=ALL)
        return code, json.loads(code.files["behaviour/code/behaviour.json"])

    def test_the_calls_have_a_record_and_their_rules_one_time(self):
        code, lazy = self.of("Lazy<IPricingEngine>", ".Value", "var engine = pricing.Value;")
        steps = {op: [s for s in lazy["flows"][op]["steps"] if s["kind"] == "call"] for op in ("OrderManager.Place", "OrderManager.Move", "OrderManager.Try")}
        self.assertEqual({op: [(s["to"], s["record"]) for s in xs] for op, xs in steps.items()},
                         {"OrderManager.Place": [("PricingEngine.Price", True), ("AuditEngine.Note", True)],
                          "OrderManager.Move": [("PricingEngine.Price", True)], "OrderManager.Try": [("PricingEngine.Price", True)]})
        self.assertEqual([[w["text"] for w in s["when"]] for s in steps["OrderManager.Try"]], [["pricing.Value != null"]])
        self.assertFalse([x for x in lazy["needs_attention"] if "no record" in x or "no call record" in x])
        gates = [r["id"].split("#")[0] for r in lazy["rules"] if r["kind"] == "gate"]
        self.assertEqual(sorted(gates), ["gate:OrderManager.Move->PricingEngine.Price", "gate:OrderManager.Place->PricingEngine.Price"])

    def test_the_rules_are_those_of_the_direct_dependency(self):
        _, lazy = self.of("Lazy<IPricingEngine>", ".Value", "")
        _, direct = self.of("IPricingEngine", "", "")
        shape = lambda model: [(r["id"], r["kind"], r.get("dsl"), r.get("dsl_gap")) for r in model["rules"]]
        self.assertTrue(shape(direct))
        self.assertEqual(shape(lazy), shape(direct))


class ExcludeTests(unittest.TestCase):
    ORDERS = SHARED + "public interface ITaxEngine { void Tax(); }\npublic class OrderManager(ITaxEngine tax) { public void Place(Order order) { tax.Tax(); } }\n"
    DOUBLE = "namespace Shop.Tests;\npublic class FakeTaxEngine : ITaxEngine { public void Tax() { } }\npublic class OrderBuilder { public Order Order { get; set; } }\n"
    FILES = {"Shop/All.cs": ORDERS, "Shop.Tests/Fakes/Tax.cs": DOUBLE, "Shop.Tests/Setup.cs":
             "namespace Shop.Tests;\npublic static class TestSetup { public static void Add(IServiceCollection s) { s.AddScoped<ITaxEngine, FakeTaxEngine>(); } }\n"}

    def test_an_excluded_file_is_in_no_output(self):
        whole = Code(self.FILES, layers=ALL)
        self.assertIn("OrderManager.Place->FakeTaxEngine.Tax", calls(whole))
        self.assertEqual((whole.model["exclude"], whole.model["files_left_out"]), ([], 0))
        self.assertNotIn("Left out", whole.summary)
        code = Code(self.FILES, layers=ALL, args=("--exclude", "*.Tests/**"))
        self.assertEqual(calls(code), {})
        for name, text in code.files.items():
            for word in ("FakeTaxEngine", "TestSetup", "OrderBuilder"):
                self.assertNotIn(word, text, name)
        self.assertEqual((code.model["exclude"], code.model["files_left_out"]), (["*.Tests/**"], 2))
        self.assertIn("Left out of the scan: 2 files, by `*.Tests/**`.", code.summary)
        self.assertNotIn("warning", code.said)

    def test_what_a_pattern_matches(self):
        files = {"All.cs": SHARED, "Top.Tests/A.cs": "class A { public void Run() { } }", "src/Deep.Tests/B.cs": "class B { public void Run() { } }", "src/Deep.Tests/Sub/C.cs": "class C { public void Run() { } }",
                 "src/Shop/OrderTests.cs": "class D { public void Run() { } }"}
        for patterns, left in ((["*.Tests/**"], "A"), (["**/*.Tests/**"], "ABC"), (["src/*.Tests/*"], "B"), (["**/*Tests.cs"], "D"),
                               (["*.Tests/**", "**/*Tests.cs"], "AD"), (["src\\Deep.Tests\\**"], "BC"), (["Top.Tests/?.cs"], "A"), (["src"], "")):
            code = Code(files, args=[x for p in patterns for x in ("--exclude", p)])
            self.assertEqual({c["name"] for c in code.model["components"]} & set("ABCD"), set("ABCD") - set(left), patterns)
            self.assertEqual("warning" in code.said, not left, code.said)

    def test_a_pattern_without_a_match_is_a_warning(self):
        code = Code(self.FILES, args=("--exclude", "*.Tests/**", "--exclude", "Old/**"))
        self.assertIn("warning: --exclude 'Old/**' matches no file", code.said)
        self.assertNotIn("'*.Tests/**' matches", code.said)

    def test_a_value_of_an_excluded_configuration_file_still_stops(self):
        files = {**self.FILES, "Shop.Tests/appsettings.json": json.dumps({"Mail": {"Key": "Zx9-kkQ2-77"}}),
                 "Shop/Mail.cs": 'namespace Shop;\npublic class MailAccess { public void Send(string key = "Zx9-kkQ2-77") { } }\n'}
        code = Code(files, layers=ALL, args=("--exclude", "*.Tests/**"))
        self.assertNotIn("Mail:Key", code.summary)
        for name, text in code.files.items():
            self.assertNotIn("Zx9-kkQ2-77", text, name)


class TestDoubleTests(unittest.TestCase):
    def of(self, double, more="", layers=ALL):
        return Code({"Shop/All.cs": SHARED + "public interface ITaxEngine { void Tax(); }\npublic class OrderManager(ITaxEngine tax, ILogger<OrderManager> logger)\n"
                     "{ public void Place(Order order) { if (order.Id > 0) { tax.Tax(); } logger.LogError(1); } }\n" + more,
                     "Shop.Tests/Tests.cs": "namespace Shop.Tests;\npublic class OrderManagerTests\n{\n    " + double + "\n}\n"}, layers=layers)

    def test_a_private_class_is_no_target_outside_its_class(self):
        for words in ("private sealed class", "sealed class"):  # without a word, a nested class is private too
            code = self.of(words + " FakeTaxEngine : ITaxEngine { public void Tax() { } }")
            self.assertEqual(calls(code), {}, words)
            self.assertEqual([(u["from"], u["type"], u["reason"]) for u in code.model["unresolved"]],
                             [("OrderManager.Place", "ITaxEngine", "the only implementer of ITaxEngine is private in OrderManagerTests")])
            behaviour = json.loads(code.files["behaviour/code/behaviour.json"])
            self.assertFalse([s for f in behaviour["flows"].values() for s in f["steps"] if "FakeTaxEngine" in s.get("to", "")])
            self.assertFalse([x for x in behaviour["needs_attention"] if "FakeTaxEngine" in x])

    def test_an_interface_of_a_library_gives_no_message(self):
        code = self.of("private sealed class RecordingLogger : ILogger<OrderManager> { public void LogError(int x) { } }")
        self.assertFalse([c for c in calls(code) if "RecordingLogger" in c])
        self.assertFalse([u for u in code.model["unresolved"] if u["type"] == "ILogger"])

    def test_other_classes_stay_a_target(self):
        for words in ("public class", "internal class", "protected class"):
            self.assertIn("OrderManager.Place->FakeTaxEngine.Tax", calls(self.of(words + " FakeTaxEngine : ITaxEngine { public void Tax() { } }", layers=("components",))))
        code = self.of("", "class PlainTaxEngine : ITaxEngine { public void Tax() { } }", layers=("components",))
        self.assertIn("OrderManager.Place->PlainTaxEngine.Tax", calls(code))

    def test_inside_the_containing_class(self):
        code = self.of("private readonly ITaxEngine mine; public void Works() { mine.Tax(); }\n"
                       "    private class FakeTaxEngine : ITaxEngine { public void Tax() { } }\n"
                       "    public class Inner { private readonly ITaxEngine other; public void Runs() { other.Tax(); } }")
        self.assertEqual(sorted(calls(code)), ["Inner.Runs->FakeTaxEngine.Tax", "OrderManagerTests.Works->FakeTaxEngine.Tax"])

    def test_a_private_context_gives_no_data_link(self):
        text = """namespace Shop;
public interface IShop { DbSet<Order> Orders { get; } }
[Table("orders", Schema = "sales")] public class Order { public int Id { get; set; } }
public class OrderAccess(IShop shop) { public object Read() { return shop.Orders.First(); } }
public class ShopTests { WORDS class FakeShop : DbContext, IShop { public DbSet<Order> Orders { get; set; } } }
"""
        self.assertEqual(list(Code(text.replace("WORDS", "public")).links()), ["OrderAccess"])
        code = Code(text.replace("WORDS", "private"))
        self.assertEqual(code.links(), {})
        self.assertEqual([u["reason"] for u in code.model["unresolved"]], ["the only context that implements IShop is private in ShopTests"])


if __name__ == "__main__":
    unittest.main()
