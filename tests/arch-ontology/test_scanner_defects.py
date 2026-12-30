"""Regression tests for the records and the STE sentences of the C# layers. One test for each cause.

Who uses the result: an architect or an agent that reads a rule and decides on it. The errors that hurt most: a rule that
the code does not have, a condition that the sentence does not say, and a scan that does not end.

Run: python -I -m unittest discover -s tests/arch-ontology
"""

import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
SCAN = HERE.parents[1] / "skills" / "arch" / "arch-ontology-components" / "scripts" / "scan_csharp.py"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RD = load(HERE / "test_rule_dsl.py", "rule_dsl_helpers")
CS = load(SCAN, "scan_csharp_defects")


def scan_facts(code):
    """The facts of one file, from a process with a time limit: a scan that does not end fails the test."""
    with tempfile.TemporaryDirectory() as tmp:
        (pathlib.Path(tmp) / "A.cs").write_text(code, encoding="utf-8")
        done = subprocess.run([sys.executable, "-I", "-B", str(SCAN), tmp], capture_output=True, timeout=20)
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")
    return json.loads(done.stdout.decode("utf-8", "replace"))


class Defects(unittest.TestCase):
    domain, behaviour, one = RD.PathTests.domain, RD.PathTests.behaviour, RD.PathTests.one

    def none(self, model, part):
        self.assertEqual([r["id"] for r in model["rules"] if part in r["id"]], [])

    def says(self, model, prefix, *parts):
        text = self.one(model, prefix)["explanation"]
        for part in parts:
            self.assertIn(part, text, prefix)
        return text


class TextTests(Defects):
    # O-11, O-13
    def test_quotes_in_an_interpolated_text(self):
        texts = [r'$"{o.Name.Replace("\"", "")}"', r"""$"{o.Name.Trim('"')}" """, r'$"{(o.A ? "\"" : "")}"', r'$"{string.Join("}", o.Tags)} \""', r'$"{{{o.Id}}} \" {o.Name}"',
                 r'$"{o.Day:yyyy-MM-dd} {o.Day:h\"h\"}"', r'$"{(o.A ? $"{o.Name}\"" : "")}"', r'$@"C:\{o.Name}\" ', r'@$"{o.Map["a;b"]} ""x"" "', '"' * 3 + ' a " b ; ' + '"' * 3,
                 '"' * 4 + ' a ' + '"' * 3 + ' ; ' + '"' * 4, '$$' + '"' * 3 + ' {{o.Name}} " { ; ' + '"' * 3, r'"plain \" ;"', '@"a""b;"', r"""'"' + "x" """, r'$"{o.Items.Select(i => { return "}"; })}"']
        for text in texts:
            with self.subTest(text):
                structure = CS.mask(f"var x = {text}; Next(); // {{ \"")[1]
                self.assertRegex(structure, r"^var x = [^;{}]*; Next\(\);\s*$")
        facts = scan_facts('public class A { public string F(Order o) => ' + texts[0] + '; }')
        self.assertEqual([m["name"] for m in facts["types"]["A"]["methods"]], ["F"])
        self.assertEqual([m["name"] for m in scan_facts('public class A { public int F() => 1 }')["types"]["A"]["methods"]], ["F"])

    # O-14
    def test_every_statement_of_an_arrow_method(self):
        model = self.domain("""
    public Task Approve(Order order) => _db.Run(() => { _log.Go(); order.Status = OrderStatus.Approved; });
    public Task Cancel(Order order) => _db.Run(new Work { Name = "x" }, async () => { _log.Go(); if (order.Paid > 0) { order.Paid = 0; } order.Status = OrderStatus.Cancelled; });
    public Task<T> Finish<T>(Order order) where T : class => _db.Run<T>(new Work { Name = "x" }, () => { _log.Go(); order.Status = OrderStatus.Closed; });
    public int After(Order order) => 1;
""")
        for value, name in (("Approved", "Approve"), ("Cancelled", "Cancel"), ("Closed", "Finish")):
            self.one(model, f"transition:Order.Status->{value}@OrderAccess.{name}")
        model = self.behaviour("""
    public Task Both(Order order) => _db.Run(async () => { await _mail.Send(order.Id); if (order.Total > 9) { await _reviews.Flag(order.Id); } });
""")
        self.one(model, "gate:OrderManager.Both->ReviewAccess.Flag")


