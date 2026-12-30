"""Tests for complete call chains (overloads, fluent calls, a component as an argument, base classes), and for a codebase
name that is also a configuration value.

Run: python -I -m unittest discover -s tests/arch-ontology -p "test_call_chains.py"

Each test writes a small invented codebase and runs the commands of the skills on it.
"""

import importlib.util
import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


Code = _load(HERE / "test_table_links.py", "table_links_for_chains").Code
MODEL = _load(HERE.parent.parent / "skills" / "arch" / "arch-ontology-components-behaviour" / "scripts" / "behaviour_model.py", "behaviour_model_for_chains")
VALUES = _load(HERE.parent.parent / "skills" / "arch" / "config_values.py", "config_values_for_chains")
ALL = ("components", "domain", "behaviour")

SHARED = """
namespace Shop;
public class Order { public int Id { get; set; } public bool Paid { get; set; } }
public interface IStoreAccess { void Save(Order order); }
public class StoreAccess : IStoreAccess { public void Save(Order order) { } }
public interface ICheckEngine { void Validate(Order order); }
public class CheckEngine : ICheckEngine
{
    private readonly IStoreAccess _store;
    public CheckEngine(IStoreAccess store) { _store = store; }
    public void Validate(Order order) { if (order.Paid) { _store.Save(order); } }
}
"""
MANAGER = """
public interface IOrderManager { void Place(Order order); }
public class OrderManager : IOrderManager
{
    private readonly ICheckEngine _check;
    public OrderManager(ICheckEngine check) { _check = check; }
    public void Place(Order order) { TEXT _check.Validate(order); }
}
"""


class OwnPathTests(unittest.TestCase):
    def test_the_name_of_the_codebase_as_a_route_is_no_leak(self):
        code = Code({"All.cs": SHARED + MANAGER.replace("TEXT", ""), "appsettings.json": '{"Prefix": "/shopfloor"}'}, layers=ALL, name="shopfloor")
        page = code.files["behaviour/shopfloor/operations/OrderManager.Place.md"]
        self.assertIn("../../components/shopfloor/", page)
        self.assertIn("behaviour/shopfloor/view.html", code.files)
        self.assertIn("domain/shopfloor/view.html", code.files)

    def test_the_same_value_in_a_text_of_the_code_is_replaced(self):
        code = Code({"All.cs": SHARED + MANAGER.replace("TEXT", 'if (order.Name == "/shopfloor") return;'), "appsettings.json": '{"Prefix": "/shopfloor"}'}, layers=ALL, name="shopfloor")
        rules = code.files["behaviour/shopfloor/behaviour.json"]
        self.assertIn(VALUES.WORD, rules)
        self.assertNotIn('"/shopfloor', rules.replace('\\"', '"'))

    def test_only_a_link_of_the_ontology_is_taken_out(self):
        clean = lambda text, *names: VALUES.without_own_paths(text, names)
        self.assertEqual(clean("[x](../../../components/shopfloor/components/X.md)", "shopfloor"), "[x](../../../components/_/components/X.md)")
        self.assertEqual(clean("../../data-stores/shop_db/view.html#t=a", "shopfloor", "shop_db"), "../../data-stores/_/view.html#t=a")
        for text in ("/shopfloor", "https://host/components/shopfloor/key", "../../components/shopfloor-2/x", "../../other/shopfloor/x", "../../components/shop/x"):
            self.assertEqual(clean(text, "shopfloor", None), text)
        self.assertTrue(VALUES.found(clean("../components/shopfloor/ and /shopfloor", "shopfloor"), {"/shopfloor"}))

    def test_the_name_in_another_place_still_stops_the_command(self):
        code = Code({"All.cs": SHARED, "appsettings.json": '{"Key": "shop-floor-7"}'}, codes=4, name="shop-floor-7")
        self.assertIn("nothing was written", code.said)
        self.assertEqual([x for x in code.files if x.startswith("components/")], [])


def calls(code):
    """call → (provenance, line) for each call between components, without those of the shared classes."""
    return {f"{c['from']}->{c['to']}": (c["provenance"], c["line"]) for c in code.model["calls"] if c["from_component"] != "CheckEngine"}


def reaches(code, method):
    return code.model["method_chains"][method]["reaches"]


