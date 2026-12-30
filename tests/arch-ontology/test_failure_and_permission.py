"""Tests for the failure and permission rules of arch-ontology-components-behaviour.

Run: python -I -m unittest discover -s tests/arch-ontology -p "test_failure_and_permission.py"

Each test writes a small invented codebase and runs the commands of the skills on it.
"""

import contextlib
import importlib.util
import io
import json
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
ARCH = ROOT / "skills" / "arch"
FIXTURE = pathlib.Path(__file__).resolve().parent / "fixtures" / "failure-permission"
SAMPLE = ROOT / "examples" / "components-behaviour-ontology" / "ontology" / "behaviour" / "harbour_events"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


inspect_components = load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_fp")
inspect_behaviour = load(ARCH / "arch-ontology-components-behaviour" / "scripts" / "inspect_behaviour.py", "inspect_behaviour_fp")

SHARED = """
namespace Shop;
public record Order(long Id, decimal Total);
public record Fault(string Code);
public record Outcome<T>(T? Value, Fault? Fault) { public bool IsFault => Fault is not null; }

public interface IOrderAccess
{
    Task<Outcome<Order>> Save(Order order);
    Task<Outcome<Order>> Find(long id);
    Task<LibraryResult<Order>> Load(long id);
    Task Touch(long id);
}
public class OrderAccess : IOrderAccess
{
    public Task<Outcome<Order>> Save(Order order) => throw new NotImplementedException();
    public Task<Outcome<Order>> Find(long id) => throw new NotImplementedException();
    public Task<LibraryResult<Order>> Load(long id) => throw new NotImplementedException();
    public Task Touch(long id) => throw new NotImplementedException();
}
"""
CLASS = """
namespace Shop;
public class OrderManager : IOrderManager
{
    private readonly IOrderAccess _orders;
    private readonly ILogger<OrderManager> _logger;
    private Outcome<Order>? _last;
    public OrderManager(IOrderAccess orders, ILogger<OrderManager> logger) { _orders = orders; _logger = logger; }
%s
}
"""


class Run:
    """The behaviour layer of a codebase with an OrderManager that has these methods."""

    def __init__(self, methods, contract=None, before_class="", before_contract="", on_method=None, shared=SHARED, extra=""):
        """`methods` has name → (return type, parameters, body); `contract` and `on_method` have name → its attributes; `extra` is more source."""
        body = "\n".join(f"    {(on_method or {}).get(n, '')}\n    public {r} {n}({p})\n    {b}" for n, (r, p, b) in methods.items())
        members = "\n".join(f"    {(contract or {}).get(n, '')}\n    {r.replace('async ', '')} {n}({p});" for n, (r, p, _) in methods.items())
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            source = root / "src"
            source.mkdir()
            (source / "Shared.cs").write_text(shared + extra, encoding="utf-8")
            (source / "OrderManager.cs").write_text((CLASS % body).replace("public class", f"{before_class}\npublic class"), encoding="utf-8")
            (source / "IOrderManager.cs").write_text(f"namespace Shop;\n{before_contract}\npublic interface IOrderManager\n{{\n{members}\n}}\n", encoding="utf-8")
            self.contract = (source / "IOrderManager.cs").read_text(encoding="utf-8").splitlines()
            self.source = (source / "OrderManager.cs").read_text(encoding="utf-8").splitlines()
            args = [str(source), "--name", "shop", "--root", str(root)]
            for step in (inspect_components, inspect_behaviour):
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = step.main(args)
                assert code == 0, err.getvalue()
            self.printed = out.getvalue()
            onto = root / ".speccen" / "architecture" / "ontology"
            self.index = (onto / "index.md").read_text(encoding="utf-8")
            self.files = {p.relative_to(onto / "behaviour" / "shop").as_posix(): p.read_text(encoding="utf-8")
                          for p in (onto / "behaviour" / "shop").rglob("*") if p.is_file()}
        self.model = inspect_behaviour._modules()[1].unpack(json.loads(self.files["behaviour.json"]))

    def rules(self, kind, start=""):
        return [r for r in self.model["rules"] if r["kind"] == kind and r["id"].split(":", 1)[1].startswith(start)]

    def attention(self, *words):
        return [n for n in self.model["needs_attention"] if all(w in n for w in words)]

    def line(self, text, lines=None):
        return next(n for n, x in enumerate(lines or self.source, 1) if text in x)