class BehaviourRecordTests(Defects):
    # O-9
    def test_a_variable_with_the_name_of_a_component(self):
        model = self.behaviour("""
    public async Task Other(Order order, bool a) { var _mail = new Letter(); if (a) { _mail.Send(order.Id); } }
    public async Task Given(Order order, bool a, Letter _mail) { if (a) { _mail.Send(order.Id); } }
    public async Task Each(List<Letter> all, bool a) { if (a) { all.ForEach(_mail => _mail.Send(1)); } }
    public async Task Same(Order order, bool a, IMailAccess _mail) { if (a) { await _mail.Send(order.Id); } }
    public async Task Mine(Order order, bool a) { if (a) { await _mail.Send(order.Id); } }
    public async Task Beside(List<Letter> all, bool a) { var n = all.Select(_mail => _mail.Size).Sum(); if (a) { await _mail.Send(1); } }
    public async Task Regions(bool a)
    {
        #region the mail
        _mail?.Prepare(1);
        #endregion
        if (a) { await _mail.Send(1); }
    }
""")
        for name in ("Other", "Given", "Each"):
            self.none(model, f"OrderManager.{name}")
        for name in ("Same", "Mine", "Beside", "Regions"):
            self.one(model, f"gate:OrderManager.{name}->MailAccess.Send")
        code = """public interface IMail { void Send(); }
public class SvcManager
{
    private readonly IMail _mail;
    public void Other() { var _mail = new Letter(); _mail.Send(); }
    public void Given(Letter _mail) { _mail.Send(); }
    public void This(Letter _mail) { this._mail.Send(); }
    public void Mine() { _mail.Send(); }
}"""
        calls = {m["name"]: len(m["calls"]) for m in scan_facts(code)["types"]["SvcManager"]["methods"]}
        self.assertEqual(calls, {"Other": 0, "Given": 0, "This": 1, "Mine": 1})

    # O-10
    def test_an_exit_that_does_not_leave_the_method(self):
        inner = {"Block": "orders.Select(o => { if (o.Total > 5) return 1; return 2; })", "Old": "orders.Select(delegate (Order o) { if (o.Total > 5) return 1; return 2; })",
                 "Task": "Task.Run(async () => { if (orders == null) return; })", "Throws": "Task.Run(() => { if (orders == null) throw new Exception(); })"}
        code = "".join(f"\n    public async Task {n}(List<Order> orders) {{ var x = {x}; await _mail.Send(1); }}\n" for n, x in inner.items())
        code += """
    public async Task Local(Order order) { int Size(Order o) { if (o.Total > 5) return 1; return 2; } await _mail.Send(Size(order)); }
    public async Task Real(Order order) { if (order == null) return; else if (order.Total > 5) return; await _mail.Send(1); }
    public async Task InBlock(List<Order> orders) { foreach (var o in orders) { if (o.Total > 5) return; await _mail.Send(1); } }
"""
        model = self.behaviour(code)
        for name in (*inner, "Local"):
            self.none(model, f"reject:OrderManager.{name}")
        self.assertEqual(sum("reject:OrderManager.Real" in r["id"] for r in model["rules"]), 2)
        self.one(model, "reject:OrderManager.InBlock")
        # in the lambda or the local function itself, the exit does stop the later calls
        model = self.behaviour("""
    public async Task Run(Order order) { await _db.Run(async () => { if (order.Total <= 0) { throw new OrderException(); } await _mail.Send(1); }); await _audit.Log(1); }
    public void Each(List<Order> orders) { orders.ForEach(o => { if (o.Total > 5) return; _mail.Send(1); }); _audit.Log(1); }
    public async Task Twice(List<Order> orders, bool dry) { await Parallel.ForEachAsync(orders, async (o, c) => { if (dry) return; await _payments.Charge(o.Id, 1); }); if (dry) return; await _mail.Send(1); }
    public async Task Later(Order order) { await _audit.Log(2); _db.Run(() => { if (order.Total <= 0) { throw new OrderException(); } _mail.Send(1); }); _audit.Log(1); }
    public async Task Local(Order order) { async Task Tell(Order o) { if (o.Total > 5) return; await _mail.Send(1); } await Tell(order); await _audit.Log(1); }
""")
        self.says(model, "reject:OrderManager.Run", "throws `OrderException` when `order.Total <= 0` is true. Then the 2 later component calls do not happen.")
        self.says(model, "reject:OrderManager.Later", "throws `OrderException` when `order.Total <= 0` is true. Then it does not call `MailAccess.Send`.")
        self.assertEqual(sorted(r["explanation"] for r in model["rules"] if r["id"].startswith("reject:OrderManager.Twice")),
                         ["A lambda in `OrderManager.Twice` returns early when `dry` is true. Then it does not call `PaymentAccess.Charge`.",
                          "`OrderManager.Twice` returns early when `dry` is true. Then it does not call `MailAccess.Send`."])
        self.says(model, "reject:OrderManager.Each", "A lambda in `OrderManager.Each` returns early when `o.Total > 5` is true. Then it does not call `MailAccess.Send`.")
        self.says(model, "reject:OrderManager.Local", "A local function in `OrderManager.Local` returns early when `o.Total > 5` is true. Then it does not call `MailAccess.Send`.")

    # O-7
    def test_what_a_catch_block_throws(self):
        catches = {"Again": ("(PaymentFailedException)", "throw;", True), "Same": ("(PaymentFailedException ex)", "throw ex;", True),
                   "Other": ("(PaymentFailedException ex)", 'throw new OrderException("x", ex);', False), "Quiet": ("(PaymentFailedException)", "", False)}
        model = self.behaviour("".join(f"\n    public async Task {n}(Order order) {{ try {{ await _payments.Charge(1, 2); }} catch {c} {{ await _orders.Cancel(1); {t} }} }}\n"
                                       f"\n    public async Task {n}Only(Order order) {{ try {{ await _payments.Charge(1, 2); }} catch {c} {{ {t} }} }}\n" for n, (c, t, _) in catches.items()))
        for name, (_, _, again) in catches.items():
            rule = self.one(model, f"sequence:OrderManager.{name}@catch")
            self.assertEqual(rule["rethrows"], again, name)
            self.assertEqual("throws the error again" in rule["explanation"], again, name)
        self.says(model, "sequence:OrderManager.Other@catch", "Then it throws `OrderException`.")
        silent = [x for x in model["needs_attention"] if "Only`" in x and "does not rethrow" in x]
        self.assertEqual([x.split("`")[1] for x in silent], ["OrderManager.QuietOnly"])

    # O-8
    def test_the_earlier_branches_of_a_gate(self):
        model = self.behaviour("""
    public async Task Last(Order order, bool a, bool b) { if (a) { order.Paid = 1; } else if (b) { order.Paid = 2; } else { await _mail.Send(1); } }
    public async Task Middle(Order order, bool a, bool b) { if (a) { order.Paid = 1; } else if (b) { await _mail.Send(1); } }
    public async Task Third(Order order, bool a, bool b, bool c) { if (a) { order.Paid = 1; } else if (b) { order.Paid = 2; } else if (c) { await _mail.Send(1); } }
    public async Task First(Order order, bool a, bool b) { if (a) { await _mail.Send(1); } else if (b) { order.Paid = 2; } }
""")
        self.says(model, "gate:OrderManager.Last->", "only when `!(a)` is true and `b` is false.")
        self.says(model, "gate:OrderManager.Middle->", "only when `b` is true and `a` is false.")
        self.says(model, "gate:OrderManager.Third->", "only when `c` is true and `a` and `b` are false.")
        self.says(model, "gate:OrderManager.First->", "only when `a` is true.")