def operation(code, name):
    return code.files[f"behaviour/code/operations/{name}.md"]


GATE = "gate:CheckEngine.Validate->StoreAccess.Save"


class OverloadTests(unittest.TestCase):
    def one(self, body, more, layers=("components",), fields=""):
        return Code(SHARED + """public class OrderManager
{
    private readonly ICheckEngine _check; private readonly IStoreAccess _store;
    public void Place(int id) { BODY }
    MORE
}
""".replace("BODY", body).replace("MORE", more), layers=layers)

    def test_an_own_overload_with_the_same_name(self):
        for form in ("Place(new Order());", "this.Place(new Order());"):
            with self.subTest(form):
                code = self.one(form, "private void Place(Order order) { _check.Validate(order); }", ALL)
                self.assertEqual(reaches(code, "OrderManager.Place"), ["CheckEngine.Validate", "StoreAccess.Save"])
                self.assertIn(GATE, operation(code, "OrderManager.Place"))
                self.assertNotIn("no call record", code.files["behaviour/code/summary.md"])

    def test_an_own_method_through_this_in_the_behaviour_layer(self):
        code = self.one("this.Help(new Order());", "private void Help(Order order) { if (order.Paid) { _check.Validate(order); } }", ALL)
        self.assertIn("gate:OrderManager.Help->CheckEngine.Validate", operation(code, "OrderManager.Place"))
        self.assertNotIn("no call record", code.files["behaviour/code/summary.md"])

    def test_a_method_that_calls_itself_ends(self):
        code = self.one("if (id > 0) Place(id - 1); _check.Validate(null);", "", ALL)
        self.assertEqual(list(calls(code)), ["OrderManager.Place->CheckEngine.Validate"])

    def test_the_number_of_arguments_selects_the_overload(self):
        more = "private void Help(Order a) { _check.Validate(a); } private void Help(Order a, int b) { _store.Save(a); } "
        for body, found in (("Help(null);", ["CheckEngine.Validate"]), ("Help(null, 1);", ["StoreAccess.Save"]),
                            ("Help(a < b, c > (d));", ["CheckEngine.Validate", "StoreAccess.Save"])):  # one or two arguments: not certain
            with self.subTest(body):
                self.assertEqual(sorted(calls(self.one(body, more))), [f"OrderManager.Place->{x}" for x in found])
        code = self.one("Help(1);", "private void Help(int a) { _check.Validate(null); } private void Help(Order a) { _store.Save(a); }")
        self.assertEqual(len(calls(code)), 2)

    def test_the_tables_of_an_overload(self):
        code = Code("""namespace Shop;
[Table("orders", Schema = "sales")] public class Order { public int Id { get; set; } }
public class ShopContext : DbContext { public DbSet<Order> Orders { get; set; } }
public class OrderAccess { private readonly ShopContext db; public object Read(int id) { return Read(id, true); } private object Read(int id, bool all) { return db.Orders.First(); } }
""")
        self.assertEqual(code.links()["OrderAccess"][0][4], ["Read"])


PIPELINE = """
public interface IStep { bool Ready(); void Run(); }
public interface IFlowEngine { ISteps For(Order order); }
public interface ISteps { ISteps Using(int rooms); ISteps Process<T>(T step, int? times = null) where T : IStep; Order Result(); }
public class FlowEngine : IFlowEngine, ISteps
{
    public ISteps For(Order order) { return this; }
    public ISteps Using(int rooms) { return this; }
    public ISteps Process<T>(T step, int? times = null) where T : IStep
    {
        if (!step.Ready()) throw new System.InvalidOperationException("no");
        step.Run();
        return this;
    }
    public Order Result() { return null; }
}
public interface IFirstStep : IStep { }
public interface ISecondStep : IStep { }
"""
PLAIN_STEPS = """
public class FirstEngine : IFirstStep { public bool Ready() { return true; } public void Run() { } }
public class SecondEngine : ISecondStep { public bool Ready() { return true; } public void Run() { } }
"""
BASE_STEPS = """
public abstract class Step : IStep { public virtual bool Ready() { return true; } public void Run() { Before(); Execute(); } protected abstract void Execute(); protected virtual void Before() { } }
public class FirstEngine : Step, IFirstStep { private readonly ICheckEngine _check; protected override void Execute() { _check.Validate(new Order()); } }
public class SecondEngine : Step, ISecondStep { private readonly IStoreAccess _store; protected override void Execute() { _store.Save(new Order()); } }
"""


