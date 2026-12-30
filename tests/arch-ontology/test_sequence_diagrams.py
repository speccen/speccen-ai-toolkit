"""Tests for the sequence diagrams of arch-ontology-components-behaviour, and for the configuration values and line
endings of the commands that write a layer from code.

Run: python -I -m unittest discover -s tests/arch-ontology -p "test_sequence_diagrams.py"

Each test writes a small invented codebase and runs the commands of the skills on it.
"""

import contextlib
import html
import importlib.util
import io
import json
import pathlib
import re
import tempfile
import unittest
import urllib.parse
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[2]
ARCH = ROOT / "skills" / "arch"
SAMPLE = ROOT / "examples" / "components-behaviour-ontology" / "ontology"
BEFORE = pathlib.Path(__file__).resolve().parent / "fixtures" / "sequence-diagrams" / "before.json"
LEFT_OUT = "configuration_value_left_out"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


COMMANDS = {layer: load(ARCH / f"arch-ontology-{folder}" / "scripts" / f"inspect_{layer}.py", f"inspect_{layer}_sd")
            for layer, folder in (("components", "components"), ("domain", "components-domain"), ("behaviour", "components-behaviour"))}

SHARED = """
namespace Shop;
public record Order(long Id, decimal Total, string Code);
public record Fault(string Code);
public record Outcome<T>(T? Value, Fault? Fault) { public bool IsFault => Fault is not null; }
public interface IOrderAccess { Task<Outcome<Order>> Save(Order order); Task<Order> Find(long id); Task Touch(long id); }
public class OrderAccess : IOrderAccess
{
    public Task<Outcome<Order>> Save(Order order) => throw new NotImplementedException();
    public Task<Order> Find(long id) => throw new NotImplementedException();
    public Task Touch(long id) => throw new NotImplementedException();
}
public interface IMailAccess { Task Send(long id); }
public class MailAccess : IMailAccess { public Task Send(long id) => throw new NotImplementedException(); }
public interface IPriceEngine { Task<decimal> Price(Order order); }
public class PriceEngine : IPriceEngine
{
    private readonly IOrderAccess _orders;
    public PriceEngine(IOrderAccess orders) { _orders = orders; }
    public async Task<decimal> Price(Order order)
    {
        if (order.Total < 0) { throw new BadOrderException(); }
        await _orders.Touch(order.Id);
        return 1;
    }
}
"""
FIELDS = "private readonly IOrderAccess _orders; private readonly IMailAccess _mail; private readonly IPriceEngine _prices; private readonly ILogger<OrderManager> _logger;"
MAKE = "public OrderManager(IOrderAccess orders, IMailAccess mail, IPriceEngine prices, ILogger<OrderManager> logger) { _orders = orders; _mail = mail; _prices = prices; _logger = logger; }"


class Shop:
    """The layers of a codebase whose OrderManager has these methods: name → (return type, parameters, body)."""

    def __init__(self, methods, extra="", private="", fields=FIELDS, make=MAKE, files=None, layers=("components", "behaviour"), proposals=None, codes=0, codebase="shop", base=""):
        body = "\n".join(f"    public {r} {n}({p})\n    {{\n        {b}\n    }}" for n, (r, p, b) in methods.items())
        members = "\n".join(f"    {r.replace('async ', '')} {n}({p});" for n, (r, p, _) in methods.items())
        self.codes, self.files, self.said = [], {}, ""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            sources = {"Shared.cs": SHARED + extra, "IOrderManager.cs": f"namespace Shop;\npublic interface IOrderManager\n{{\n{members}\n}}\n",
                       "OrderManager.cs": f"namespace Shop;\npublic class OrderManager : {base}IOrderManager\n{{\n    {fields}\n    {make}\n{body}\n{private}\n}}\n", **(files or {})}
            for name, text in sources.items():
                (root / "src" / name).parent.mkdir(parents=True, exist_ok=True)
                (root / "src" / name).write_text(text, encoding="utf-8")
            onto = root / ".speccen" / "architecture" / "ontology"
            if proposals:
                (onto / "behaviour" / "shop").mkdir(parents=True)
                (onto / "behaviour" / "shop" / "proposals.json").write_text(json.dumps(proposals), encoding="utf-8")
            for layer in layers:
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    self.codes.append(COMMANDS[layer].main([str(root / "src"), "--name", codebase, "--root", str(root)]))
                self.said += out.getvalue() + err.getvalue()
            self.files = {p.relative_to(onto).as_posix(): p.read_bytes() for p in onto.rglob("*") if p.is_file() and p.name != "proposals.json"} if onto.exists() else {}
        assert codes is None or set(self.codes) == {codes}, self.said
        if "behaviour/shop/behaviour.json" in self.files:
            self.model = json.loads(self.files["behaviour/shop/behaviour.json"])
            self.view = self.files["behaviour/shop/view.html"].decode("utf-8")

    def rows(self, operation):
        return diagram(self.view, operation)[1]

    def lanes(self, operation):
        return diagram(self.view, operation)[0]


def diagram(view, operation):
    """The lanes and the rows of the diagram of an operation, read from the SVG in the page. A row is a dict: its kind,
    its `data-` values, its text and the targets of its links."""
    figure = re.search(r'<figure class="seq" data-operation="' + re.escape(operation) + r'">.*?(<svg.*?</svg>)', view, re.S)
    if not figure:
        return [], []
    svg = ET.fromstring(figure[1])
    named = lambda x: x.tag.split("}")[-1]
    rows = []
    for g in svg.iter():
        kind = (g.get("class") or "").split()
        if named(g) == "g" and kind and kind[0] == "row":
            rows.append({"kind": kind[1], "problem": "problem" in kind, "links": [a.get("href") for a in g.iter() if named(a) == "a"],
                         "text": " ".join(" ".join(t.itertext()) for t in g.iter() if named(t) == "text"),
                         "titles": " ".join(t.text or "" for t in g.iter() if named(t) == "title"),
                         **{k[5:]: v for k, v in g.attrib.items() if k.startswith("data-")}})
    return [g.get("data-name") for g in svg.iter() if g.get("class") == "lane"], rows