def method(body, returns="async Task", params="Order order"):
    return returns, params, "{ " + body + " }" if not body.startswith("=>") else body


class FailureTests(unittest.TestCase):
    # 2026-12-25.behaviour_failure_and_permission_rules/T-1
    def test_ignored_fault(self):
        run = Run({"Place": method("await _orders.Save(order);"), "Drop": method("_ = await _orders.Save(order).ConfigureAwait(false);"),
                   "Touch": method("await _orders.Touch(order.Id);")})
        found = run.rules("failure", "OrderManager.Place")
        self.assertEqual(len(found), 1)
        r = found[0]
        self.assertEqual((r["id"], r["does"], r["provenance"]), ("failure:OrderManager.Place->OrderAccess.Save@fault", "ignore", "declared"))
        self.assertEqual(r["dsl"], "on OrderManager.Place\ncall OrderAccess.Save\n  on fault:\n    ignore")
        self.assertEqual(len(run.attention("OrderManager.Place", "OrderAccess.Save", f"OrderManager.cs:{run.line('{ await _orders.Save')}", "does not look")), 1)
        self.assertEqual([r["does"] for r in run.rules("failure", "OrderManager.Drop")], ["ignore"])
        self.assertEqual(run.rules("failure", "OrderManager.Touch") + run.attention("OrderAccess.Touch"), [])

    # 2026-12-25.behaviour_failure_and_permission_rules/T-2
    def test_returned_and_translated_fault(self):
        result = "async Task<Outcome<Order>>"
        run = Run({
            "Checked": method("var saved = await _orders.Save(order); if (saved.IsFault) return saved.Fault; return saved;", result),
            "Direct": method("return await _orders.Save(order);", result),
            "Other": method("var saved = await _orders.Save(order); if (saved.IsFault) { _logger.LogError(\"x\"); return OrderFault.Closed; } return saved;", result),
            "Thrown": method("var saved = await _orders.Save(order); if (saved.IsFault) throw new OrderClosedException(); await _orders.Touch(1);"),
            "Library": method("var found = await _orders.Load(order.Id); if (found.IsFailed) return found; return found;", "async Task<LibraryResult<Order>>"),
        })
        found = {r["id"].split(":")[1].split("->")[0].split(".")[1]: r for r in run.rules("failure")}
        self.assertEqual({k: (r["does"], r.get("to")) for k, r in found.items()}, {
            "Checked": ("return", None), "Direct": ("return", None), "Other": ("translate", "OrderFault.Closed"),
            "Thrown": ("translate", "OrderClosedException"), "Library": ("return", None)})
        self.assertIn("on fault:\n    return fault", found["Checked"]["dsl"])
        self.assertIn("on fault:\n    return OrderFault.Closed", found["Other"]["dsl"])
        self.assertIn("on fault:\n    throw OrderClosedException", found["Thrown"]["dsl"])
        self.assertIn("throws `OrderClosedException`", found["Thrown"]["explanation"])
        self.assertEqual(found["Library"]["provenance"], "inferred")  # only its use shows that this type holds a fault

    # 2026-12-25.behaviour_failure_and_permission_rules/T-3
    def test_handled_exceptions(self):
        guarded = "try { await _orders.Touch(order.Id); } catch (IOException e) { %s }"
        run = Run({name: method(guarded % body) for name, body in {
            "Empty": "", "Again": "_logger.LogError(e, \"x\"); throw;", "Changed": "throw new OrderClosedException();",
            "Busy": "_last = null;", "Undo": "await _orders.Touch(0); throw;"}.items()})
        does = {r["id"].split(":")[1].split("->")[0].split(".")[1]: (r["does"], r.get("to"), r["types"]) for r in run.rules("failure")}
        self.assertEqual(does, {"Empty": ("ignore", None, ["IOException"]), "Again": ("return", None, ["IOException"]),
                                "Changed": ("translate", "OrderClosedException", ["IOException"])})
        self.assertEqual(len(run.rules("sequence", "OrderManager.Undo")), 1)

    # 2026-12-25.behaviour_failure_and_permission_rules/T-6
    def test_uncertain_use_of_a_result(self):
        result = "async Task<Outcome<Order>>"
        uses = {
            "Stored": method("_last = await _orders.Save(order);"),
            "Compound": method("var r = await _orders.Save(order); if (r.IsFault && order.Total > 1) return r; return r;", result),
            "Passed": method("var r = await _orders.Save(order); Show(r);"),
            "Nested": method("var r = await _orders.Save(order); if (order.Total > 1) { if (r.IsFault) return r; } return r;", result),
            "Skipped": method("var r = await _orders.Save(order); if (order.Total > 1) return r; if (r.IsFault) return r; return r;", result),
        }
        run = Run(uses)
        self.assertEqual([r["id"] for r in run.rules("failure")], [])
        self.assertEqual(run.attention("does not look"), [])
        for name in uses:
            self.assertEqual(len(run.attention(f"OrderManager.{name}`", "cannot tell")), 1, name)

    # 2026-12-25.behaviour_failure_and_permission_rules/T-7
    def test_calls_with_this(self):
        body = ("if (order.Total > 100) { await _orders.Touch(order.Id); } var found = await _orders.Find(order.Id); if (found.IsFault) return found.Fault; "
                "var id = await _orders.Load(1); await _orders.Save(id); "
                "try { await _orders.Touch(2); } catch (IOException) { await _orders.Touch(3); throw; } return found;")
        plain, this = (Run({"Place": method(b, "async Task<Outcome<Order>>")}) for b in (body, body.replace("_orders.", "this._orders.")))
        texts = lambda run: {r["id"]: r.get("dsl") or r["dsl_gap"] for r in run.model["rules"]}
        self.assertTrue({"gate", "reject", "derive", "failure", "sequence"} <= {r["kind"] for r in plain.model["rules"]})
        self.assertEqual(texts(this), texts(plain))


    # 2026-12-25.behaviour_failure_and_permission_rules/T-10
    def test_overloads_with_different_results(self):
        def overloads(*members):
            """The access component with these members in place of `Save`, in this order."""
            return SHARED.replace("    Task<Outcome<Order>> Save(Order order);\n", "".join(f"    {m};\n" for m in members)).replace(
                "    public Task<Outcome<Order>> Save(Order order) =>", "".join(f"    public {m} => throw new NotImplementedException();\n" for m in members[1:]) + f"    public {members[0]} =>")
        checked, quick, by_id = "Task<Outcome<Order>> Save(Order order)", "Task Save(Order order, bool quick)", "Task Save(long id)"
        waits = "Task<Outcome<Order>> Save(Order order, CancellationToken token = default)"
        rule = [("failure:OrderManager.Place->OrderAccess.Save@fault", "ignore")]
        # the overloads, the call, its rules, and the words of its one line
        cases = [((checked, quick), "_orders.Save(order, true)", [], None), ((quick, checked), "_orders.Save(order, true)", [], None),
                 ((checked, quick), "_orders.Save(order)", rule, "does not look"), ((quick, checked), "_orders.Save(order)", rule, "does not look"),
                 ((by_id, waits), "_orders.Save(order, token)", rule, "does not look"),
                 ((by_id, waits), "_orders.Save(order)", [], "cannot tell"), ((checked, by_id), "_orders.Save(order.Id)", [], "cannot tell")]
        for members, call, rules, words in cases:
            with self.subTest(members=members, call=call):
                run = Run({"Place": method(f"await {call};", params="Order order, CancellationToken token")}, shared=overloads(*members))
                self.assertEqual([(r["id"], r["does"]) for r in run.rules("failure")], rules)
                lines = run.attention("OrderManager.Place", "OrderAccess.Save")
                self.assertEqual([words in n for n in lines], [True] if words else [], lines)