class DomainRecordTests(Defects):
    # O-1
    def test_the_conditions_before_a_write(self):
        model = self.domain("""
    public void Stops(Order order, bool a) { if (a) return; order.Status = OrderStatus.Approved; }
    public void Leaves(Order order, bool a) { if (a) { order.Paid = 1; return; } order.Status = OrderStatus.Approved; }
    public void Skips(List<Order> orders, bool a) { foreach (Order order in orders) { if (a) continue; order.Status = OrderStatus.Approved; } }
    public void Otherwise(Order order, bool a) { if (a) order.Paid = 1; else order.Status = OrderStatus.Approved; }
    public void Throws(Order order, bool a) { if (a) throw new OrderException(); order.Status = OrderStatus.Approved; }
    public void Beside(Order order, bool a, bool b, bool c) { if (a) { if (b) return; order.Paid = 1; } if (c) { order.Status = OrderStatus.Approved; } }
    public void NextThrows(Order order, bool a, bool b, bool c) { if (a) { if (b) throw new OrderException(); order.Paid = 1; } if (c) { order.Status = OrderStatus.Approved; } }
    public void Free(Order order) { order.Status = OrderStatus.Approved; }
""")
        rule = lambda name: f"transition:Order.Status->Approved@OrderAccess.{name}"
        for name in ("Stops", "Leaves", "Skips"):
            self.assertNotIn("No guard", self.says(model, rule(name), "It does not do this when `a` is true."))
        self.assertNotIn("No guard", self.says(model, rule("Otherwise"), "It does this in an else branch."))
        self.says(model, rule("Throws"), "It throws `OrderException` when `a` is true.")
        for name in ("Beside", "NextThrows"):
            self.assertNotIn("`b`", self.says(model, rule(name), "only when `c` is true."))
        self.says(model, rule("Free"), "No guard checks the current state.")

    # O-2, O-5
    def test_the_writes_of_a_save_hook(self):
        hook = """
public class ShopDbContext : DbContext
{
    public DbSet<Order> Orders { get; set; }
    public override int SaveChanges()
    {
        foreach (var entry in ChangeTracker.Entries<Order>())
        {
            if (entry.Entity.Paid < 0) throw new OrderException();
            if (entry.State == EntityState.Added) { entry.Entity.ModifiedAt = DateTimeOffset.UtcNow; }
        }
        var n = base.SaveChanges();
        foreach (var entry in ChangeTracker.Entries<Order>()) { entry.Entity.IsDeleted = false; }
        return n;
    }
}
public class TwoDbContext : DbContext
{
    public override int SaveChanges()
    {
        if (!Active) return base.SaveChanges();
        foreach (var entry in ChangeTracker.Entries<Order>()) { entry.Entity.ClosedAt = DateTimeOffset.UtcNow; }
        return base.SaveChanges();
    }
}
public class DoneInterceptor : SaveChangesInterceptor
{
    public override int SavedChanges(SaveChangesCompletedEventData eventData, int result)
    {
        foreach (var entry in eventData.Context!.ChangeTracker.Entries<Order>()) { entry.Entity.Paid = 0; }
        return result;
    }
}
"""
        model = self.domain("", context=lambda text: text.replace("public class AppDbContext", hook + "\npublic class AppDbContext"))
        text = self.says(model, "side-effect:Order.ModifiedAt@ShopDbContext", "It throws `OrderException` when `entry.Entity.Paid < 0` is true.", "`entry.State == EntityState.Added` is true.")
        self.assertNotIn("does this when `entry.Entity.Paid < 0`", text)
        self.assertEqual(self.one(model, "side-effect:Order.ModifiedAt@ShopDbContext")["when"], ["entry.State == EntityState.Added"])
        self.none(model, "Order.IsDeleted@ShopDbContext")
        self.none(model, "Order.Paid@DoneInterceptor")
        self.assertEqual(sum("after the save" in x for x in model["needs_attention"]), 2)
        self.one(model, "side-effect:Order.ClosedAt@TwoDbContext")

    # O-3
    def test_an_object_that_is_not_the_entity(self):
        model = self.domain("""
    private readonly OrderView _view;
    private readonly OrderBase _base;
    public object New() => new OrderView { Status = OrderStatus.Approved };
    public void Request(OrderView request) { request.Status = OrderStatus.Approved; }
    public void Library(HttpResponse response) { response.Status = OrderStatus.Approved; }
    public void Local() { var view = new OrderView(); view.Status = OrderStatus.Approved; }
    public void Field() { _view.Status = OrderStatus.Approved; }
    public int Reads(OrderView request) { if (request.Status == OrderStatus.Draft) return 1; return 2; }
    public void Entity(Order order) { order.Status = OrderStatus.Approved; }
    public void Unknown(long id) { var o = Find(id); o.Status = OrderStatus.Approved; }
    public void Base(OrderBase order) { order.Status = OrderStatus.Approved; }
    public void Generic<TOrder>(TOrder order) { order.Status = OrderStatus.Approved; }
    public void Derived(RushOrder order) { order.Status = OrderStatus.Approved; }
    public void Tested(object x) { if (x is RushOrder order) { order.Status = OrderStatus.Approved; } }
    public void Alias(OrderEntity order) { order.Status = OrderStatus.Approved; }
    public void Maybe(List<Order>? orders) { if (orders == null) return; foreach (var order in orders) { order.Status = OrderStatus.Approved; } }
    public void Queued(Queue<Order> orders) { foreach (var order in orders) { order.Status = OrderStatus.Approved; } }
    public void Paged(PagedResult<Order> orders) { foreach (var order in orders) { order.Status = OrderStatus.Approved; } }
    public void Own(OrderList orders) { foreach (var order in orders) { order.Status = OrderStatus.Approved; } }
    public async Task Waits(Task<Order> t) { var order = await t; order.Status = OrderStatus.Approved; }
    public void Reply(ApiResponse<OrderRequest> response) { response.Status = OrderStatus.Approved; }
    public ApiResponse<OrderRequest> Get() => null;
    public void Got() { var response = Get(); response.Status = OrderStatus.Approved; }
    public int Faulted(Task<Order> task) { if (task.Status == TaskStatus.Faulted) return 1; return 2; }
    public void Fixed(ImmutableList<OrderView> views) { foreach (var view in views) { view.Status = OrderStatus.Approved; } }
    public void ViewAlias(ViewModel view) { view.Status = OrderStatus.Approved; }
    public void SameName(Pay.Command command) { command.Status = OrderStatus.Approved; }
    public void Views(List<OrderView>? views) { foreach (var view in views) { view.Status = OrderStatus.Approved; } }
""", context=lambda text: "global using OrderEntity = Domain.Data.Order;\nglobal using ViewModel = Domain.Data.OrderView;\nusing Row = Domain.Data.Order;\nusing Line = Domain.Data.OrderView;\n" + text + """
public class RushOrder : Order { }
public class AliasAccess { public void Own(Row row) { row.Status = OrderStatus.Approved; } public void Other(Line line) { line.Status = OrderStatus.Approved; } }
public class OrderRequest { public long Id { get; set; } }
public class ApiResponse<T> { public OrderStatus Status { get; set; } public T Body { get; set; } }
public static class Pay { public class Command { public OrderStatus Status { get; set; } } }
public static class Stop { public class Command { public long Id { get; set; } } }
public class PagedResult<T> : List<T> { public int Page { get; set; } }
public class OrderList : List<Order> { }
public class OrderBase { public OrderStatus Status { get; set; } }
public class OrderView { public OrderStatus Status { get; set; } public void Approve() { this.Status = OrderStatus.Approved; } }
""")
        for name in ("New", "Request", "Library", "Local", "Field", "Reads", "Views", "Reply", "Got", "Faulted", "Fixed", "ViewAlias", "SameName"):
            self.none(model, f"@OrderAccess.{name}")
        self.none(model, "@OrderView.Approve")
        self.none(model, "@AliasAccess.Other")
        self.one(model, "transition:Order.Status->Approved@AliasAccess.Own")
        for name in ("Entity", "Unknown", "Generic", "Derived", "Tested", "Alias", "Maybe", "Queued", "Paged", "Own", "Waits"):
            self.one(model, f"transition:Order.Status->Approved@OrderAccess.{name}")
        self.none(model, "@OrderAccess.Base")  # here the entity does not have this base class

    # O-4
    def test_the_configuration_of_an_owned_type(self):
        change = """modelBuilder.Entity<Order>().OwnsOne(o => o.Address, a => { a.Property(x => x.Total).HasDefaultValue(3m); });
        modelBuilder.Entity<Order>().Property(o => o.Paid).HasDefaultValue(4m);
        modelBuilder.Entity<Order>().ToTable("""
        model = self.domain("", context=lambda text: text.replace("modelBuilder.Entity<Order>().ToTable(", change, 1))
        self.none(model, "side-effect:Order.Total@")
        self.assertTrue([x for x in model["needs_attention"] if "`Order`" in x and "another type" in x and "AppDbContext.cs" in x])
        self.one(model, "side-effect:Order.Paid@default")

    # O-6
    def test_the_state_changes_before_an_event(self):
        model = self.domain("""
    public void Either(Order order, bool a)
    {
        if (a) { order.Status = OrderStatus.Approved; _mediator.Publish(new Yes(1)); }
        else { order.Status = OrderStatus.Cancelled; _mediator.Publish(new No(1)); }
    }
    public void Early(Order order, bool a) { if (a) { order.Status = OrderStatus.Approved; return; } order.Status = OrderStatus.Cancelled; _mediator.Publish(new Left(1)); }
    public void Late(Order order) { order.Status = OrderStatus.Approved; _mediator.Publish(new Sent(1)); order.Status = OrderStatus.Closed; }
    public void Twice(Order order) { order.Status = OrderStatus.Approved; order.Status = OrderStatus.Closed; _mediator.Publish(new Last(1)); }
    public void Maybe(Order order, bool a) { order.Status = OrderStatus.Approved; if (a) { order.Status = OrderStatus.Closed; } _mediator.Publish(new Any(1)); }
    public void New() { _db.Orders.Add(new Order { Status = OrderStatus.Approved }); _db.Orders.Add(new Order { Status = OrderStatus.Closed }); _mediator.Publish(new Both(1)); }
    public void Kind(Order order, int k)
    {
        switch (k) { case 1: order.Status = OrderStatus.Approved; _mediator.Publish(new One(1)); break; case 2: order.Status = OrderStatus.Closed; _mediator.Publish(new Two(1)); break; }
    }
""")
        found = sorted(r["id"].split("->")[1] for r in model["rules"] if r["kind"] == "reaction" and "OrderSubmitted" not in r["id"])
        self.assertEqual(found, sorted(["Approved=>Yes", "Cancelled=>No", "Cancelled=>Left", "Approved=>Sent", "Closed=>Last", "Approved=>Any", "Closed=>Any", "Approved=>One", "Closed=>Two", "Approved=>Both", "Closed=>Both"]))



class EnumTests(unittest.TestCase):
    def test_each_member_of_an_enum_is_there(self):
        facts = scan_facts("""namespace A;
#pragma warning disable CA1008
public enum Kind
#pragma warning restore CA1008 // with a {
{
    None,
    [Old("x, ]")] Web = 1 << 1,
#if NEW
    Phone = Web | (4 << 1),
#endif
    Desk = 'd',
    Last
}
public class After { public void Go() { } }
""")
        self.assertEqual([(m["name"], m["value"]) for m in facts["types"]["A.Kind"]["members"]],
                         [("None", None), ("Web", "1 << 1"), ("Phone", "Web | (4 << 1)"), ("Desk", "'d'"), ("Last", None)])
        self.assertEqual(facts["types"]["A.Kind"]["line"], 3)
        self.assertIn("A.After", facts["types"])


if __name__ == "__main__":
    unittest.main()