def anchors(view):
    """The ids of the elements of a page, as a browser compares them with the decoded end of a link."""
    return {html.unescape(x) for x in re.findall(r'\bid=["\']([^"\']+)["\']', view)}


def arrows(rows):
    return [(r["from"], r["to"], r["method"]) for r in rows if r["kind"] == "call"]


TASK = "async Task"

FORMS_TYPES = """
public interface IStockAccess { Task<bool> Has(long id); Task<T> Get<T>(long id); IAsyncEnumerable<Order> Stream(); Task Note(string a, Func<Task> b); }
public class StockAccess : IStockAccess { public Task<bool> Has(long id) => null; public Task<T> Get<T>(long id) => null; public IAsyncEnumerable<Order> Stream() => null; public Task Note(string a, Func<Task> b) => null; }
public abstract class RootBase { protected RootBase(IMailAccess post) { Post = post; } protected IMailAccess Post { get; } }
public abstract class ManagerBase : RootBase { protected readonly IOrderAccess Orders; protected ManagerBase(IMailAccess m, IOrderAccess o) : base(m) { Orders = o; } protected Task Tell(long id) => Post.Send(id); }
"""
FORMS_PRIVATE = """    private async Task Handle(long id) { await _mail.Send(id); }
    private bool Ok(long id) => id > 0;
    private int Next(int id) => id + 1;
    private void Fault(int id) { _mail.Send(id); }
    private IDisposable Open() => null;
    private Task Note2(string text) => null;"""
FORMS = {  # name: (parameters, body, the methods in the diagram, in order)
    'Conf': ('long id', 'await _mail.Send(id).ConfigureAwait(false);', 'Send'),
    'Paren': ('long id', '(await _orders.Find(id)).ToString();', 'Find'),
    'Bang': ('long id', 'await _mail!.Send(id);', 'Send'),
    'Lines': ('long id', 'await _mail\n            .Send(id)\n            .ConfigureAwait(false);', 'Send'),
    'Generic': ('long id', 'var x = await _stock.Get<Order>(id);', 'Get'),
    'Generic2': ('long id', 'var x = await _stock.Get<Dictionary<string, Order>>(id);', 'Get'),
    'Nested': ('long id', 'await _orders.Save(await _orders.Find(id));', 'Find Save'),
    'Stream': ('long id', 'await foreach (var o in _stock.Stream()) { await _orders.Save(o); }', 'Stream Save'),
    'Both': ('long id', 'if (await _stock.Has(id) && await _stock.Has(2)) await _mail.Send(id);', 'Has Has Send'),
    'Switch': ('int kind', 'var x = kind switch { 1 => _mail.Send(1), 2 => _orders.Touch(2), _ => Task.CompletedTask };\n        await x;', 'Send Touch'),
    'Tern': ('int kind', 'await (kind == 1 ? _mail.Send(1) : _orders.Touch(2));', 'Send Touch'),
    'Tern2': ('int kind', 'await (kind == 1? _mail.Send(1): _orders.Touch(2));', 'Send Touch'),
    'All': ('long id', 'var a = _mail.Send(1);\n        var b = _orders.Touch(2);\n        await Task.WhenAll(a, b);', 'Send Touch'),
    'Finally': ('long id', 'try { await _orders.Touch(1); } finally { await _mail.Send(1); }', 'Touch Send'),
    'Using': ('long id', 'using (var s = Open()) { await _mail.Send(1); }\n        using var q = Open();\n        await _orders.Touch(1);', 'OrderManager.Open Send OrderManager.Open Touch'),
    'Lock': ('long id', 'lock (_gate) { _mail.Send(1); }', 'Send'),
    'Lambda': ('long id', 'await _stock.Note("a", async () => { await _mail.Send(1); });', 'Send Note'),
    'Lambda2': ('long id', 'await _stock.Note("a", () => _mail.Send(1));', 'Send Note'),
    'Linq': ('IReadOnlyList<long> ids', 'var q = from id in ids select _mail.Send(id);\n        await Task.WhenAll(q);', 'Send'),
    'LinqOwn': ('IReadOnlyList<long> ids', 'var q = from id in ids where Ok(id) orderby id select Handle(id);\n        await Task.WhenAll(q);', 'OrderManager.Ok OrderManager.Handle Send'),
    'Tight': ('int id', 'var x = id > 0? Handle(1) : null;\n        await Handle(2);', 'OrderManager.Handle Send OrderManager.Handle'),
    'NewName': ('int id', 'Fault(id);\n        throw new Fault("x");', 'OrderManager.Fault Send'),
    'NewInit': ('int id', 'var x = new Order { Id = Next(id) };\n        await _orders.Save(x);', 'OrderManager.Next Save'),
    'When': ('int id', 'var x = id switch { var y when Ok(y) => 1, _ => 2 };\n        await _mail.Send(1);', 'OrderManager.Ok Send'),
    'Inherit': ('long id', 'await Orders.Touch(id);\n        await this.Orders.Touch(id);\n        await base.Orders.Touch(id);', 'Touch Touch Touch'),
    'InheritProp': ('long id', 'await Post.Send(id);', 'Send'),
    'InheritCall': ('long id', 'await Tell(id);', 'ManagerBase.Tell Send'),
    'Prop': ('long id', 'var x = await Stock.Has(id);', 'Has'),
    'ThisProp': ('long id', 'var x = await this.Stock.Has(id);', 'Has'),
    'Interp': ('long id', '_logger.LogInformation($"x {await _stock.Has(id)}");', 'Has'),
    'Named': ('long id', 'await _mail.Send(id: id);', 'Send'),
    'Assign': ('Order o', 'o.Total = (await _orders.Find(1)).Total;', 'Find'),
    'Discard': ('long id', '_ = _mail.Send(1);', 'Send'),
    'Do': ('long id', 'do { await _mail.Send(1); } while (await _stock.Has(id));', 'Send Has'),
    'For': ('int n', 'for (var i = 0; i < n; i++) await _mail.Send(i);', 'Send'),
    'SwitchStmt': ('int k', 'switch (k) { case 1: await _mail.Send(1); break; default: await _orders.Touch(1); break; }', 'Send Touch'),
    'Tuple': ('long id', 'var (a, b) = (await _stock.Has(1), await _orders.Find(2));', 'Has Find'),
    'Coll': ('long id', 'var l = new List<Task> { _mail.Send(1), _orders.Touch(1) };\n        await Task.WhenAll(l);', 'Send Touch'),
    'Coll2': ('long id', 'Task[] l = [_mail.Send(1), _orders.Touch(1)];\n        await Task.WhenAll(l);', 'Send Touch'),
    'LocalFn': ('long id', 'await Go(1);\n        async Task Go(long n) { await _mail.Send(n); }', 'Send'),
    'LocalTuple': ('long id', '(int a, int b) Handle(long n) { return (1, 2); }\n        var x = Handle(1);\n        await _mail.Send(1);', 'Send'),
    'Method': ('IReadOnlyList<long> ids', 'await Task.WhenAll(ids.Select(Handle));', 'OrderManager.Handle Send'),
    'Is': ('object o', 'if (o is Fault(var m)) return;\n        await _mail.Send(1);', 'Send'),
    'Table': ('string s', 'var map = new Dictionary<string, Func<long, Task>> { ["a"] = _mail.Send, ["b"] = _orders.Touch };\n        await map[s](1);\n        await _orders.Find(1);', 'Send Touch Find'),
    'Variable': ('long id', 'Func<long, Task> send = _mail.Send;\n        await _orders.Touch(id);\n        await send(id);', 'Send Touch'),
    'Choice': ('long id', 'Func<long, Task> send = id > 1 ? _mail.Send : _orders.Touch;\n        await send(id);', 'Send Touch'),
    'Argument': ('long id', 'await _stock.Note("a", b: Handle);', 'OrderManager.Handle Send Note'),
    'ArgumentName': ('long id', 'await _stock.Note(a: "x", b: null);\n        var t = (Handle: 1, 2);', 'Note'),
    'Equal': ('Func<long, Task> f', 'if (f == Handle) return;\n        await _mail.Send(1);', 'Send'),
    'SwitchValue': ('int k', 'Func<long, Task> f = k switch { 1 => Handle, _ => _orders.Touch };\n        await f(1);', 'OrderManager.Handle Send Touch'),
    'Otherwise': ('Func<long, Task> g', 'var f = g ?? Handle;\n        await f(1);', 'OrderManager.Handle Send'),
    'List': ('long id', 'var l = new List<Func<long, Task>> { _mail.Send, _orders.Touch };\n        await l[0](id);', 'Send Touch'),
    'Returned': ('long id', 'Func<long, Task> Pick() { return _mail.Send; }\n        await Pick()(id);', 'Send'),
    'Removed': ('Button b', 'b.Click -= Handle;\n        await _orders.Touch(1);', 'Touch'),
    'TypeName': ('object o', 'if (o.GetType() == typeof(Fault)) return;\n        await _orders.Touch(1);', 'Touch'),
    'Bracket': ('string s', """await Note2($"n {s.TrimStart('(')}");\n        await _mail.Send(1);""", 'OrderManager.Note2 Send'),
}