class PermissionTests(unittest.TestCase):
    # 2026-12-25.behaviour_failure_and_permission_rules/T-4
    def test_authorization_attributes(self):
        task = method("await _orders.Touch(1);", params="")
        run = Run({n: task for n in ("Read", "Edit", "Audit", "Look")}, before_class='[Authorize]', contract={
            "Edit": '[Authorize(Roles = "Clerk,Admin")]', "Audit": '[Authorize(Policy = "Finance")]', "Look": "[AllowAnonymous]"})
        texts = {op: sorted(r.get("dsl") or "gap " + r["dsl_gap"] for r in run.rules("permission", f"OrderManager.{op}")) for op in ("Read", "Edit", "Audit", "Look")}
        signed_in = "on OrderManager.%s\nrequire user.IsAuthenticated else NotAuthorized"
        self.assertEqual(texts["Read"], [signed_in % "Read"])
        self.assertEqual(texts["Edit"], [signed_in % "Edit", 'on OrderManager.Edit\nrequire user.Role == "Clerk" || user.Role == "Admin" else NotAuthorized'])
        self.assertEqual(texts["Audit"][1], signed_in % "Audit")
        self.assertIn('Policy = "Finance"', texts["Audit"][0])
        self.assertEqual(texts["Look"], ["allow Anyone -> OrderManager.Look"])
        for where in ({"before_contract": "[Authorize]"}, {"contract": {"Read": "[Authorize]"}}, {"on_method": {"Read": "[Authorize]"}}):
            self.assertEqual([r.get("dsl") for r in Run({"Read": task}, **where).rules("permission")], [signed_in % "Read"], where)

    # 2026-12-25.behaviour_failure_and_permission_rules/T-5
    def test_missing_authorization(self):
        methods = {n: method("await _orders.Touch(1);", params="") for n in ("Read", "Edit", "Cancel")}
        run = Run(methods, contract={"Read": "[Authorize]", "Edit": "[Authorize]"})
        found = run.attention("no authorization")
        self.assertEqual(len(found), 1)
        for word in ("`OrderManager.Cancel`", f"IOrderManager.cs:{run.line('Cancel(', run.contract)}", "`IOrderManager`", "2 of 3"):
            self.assertIn(word, found[0])
        self.assertEqual(Run(methods).attention("no authorization"), [])
        self.assertEqual(Run(methods, contract={"Read": "[Authorize]", "Edit": "[Authorize]", "Cancel": "[AllowAnonymous]"}).attention("no authorization"), [])


    # 2026-12-25.behaviour_failure_and_permission_rules/T-11
    def test_missing_authorization_with_two_implementations(self):
        methods = {n: method("await _orders.Touch(1);", params="") for n in ("Read", "Edit", "Cancel")}
        second = ("\npublic class ArchiveManager : IOrderManager\n{\n    private readonly IOrderAccess _orders;\n    public ArchiveManager(IOrderAccess orders) { _orders = orders; }\n"
                  + "".join(f"    public async Task {n}() {{ await _orders.Touch(2); }}\n" for n in methods) + "}\n")
        some = {"Read": "[Authorize]", "Edit": "[Authorize]"}
        cases = [({"contract": some, "on_method": {"Cancel": "[Authorize]"}}, ["ArchiveManager.Cancel"]),
                 ({"contract": some}, ["ArchiveManager.Cancel", "OrderManager.Cancel"]),
                 ({"before_class": "[Authorize]"}, ["ArchiveManager.Cancel", "ArchiveManager.Edit", "ArchiveManager.Read"]), ({}, [])]
        for where, names in cases:
            with self.subTest(where=where):
                found = Run(methods, extra=second, **where).attention("no authorization")
                self.assertEqual(sorted(n.split("`")[1] for n in found), names)
                for n in found:
                    self.assertIn("0 of 3" if "before_class" in where else "2 of 3", n)