def caller(body, name="OrderManager"):
    return f"""public class {name}
{{
    private readonly IFlowEngine _flow; private readonly IFirstStep _first; private readonly ISecondStep _second; private readonly Lazy<IFirstStep> _lazy;
    public void Place(Order order)
    {{
        {body}
    }}
}}
"""


class FluentTests(unittest.TestCase):
    def one(self, body, more="", pipeline=PIPELINE):
        code = Code({"Shared.cs": SHARED + pipeline + PLAIN_STEPS + more, "All.cs": caller(body)})
        return {k.split("->")[1]: v for k, v in calls(code).items()}, code.model["unresolved"]

    def test_each_call_of_a_chain(self):
        found, open_ = self.one("_flow.For(order)\n            .Using(2)\n            .Result();")
        self.assertEqual(found, {"FlowEngine.For": ("inferred", 6), "FlowEngine.Using": ("inferred", 7), "FlowEngine.Result": ("inferred", 8)})
        self.assertEqual(open_, [])

    def test_the_weakest_provenance_of_the_chain(self):
        more = "public class Setup { void Add(object s) { s.AddScoped<ISteps, FlowEngine>(); } }"
        self.assertEqual(self.one("_flow.For(order).Using(2);", more)[0], {"FlowEngine.For": ("inferred", 6), "FlowEngine.Using": ("inferred", 6)})
        more = "public class Setup { void Add(object s) { s.AddScoped<ISteps, FlowEngine>(); s.AddScoped<IFlowEngine, FlowEngine>(); } }"
        self.assertEqual(self.one("_flow.For(order).Using(2);", more)[0], {"FlowEngine.For": ("declared", 6), "FlowEngine.Using": ("declared", 6)})

    def test_a_call_outside_the_chain_keeps_its_provenance(self):
        more = "public class Setup { void Add(object s) { s.AddScoped<IFirstStep, FirstEngine>(); } }"
        found, _ = self.one("_second.Run(); _flow.For(order).Using(2); _first.Run();", more)
        self.assertEqual({k: v[0] for k, v in found.items()}, {"SecondEngine.Run": "inferred", "FlowEngine.For": "inferred", "FlowEngine.Using": "inferred", "FirstEngine.Run": "declared"})

    def test_a_chain_that_ends_in_data_or_a_library_is_complete(self):
        for body in ("var x = _flow.For(order).Result().ToString();", "var x = _flow.For(order).Result().Id.ToString();"):
            with self.subTest(body):
                found, open_ = self.one(body)
                self.assertEqual((sorted(found), open_), (["FlowEngine.For", "FlowEngine.Result"], []))

    def test_a_chain_that_cannot_be_followed_has_one_line(self):
        found, open_ = self.one("_flow.For(order).Twice().Using(2).Result();")
        self.assertEqual(sorted(found), ["FlowEngine.For"])
        self.assertEqual([(u["from"], u["member"], u["reason"]) for u in open_], [("OrderManager.Place", "Twice", "the chain stops: Twice is not declared in ISteps")])
        found, open_ = self.one("_flow.For(order).Using(2).Result();", "public class OtherSteps : ISteps { public Order Result() { return null; } }")
        self.assertEqual((sorted(found), len(open_)), (["FlowEngine.For"], 1))
        self.assertIn("2 implementers of ISteps", open_[0]["reason"])


class GenericChainTests(unittest.TestCase):
    def test_the_type_argument_goes_along_the_chain(self):
        code = Code(SHARED + """public interface INode<T> { INode<T> Add(T x); T Value(); T Pick<R>(R x); R Other<R>(); }
public class NodeEngine<T> : INode<T> { public INode<T> Add(T x) { return this; } public T Value() => default; public T Pick<R>(R x) => default; public R Other<R>() => default; }
public class OrderManager
{
    private readonly INode<ICheckEngine> _node;
    public void Place(Order order) { _node.Add(null).Add(null).Value().Validate(order); }
    public void Stop(Order order) { _node.Other<ICheckEngine>().Validate(order); }
    public void Stop(int id) { _node.Other<ICheckEngine>().Validate(null); }
}
""")
        self.assertIn("OrderManager.Place->CheckEngine.Validate", calls(code))
        self.assertEqual([(u["from"], u["member"], u["reason"]) for u in code.model["unresolved"]],
                         [("OrderManager.Stop", "Validate", "the chain stops: the return type of INode.Other is the type parameter R")] * 2)