class DiagramTests(unittest.TestCase):
    # 2026-12-25.operation_sequence_diagrams/T-1
    def test_calls_in_order(self):
        events = """
public record OrderPlaced(long Id) : INotification;
public class OrderPlacedHandler : INotificationHandler<OrderPlaced>
{
    private readonly IMailAccess _mail;
    public OrderPlacedHandler(IMailAccess mail) { _mail = mail; }
    public async Task Handle(OrderPlaced e, CancellationToken ct) { await _mail.Send(e.Id); }
}
"""
        shop = Shop({"Place": (TASK, "Order order", "var found = await _orders.Find(order.Id);\n        await Finish(order);\n        await _bus.Publish(new OrderPlaced(order.Id));"),
                     "Nothing": ("int", "int a", "return a;")},
                    private="    private async Task Finish(Order order)\n    {\n        var price = await _prices.Price(order);\n        await _orders.Touch(1);\n    }", extra=events,
                    fields=FIELDS + " private readonly IBus _bus;")
        self.assertEqual(shop.lanes("OrderManager.Place")[:3], ["OrderManager", "OrderAccess", "PriceEngine"])
        rows = shop.rows("OrderManager.Place")
        self.assertEqual(arrows(rows)[:4], [("OrderManager", "OrderAccess", "Find"), ("OrderManager", "PriceEngine", "Price"), ("PriceEngine", "OrderAccess", "Touch"),
                                            ("OrderManager", "OrderAccess", "Touch")])
        own = [r["method"] for r in rows if r["kind"] == "own"]
        self.assertEqual(own, ["OrderManager.Finish"])
        self.assertEqual([r["kind"] for r in rows if r["kind"] != "stop"][:5], ["call", "own", "call", "call", "call"])
        event = [r for r in rows if r["kind"] == "event"]
        self.assertEqual([(r["event"], r["to"]) for r in event], [("OrderPlaced", "OrderPlacedHandler")])
        self.assertEqual(arrows(rows)[-1], ("OrderPlacedHandler", "MailAccess", "Send"))
        self.assertEqual(shop.rows("OrderManager.Nothing"), [])
        self.assertIn("The scan found no step", shop.view)

    # 2026-12-25.operation_sequence_diagrams/T-2
    def test_conditions_and_loops(self):
        shop = Shop({"Place": (TASK, "Order order, List<long> ids", """if (order.Total > 0) { await _mail.Send(1); } else { await _mail.Send(2); }
        switch (order.Code) { case "a": await _orders.Touch(3); break; }
        foreach (var id in ids) { await _mail.Send(id); }
        await _orders.Touch(4);"""), "Unsure": (TASK, "Order order", "Later(async () => { await _mail.Send(1); });")})
        when = [r.get("when", "") for r in shop.rows("OrderManager.Place") if r["kind"] == "call"]
        self.assertEqual(when, ["only when order.Total > 0", "only when not (order.Total > 0)", 'only when order.Code is "a"', "", ""])
        loops = [r.get("repeats", "") for r in shop.rows("OrderManager.Place") if r["kind"] == "call"]
        self.assertEqual(loops, ["", "", "", "foreach (var id in ids)", ""])
        text = [r["text"] for r in shop.rows("OrderManager.Place") if r["kind"] == "call"]
        self.assertIn("order.Total > 0", text[0])
        self.assertIn("foreach", text[3])
        self.assertIn("not certain", shop.rows("OrderManager.Unsure")[0]["when"])

    # 2026-12-25.operation_sequence_diagrams/T-3
    def test_stops(self):
        shop = Shop({"Place": ("async Task<string>", "Order order", """if (order.Id == 0) return "none";
        if (order.Total > 9)
        {
            _logger.LogError("too much");
            throw new TooMuchException(order.Id);
        }
        if (order.Total > 5) { _logger.LogInformation("large"); }
        OldOrderException.ThrowIfOld(order.Id);
        await _prices.Price(order);
        if (order.Id == 7) { return "last"; }
        return "done";""")}, proposals={"statements": {}})
        stops = [r for r in shop.rows("OrderManager.Place") if r["kind"] == "stop"]
        self.assertEqual([(r["in"], r["condition"], r["ends"]) for r in stops], [
            ("OrderManager.Place", "order.Id == 0", 'returns "none"'), ("OrderManager.Place", "order.Total > 9", "throws TooMuchException"),
            ("OrderManager.Place", "OldOrderException.ThrowIfOld(order.Id)", "throws OldOrderException"),
            ("PriceEngine.Price", "order.Total < 0", "throws BadOrderException"), ("OrderManager.Place", "order.Id == 7", 'returns "last"')])
        self.assertIn("PriceEngine.Price", stops[3]["text"])  # it stops the called method, and not the operation itself
        rule = next(r["id"] for r in shop.model["rules"] if r["kind"] == "reject" and r["condition"] == "order.Id == 0")
        self.assertTrue(any("reject" in x for x in stops[0]["links"]))
        self.assertIn("no rule", stops[4]["text"])
        self.assertNotIn("no rule", stops[0]["text"])
        self.assertEqual([r.get("when", "") for r in shop.rows("OrderManager.Place") if r["kind"] == "call"], ["", ""])  # the stops are steps already
        said = Shop({"Place": ("async Task<string>", "Order order", 'if (order.Id == 0) return "none";\n        await _orders.Touch(1);\n        return "x";')},
                    proposals={"statements": {rule: "An order must have a number."}}).rows("OrderManager.Place")[0]
        self.assertIn("An order must have a number.", said["text"])
        self.assertIn("order.Id == 0", said["titles"])

    # 2026-12-25.operation_sequence_diagrams/T-4
    def test_problems_and_rules(self):
        result = "async Task<Outcome<Order>>"
        shop = Shop({"Lost": (TASK, "Order order", "await _orders.Save(order);\n        await _mail.Send(1);"),
                     "Kept": (result, "Order order", "var saved = await _orders.Save(order);\n        if (saved.IsFault) return saved.Fault;\n        await _mail.Send(1);\n        return saved;"),
                     "Undone": (TASK, "Order order", "try { await _orders.Touch(1); }\n        catch (IOException e) { await _mail.Send(2); throw; }\n        await _mail.Send(3);")})
        lost = shop.rows("OrderManager.Lost")
        self.assertEqual([r["problem"] for r in lost], [True, False])
        self.assertIn("ignored", lost[0]["text"])
        ids = {r["id"] for r in shop.model["rules"]}
        self.assertIn("failure:OrderManager.Lost->OrderAccess.Save@fault", ids)
        self.assertTrue(any("failure" in x for x in lost[0]["links"]))
        kept = shop.rows("OrderManager.Kept")
        self.assertFalse(any(r["problem"] for r in kept))
        self.assertEqual([r["kind"] for r in kept], ["call", "stop", "call"])
        self.assertNotIn("no rule", kept[1]["text"])  # the rule of the call says what happens with its fault
        undone = shop.rows("OrderManager.Undone")
        self.assertEqual([(r["kind"], r.get("when", "")) for r in undone], [("call", ""), ("caught", ""), ("call", "when IOException occurs"), ("stop", "when IOException occurs"), ("call", "")])
        self.assertEqual(undone[3]["ends"], "throws the exception again")
        targets = anchors(shop.view)
        for op in ("Lost", "Kept", "Undone"):
            for link in [x for r in shop.rows(f"OrderManager.{op}") for x in r["links"] if x.startswith("#")]:
                self.assertIn(urllib.parse.unquote(link[1:]), targets)
        style = re.search(r"--problem:(#\w+)", shop.view)[1]
        self.assertGreater(int(style[1:3], 16), 2 * max(int(style[3:5], 16), int(style[5:7], 16)))  # red
        self.assertNotIn(style, re.findall(r"--k-\w+:(#\w+)", shop.view))

    # 2026-12-25.operation_sequence_diagrams/T-5
    def test_calls_without_a_record(self):
        extra = """
public class OrderDocument
{
    public static async Task<Order> Import(Order order, IOrderAccess access)
    {
        if (order.Id == 0) { return null; }
        await access.Save(order);
        return order;
    }
}
public class OrderBook { public static Task Print(Order order, IOrderAccess access) => access.Touch(1); }
public class OrderCard { public static Task Print(Order order, IOrderAccess access) => access.Touch(2); }
"""
        shop = Shop({"Place": (TASK, "Order order", "await _orders.Value.Touch(order.Id);\n        await OrderDocument.Import(order, _orders.Value);\n        await OrderBook.Print(order, _orders.Value);"),
                     "Print": (TASK, "Order order", "var made = Pick();\n        await made.Print(order, _orders.Value);")},
                    extra=extra, fields="private readonly Lazy<IOrderAccess> _orders;", make="public OrderManager(Lazy<IOrderAccess> orders) { _orders = orders; }")
        rows = shop.rows("OrderManager.Place")
        self.assertEqual([(r["kind"], r.get("method") or r.get("condition")) for r in rows], [("call", "Touch"), ("other", "OrderDocument.Import"), ("stop", "order.Id == 0"),
                                                                                             ("call", "Save"), ("other", "OrderBook.Print"), ("call", "Touch")])
        self.assertEqual(arrows(rows), [("OrderManager", "OrderAccess", "Touch"), ("OrderManager", "OrderAccess", "Save"), ("OrderManager", "OrderAccess", "Touch")])
        components = json.loads(shop.files["components/shop/components.json"])
        # 2026-12-28.calls_through_lazy_have_a_record: a call through `Lazy<T>` has one, a call on a given component has none
        self.assertEqual([c["id"] for c in components["calls"] if c["from"].startswith("OrderManager")], ["call:OrderManager.Place->OrderAccess.Touch"])
        self.assertEqual([s["record"] for s in shop.model["flows"]["OrderManager.Place"]["steps"] if s["kind"] == "call"], [True])
        self.assertEqual([x.split("`")[1] for x in shop.model["needs_attention"] if "no record" in x], ["OrderBook", "OrderDocument"])
        unsure = shop.rows("OrderManager.Print")
        self.assertEqual([r["kind"] for r in unsure], ["other"])
        self.assertIn("cannot tell", unsure[0]["text"])

    # 2026-12-25.operation_sequence_diagrams/T-6
    def test_large_and_circular_operations(self):
        many = "\n".join(f"    private async Task Step{n}() {{ await _mail.Send({n}); await Step{n + 1}(); await Step{n + 1}(); }}" for n in range(20))
        circle = """
public interface IStockEngine { Task Count(); }
public class StockEngine : IStockEngine
{
    private readonly IShelfEngine _shelves;
    public StockEngine(IShelfEngine shelves) { _shelves = shelves; }
    public async Task Count() { await _shelves.Walk(); }
}
public interface IShelfEngine { Task Walk(); }
public class ShelfEngine : IShelfEngine
{
    private readonly IStockEngine _stock;
    public ShelfEngine(IStockEngine stock) { _stock = stock; }
    public async Task Walk() { await _stock.Count(); }
}
"""
        shop = Shop({"Deep": (TASK, "int a", "await Step0();"), "Count": (TASK, "int a", "await _stock.Count();"),
                     "Again": (TASK, "Order order", "await _prices.Price(order);\n        await _prices.Price(order);\n        await _prices.Price(order);")},
                    private=many + "\n    private async Task Step20() { await _mail.Send(20); }", extra=circle,
                    fields=FIELDS + " private readonly IStockEngine _stock;", make=MAKE.replace("ILogger<OrderManager> logger)", "ILogger<OrderManager> logger, IStockEngine stock)"))
        rows = shop.rows("OrderManager.Again")
        self.assertEqual([r.get("method") or r["kind"] for r in rows], ["Price", "stop", "Touch", "Price", "Price"])
        self.assertEqual(["above" in r["text"] for r in rows], [False, False, False, True, True])
        deep = shop.rows("OrderManager.Deep")
        self.assertEqual(sorted({r["method"] for r in deep if r["kind"] == "own"}), sorted(f"OrderManager.Step{n}" for n in range(21)))
        self.assertLess(len(deep), 21 * 4)
        self.assertEqual(arrows(shop.rows("OrderManager.Count")), [("OrderManager", "StockEngine", "Count"), ("StockEngine", "ShelfEngine", "Walk"), ("ShelfEngine", "StockEngine", "Count")])

    # 2026-12-25.operation_sequence_diagrams/T-9
    def test_a_call_in_a_return_comes_before_the_stop(self):
        shop = Shop({"Inline": ("async Task<Order>", "Order order, bool on", "if (!on) return await _orders.Find(order.Id);\n        await _mail.Send(1);\n        return order;"),
                     "Block": ("async Task<Order>", "Order order, bool on", "if (on) { return await _orders.Find(order.Id); }\n        await _mail.Send(1);\n        return order;"),
                     "Thrown": (TASK, "Order order", "if (order.Id == 0) throw new BadOrderException(await _orders.Find(1));\n        await _mail.Send(1);"),
                     "Caught": ("async Task<Order>", "Order order", "try { await _mail.Send(1); return order; }\n        catch (IOException) { return await _orders.Find(2); }")})
        for op in ("Inline", "Block", "Thrown"):
            rows = shop.rows(f"OrderManager.{op}")
            self.assertEqual([r.get("method") or r["kind"] for r in rows], ["Find", "stop", "Send"], op)
        self.assertEqual([r.get("method") or r["kind"] for r in shop.rows("OrderManager.Caught")], ["Send", "caught", "Find", "stop"])

    # 2026-12-25.operation_sequence_diagrams/T-10
    def test_calls_in_other_forms_are_not_lost(self):
        extra = """
public interface INotifyEngine { Task Notify(long id); }
public class LetterEngine : INotifyEngine { public Task Notify(long id) => Task.CompletedTask; }
public class PhoneEngine : INotifyEngine { public Task Notify(long id) => Task.CompletedTask; }
public abstract class ReportBase { public Task Print(IMailAccess mail) => mail.Send(7); }
public interface IReportEngine { Task Make(); Task Print(IMailAccess mail); }
public class ReportEngine : ReportBase, IReportEngine { public Task Make() => Task.CompletedTask; }
public abstract class ManagerBase
{
    protected readonly IMailAccess Mail;
    protected async Task Log(Order order) { if (order.Id == 0) throw new BadOrderException(); await Mail.Send(9); }
}
"""
        shop = Shop({"Either": (TASK, "Order order", "await _notify.Notify(order.Id);"),
                     "Each": (TASK, "IReadOnlyList<long> ids", "await Task.WhenAll(ids.Select(_mail.Send));"),
                     "Maybe": (TASK, "Order order", "await _mail?.Send(order.Id);"),
                     "Mine": (TASK, "Order order", "await this.Check(order);\n        await _orders.Touch(1);"),
                     "Base": (TASK, "Order order", "await Log(order);\n        await _orders.Touch(1);"),
                     "Above": (TASK, "Order order", "await _report.Print(_mail);\n        await _report.Absent(1);"),
                     "Nothing": (TASK, "Order order", "await Task.CompletedTask;")},
                    private="    private async Task Check(Order order) { if (order.Total < 0) throw new BadOrderException(); await _mail.Send(1); }", extra=extra,
                    fields=FIELDS + " private readonly INotifyEngine _notify; private readonly IReportEngine _report;", make=MAKE.replace("logger)", "logger, INotifyEngine notify, IReportEngine report)"), base="ManagerBase, ")
        either = shop.rows("OrderManager.Either")
        self.assertEqual(arrows(either), [("OrderManager", "INotifyEngine", "Notify")])
        self.assertIn("cannot tell which of 2 classes", either[0]["text"])
        each = shop.rows("OrderManager.Each")
        self.assertEqual(arrows(each), [("OrderManager", "MailAccess", "Send")])
        self.assertIn("another method runs it", each[0]["text"])
        maybe = shop.rows("OrderManager.Maybe")
        self.assertEqual((arrows(maybe), maybe[0]["when"]), ([("OrderManager", "MailAccess", "Send")], "only when _mail != null"))
        for op, name in (("Mine", "OrderManager.Check"), ("Base", "ManagerBase.Log")):
            rows = shop.rows(f"OrderManager.{op}")
            self.assertEqual([(r["kind"], r.get("method")) for r in rows], [("own", name), ("stop", None), ("call", "Send"), ("call", "Touch")], op)
        above = [r for r in shop.rows("OrderManager.Above") if r["kind"] == "call"]
        self.assertEqual([r["method"] for r in above], ["Print", "Send", "Absent"])
        self.assertIn("does not find this method", above[2]["text"])
        self.assertNotIn("no component call", shop.view)

    # 2026-12-25.operation_sequence_diagrams/T-11
    def test_a_catch_says_its_filter_and_has_its_own_rules(self):
        shop = Shop({"Narrow": (TASK, "Order order", "try { await _orders.Touch(1); }\n        catch (HttpRequestException e) when (e.StatusCode == HttpStatusCode.NotFound) { }\n        await _mail.Send(1);"),
                     "Two": (TASK, "Order order", "try { await _orders.Touch(1); }\n        catch (TimeoutException) { await _mail.Send(2); }\n        catch (Exception)\n        {\n            await _mail.Send(3);\n            throw new BadOrderException();\n        }")})
        caught = next(r for r in shop.rows("OrderManager.Narrow") if r["kind"] == "caught")
        self.assertIn("e.StatusCode == HttpStatusCode.NotFound", caught["text"])
        two = shop.rows("OrderManager.Two")
        stop = next(r for r in two if r["kind"] == "stop")
        self.assertEqual(stop["links"], [r for r in two if r["kind"] == "caught"][1]["links"])
        self.assertEqual(len(stop["links"]), 1)

    # 2026-12-25.operation_sequence_diagrams/T-12
    def test_the_type_of_the_object_selects_the_class(self):
        extra = """
public class Ledger { public Task Register(IOrderAccess orders) => orders.Touch(1); }
public class Journal { public Task Note(IOrderAccess orders) => orders.Touch(2); }
"""
        shop = Shop({"Outside": (TASK, "IHealthRegistry registry", "await registry.Register(_orders);"),
                     "Inside": (TASK, "Journal journal", "await journal.Note(_orders);"),
                     "Later": (TASK, "Order order", "async Task Undo() { await _mail.Send(1); }\n        await _orders.Touch(1);\n        await Undo();")}, extra=extra)
        outside = shop.rows("OrderManager.Outside")
        self.assertEqual([r["kind"] for r in outside], ["other"])
        self.assertIn("does not find", outside[0]["text"])
        self.assertEqual(arrows(shop.rows("OrderManager.Inside")), [("OrderManager", "Journal", "Note"), ("Journal", "OrderAccess", "Touch")])
        self.assertIn("place in the order", next(r for r in shop.rows("OrderManager.Later") if r.get("method") == "Send")["when"])

    # 2026-12-25.operation_sequence_diagrams/T-14
    def test_the_class_that_runs_selects_the_method(self):
        extra = """
public interface ITaxEngine { Task Reset(long id); }
public abstract class EngineBase
{
    private readonly IOrderAccess _orders;
    public async Task Reset(long id) { await OnReset(id); }
    protected virtual async Task OnReset(long id) { await _orders.Find(id); }
}
public class TaxEngine : EngineBase, ITaxEngine
{
    private readonly IMailAccess _mail;
    protected override async Task OnReset(long id) { await _mail.Send(id); }
}
public abstract class ManagerBase
{
    protected readonly IMailAccess Mail;
    protected async Task Run(long id) { await After(id); await Core(id); }
    protected virtual async Task After(long id) { await Mail.Send(99); }
    protected abstract Task Core(long id);
    protected async Task Keep(Order order, bool now) { await Mail.Send(5); }
    protected Task Plain(long id) => Mail.Send(id);
}
public abstract class DocumentBase { public static Task Import(Order order, IOrderAccess orders) => orders.Save(order); }
public class OrderDocument : DocumentBase { }
"""
        private = """
    protected override async Task After(long id) { await base.After(id); await _orders.Touch(id); }
    protected override async Task Core(long id) { await _orders.Find(id); }
    private async Task Keep(Order order) { await _orders.Save(order); }
    private async Task Load(long id) { await this.Load(id, true); }
    private async Task Load(long id, bool fresh) { await _orders.Touch(id); }"""
        shop = Shop({"Whole": (TASK, "long id", "await Run(id);"), "Other": (TASK, "long id", "await _tax.Reset(id);"),
                     "Overload": (TASK, "Order order", "await Keep(order, true);"), "Again": (TASK, "long id", "await Load(id);"),
                     "Above": (TASK, "Order order", "await OrderDocument.Import(order, _orders);")},
                    extra=extra, private=private, fields=FIELDS + " private readonly ITaxEngine _tax;", make=MAKE.replace("logger)", "logger, ITaxEngine tax)"), base="ManagerBase, ")
        steps = lambda op: [r["method"] for r in shop.rows(f"OrderManager.{op}") if r.get("method")]
        self.assertEqual(steps("Whole"), ["ManagerBase.Run", "OrderManager.After", "ManagerBase.After", "Send", "Touch", "OrderManager.Core", "Find"])
        self.assertEqual(steps("Other"), ["Reset", "TaxEngine.OnReset", "Send"])
        self.assertEqual(steps("Overload"), ["ManagerBase.Keep", "Send"])
        self.assertEqual(steps("Again"), ["OrderManager.Load", "OrderManager.Load", "Touch"])
        self.assertEqual(steps("Above"), ["DocumentBase.Import", "Save"])

    # 2026-12-25.operation_sequence_diagrams/T-15
    def test_an_inherited_call_in_an_expression(self):
        extra = """
public abstract class ManagerBase { protected readonly IMailAccess Mail; protected Task Log(long id) => Mail.Send(id); }
public interface INightManager { Task Whole(long id); }
public class NightManager : ManagerBase, INightManager { public Task Whole(long id) => Log(id); }
"""
        shop = Shop({"Retry": (TASK, "long id", "await _retry.ExecuteAsync(() => Log(id));\n        await _orders.Touch(1);"),
                     "Each": (TASK, "IReadOnlyList<long> ids", "await Task.WhenAll(ids.Select(x => Log(x)));"),
                     "Cached": (TASK, "Task cached", "var x = cached ?? Log(3);"),
                     "Either": (TASK, "long id", "var x = id > 0 ? Log(1) : Task.CompletedTask;"),
                     "Hidden": (TASK, "long id", "async Task<int> Log(long x) { return 1; }\n        object Make() { return null; }\n        await Log(id);\n        Use(Make());\n        await _orders.Touch(1);"),
                     "Names": (TASK, "long id", 'if (id == 0) throw new ArgumentException("bad", nameof(_orders.Find));\n        _logger.LogError("x {M}", nameof(_mail.Send));\n        await _orders.Touch(1);')},
                    private="    private object Make(int n = 1) => _mail.Send(n);", extra=extra, base="ManagerBase, ")
        steps = lambda op: [r["method"] for r in shop.rows(f"OrderManager.{op}") if r.get("method")]
        for op in ("Each", "Cached", "Either"):
            self.assertEqual(steps(op), ["ManagerBase.Log", "Send"], op)
        self.assertEqual([r["method"] for r in shop.rows("NightManager.Whole")], ["ManagerBase.Log", "Send"])
        self.assertEqual(steps("Retry"), ["ManagerBase.Log", "Send", "Touch"])
        self.assertEqual(steps("Hidden"), ["Touch"])
        self.assertEqual(steps("Names"), ["Touch"])

    # 2026-12-25.operation_sequence_diagrams/T-16
    def test_ordinary_forms_of_code(self):
        shop = Shop({name: (TASK, params, body) for name, (params, body, _) in FORMS.items()}, extra=FORMS_TYPES, private=FORMS_PRIVATE, base="ManagerBase, ",
                    fields=FIELDS + " private readonly IStockAccess _stock; private IStockAccess Stock { get; }", make=MAKE.replace("logger)", "logger, IStockAccess stock)"))
        for name, (_, body, methods) in FORMS.items():
            with self.subTest(form=name, code=body):
                self.assertEqual([r["method"] for r in shop.rows(f"OrderManager.{name}") if r.get("method")], methods.split())
        for name in ("Method", "Argument"):
            self.assertIn("another method runs it", shop.rows(f"OrderManager.{name}")[0]["text"])

    # 2026-12-25.operation_sequence_diagrams/T-17
    def test_an_abstract_class_as_a_dependency(self):
        extra = """
public abstract class SmsEngineBase { protected readonly IMailAccess Mail; public virtual Task Notify(long id) => Mail.Send(1); public Task Plain(long id) => Mail.Send(2); }
public class SmsEngine : SmsEngineBase { private readonly IOrderAccess _own; public override Task Notify(long id) => _own.Touch(id); }
public abstract class PushEngineBase { protected readonly IMailAccess Mail; public virtual Task Notify(long id) => Mail.Send(1); public Task Plain(long id) => Mail.Send(2); }
public class PushEngine : PushEngineBase { private readonly IOrderAccess _own; public override Task Notify(long id) => _own.Touch(id); }
public class LoudEngine : PushEngineBase { }
"""
        shop = Shop({"One": (TASK, "long id", "await _sms.Notify(id);"), "Two": (TASK, "long id", "await _push.Notify(id);"), "Same": (TASK, "long id", "await _push.Plain(id);")}, extra=extra,
                    fields=FIELDS + " private readonly SmsEngineBase _sms; private readonly PushEngineBase _push;", make=MAKE.replace("logger)", "logger, SmsEngineBase sms, PushEngineBase push)"))
        steps = lambda op: [r["method"] for r in shop.rows(f"OrderManager.{op}")]
        self.assertEqual(steps("One"), ["Notify", "Touch"])
        self.assertEqual(steps("Two"), ["Notify"])
        self.assertIn("PushEngine can override this method", shop.rows("OrderManager.Two")[0]["text"])
        self.assertEqual(steps("Same"), ["Plain", "Send"])