class OlderDefectTests(unittest.TestCase):
    """Two defects that are older than these rules, and that hid cases of them."""

    def test_an_attribute_on_the_line_of_its_method(self):
        def run(gap, attribute="[Authorize]"):
            shared = SHARED.replace("    Task<Outcome<Order>> Save(Order order);", f"    [OperationContract]{gap}Task<Outcome<Order>> Save(Order order);")
            members = "\n".join(f"    {a}{gap}public async Task {n}(Order order) {{ {b} }}" for a, n, b in (
                (attribute, "Read", "await _orders.Touch(1);"), (attribute, "Edit", "await _orders.Save(order);"), ("", "Cancel", "await _orders.Touch(2);")))
            return Run({}, shared=shared, extra="\npublic class StockManager : IOrderManager\n{\n    private readonly IOrderAccess _orders;\n"
                       f"    [ActivatorUtilitiesConstructor]{gap}public StockManager(IOrderAccess orders) {{ _orders = orders; }}\n{members}\n}}\n").model
        for attribute in ("[Authorize]", "[Obsolete] [Authorize]", "[Obsolete, Authorize]", '[Tags(new[] { "a" })][Authorize]', "#region Work\n[Authorize]"):
            with self.subTest(attribute=attribute):
                one, own = run(" ", attribute), run("\n    ", attribute)
                self.assertEqual([r["id"] for r in one["rules"]], ["failure:StockManager.Edit->OrderAccess.Save@fault",
                                                                  "permission:StockManager.Edit#64dc0941", "permission:StockManager.Read#64dc0941"])
                self.assertEqual([(r["id"], r["dsl"]) for r in one["rules"]], [(r["id"], r["dsl"]) for r in own["rules"]])
                self.assertEqual(len([n for n in one["needs_attention"] if "`StockManager.Cancel`" in n and "2 of 3" in n]), 1, one["needs_attention"])
                self.assertEqual(len(one["needs_attention"]), len(own["needs_attention"]))

    def test_each_overload_of_a_caller_is_read(self):
        first = "    public async Task Place(Order order) { if (order.Total > 10) { throw new ArgumentException(); }\n await _orders.Save(order); }"
        second = "    public async Task Place(long id) { if (id > 10) { throw new ArgumentException(); }\n await _orders.Touch(id); }"
        third = "    public async Task<Outcome<Order>> Place(Order order, bool quick) { return await _orders.Save(order); }"

        def run(*overloads):
            return Run({}, extra="\npublic class StockManager : IOrderManager\n{\n    private readonly IOrderAccess _orders;\n"
                       "    public StockManager(IOrderAccess orders) { _orders = orders; }\n" + "\n".join(overloads) + "\n}\n").model
        for order in ((first, second), (second, first)):
            with self.subTest(first=order[0]):
                model = run(*order)
                self.assertEqual(sorted((r["kind"], r.get("condition") or r["does"]) for r in model["rules"]),
                                 [("failure", "ignore"), ("reject", "id > 10"), ("reject", "order.Total > 10")])
                self.assertEqual(len([n for n in model["needs_attention"] if "does not look at the result of `OrderAccess.Save`" in n]), 1)
                operation = next(o for o in model["operations"] if o["id"] == "StockManager.Place")
                self.assertEqual([x.get("to") or x["condition"] for x in operation["steps"]],
                                 [x for o in order for x in (("order.Total > 10", "OrderAccess.Save") if o is first else ("id > 10", "OrderAccess.Touch"))])
                self.assertEqual([o["id"] for o in model["operations"]].count("StockManager.Place"), 1)
        # two overloads that treat a fault in another way have a rule each
        self.assertEqual(sorted((r["does"], r["id"].count("#")) for r in run(first, third)["rules"] if r["kind"] == "failure"), [("ignore", 1), ("return", 1)])