class GivenTests(unittest.TestCase):
    def test_each_caller_reaches_only_its_own_steps(self):
        code = Code(SHARED + PIPELINE + PLAIN_STEPS + caller("_flow.For(order).Process(_first);") + caller("_flow.For(order).Process(step: this._second);", "StockManager"))
        self.assertEqual([x for x in reaches(code, "OrderManager.Place") if "Flow" not in x], ["FirstEngine.Ready", "FirstEngine.Run"])
        self.assertEqual([x for x in reaches(code, "StockManager.Place") if "Flow" not in x], ["SecondEngine.Ready", "SecondEngine.Run"])
        self.assertEqual(reaches(code, "FlowEngine.Process"), [])
        call = next(c for c in code.model["calls"] if c["to"] == "FirstEngine.Run")
        self.assertEqual((call["provenance"], call["reason"], call["given_to"], call["allowed"]), ("inferred", "given to FlowEngine.Process, which calls it", "FlowEngine.Process", True))

    def one(self, body, more="", pipeline=PIPELINE):
        code = Code(SHARED + pipeline + PLAIN_STEPS + more + caller(body))
        return [k.split("->")[1] for k in calls(code) if "Flow" not in k.split("->")[1]]

    def test_the_forms_of_the_argument(self):
        for body, found in (("_flow.For(order).Process(_lazy.Value);", ["FirstEngine.Ready", "FirstEngine.Run"]),
                            ("var s = _first; _flow.For(order).Process(s);", []),  # a variable is not followed
                            ("_flow.For(order).Using(_first.GetHashCode());", ["FirstEngine.GetHashCode"])):
            with self.subTest(body):
                self.assertEqual(self.one(body), found)

    def test_a_method_that_does_not_call_the_argument(self):
        silent = PIPELINE.replace("step.Run();", "").replace("if (!step.Ready()) throw", "if (step == null) throw")
        self.assertEqual(self.one("_flow.For(order).Process(_first);", pipeline=silent), [])
        other = PIPELINE.replace("step.Run();", "step = default(T); step.Run();")
        self.assertEqual(self.one("_flow.For(order).Process(_first);", pipeline=other), [])  # the parameter gets another object

    def test_the_argument_goes_on_to_an_own_method(self):
        deeper = PIPELINE.replace("step.Run();", "Start(1, step);").replace("public Order Result()", "private void Start(int n, IStep s) { s.Run(); } public Order Result()")
        self.assertEqual(self.one("_flow.For(order).Process(_first);", pipeline=deeper), ["FirstEngine.Ready", "FirstEngine.Run"])

    def test_an_own_method_that_gets_the_component(self):
        self.assertEqual(self.one("Start(_second); } private void Start(IStep s) { s.Run();"), ["SecondEngine.Run"])