class WritingTests(unittest.TestCase):
    # 2026-12-25.operation_sequence_diagrams/T-13
    def test_a_configuration_value_with_a_quote(self):
        value = 'ab"cd{12345}-zz'
        shop = Shop({"Keys": (TASK, "Order order", 'if (order.Code == @"ab""cd{12345}-zz") return;\n        if (order.Code == "ab\\"cd{12345}-zz") return;\n        if (order.Code == $@"ab""cd{{12345}}-zz") return;\n        await _mail.Send(1);')},
                    files={"appsettings.json": json.dumps({"Key": value})}, layers=("components", "domain", "behaviour"))
        for name, data in shop.files.items():
            self.assertNotRegex(data.decode("utf-8"), r"cd\{+12345", name)
        self.assertIn(LEFT_OUT, shop.view)
        values = load(ARCH / "config_values.py", "config_values_sd")
        for form in ('ab""cd{12345}-zz', 'ab\\"cd{12345}-zz', "ab&quot;cd{12345}-zz", 'ab""cd{{12345}}-zz'):
            self.assertTrue(values.found(f"x {form} y", {value}), form)
        self.assertFalse(values.found("x abcd12345 y", {value}))

    # 2026-12-25.operation_sequence_diagrams/T-7
    def test_configuration_values_are_left_out(self):
        folder, plain, escaped, lines = "Harbour.Shop.Parts", "sk-live-0123456789abcdef", "C:\\exports\\orders-7f3", "s3cret\n   value-7f3"
        settings = {"Queue": folder, "Key": plain, "Folder": escaped, "Two": lines}
        codes = {"One": f'"{plain}"', "Two": f'@"{escaped}"', "Three": f'@"{lines}"'}
        body = {n: (TASK, "Order order", f"if (order.Code == {x}) {{ await _orders.Touch(1); }}\n        if (order.Code != {x}) return;\n        await _mail.Send(1);") for n, x in codes.items()}
        kinds = """
namespace Shop;
public enum BoxStatus { Open, Closed }
public class Box
{
    public BoxStatus Status { get; private set; }
    public string Name { get; set; } = "%s";
    public void Close() { if (Name == "%s") throw new ArgumentException("x"); Status = BoxStatus.Closed; }
}
""" % (plain, plain)
        shop = Shop(body, files={"appsettings.json": json.dumps(settings), f"{folder}/Box.cs": kinds, f"{folder}/BoxAccess.cs":
                                 "namespace Shop;\npublic interface IBoxAccess { Task Open(long id, string key = \"" + plain + "\"); }\npublic class BoxAccess : IBoxAccess { public Task Open(long id, string key = \"" + plain + "\") => throw new NotImplementedException(); }\n"},
                    layers=("components", "domain", "behaviour"))
        flat = {name: " ".join(data.decode("utf-8").split()) for name, data in shop.files.items()}
        forms = {" ".join(x.split()) for k, v in settings.items() if k != "Queue" for x in (v, json.dumps(v)[1:-1], json.dumps(json.dumps(v)[1:-1])[1:-1])}
        for name, text in flat.items():
            for x in forms:
                self.assertFalse(x in text, f"{name} has the value of {[k for k, v in settings.items() if ' '.join(v.split()) in x or x in ' '.join(v.split())]}")
        for layer in ("components/shop/components.json", "behaviour/shop/behaviour.json", "behaviour/shop/view.html"):
            self.assertIn(LEFT_OUT, flat[layer])
        # a value that is exactly the name of a folder is a public fact of the code: decision 2026-12-28.names_of_the_code_are_no_configuration_value
        self.assertIn(f"{folder}/BoxAccess.cs", flat["components/shop/components.json"])
        for layer in ("components", "behaviour"):
            self.assertRegex(flat[f"{layer}/shop/summary.md"], r"configuration value.{0,80}`configuration_value_left_out`")
        self.assertEqual(len(shop.rows("OrderManager.One")), 3)
        normal = Shop(body, files={"appsettings.json": json.dumps({"Level": "Information", "Key": "another-value-1"})}, layers=("components", "domain", "behaviour"))
        self.assertFalse(any(LEFT_OUT.encode() in data for data in normal.files.values()))
        # the net below it: a value that the person gives as the name of the codebase is not replaced, so nothing is written
        refused = Shop({"Place": (TASK, "Order order", "await _orders.Touch(1);")}, files={"appsettings.json": json.dumps({"Codebase": "shop-7f3-main"})}, layers=("components",), codes=4, codebase="shop-7f3-main")
        self.assertEqual(refused.files, {})
        model = COMMANDS["behaviour"]._modules()[1].unpack(json.loads(normal.files["behaviour/shop/behaviour.json"]))
        with tempfile.TemporaryDirectory() as tmp:
            model["rules"][0]["explanation"] += plain
            with self.assertRaises(COMMANDS["behaviour"].Fail) as stopped:
                COMMANDS["behaviour"].write_layer(tmp, model, {plain})
            self.assertEqual((stopped.exception.code, list(pathlib.Path(tmp).iterdir())), (4, []))

    # 2026-12-25.operation_sequence_diagrams/T-8
    def test_examples_and_line_endings(self):
        view = (SAMPLE / "behaviour" / "harbour_events" / "view.html").read_text(encoding="utf-8")
        model = json.loads((SAMPLE / "behaviour" / "harbour_events" / "behaviour.json").read_text(encoding="utf-8"))
        rows, targets = [], anchors(view)
        for o in model["operations"]:
            found = diagram(view, o["id"])[1]
            self.assertTrue(found or "steps_id" not in o, o["id"])
            rows += found
        for r in rows:
            self.assertFalse([x for x in r["links"] if x.startswith("#") and urllib.parse.unquote(x[1:]) not in targets], r)
        self.assertTrue(any(r["problem"] for r in rows))
        self.assertTrue({"call", "own", "stop", "caught", "event", "other"} <= {r["kind"] for r in rows}, {r["kind"] for r in rows})
        self.assertTrue(any(r.get("when", "").startswith("only when") for r in rows))
        self.assertTrue(any(r.get("repeats") for r in rows))
        self.assertTrue(any("no rule" in r["text"] for r in rows if r["kind"] == "stop"))
        self.assertTrue(any("no record" in x for x in model["needs_attention"]))
        before = json.loads(BEFORE.read_text(encoding="utf-8"))
        now = {r["id"]: [r.get("dsl") or r.get("dsl_gap"), r["explanation"]] for r in model["rules"]}
        self.assertEqual({k: now.get(k) for k in before["rules"]}, before["rules"])
        components = json.loads((SAMPLE / "components" / "harbour_events" / "components.json").read_text(encoding="utf-8"))
        self.assertEqual([x for x in before["calls"] if x not in {c["id"] for c in components["calls"]}], [])
        shop = Shop({"Place": (TASK, "Order order", "await _orders.Touch(1);")}, layers=("components", "domain", "behaviour"))
        self.assertEqual([n for n, data in shop.files.items() if b"\r" in data], [])


if __name__ == "__main__":
    unittest.main()