class OutputTests(unittest.TestCase):
    # 2026-12-25.behaviour_failure_and_permission_rules/T-8
    def test_pages_show_both_kinds(self):
        run = Run({"Place": method("await _orders.Save(order);")}, contract={"Place": "[Authorize]"})
        self.assertEqual((run.model["counts"].get("failure"), run.model["counts"].get("permission")), (1, 1))
        self.assertIn("1 failures, 1 permissions", run.printed)
        summary, page, view = run.files["summary.md"], run.files["operations/OrderManager.Place.md"], run.files["view.html"]
        for title in ("## Failures", "## Permissions"):
            self.assertIn(title, summary)
        for r in run.rules("failure") + run.rules("permission"):
            self.assertIn(r["id"], page)
            self.assertIn(r["dsl"], page)
            self.assertIn(f"mark k-{r['kind']}", view)
            self.assertIn(f"--k-{r['kind']}:", view)
        self.assertIn("| Failures | Permissions |", run.index)

    # 2026-12-25.behaviour_failure_and_permission_rules/T-9
    def test_sample_has_each_case_and_keeps_the_earlier_rules(self):
        model = json.loads((SAMPLE / "behaviour.json").read_text(encoding="utf-8"))
        now = {r["id"]: r.get("dsl") or r.get("dsl_gap") for r in model["rules"]}
        before = json.loads((FIXTURE / "sample-before.json").read_text(encoding="utf-8"))
        self.assertEqual({k: now.get(k) for k in before}, before)
        failures = {(r["on"], r["does"]) for r in model["rules"] if r["kind"] == "failure"}
        self.assertLessEqual({("fault", "ignore"), ("fault", "return"), ("fault", "translate"), ("exception", "ignore")}, failures)
        permissions = [r for r in model["rules"] if r["kind"] == "permission"]
        self.assertTrue([r for r in permissions if r.get("condition")])
        self.assertTrue([r for r in permissions if r.get("anonymous")])
        self.assertTrue([n for n in model["needs_attention"] if "no authorization" in n])


if __name__ == "__main__":
    unittest.main()