class BaseClassTests(unittest.TestCase):
    def test_the_override_of_the_class_runs(self):
        code = Code(SHARED + PIPELINE + BASE_STEPS, layers=ALL)
        self.assertEqual(reaches(code, "FirstEngine.Run"), ["CheckEngine.Validate", "StoreAccess.Save"])
        self.assertEqual(reaches(code, "SecondEngine.Run"), ["StoreAccess.Save"])
        call = next(c for c in code.model["calls"] if c["from"] == "FirstEngine.Run")
        line = next(n for n, text in enumerate((SHARED + PIPELINE + BASE_STEPS).split("\n"), 1) if "class FirstEngine" in text)
        self.assertEqual((call["file"], call["line"]), ("All.cs", line))
        self.assertNotIn("no call record", code.files["behaviour/code/summary.md"])

    def one(self, classes):
        return sorted(calls(Code(SHARED + classes)))

    def test_the_nearest_override_and_base(self):
        base = "public class AEngine { private readonly ICheckEngine _c; public void Go() { Work(); } protected virtual void Work() { _c.Validate(null); } }\n"
        a = "AEngine.Go->CheckEngine.Validate"
        self.assertEqual(self.one(base + "public class BEngine : AEngine { public BEngine(ICheckEngine c) { } }"), [a, "BEngine.Go->CheckEngine.Validate"])
        self.assertEqual(self.one(base + "public class BEngine : AEngine { protected override void Work() { } }"), [a])
        self.assertEqual(self.one(base + "public class BEngine : AEngine { protected override void Work() { base.Work(); } }"), [a, "BEngine.Go->CheckEngine.Validate"])
        self.assertEqual(self.one(base + "public class BEngine : AEngine { protected new void Work() { } }"), [a, "BEngine.Go->CheckEngine.Validate"])  # not an override
        self.assertEqual(self.one(base + "public class BEngine : AEngine { protected override void Work() { } }\npublic class CEngine : BEngine { public CEngine(ICheckEngine c) { } }"), [a])

    def test_the_tables_of_an_inherited_method(self):
        code = Code("""namespace Shop;
[Table("orders", Schema = "sales")] public class Order { public int Id { get; set; } }
public class ShopContext : DbContext { public DbSet<Order> Orders { get; set; } }
public abstract class Reader<T> { protected ShopContext db; public object Read() { return Load(); } protected virtual object Load() { return db.Set<T>().First(); } }
public class OrderAccess : Reader<Order> { public OrderAccess(ShopContext c) { db = c; } }
""")
        self.assertEqual([(x[0], x[2], x[4]) for x in code.links()["OrderAccess"]], [("Order", "inferred", ["Read"])])


class SeriesTests(unittest.TestCase):
    MANAGER = """public class OrderManager
{
    private readonly IFlowEngine _flow; private readonly IFirstStep _first; private readonly ISecondStep _second;
    public void Place(int id) { var o = new Order(); o = this.Place(o); }
    private Order Place(Order order) { _flow.For(order).Using(3).Process(_first).Process(_second); return order; }
}
"""

    def test_the_rule_at_the_end_is_on_the_page_of_the_operation(self):
        code = Code(SHARED + PIPELINE + BASE_STEPS + self.MANAGER, layers=ALL)
        self.assertEqual(reaches(code, "OrderManager.Place"), ["CheckEngine.Validate", "FirstEngine.Ready", "FirstEngine.Run", "FlowEngine.For", "FlowEngine.Process",
                                                               "FlowEngine.Using", "SecondEngine.Ready", "SecondEngine.Run", "StoreAccess.Save"])
        page = operation(code, "OrderManager.Place")
        self.assertIn(GATE, page)
        run = next(x for x in page.splitlines() if "- " in x and "[`FirstEngine.Run`]" in x)
        self.assertIn("gives a component to `FlowEngine.Process`, which calls [`FirstEngine.Run`]", run)
        behaviour = MODEL.unpack(json.loads(code.files["behaviour/code/behaviour.json"]))
        op = behaviour["operations"][0]
        found, todo = set(), list(op["steps"])
        while todo:
            step = todo.pop()
            found |= {step.get("to") or step.get("method")} | set(step.get("rules", []))
            todo += step.get("steps", [])
        self.assertTrue({"OrderManager.Place", "FlowEngine.Process", "FirstEngine.Run", "FirstEngine.Execute", "CheckEngine.Validate"} <= found, found)
        self.assertTrue(any(x and x.startswith(GATE) for x in found))
        self.assertEqual(behaviour["rules_on_no_operation"], {"count": 0, "components": []})
        self.assertNotIn("on no operation", code.files["behaviour/code/summary.md"])

    def test_the_summary_says_which_rules_are_on_no_operation(self):
        code = Code(SHARED + "public class OrderManager { public void Place(Order order) { } }", layers=ALL)
        self.assertEqual(json.loads(code.files["behaviour/code/behaviour.json"])["rules_on_no_operation"],
                         {"count": 1, "components": [{"component": "CheckEngine", "rules": 1}]})
        self.assertIn("1 of 1 rules is on no operation: `CheckEngine` (1).", code.files["behaviour/code/summary.md"])


if __name__ == "__main__":
    unittest.main()
