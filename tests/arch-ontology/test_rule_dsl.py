"""Tests for the rule DSL: the five new kinds, the checker, the writer, and the texts in both rule layers.

Run: python -I -m unittest discover -s tests/arch-ontology
"""

import copy
import html
import importlib.util
import json
import pathlib
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCH = ROOT / "skills" / "arch"
VERDICTS = HERE / "fixtures" / "rule-dsl" / "cel_verdicts.jsonl"
EXAMPLES = ROOT / "examples"
BUNDLE = "2026-12-24.rule_dsl_column"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DSL = load(ARCH / "rule_dsl.py", "rule_dsl_t")
TEXT = load(ARCH / "rule_dsl_text.py", "rule_dsl_text_t")
RM = load(ARCH / "rule_model.py", "rule_model_for_dsl_t")
TD = load(HERE / "test_domain_ontology.py", "test_domain_for_dsl")
TB = load(HERE / "test_behaviour_ontology.py", "test_behaviour_for_dsl")
NEW_KINDS = ("failure", "transaction", "permission", "limit", "correction")


def new_rules():
    """Every form of the five new kinds, by a short name."""
    code = [{"source": "code", "file": "A.cs", "line": 1, "text": "x", "provenance": "declared"}]

    def r(kind, subject, where=None, text=None, **facts):
        return dict(RM.make_rule(kind, subject, where=where, text=text, enforced_at=code), **facts)
    return {
        "returned": r("failure", "OrderManager.Place->StockAccess.Reserve", "fault", call="StockAccess.Reserve", on="fault", types=[], does="return"),
        "ignored": r("failure", "OrderManager.Place->MailAccess.Send", "exception", "SmtpException", call="MailAccess.Send",
                     on="exception", types=["SmtpException"], does="ignore"),
        "translated": r("failure", "OrderManager.Place->PaymentAccess.Charge", "exception", "TimeoutException", call="PaymentAccess.Charge",
                        on="exception", types=["TimeoutException"], does="translate", to="PaymentFailedException"),
        "retried": r("failure", "OrderManager.Place->StockAccess.Check", "exception", "TimeoutException", call="StockAccess.Check",
                     on="exception", types=["TimeoutException"], does="retry", times=3, wait="2s", step="1s"),
        "atomic": r("transaction", "OrderManager.Place", text="OrderAccess.Create, StockAccess.Reserve",
                    atomic=True, calls=["OrderAccess.Create", "StockAccess.Reserve"]),
        "not atomic": r("transaction", "OrderManager.Close", text="OrderAccess.Close, LedgerAccess.Post",
                        atomic=False, calls=["OrderAccess.Close", "LedgerAccess.Post"]),
        "caller": r("permission", "OrderManager.Approve", text='user.Role == "manager"', operation="OrderManager.Approve",
                    condition='user.Role == "manager"', outcome="Forbidden"),
        "layer": r("permission", "Manager->Engine", source="Manager", target="Engine", allowed=True),
        "layer denied": r("permission", "Engine->Manager", source="Engine", target="Manager", allowed=False),
        "limit": r("limit", "Order.Discount", "PricingEngine.Quote", "discount <= 40", operation="PricingEngine.Quote",
                   condition="discount <= 40", when="customer.Tier > 1", unknown="skip"),
        "correction": r("correction", "Order.Quantity", "PricingEngine.Quote", "quantity < 1", operation="PricingEngine.Quote",
                        when="quantity < 1", property="Order.Quantity", value="1"),
    }


def texts(model):
    return {r["id"]: r.get("dsl") for r in model["rules"]}


def one_of_two(test, model):
    """Exactly one of the two keys on each rule, and every text passes the checker."""
    for r in model["rules"]:
        test.assertEqual(("dsl" in r) + ("dsl_gap" in r), 1, r["id"])
        if "dsl" in r:
            test.assertEqual(DSL.check(r["dsl"]), [], f"{r['id']}\n{r['dsl']}")
        else:
            test.assertTrue(r["dsl_gap"].endswith("."), r["id"])


class ModelTests(unittest.TestCase):
    # 2026-12-24.rule_dsl_column/T-1
    def test_new_kinds_ids_and_old_ids(self):
        self.assertEqual({f: len(k) for f, k in RM.FAMILIES.items()}, {"state": 7, "integration": 8, "calculation": 2})
        self.assertEqual(len(RM.KINDS), 17)
        for k in ("failure", "transaction", "permission"):
            self.assertEqual(RM.KINDS[k], "integration")
        for k in ("limit", "correction"):
            self.assertEqual(RM.KINDS[k], "calculation")
        patterns = {"returned": r"failure:OrderManager\.Place->StockAccess\.Reserve@fault",
                    "ignored": r"failure:OrderManager\.Place->MailAccess\.Send@exception#[0-9a-f]{8}",
                    "atomic": r"transaction:OrderManager\.Place#[0-9a-f]{8}", "caller": r"permission:OrderManager\.Approve#[0-9a-f]{8}",
                    "layer": r"permission:Manager->Engine", "limit": r"limit:Order\.Discount@PricingEngine\.Quote#[0-9a-f]{8}",
                    "correction": r"correction:Order\.Quantity@PricingEngine\.Quote#[0-9a-f]{8}"}
        made = new_rules()
        for name, r in made.items():
            self.assertEqual(RM.validate(r), [], name)
        for name, pattern in patterns.items():
            self.assertRegex(made[name]["id"], "^" + pattern + "$")
        # the ids of the existing kinds stay the same
        self.assertEqual(RM.rule_id("gate", "OrderManager.Place->ReviewAccess.Flag", text="order.Total > 1000"),
                         "gate:OrderManager.Place->ReviewAccess.Flag#7271d49c")
        self.assertEqual(RM.rule_id("sequence", "OrderManager.Place", where="catch", text="catch (PaymentFailedException)"),
                         "sequence:OrderManager.Place@catch#b6342118")

    # 2026-12-24.rule_dsl_column/T-2
    def test_ste_templates_of_the_new_kinds(self):
        expected = {
            "returned": ["`StockAccess.Reserve`", "`OrderManager.Place`", "returns"],
            "ignored": ["`MailAccess.Send`", "`SmtpException`", "ignores"],
            "translated": ["`PaymentAccess.Charge`", "`TimeoutException`", "`PaymentFailedException`"],
            "retried": ["`StockAccess.Check`", "`TimeoutException`", "3 times", "`2s`", "`1s`"],
            "atomic": ["`OrderAccess.Create`", "`StockAccess.Reserve`", "together"],
            "not atomic": ["`OrderAccess.Close`", "`LedgerAccess.Post`", "not"],
            "caller": ["`OrderManager.Approve`", '`user.Role == "manager"`', "`Forbidden`"],
            "layer": ["`Manager`", "`Engine`", "can call"],
            "layer denied": ["`Manager`", "`Engine`", "cannot call"],
            "limit": ["`Order.Discount`", "`discount <= 40`", "`customer.Tier > 1`", "does not change"],
            "correction": ["`Order.Quantity`", "`quantity < 1`", "`1`"]}
        for name, r in new_rules().items():
            said = TEXT.explanation(r)
            for part in expected[name]:
                self.assertIn(part, said, name)
            for sentence in TB.sentences(said):
                self.assertLessEqual(len(sentence.split()), 20, f"{name}: {sentence}")
            self.assertTrue(said.endswith("."), name)


ACCEPTED = [
    "on A.B(x, y)\ncall name = C.D(x)\ncall E.F(name, count: 2)",
    "every Manager.operation except Ping, Health:\n  require user.Role != null else Forbidden",
    "on A.B\nwhen x > 1\ncall C.D",
    "on A.B\nrequire x != null else throw System.ArgumentException\nwhen y > 1:\n  call C.D",
    "on A.B\nrequire x <= 40",
    "on A.B\nrequire x else return\nrequire y else return null\nrequire z else ignore\nrequire q else stop",
    "on A.B\nroute kind\n  Kind.Pdf: call P.Render\n  Kind.Csv:\n    call C.Render\n    call C.Zip\n  other: skip",
    "on A.B\nroute\n  x > 10: call C.D\n  x > 5: call E.F",
    "on A.B\nlet price = x * 2\nlookup label by price\n  < 60: \"low\"\n  >= 60: \"high\"\n  other: \"none\"\ncall C.D(price, label)",
    "on A.B\nin order:\n  call C.D\n  call E.F",
    "on A.B\nfor each l in lines where l.open order by l.rank, l.id:\n  call C.D(l)",
    "on A.B\npoll C.Ready(id) every duration(\"5s\") until ready\nwait duration(\"1m\")",
    "on A.B\nin background:\n  call C.D",
    "on A.B\ncall C.D\n  on fault NotFound, Closed:\n    return null\n  on exception TimeoutException:\n    retry 3 wait duration(\"2s\") step duration(\"1s\")\n  on success:\n    call E.F\n  always:\n    log \"done\"",
    "on A.B\ncall C.D\ncall E.F\non exception X:\n  call C.Undo\n  throw",
    "on A.B\natomic:\n  call C.D\n  call E.F",
    "on A.B\nnot atomic:\n  call C.D\n  call E.F",
    "on A.B\nlock Order else Busy:\n  call C.D",
    "allow Manager -> Engine, Access",
    "deny Engine -> Manager",
    "on A.B\nset Order.Status = OrderStatus.Closed\npublish OrderClosed(order.Id)\ndo keepRow(Order)",
    "every order:\n  require paid <= total else stop\n  unknown: skip",
    "on A.B\nrequire x > 1 else throw E\nunknown: use 0",
    "states Order.Status: OrderStatus.Draft, OrderStatus.Closed",
    "states Booking.StatusCode: \"cancelled\" held in booking.booking_status",
    "show Order where !Order.IsDeleted",
    "index order_open_idx covers Order where status != \"Closed\"",
    "index \"IX-Order Open\" covers Order where status != \"Closed\"",
    "on A.B\ndepends on Order.Status: OrderStatus.Paid",
    "on A.B\ndepends on Order.Status",
    "// a comment\non A.B  // the rest\ncall C.D(\"http://x\")",
]
REFUSED = [  # text, line of the problem, a part of the message
    ("", 1, "empty"),
    ("call C.D", 1, "first line"),
    ("on A.B", 1, "nothing"),
    ("on A.B\non C.D\ncall E.F", 2, "one trigger"),
    ("on A.B, C.D\ncall E.F", 1, "one trigger"),
    ("on A.B\nfoo C.D", 2, "foo"),
    ("on A.B\ncall", 2, "name"),
    ("on A.B\ncall C.D(x", 2, ")"),
    ("on A.B\ncall C.D x", 2, "x"),
    ("on A.B\nrequire", 2, "condition"),
    ("on A.B\nrequire x > ", 2, "end of the line"),
    ("on A.B\nrequire x > 1 else", 2, "outcome"),
    ("on A.B\nrequire 0 <= x <= 5 else stop", 2, "two comparisons"),
    ("on A.B\nrequire x = 5", 2, "="),
    ("on A.B\ncall C.D\nwhen x > 1\ncall E.F", 3, "block"),
    ("on A.B\nwhen x > 1:\ncall E.F", 2, "indented"),
    ("on A.B\n  call C.D", 2, "indent"),
    ("on A.B\ncall C.D\n    on success:\n        call E.F\n      call G.H", 5, "indent"),
    ("on A.B\n\tcall C.D", 2, "tab"),
    ("on A.B\nset Order.Status == 1", 2, "="),
    ("on A.B\nlookup l by x\n  < 60: 1", 2, "other"),
    ("on A.B\nlookup l by x\n  other: 1\n  < 60: 2", 4, "other"),
    ("on A.B\nroute x", 2, "case"),
    ("on A.B\nunknown: maybe", 2, "apply"),
    ("on A.B\nthrow", 2, "handler"),
    ("allow Manager Engine", 1, "->"),
    ("states Order.Status", 1, "state"),
    ("show Order", 1, "where"),
    ("on A.B\nrequire \"open else stop", 2, "text"),
    ("on A.B\ncall C.D;", 2, ";"),
]


class CheckerTests(unittest.TestCase):
    # 2026-12-24.rule_dsl_column/T-3
    def test_cel_verdicts(self):
        verdicts = [json.loads(x) for x in VERDICTS.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(verdicts), 62)
        ranges = 0
        for v in verdicts:
            problems = DSL.cel(v["text"])
            is_range = re.search(r"<=? .* <=? ", v["text"]) is not None and v["official"]
            ranges += is_range
            self.assertEqual(not problems, v["official"] and not is_range, f"{v['text']!r}: {problems}")
        self.assertEqual(ranges, 3)
        self.assertIn("one line", DSL.cel("total > 5 // ok\n and closed")[0])

    # 2026-12-24.rule_dsl_column/T-4
    def test_statements(self):
        for t in ACCEPTED:
            self.assertEqual(DSL.check(t), [], t)
        for t, line, part in REFUSED:
            problems = DSL.check(t)
            self.assertTrue(problems, t)
            self.assertIn(f"line {line}:", problems[0], t)
            self.assertIn(part, problems[0], t)
        tree = DSL.parse(ACCEPTED[3])
        self.assertEqual([s["word"] for s in tree], ["on", "require", "when"])
        self.assertEqual([s["word"] for s in tree[2]["block"]], ["call"])


CSHARP = [
    ("order!.Status is null", "order.Status == null"), ("order is not null", "order != null"),
    ("order!=null && !order.Closed", "order != null && !order.Closed"),
    ("!lines.Any()", "!(lines.size() > 0)"), ("lines.Any(l => l.Quantity > 0)", "lines.exists(l, l.Quantity > 0)"),
    ("lines.All((l) => l.Quantity > 0 && l.Open)", "lines.all(l, l.Quantity > 0 && l.Open)"),
    ("lines.Count() > 3", "lines.size() > 3"), ("order.Lines.Count(l => l.Open) == 0", "order.Lines.filter(l, l.Open).size() == 0"),
    ("price > 10m", "price > 10.0"), ("price >= 1.5M", "price >= 1.5"), ("n == 1_000L", "n == 1000"),
    ("string.IsNullOrEmpty(name)", 'name == null || name == ""'),
    ("!string.IsNullOrEmpty(name)", '!(name == null || name == "")'),
    ("String.IsNullOrWhiteSpace(o.Name) && x", '(o.Name == null || !o.Name.matches("\\\\S")) && x'),
    ("end.HasValue", "end != null"), ("!end.HasValue", "!(end != null)"),
    ('code.StartsWith("HB-")', 'code.startsWith("HB-")'), ('code.EndsWith(suffix)', 'code.endsWith(suffix)'),
    ("a || b && c", "a || (b && c)"), ("(a || b) && c", "(a || b) && c"), ("a - (b - c) > 0", "a - (b - c) > 0"),
    ("((a - b)) - c > 0", "a - b - c > 0"), ("(a > b) == true", "(a > b) == true"),
    ("status is OrderStatus.Paid or OrderStatus.Closed", "status == OrderStatus.Paid || status == OrderStatus.Closed"),
    ("status is not OrderStatus.Paid", "status != OrderStatus.Paid"),
    ("lines[0].Price > 1", "lines[0].Price > 1"), ("a ? b : c", "a ? b : c"), ("-total < 0", "-total < 0"),
    ("at < DateTimeOffset.UtcNow", "at < now()"), (r'name == @"a\b"', r'name == "a\\b"'), (r'name == "a\"b"', r'name == "a\"b"'),
    ("this.Total > 0", "this.Total > 0"),
]
CSHARP_GAPS = [  # text, the part that the reason names
    ("order?.Status == 1", "?."), ("(a ?? b) > 1", "??"), ("(int)x > 1", "(int)"), ("total > (decimal)-1", "(decimal)"), ("new[] { 1, 2 }.Any()", "new"),
    ("await _orders.Exists(id)", "await"), ("ids.Contains(id)", "Contains"), ('name == $"a{b}"', '$"'),
    ("_clock.Now() > x", "_clock.Now"), ("IsOpen(order)", "IsOpen"), ("x is Order o", "is Order"), ("x is Order", "is Order"),
    ("x is { Open: true }", "is {"), ("a & b", "&"), ("x is > 5", "is >"), ("name == 'x'", "'x'"), ("n == 0xFF", "0xFF"),
    ('code.StartsWith("a", StringComparison.Ordinal)', "StartsWith"), ("lines.Where(l => l.Open).Any()", "Where"),
    ("a < b == c < d", "=="), ("matches no case", "no"), ("let > 1", "let"), ("", "empty"),
]


class CSharpTests(unittest.TestCase):
    # 2026-12-24.rule_dsl_column/T-5
    def test_known_forms(self):
        for source, expected in CSHARP:
            got = TEXT.from_csharp(source, enums={"OrderStatus"})
            self.assertEqual(got, expected, source)
            self.assertEqual(DSL.cel(got), [], got)

    # 2026-12-24.rule_dsl_column/T-6
    def test_unknown_forms(self):
        for source, part in CSHARP_GAPS:
            with self.assertRaises(TEXT.Gap, msg=source) as c:
                TEXT.from_csharp(source, enums={"OrderStatus"})
            self.assertIn(part, str(c.exception), source)
            self.assertTrue(str(c.exception).endswith("."), source)

    # 2026-12-24.rule_dsl_column/T-7
    def test_request_checks(self):
        def attribute(text, ptype):
            r = dict(RM.make_rule("reject", "M.P", where="X"), attribute=text, model="M", property="P")
            return TEXT.text(r, types={"M.P": ptype})

        def validator(check, ptype):
            r = dict(RM.make_rule("reject", "M", where="V"), validator="V", checks=[check])
            return TEXT.text(r, types={"M.P": ptype})
        good = [
            (attribute, "[Range(1, 10)]", "int", "P >= 1 && P <= 10"),
            (attribute, "[Range(1, 10)]", "int?", "P == null || (P >= 1 && P <= 10)"),
            (attribute, "[Range(1, int.MaxValue)]", "int", "P >= 1 && P <= 2147483647"),
            (attribute, "[Required]", "string", 'P != null && P.matches("\\\\S")'), (attribute, "[Required]", "long?", "P != null"),
            (attribute, "[Required(AllowEmptyStrings = true)]", "string", "P != null"),
            (attribute, '[MaxLength(20, ErrorMessage = "a, b")]', "string", "P == null || P.size() <= 20"),
            (attribute, "[MinLength(2)]", "string?", "P == null || P.size() >= 2"),
            (attribute, "[StringLength(20, MinimumLength = 2)]", "string", "P == null || (P.size() >= 2 && P.size() <= 20)"),
            (attribute, "[EmailAddress]", "string", "P == null || isEmailAddress(P)"),
            (attribute, r'[RegularExpression(@"[A-Z]{2,3}\d+")]', "string", r'P == null || P == "" || P.matches("^(?:[A-Z]{2,3}\\d+)$")'),
            (validator, "RuleFor(x => x.P).GreaterThan(0)", "int", "P > 0"),
            (validator, "RuleFor(x => x.P).GreaterThanOrEqualTo(0).LessThan(9).WithMessage(\"no (x)\")", "decimal?",
             "(P == null || P >= 0) && (P == null || P < 9)"),
            (validator, "RuleFor(x => x.P).NotEmpty()", "string", 'P != null && P.matches("\\\\S")'),
            (validator, "RuleFor(x => x.P).NotEmpty()", "int", "P != 0"),
            (validator, "RuleFor(x => x.P).NotNull().MaximumLength(5)", "string", "P != null && (P == null || P.size() <= 5)"),
            (validator, "RuleFor(x => x.P).InclusiveBetween(1, 5)", "int", "P >= 1 && P <= 5"),
        ]
        for make, source, ptype, condition in good:
            self.assertEqual(make(source, ptype), {"dsl": f"every M:\n  require {condition} else stop"}, source)
        for make, source, ptype, part in [
                (attribute, '[Range(typeof(decimal), "0", "10")]', "decimal", "typeof"), (attribute, "[MaxLength]", "string", "MaxLength"),
                (attribute, r'[RegularExpression("(?=a)b")]', "string", "(?="), (attribute, "[Range(1, 5, MinimumIsSomething = true)]", "int", "MinimumIsSomething"),
                (validator, "RuleFor(x => x.P).Must(BeOpen)", "int", "Must"), (validator, "RuleFor(x => x.P).GreaterThan(x => x.Q)", "int", "x => x.Q"),
                (validator, "RuleFor(x => x.P).GreaterThan(0).When(x => x.Q)", "int", "When"), (validator, "RuleFor(x => x.P).NotEmpty()", "Guid", "NotEmpty")]:
            got = make(source, ptype)
            self.assertEqual(list(got), ["dsl_gap"], source)
            self.assertIn(part, got["dsl_gap"], source)


SQL = [
    ("([Total]>=(0) AND [Total]<=(500))", "Total >= 0 && Total <= 500"), ("((status_code)::text = 'published'::text)", 'status_code == "published"'),
    ("status IN ('a','b')", 'status in ["a", "b"]'), ("status NOT IN ('a')", '!(status in ["a"])'), ("a BETWEEN 1 AND 5", "a >= 1 && a <= 5"),
    ("((status)::text = ANY ((ARRAY['Draft'::character varying, 'Paid'::character varying])::text[]))", 'status in ["Draft", "Paid"]'),
    ("((organisation_id IS NOT NULL) OR (booking_id IS NOT NULL))", "organisation_id != null || booking_id != null"),
    ("closed_at IS NULL OR status = 'Closed'", 'closed_at == null || status == "Closed"'), ("NOT a = b", "!(a == b)"),
    ("a <> 1 AND (b = 2 OR c = 3)", "a != 1 && (b == 2 || c == 3)"), ("(price >= (0)::numeric)", "price >= 0"), ("(ends_at > starts_at)", "ends_at > starts_at"),
    ("name = N'O''Brien'", 'name == "O\'Brien"'), ("total - paid > 0.5", "total - paid > 0.5"), ("CURRENT_TIMESTAMP", "now()"), ("now()", "now()"), ("((0))", "0"),
    ("length(code) = 3", "code.size() == 3"), ('"Order Total" > 1', None), ("[Order].[Total] > 1", "Order.Total > 1"), ("(-1)", "-1"), ("is_open", "is_open"),
]
SQL_GAPS = [("name LIKE 'a%'", "LIKE"), ("a || b = 'x'", "||"), ("CASE WHEN a THEN 1 END = 1", "CASE"), ("a = NULL", "NULL"), ("lower(a) = 'x'", "lower"),
            ("a::date > b", "date"), ("a ~ '^x'", "~"), ("a IS DISTINCT FROM b", "DISTINCT"), ("a = 1 = b", "="), ("", "empty"), ("'2020-01-01'::date < d", "date")]


class SqlTests(unittest.TestCase):
    # 2026-12-24.rule_dsl_column/T-8
    def test_known_forms_and_missing_values(self):
        for source, expected in SQL:
            if expected is None:
                self.assertRaises(TEXT.Gap, TEXT.from_sql, source)
                continue
            got = TEXT.from_sql(source)
            self.assertEqual(got, expected, source)
            self.assertEqual(DSL.cel(got), [], got)

        def check(condition, not_null):
            r = RM.make_rule("invariant", "Order", where="ck", governs=[{"type": "table", "ref": "s.order"}],
                             enforced_at=[{"source": "database", "table": "s.order", "constraint": "ck", "text": condition, "provenance": "declared"}])
            return TEXT.text(dict(r, condition=condition), not_null=not_null)["dsl"]
        self.assertEqual(check("(paid <= total)", {"s.order.paid", "s.order.total"}), "every Order:\n  require paid <= total else stop")
        self.assertEqual(check("(paid <= total)", {"s.order.total"}), "every Order:\n  require paid <= total else stop\n  unknown: skip")
        self.assertEqual(check("(closed IS NULL OR paid = total)", {"s.order.paid", "s.order.total"}),
                         "every Order:\n  require closed == null || paid == total else stop")

    # 2026-12-24.rule_dsl_column/T-9
    def test_unknown_forms(self):
        for source, part in SQL_GAPS:
            with self.assertRaises(TEXT.Gap, msg=source) as c:
                TEXT.from_sql(source)
            self.assertIn(part, str(c.exception), source)


STATE_TEXTS = {
    "lifecycle:Order.IsDeleted": "states Order.IsDeleted: true, false",
    "lifecycle:Invoice.StatusCode": 'states Invoice.StatusCode: "issued", "void" held in billing.invoice_status',
    "transition:Order.Status->Submitted@OrderAccess.Submit":
        "on OrderAccess.Submit\nrequire order.Status == OrderStatus.Draft else throw InvalidOperationException\nset Order.Status = OrderStatus.Submitted",
    "transition:Order.Status->Closed@OrderAccess.Close":
        "on OrderAccess.Close\nrequire !(order.Paid < order.Total) else throw InvalidOperationException\nset Order.Status = OrderStatus.Closed",
    "transition:Order.Status->Approved@OrderAccess.SetStatus":
        "on OrderAccess.SetStatus\nwhen status == OrderStatus.Approved\nset Order.Status = OrderStatus.Approved",
    "transition:Invoice.StatusCode->issued@InvoiceAccess.SetStatus": 'on InvoiceAccess.SetStatus\nwhen status == "issued"\nset Invoice.StatusCode = "issued"',
    "transition:Order.Status->unknown@OrderAccess.SetStatus": None,
    "invariant:Order#764907a4": "on OrderAccess.Close\nrequire !(order.Paid < order.Total) else throw InvalidOperationException",
    "invariant:Order@ck_order_closed": 'every Order:\n  require closed_at == null || status == "Closed" else stop',
    "side-effect:Order.IsDeleted@AppDbContext.SaveChangesAsync": "on Order.delete\nset Order.IsDeleted = true\ndo keepRow(Order)",
    "side-effect:Order.IsDeleted@default": "on Order.insert\nwhen !has(Order.IsDeleted)\nset Order.IsDeleted = false",
    "side-effect:Order.ModifiedAt@AppDbContext.SaveChangesAsync":
        "on Order.save\nwhen entry.State == EntityState.Modified\nset Order.ModifiedAt = now()",
    "side-effect:Order.ModifiedAt@AuditInterceptor.SavingChanges": "on Order.save\nset Order.ModifiedAt = now()",
    "side-effect:Order.RowVersion@concurrency-token":
        "on Order.update\nrequire Order.RowVersion == stored.RowVersion else stop\ndo newValue(Order.RowVersion)",
    "side-effect:Order.balance@computed": "on Order.save\nset Order.balance = total - paid",
    "visibility:Order@query-filter": "show Order where !Order.IsDeleted",
    "visibility:Order@order_open_idx": 'index order_open_idx covers Order where status != "Closed"',
    "state-dependent:Order.Status@ShippingEngine.Quote": "on ShippingEngine.Quote\ndepends on Order.Status: OrderStatus.Approved",
    "reaction:Order.Status->Submitted=>OrderSubmitted":
        "on OrderAccess.Submit\nwhen Order.Status == OrderStatus.Submitted\npublish OrderSubmitted",
}
INTEGRATION_TEXTS = {
    "gate:OrderManager.Place->ReviewAccess.Flag#7271d49c": "on OrderManager.Place\nwhen order.Total > 1000\ncall ReviewAccess.Flag",
    "route:OrderManager.Place#e06892f1": "on OrderManager.Place\nroute\n  customer.IsVip: call VipDeskAccess.Notify\n  other: call MailAccess.Send",
    "route:OrderManager.Fulfil#6eb5a9ff":
        "on OrderManager.Fulfil\nroute order.Status\n  OrderStatus.Paid: call ShippingAccess.Ship\n  OrderStatus.Draft: call OrderAccess.Cancel",
    "reject:OrderManager.Place#7eceeff3": "on OrderManager.Place\nrequire !(req.Quantity > 50) else throw ArgumentException",
    "reject:OrderManager.Place#2ba20712": "on OrderManager.Place\nrequire !customer.IsBlocked else return null",
    "reject:PlaceOrderRequest.Quantity@Range": "every PlaceOrderRequest:\n  require Quantity >= 1 && Quantity <= 100 else stop",
    "reject:PlaceOrderRequest@PlaceOrderValidator": "every PlaceOrderRequest:\n  require Quantity > 0 else stop",
    "sequence:OrderManager.Place@catch#b6342118":
        "on OrderManager.Place\ncall PaymentAccess.Charge\n  on exception PaymentFailedException:\n    call OrderAccess.Cancel\n    throw",
    "sequence:OrderShipped=>OrderShippedHandler.Handle":
        "// ShippingAccess.Ship publishes OrderShipped\non OrderShipped\ncall OrderShippedHandler.Handle",
    "derive:OrderManager.Place->OrderAccess.Create.total":
        "on OrderManager.Place\ncall price = PricingEngine.Quote\ncall OrderAccess.Create(total: price)",
}
EXTRA_MANAGER = """
    public async Task Grade(Order order, int level, bool a, bool b)
    {
        if (level > 10) { order.Total = 1; }
        else if (level > 5) { await _mail.Send(order.Id); }
        if (a) { order.Total = 2; }
        else if (b) { order.Total = 3; }
        else { await _audit.Log(order.Id); }
    }

    public async Task Pay(Order order)
    {
        try { await _payments.Charge(order.Id, 1); }
        catch (PaymentFailedException e) when (e.Retry) { await _orders.Cancel(order.Id); throw; }
    }

    public async Task Send(Order order)
    {
        switch (order.Status)
        {
            case OrderStatus.Placed:
            case OrderStatus.Paid:
                await _shipping.Ship(order.Id);
                break;
            default:
                await _orders.Cancel(order.Id);
                break;
        }
    }

    public async Task Notify(Order order)
    {
        switch (order.Status)
        {
            case OrderStatus.Placed:
            case OrderStatus.Paid:
                await _mail.Send(order.Id);
                break;
        }
    }

    public async Task Twice(Order order)
    {
        if (order.Total > 7) return;
        await _mail.Send(order.Id);
        if (order.Total > 7) throw new ArgumentException("x");
        await _audit.Log(order.Id);
    }

    public async Task Inner(Order order, bool a, bool b)
    {
        if (a)
        {
            if (b) { await _mail.Send(order.Id); }
            if (order.Total > 8) return;
            await _audit.Log(order.Id);
        }
    }

    public async Task Undo(Order order, bool a)
    {
        try { await _payments.Charge(order.Id, 1); }
        catch (PaymentFailedException) { if (a) { await _orders.Cancel(order.Id); } }
    }

    public async Task Wrap(Order order)
    {
        try { await _payments.Charge(order.Id, 1); }
        catch (PaymentFailedException) { await _orders.Cancel(order.Id); throw new ArgumentException("y"); }
    }

    public async Task Mixed(Order order, bool a, bool b)
    {
        if (a) { await _mail.Send(order.Id); if (b) { await _shipping.Ship(order.Id); } }
        else { await _audit.Log(order.Id); }
    }
"""
EXTRA_ACCESS = """
    public async Task Step(long id, bool urgent)
    {
        var order = await _db.Orders.FindAsync(id);
        if (urgent) { order.Paid = 1; }
        else if (order.Paid > 0) { order.Status = OrderStatus.Approved; }
        await _db.SaveChangesAsync();
    }

    public async Task Both(long id, bool urgent)
    {
        var order = await _db.Orders.FindAsync(id);
        if (urgent) { order.Status = OrderStatus.Approved; }
        if (order.Paid > 0) { order.Status = OrderStatus.Approved; }
        await _db.SaveChangesAsync();
    }

    public async Task Early(long id, bool urgent)
    {
        var order = await _db.Orders.FindAsync(id);
        if (urgent) return;
        if (order.Paid < 0) { throw new InvalidOperationException("paid"); }
        order.Status = OrderStatus.Approved;
    }

    public async Task Braceless(long id, bool urgent)
    {
        var order = await _db.Orders.FindAsync(id);
        if (urgent) order.Paid = 1;
        else order.Status = OrderStatus.Approved;
    }

    public async Task Inside(long id, List<int> marks)
    {
        var order = await _db.Orders.FindAsync(id);
        foreach (var mark in marks) { if (mark > 3) return; }
        order.Status = OrderStatus.Approved;
    }

    public async Task Sorted(long id, bool urgent)
    {
        var order = await _db.Orders.FindAsync(id);
        switch (order.Paid)
        {
            case 1: order.Total = 1; break;
            default: order.Status = OrderStatus.Approved; break;
        }
    }

    public void Many(List<Order> orders)
    {
        foreach (Order order in orders.Where(o => o.Paid > 0)) { order.Status = OrderStatus.Approved; }
    }
"""


def with_extra(fixture, file, extra):
    """A copy of a fixture's source with more members in one class."""
    tmp = tempfile.TemporaryDirectory()
    src = pathlib.Path(tmp.name) / "src"
    shutil.copytree(fixture / "src", src)
    text = (src / file).read_text(encoding="utf-8").rstrip()
    assert text.endswith("}")
    (src / file).write_text(text[:-1] + extra + "}\n", encoding="utf-8")
    return tmp, src


def random_csharp(rnd, depth):
    if depth == 0:
        return rnd.choice(["a", "order.Total", "order!.Status", "10m", "3", '"x"', "null", "true", "lines.Count()", "x?.Y", "Get(a)", "OrderStatus.Paid", "1.5", "end.HasValue"])
    one, two, three = (random_csharp(rnd, depth - 1) for _ in range(3))
    return rnd.choice([f"{one} && {two}", f"{one} || {two}", f"!({one})", f"({one})", f"{one} > {two}", f"{one} == {two}", f"{one} - {two}", f"{one} * ({two})",
                       f"lines.Any(l => {one})", f"-{one}", f"{one} is null", f"({one}) ? {two} : {three}", f"!{one}", f"{one} ?? {two}", f"({one}) != ({two})"])


def random_sql(rnd, depth):
    if depth == 0:
        return rnd.choice(["a", "[b]", "(3)", "'x'::text", "1.5", "c IS NULL", "now()", "lower(d)", "NULL"])
    one, two = (random_sql(rnd, depth - 1) for _ in range(2))
    return rnd.choice([f"{one} AND {two}", f"{one} OR {two}", f"NOT {one}", f"({one})", f"({one}) = ({two})", f"{one} <= {two}", f"{one} + {two}",
                       f"a IN ({one}, {two})", f"b BETWEEN {one} AND {two}", f"{one} LIKE {two}", f"-{one}"])


class LayerTests(unittest.TestCase):
    # 2026-12-24.rule_dsl_column/T-10
    def test_state_kinds(self):
        _, model = TD.shared()
        one_of_two(self, model)
        got = texts(model)
        for rid, expected in STATE_TEXTS.items():
            self.assertEqual(got[rid], expected, rid)
        self.assertIn("value", TD.rule(model, "transition:Order.Status->unknown@OrderAccess.SetStatus")["dsl_gap"])

    # 2026-12-24.rule_dsl_column/T-11
    def test_integration_kinds(self):
        _, model = TB.shared()
        one_of_two(self, model)
        got = texts(model)
        for rid, expected in INTEGRATION_TEXTS.items():
            self.assertEqual(got[rid], expected, rid)

    # 2026-12-24.rule_dsl_column/T-12
    def test_no_wrong_text(self):
        tmp, src = with_extra(TB.FIXTURE, "Managers/OrderManager.cs", EXTRA_MANAGER)
        ws = TB.Workspace(source=src)
        code, _, err = ws.run()
        self.assertEqual(code, 0, err)
        model = ws.model()
        one_of_two(self, model)

        def starting(prefix):
            hits = [r for r in model["rules"] if r["id"].startswith(prefix)]
            self.assertEqual(len(hits), 1, [r["id"] for r in hits])
            return hits[0]
        self.assertEqual(starting("gate:OrderManager.Grade->MailAccess.Send")["dsl"],
                         "on OrderManager.Grade\nwhen !(level > 10) && level > 5\ncall MailAccess.Send")
        self.assertEqual(starting("gate:OrderManager.Grade->AuditAccess.Log")["dsl"],
                         "on OrderManager.Grade\nwhen !a && !b\ncall AuditAccess.Log")
        self.assertIn("e.Retry", starting("sequence:OrderManager.Pay@catch")["dsl_gap"])
        self.assertEqual(starting("route:OrderManager.Send")["dsl"],
                         "on OrderManager.Send\nroute order.Status\n  OrderStatus.Placed: call ShippingAccess.Ship\n"
                         "  OrderStatus.Paid: call ShippingAccess.Ship\n  other: call OrderAccess.Cancel")
        self.assertNotIn("calls no component", starting("route:OrderManager.Send")["explanation"])
        shared_case = starting("gate:OrderManager.Notify->MailAccess.Send")
        self.assertEqual(shared_case["dsl"], "on OrderManager.Notify\nwhen order.Status == OrderStatus.Placed || order.Status == OrderStatus.Paid\ncall MailAccess.Send")
        self.assertIn("`order.Status == OrderStatus.Placed`", shared_case["explanation"])
        self.assertIn("2 places", starting("reject:OrderManager.Twice")["dsl_gap"])
        self.assertEqual(starting("gate:OrderManager.Inner->MailAccess.Send")["dsl"], "on OrderManager.Inner\nwhen a\nwhen b\ncall MailAccess.Send")
        self.assertEqual(starting("reject:OrderManager.Inner")["dsl"], "on OrderManager.Inner\nwhen a\nrequire !(order.Total > 8) else return")
        self.assertIn("more than the record holds", starting("sequence:OrderManager.Undo@catch")["dsl_gap"])
        self.assertIn("catch", starting("gate:OrderManager.Undo->OrderAccess.Cancel")["dsl_gap"])
        self.assertEqual(starting("sequence:OrderManager.Wrap@catch")["dsl"], "on OrderManager.Wrap\ncall PaymentAccess.Charge\n"
                         "  on exception PaymentFailedException:\n    call OrderAccess.Cancel\n    throw ArgumentException")
        self.assertIn("more than the record holds", starting("route:OrderManager.Mixed")["dsl_gap"])
        ws.close()
        tmp.cleanup()

        tmp, src = with_extra(TD.FIXTURE, "Access/OrderAccess.cs", EXTRA_ACCESS)
        ws = TD.Workspace(source=src)
        code, _, err = ws.run()
        self.assertEqual(code, 0, err)
        model = ws.model()
        one_of_two(self, model)

        def approved(method):
            return TD.rule(model, f"transition:Order.Status->Approved@OrderAccess.{method}")
        write = "set Order.Status = OrderStatus.Approved"
        self.assertEqual(approved("Step")["dsl"], f"on OrderAccess.Step\nwhen !urgent && order.Paid > 0\n{write}")
        self.assertTrue(approved("Step")["guards"][0]["chained"])
        self.assertIn("2 places", approved("Both")["dsl_gap"])
        self.assertEqual(approved("Early")["dsl"], "on OrderAccess.Early\nwhen !urgent\n"
                         f"require !(order.Paid < 0) else throw InvalidOperationException\n{write}")
        self.assertEqual(approved("Braceless")["dsl"], f"on OrderAccess.Braceless\nwhen !urgent\n{write}")
        self.assertIn("can leave", approved("Inside")["dsl_gap"])
        self.assertIn("default", approved("Sorted")["dsl_gap"])
        self.assertIn("loop", approved("Many")["dsl_gap"])
        ws.close()
        tmp.cleanup()

    # 2026-12-24.rule_dsl_column/T-13
    def test_random_conditions(self):
        rnd, converted = random.Random(20261224), 0
        for i in range(2000):
            make, convert = (random_csharp, TEXT.from_csharp) if i % 2 else (random_sql, TEXT.from_sql)
            source = make(rnd, rnd.randint(0, 4))
            try:
                got = convert(source)
            except TEXT.Gap as g:
                self.assertTrue(str(g).endswith("."), source)
                continue
            converted += 1
            self.assertEqual(DSL.cel(got), [], f"{source} => {got}")
        self.assertGreater(converted, 500)

    # 2026-12-24.rule_dsl_column/T-14
    def test_new_kinds(self):
        call = "on OrderManager.Place\ncall {}\n  on {}:\n    {}"
        expected = {
            "returned": call.format("StockAccess.Reserve", "fault", "return fault"),
            "ignored": call.format("MailAccess.Send", "exception SmtpException", "ignore"),
            "translated": call.format("PaymentAccess.Charge", "exception TimeoutException", "throw PaymentFailedException"),
            "retried": call.format("StockAccess.Check", "exception TimeoutException", 'retry 3 wait duration("2s") step duration("1s")'),
            "atomic": "on OrderManager.Place\natomic:\n  call OrderAccess.Create\n  call StockAccess.Reserve",
            "not atomic": "on OrderManager.Close\nnot atomic:\n  call OrderAccess.Close\n  call LedgerAccess.Post",
            "caller": 'on OrderManager.Approve\nrequire user.Role == "manager" else Forbidden',
            "layer": "allow Manager -> Engine", "layer denied": "deny Engine -> Manager",
            "limit": "on PricingEngine.Quote\nwhen customer.Tier > 1\nrequire discount <= 40\nunknown: skip",
            "correction": "on PricingEngine.Quote\nwhen quantity < 1\nset Order.Quantity = 1"}
        for name, r in new_rules().items():
            self.assertEqual(TEXT.text(r), {"dsl": expected[name]}, name)
            self.assertEqual(DSL.check(expected[name]), [], name)


PATH_ACCESS = """
    public void Sections(Order order, OrderStatus to)
    {
        switch (to)
        {
            case OrderStatus.Submitted:
                if (order.Paid == 0) throw new InvalidOperationException("x");
                order.Total = 1;
                break;
            case OrderStatus.Approved:
                if (order.Total == 0) break;
                order.Status = OrderStatus.Approved;
                break;
        }
    }
    public void Choice(bool vip) { var order = vip ? new Order { Status = OrderStatus.Approved } : null; }
    public void Missing(Order? existing) { Order? order = existing ?? new Order { Status = OrderStatus.Approved }; }
    public void Fill(Order? order) { order ??= new Order { Status = OrderStatus.Approved }; }
    public void Kinds(int kind) { var order = kind switch { 1 => new Order { Status = OrderStatus.Approved }, _ => null }; }
    public void Plain(Order? other) { Order? order = new Order { Status = OrderStatus.Approved }; }
    public void Stop(List<int> marks, Order order)
    {
        foreach (var mark in marks)
        {
            if (order.Paid > 0) { order.Total = 1; } else { break; }
            order.Status = OrderStatus.Approved;
        }
    }
    public void Deep(List<int> marks, Order order, bool strict)
    {
        foreach (var mark in marks) { if (strict) { if (order.Paid == 0) break; } order.Status = OrderStatus.Approved; }
    }
    public IEnumerable<int> Items(Order order) { if (order.Paid == 0) yield break; order.Status = OrderStatus.Approved; yield return 1; }
    public void Count(Order order, int n) { for (var i = 0; i < n && order.Paid > 0; i++) { order.Status = OrderStatus.Approved; } }
    public void Turns(Order order, int n) { for (var i = 0; i < n; i++) { order.Status = OrderStatus.Approved; } }
    public void Each(List<Order> orders) { orders.Where(o => o.Paid > 0).ToList().ForEach(order => { order.Status = OrderStatus.Approved; }); }
    public void Named(List<Order> orders) { foreach (var order in orders.Where(IsOpen)) { order.Status = OrderStatus.Approved; } }
    public void Chain(List<Order> orders) { orders.Where(IsOpen).ToList().ForEach(order => { order.Status = OrderStatus.Approved; }); }
    public async Task Found(long id)
    {
        var order = await _db.Orders.FindAsync(id) ?? throw new KeyNotFoundException("x");
        order.Status = OrderStatus.Approved;
    }
    public void After(Order order, List<int> marks, int kind)
    {
        foreach (var mark in marks) { if (mark > 3) break; if (mark > 2) continue; order.Total = 1; }
        switch (kind) { case 1: order.Total = 2; break; default: break; }
        order.Status = OrderStatus.Approved;
    }
    public void Inner(Order order, bool a)
    {
        void Mark() { order.Status = OrderStatus.Approved; }
        if (a) Mark();
    }
    public void Lambda(Order order, List<int> marks)
    {
        var large = marks.Select(m => { if (m > 5) return 1; return 2; });
        order.Status = OrderStatus.Approved;
    }
"""
PATH_MANAGER = """
    public async Task Settle(Order order)
    {
        if (order.Total == 0) { order.Paid = 1; return; }
        if (order.IsDeleted) return;
        if (order.Paid > 5) { await _mail.Send(order.Id); }
        else { await _payments.Charge(order.Id, order.Total); }
    }
    public async Task Repeat(Order order) { while (order.Total > 0) { if (order.Paid > 5) { await _mail.Send(order.Id); } } }
    public async Task Test(Order order, bool a, bool test)
    {
        if (a) { var x = test ? null : await _payments.Charge(order.Id, 1); }
    }
    public async Task Within(Order order, bool a)
    {
        await _db.Run(async () => { if (order.Total == 0) return; if (a) { await _mail.Send(order.Id); } });
        if (a) { await _audit.Log(order.Id); }
    }
    public async Task Alarm(Order order, bool a, bool quiet)
    {
        if (a) { if (quiet) { order.Paid = 5; return; } await _mail.Send(order.Id); }
        else { await _audit.Log(order.Id); }
    }
"""
CATCH_MANAGER = """
    public async Task Maybe(Order order, bool a)
    {
        try { await _payments.Charge(order.Id, 1); }
        catch (PaymentFailedException) { await _orders.Cancel(order.Id); if (a) throw; }
    }
    public async Task Second(Order order)
    {
        try { await _payments.Charge(order.Id, 1); }
        catch (PaymentFailedException) { await _orders.Cancel(order.Id); throw; }
        catch (Exception) { await _mail.Send(order.Id); throw; }
    }
    public async Task Partly(Order order, bool a)
    {
        try { if (a) { await _payments.Charge(order.Id, 1); } await _shipping.Ship(order.Id); }
        catch (PaymentFailedException) { await _orders.Cancel(order.Id); }
    }
    public async Task Twofold(Order order, bool a) { if (a) { await _payments.Charge(order.Id, order.Total * 2); } }
"""
BLOCK_VALIDATORS = """using FluentValidation;
using Shop.Contracts;
namespace Shop.Contracts;
public class RushValidator : AbstractValidator<PlaceOrderRequest>
{
    public RushValidator() { When(x => x.CustomerId > 0, () => { RuleFor(x => x.Quantity).LessThan(5); }); }
}
public class SetValidator : AbstractValidator<PlaceOrderRequest>
{
    public SetValidator() { RuleSet("Admin", () => RuleFor(x => x.Quantity).Equal(7)); }
}
public class StrictValidator : AbstractValidator<PlaceOrderRequest>
{
    public StrictValidator(bool strict)
    {
        if (strict)
            RuleFor(x => x.Quantity).LessThan(5);
    }
}
public class FlatValidator : AbstractValidator<PlaceOrderRequest>
{
    public FlatValidator() { RuleFor(x => x.Quantity).LessThan(5); }
}
"""


class Body:
    """A random C# method body with one marked statement, as source text and as something that can run."""

    def __init__(self, rnd, mark, kinds=("try", "each", "chosen"), more=()):
        self.rnd, self.mark, self.kinds, self.more, self.state, self.lists = rnd, mark, kinds, more, None, 0
        self.tree = self.block(3, False, False)
        self.spots = []
        self.collect(self.tree)
        rnd.choice(self.spots).insert(0, ("mark",)) if rnd.random() < .2 else self.place()

    def place(self):
        spot = self.rnd.choice(self.spots)
        spot.insert(self.rnd.randint(0, len(spot) - (bool(spot) and spot[-1][0] in ("leave",))), ("mark",))

    def collect(self, items):
        self.spots.append(items)
        for x in items:
            for part in x[1:]:
                for block in part if isinstance(part, list) else ():
                    if isinstance(block, tuple) and len(block) == 2 and isinstance(block[1], list):
                        self.collect(block[1])

    def condition(self):
        a, b = self.rnd.sample("abcd", 2)
        return self.rnd.choice([a, f"!{a}", f"{a} && {b}", f"{a} || {b}", f"!({a} && !{b})"])

    def block(self, depth, loop, switch):
        items = [self.statement(depth, loop, switch) for _ in range(self.rnd.randint(1, 3))]
        if depth < 3 and self.rnd.random() < .3:
            items.append(("leave", self.rnd.choice(["return", "throw"] + ["break"] * (loop or switch) + ["continue"] * loop)))
        return items

    def statement(self, depth, loop, switch):
        kind = self.rnd.choice(["step", "if", "if", "if", "loop", "switch", "while", "do", "using", *self.kinds]) if depth else self.rnd.choice(["step", *self.more])
        below = lambda lo=loop, sw=switch: self.block(depth - 1, lo, sw)
        if kind == "if":
            branches = [(self.condition(), below()) for _ in range(self.rnd.choice([1, 1, 1, 2]))]
            return ("if", branches + ([("else", below())] if self.rnd.random() < .4 else []))
        if kind == "loop":
            return ("loop", [(self.rnd.choice(["foreach (var x in xs)", "for (var i = 0; i < n; i++)"]), below(True, False))])
        if kind == "while":
            return ("while", [(self.condition(), below(True, False))])
        if kind == "do":
            return ("do", [("do", below(True, False))])
        if kind == "try":
            return ("try", [("try", below()), ("catch (InvalidOperationException)", below())])
        if kind == "each":
            return ("each", self.condition())
        if kind == "chosen":
            self.lists += 1
            return ("chosen", [((self.lists, self.condition()), below(True, False))])
        if kind == "using":
            return ("using", [("using (var s = _db.Open())", below())])
        if kind == "switch":
            return ("switch", [(labels, below(loop, True)) for labels in self.rnd.choice([((1,), (2, 3)), ((1,), (2,), (0,)), ((1, 2), ("default",)), (("1 when a",), (1,), (2, 3)), (("2 when b",), (1,), (2,))])])
        if kind == "set":
            return ("set", self.rnd.choice(["Closed", "Submitted"]))
        return ("step",)

    def source(self, items=None, pad="        "):
        out = []
        for x in self.tree if items is None else items:
            if x[0] == "step":
                out.append(f"{pad}n++;")
            elif x[0] == "mark":
                out.append(pad + self.mark)
            elif x[0] == "each":
                out.append(f'{pad}xs.ForEach(x => {{ if ({x[1]}) throw new InvalidOperationException("x"); }});')
            elif x[0] == "chosen":
                (number, head), block = x[1][0]
                out += [f"{pad}var list{number} = xs.Where(x => {head}).ToList();", f"{pad}foreach (var x in list{number})", pad + "{", self.source(block, pad + "    "), pad + "}"]
            elif x[0] == "set":
                out.append(f"{pad}order.Status = OrderStatus.{x[1]};")
            elif x[0] == "leave":
                out.append(pad + {"throw": 'throw new InvalidOperationException("x")'}.get(x[1], x[1]) + ";")
            elif x[0] == "switch":
                out += [f"{pad}switch (k)", pad + "{"]
                for labels, block in x[1]:
                    out += [f"{pad}    " + ("default:" if v == "default" else f"case {v}:") for v in labels] + [self.source(block, pad + "        ")]
                    if not block or block[-1][0] != "leave":
                        out.append(f"{pad}        break;")
                out.append(pad + "}")
            else:
                for i, (head, block) in enumerate(x[1]):
                    text = "else" if head == "else" else ("else " if i else "") + f"if ({head})" if x[0] == "if" else f"while ({head})" if x[0] == "while" else head
                    short = x[0] != "try" and len(block) == 1 and block[0][0] in ("step", "mark", "leave") and len(x[1]) == 1
                    out += [pad + text, self.source(block, pad + "    ")] if short else [pad + text, pad + "{", self.source(block, pad + "    "), pad + "}"]
                if x[0] == "do":
                    out.append(f"{pad}while (n < 0);")
        return "\n".join(out)

    def run(self, env, items=None):
        """\"mark" when the marked statement runs, else how the block ends (None at its end). Each loop runs one time."""
        for x in self.tree if items is None else items:
            end = None
            if x[0] == "mark":
                return "mark"
            if x[0] == "leave":
                return x[1]
            if x[0] == "set":
                self.state = x[1]
            if x[0] == "if":
                block = next((b for head, b in x[1] if head == "else" or holds(head, env)), [])
                end = self.run(env, block)
            elif x[0] == "switch":
                block = next((b for labels, b in x[1] if any(chosen(v, env) for v in labels)), [])
                end = self.run(env, block)
                end = None if end == "break" else end
            elif x[0] == "try":
                end = self.run(env, x[1][0][1])
                end = self.run(env, x[1][1][1]) if end == "throw" else end
            elif x[0] in ("loop", "while", "do"):
                end = self.run(env, x[1][0][1]) if x[0] != "while" or holds(x[1][0][0], env) else None
                end = None if end in ("break", "continue") else end
            elif x[0] == "using":
                end = self.run(env, x[1][0][1])
            elif x[0] == "each":
                end = "throw" if holds(x[1], env) else None
            elif x[0] == "chosen":
                end = self.run(env, x[1][0][1]) if holds(x[1][0][0][1], env) else None
                end = None if end in ("break", "continue") else end
            if end:
                return end
        return None


def chosen(label, env):
    if isinstance(label, str) and " when " in label:
        value, condition = label.split(" when ")
        return env["k"] == int(value) and holds(condition, env)
    return label in ("default", env["k"])


def holds(condition, env):
    text = condition.replace("&&", " and ").replace("||", " or ")
    return bool(eval(re.sub(r"!(?!=)", " not ", text).strip(), {"__builtins__": {}}, env))


def text_holds(dsl, env):
    """The conditions of a text: whether what it states occurs."""
    lines = [x.strip() for x in dsl.split("\n")]
    return all(holds(re.sub(r"^(?:when|require) | else .*$|:$", "", x), env) for x in lines if x.startswith(("when ", "require ")))


ENVIRONMENTS = [dict(a=bool(i & 1), b=bool(i & 2), c=bool(i & 4), d=bool(i & 8), k=k) for i in range(16) for k in range(5)]
SIGNATURE = "(Order order, bool a, bool b, bool c, bool d, int k, int n, List<int> xs)"


STATEMENTS = [
    "ACT", "if (x) { ACT }", "foreach (var o in orders[c.Id]) { ACT }", "var q = orders.Where(o => o.X > 1).ToList(); ACT", "CALL ACT", "return x ? 1 : 2;",
    "try { ACT CALL } catch (E e) when (e.X == 1) { throw; } finally { CALL }", "switch (order.Status) { case OrderStatus.Draft: ACT break; default: CALL return; }",
    "using var t = _db.Begin(); ACT t.Commit();", "orders.ForEach(o => { if (o.X) { return; } ACT });", "var f = (int i) => { ACT }; f(1);", "void L() { ACT } L();", "lock (_l) { ACT }",
    "for (var i = 0; i < 3; i++) { ACT CALL }", "order = order with { Status = OrderStatus.Approved };", "_ = Task.Run(async () => { CALL ACT });",
    "var s = order switch { { Status: OrderStatus.Draft } => 1, _ => throw new E() }; ACT", "do { ACT } while (x);", "var n = new Order { Status = OrderStatus.Approved, Lines = { new Line() } };",
    "_bus.Publish(new E { A = order.Id }); ACT", "", ";", "if (x) ACT else CALL", "yield return order; ACT",
    "var d = new Dictionary<int, Func<Task>> { [1] = async () => { CALL }, [2] = () => null }; ACT", "goto L; L: ACT", "checked { ACT }", "unsafe { ACT }", "await foreach (var o in Get()) { ACT }",
    "throw new E(); ",
    "if (x) { CALL }", "if (order.Status == OrderStatus.Draft) { CALL } else { throw new E(); }"]
MEMBERS = {
    "Block": "public async Task M(Order order, C c, bool x) { BODY }", "Arrow": "public Task M(Order order, C c, bool x) => _s.Run(async () => { BODY });",
    "Wrapped": "public async Task M(Order order, C c, bool x) { await _s.Run(async () => { BODY }); }",
    "Short": "public void M(Order order, C c, bool x) => SHORT;", "Twice": "public Task M(Order order) => _s.Run(() => _t.Run(async (a, i) => { BODY }, 1), () => { BODY });",
    "Old": "public Task M(Order order) => _s.Run(delegate { BODY });", "Made": "public object M(Order order) => new X { F = () => { BODY }, G = 1 };",
    "Cases": "public Task M(Order order, int k) => k switch { 1 => A(() => { BODY }), _ => B(async () => { BODY }) };", "Ctor": "public Svc(Order order, C c) : base(c) { BODY }",
    "RegionEnd": "#region Orders; Draft => Approved\n    public async Task M(Order order, C c, bool x) { BODY }\n    #endregion", "RegionOpen": "#region {Orders} => (x\n    public async Task M(Order order, C c, bool x) { BODY }\n    #endregion",
    "DelegateRegion": "[Inject] public Svc(Order order, C c, bool x) : base(\n#region a } b\n        delegate { BODY }) { }",
    "Region": "#region Orders => Mail\n    public async Task M(Order order, C c, bool x) { BODY }\n    #endregion", "Inject": "[Inject] public Svc(Order order, C c, bool x) : base(o => o.UseIt(), Of(() => c)) { BODY }",
    "Delegate": "[Inject] public Svc(Order order, C c, bool x) : base(delegate { BODY }) { }", "DelegateArg": "[Inject] public Svc(Order order, C c, bool x) : base(c, delegate (int i) { BODY }) { }",
    "CtorBase": "public Svc(Order order) : base(order) => Run(() => { BODY });", "GenericMade": "public Task<T> M<T>(Order order) where T : class => Add(new Order { Status = OrderStatus.Approved }, () => { BODY });",
    "CtorShort": "public Svc(Order order) => _x = () => { BODY };", "Prop": "public int P { get { BODY } set { BODY } }", "PropShort": "public int P { get => R(() => { BODY }); init => _p = value; }",
    "PropLambda": "public Action P => () => { BODY };", "Field": "private readonly Action _f = () => { BODY };",
    "Fields": "private static readonly Dictionary<int, Action<Order>> _f = new() { [1] = order => { BODY }, [2] = order => SHORT };", "Index": "public int this[int i] { get { BODY } }",
    "Operator": "public static Svc operator +(Svc a, Order order) { BODY }", "OperatorShort": "public static implicit operator Svc(Order order) => R(() => { BODY });",
    "Types": "public async Task<T> M<T>(Order order, Func<T, Task<int>> f) where T : class, new() { BODY }",
    "Generic": "public Task<T> M<T>(Order order) where T : class => _s.Run<T>(async t => { BODY });", "Local": "public void M(Order order) { async Task L(int i) => await R(() => { BODY }); L(1); }",
    "Nested": "private class In { public void M(Order order) => R(() => { BODY }); }", "Explicit": "Task IX.M(Order order) => _s.Run(async () => { BODY });",
    "Attribute": '[Http("a", Order = 1)] public Task M([From] Order order, int k = 3) => R(() => { BODY });', "Tuple": "public (int A, Order B) M(Order order) => (1, R(() => { BODY }));",
    "Choice": "public Task M(Order order, bool x) => x ? R(() => { BODY }) : _s.Run(async () => { BODY });",
    "Query": "public object M(List<Order> orders) => from order in orders where order.X select R(() => { BODY });", "Partial": "partial void M(Order order);",
    "Event": "public event Action E { add { BODY } remove { BODY } }", "Dtor": "~Svc() { BODY }", "Chain": "public Task M(Order order) => _s.A(x => x.B).C(() => { BODY }).D(async y => { BODY });"}


class PathTests(unittest.TestCase):
    def domain(self, extra, context=lambda text: text, schema=lambda text: text):
        tmp, src = with_extra(TD.FIXTURE, "Access/OrderAccess.cs", extra)
        self.addCleanup(tmp.cleanup)
        for path, change in ((src / "Data" / "AppDbContext.cs", context), (None, schema)):
            if path is None:
                ws = TD.Workspace(source=src)
                self.addCleanup(ws.close)
                path = ws.onto / "data-stores" / "domainfixture" / "schema.json"
            path.write_text(change(path.read_text(encoding="utf-8")), encoding="utf-8")
        code, _, err = ws.run()
        self.assertEqual(code, 0, err)
        model = ws.model()
        one_of_two(self, model)
        return model

    def behaviour(self, extra, files=()):
        tmp, src = with_extra(TB.FIXTURE, "Managers/OrderManager.cs", extra)
        self.addCleanup(tmp.cleanup)
        for name, text in dict(files).items():
            (src / name).write_text(text, encoding="utf-8")
        ws = TB.Workspace(source=src)
        self.addCleanup(ws.close)
        code, _, err = ws.run()
        self.assertEqual(code, 0, err)
        model = ws.model()
        one_of_two(self, model)
        return model

    def one(self, model, prefix):
        hits = [r for r in model["rules"] if r["id"].startswith(prefix)]
        self.assertEqual(len(hits), 1, f"{prefix}: {[r['id'] for r in hits]}")
        return hits[0]

    # 2026-12-24.rule_dsl_column/T-21
    def test_path_to_a_statement(self):
        model, write = self.domain(PATH_ACCESS), "set Order.Status = OrderStatus.Approved"
        found = {m: TD.rule(model, f"transition:Order.Status->Approved@OrderAccess.{m}") for m in
                 ("Sections", "Choice", "Missing", "Fill", "Kinds", "Plain", "Stop", "Deep", "Items", "Count", "Turns", "Each", "Chain", "Named", "Found", "After", "Inner", "Lambda")}
        texts_ = {"Sections": "when to == OrderStatus.Approved\nwhen order.Total != 0", "Plain": "", "Stop": "when order.Paid > 0", "Items": "when order.Paid != 0",
                  "Turns": "", "Found": "require order != null else throw KeyNotFoundException", "After": "", "Lambda": ""}
        for m, path in texts_.items():
            self.assertEqual(found[m].get("dsl"), "\n".join(x for x in (f"on OrderAccess.{m}", path, write) if x), found[m])
        for m, part in {"Choice": "`?`", "Missing": "`??`", "Fill": "`??`", "Kinds": "`switch`", "Deep": "can leave", "Count": "loop", "Each": "list", "Chain": "list", "Named": "loop", "Inner": "local function"}.items():
            self.assertIn(part, found[m].get("dsl_gap", found[m].get("dsl")), m)

        model = self.behaviour(PATH_MANAGER)
        self.assertEqual(self.one(model, "route:OrderManager.Settle").get("dsl"), "on OrderManager.Settle\nwhen order.Total != 0\nroute\n"
                         "  order.Paid > 5: call MailAccess.Send\n  other: call PaymentAccess.Charge")
        self.assertIn("loop", self.one(model, "gate:OrderManager.Repeat->MailAccess.Send").get("dsl_gap", ""))
        self.assertIn("`?`", self.one(model, "gate:OrderManager.Test->PaymentAccess.Charge").get("dsl_gap", ""))
        self.assertEqual(self.one(model, "gate:OrderManager.Within->MailAccess.Send").get("dsl"), "on OrderManager.Within\nwhen order.Total != 0\nwhen a\ncall MailAccess.Send")
        self.assertEqual(self.one(model, "gate:OrderManager.Within->AuditAccess.Log").get("dsl"), "on OrderManager.Within\nwhen a\ncall AuditAccess.Log")
        self.assertIn("lambda", self.one(model, "reject:OrderManager.Within").get("dsl_gap", ""))
        self.assertIn("more than the record holds", self.one(model, "route:OrderManager.Alarm").get("dsl_gap", ""))

        model = self.domain("""
    public async Task Tell(Order order, bool quiet)
    {
        order.Status = OrderStatus.Approved;
        if (quiet) { order.Total = 5; return; }
        await _mediator.Publish(new OrderSubmitted(order.Id));
    }
""")
        self.assertEqual(self.one(model, "reaction:Order.Status->Approved=>OrderSubmitted").get("dsl"),
                         "on OrderAccess.Tell\nwhen Order.Status == OrderStatus.Approved\nwhen !quiet\npublish OrderSubmitted")

    # 2026-12-24.rule_dsl_column/T-22
    def test_catch_blocks_and_validators(self):
        model = self.behaviour(CATCH_MANAGER, {"Contracts/BlockValidators.cs": BLOCK_VALIDATORS})
        self.assertIn("more than the record holds", self.one(model, "sequence:OrderManager.Maybe@catch").get("dsl_gap", ""))
        first, second = [r for r in model["rules"] if r["id"].startswith("sequence:OrderManager.Second@catch")][:2]
        if "MailAccess.Send" in first["undoes"]:
            first, second = second, first
        self.assertEqual(first.get("dsl"), "on OrderManager.Second\ncall PaymentAccess.Charge\n  on exception PaymentFailedException:\n    call OrderAccess.Cancel\n    throw")
        self.assertIn("`PaymentFailedException`", second.get("dsl_gap", ""))
        self.assertIn("more than the record holds", self.one(model, "sequence:OrderManager.Partly@catch").get("dsl_gap", ""))
        self.assertEqual(self.one(model, "derive:OrderManager.Twofold").get("dsl"), "on OrderManager.Twofold\nwhen a\ncall PaymentAccess.Charge(amount: order.Total * 2)")
        for name in ("RushValidator", "SetValidator", "StrictValidator"):
            self.assertIn("own condition", self.one(model, f"reject:PlaceOrderRequest@{name}").get("dsl_gap", ""), name)
        self.assertEqual(self.one(model, "reject:PlaceOrderRequest@FlatValidator").get("dsl"), "every PlaceOrderRequest:\n  require Quantity < 5 else stop")

    # 2026-12-24.rule_dsl_column/T-23
    def test_random_method_bodies(self):
        rnd = random.Random(20261224)
        write = "order.Status = OrderStatus.Approved;"
        bodies = {f"Made{i}": Body(rnd, write) for i in range(120)}
        model = self.domain("".join(f"\n    public void {n}{SIGNATURE}\n    {{\n{b.source()}\n    }}\n" for n, b in bodies.items()))
        stated = 0
        for name, body in bodies.items():
            rule = TD.rule(model, f"transition:Order.Status->Approved@OrderAccess.{name}")
            if "dsl" not in rule:
                continue
            stated += 1
            for env in ENVIRONMENTS:
                self.assertEqual(text_holds(rule["dsl"], env), body.run(env) == "mark", f"{env}\n{body.source()}\n{rule['dsl']}")
        self.assertGreater(stated, 25)

        calls = {f"Made{i}": Body(rnd, "await _mail.Send(order.Id);", ()) for i in range(80)}
        model = self.behaviour("".join(f"\n    public async Task {n}{SIGNATURE}\n    {{\n{b.source()}\n    }}\n" for n, b in calls.items()))
        rules, checked = {}, 0
        for r in model["rules"]:
            rules.setdefault(re.split(r"->|#|@", r["id"].split(":", 1)[1])[0].split(".")[-1], []).append(r)
        for name, body in calls.items():
            own = rules.get(name, [])
            if not any(r["kind"] == "gate" for r in own) or any("dsl" not in r for r in own):
                continue
            checked += 1
            for env in ENVIRONMENTS:
                gate = all(text_holds(r["dsl"], env) for r in own if r["kind"] == "gate")
                stopped = any(text_holds(re.sub(r"(?m)^( *)require .*$", "", r["dsl"]), env) and not text_holds(r["dsl"], env) for r in own if r["kind"] == "reject")
                self.assertEqual(gate and not stopped, body.run(env) == "mark", f"{env}\n{body.source()}\n" + "\n".join(r["dsl"] for r in own))
        self.assertGreater(checked, 10)

        # a check between other statements, and an event after state changes
        checks = {f"Made{i}": Body(rnd, f'if (order.Paid > order.Total + {i + 1000}) throw new ArgumentException("x"); order.Total = 3;') for i in range(60)}
        events = {f"Sent{i}": Body(rnd, f"_mediator.Publish(new Sent{i}Event(1));", (), ("set", "set")) for i in range(140)}
        model = self.domain("".join(f"\n    public void {n}{SIGNATURE}\n    {{\n{b.source()}\n    }}\n" for n, b in {**checks, **events}.items()))
        found, sent = 0, 0
        for r in model["rules"]:
            if r["kind"] == "invariant" and "dsl" in r and r.get("throws") == "ArgumentException":
                body, lines = checks[r["dsl"].split("\n")[0].split(".")[-1]], r["dsl"].split("\n")
                found += 1
                self.assertIn("order.Paid > order.Total", lines[-1])
                for env in ENVIRONMENTS:
                    self.assertEqual(text_holds("\n".join(lines[:-1]), env), body.run(env) == "mark", f"{env}\n{body.source()}\n{r['dsl']}")
            if r["kind"] == "reaction" and "dsl" in r and r["event"].startswith("Sent"):
                name = r["event"][:-5]
                body, change = events[name], TD.rule(model, r["transition"])
                sent += 1
                path = "\n".join(x for x in r["dsl"].split("\n") if "Order.Status ==" not in x) + "\n" + change.get("dsl", "")  # without a text, the event states every exit
                for env in ENVIRONMENTS:
                    body.state = None
                    ran = body.run(env) == "mark"
                    self.assertEqual(text_holds(path, env), ran, f"{env}\n{body.source()}\n{r['dsl']}")
                    if ran:
                        self.assertEqual(body.state, change["value"], f"{env}\n{body.source()}\n{r['dsl']}")
        self.assertGreater(found, 12)
        self.assertGreater(sent, 5)

    # 2026-12-24.rule_dsl_column/T-24
    def test_words_and_definitions(self):
        for word in ("CURRENT_DATE", "current_time", "LOCALTIMESTAMP", "CURRENT_USER", "SESSION_USER", "SYSTEM_USER", "user"):
            with self.assertRaises(TEXT.Gap, msg=word) as c:
                TEXT.from_sql(f"((due_on >= {word}) OR (total = (0)::numeric))")
            self.assertIn(word.upper(), str(c.exception).upper())
        self.assertEqual(TEXT.from_sql('"current_date" > [user]'), "current_date > user")
        point = {"source": "database", "table": "s.order", "constraint": "ck", "text": "x", "provenance": "declared"}
        rule = RM.make_rule("invariant", "Order", where="ck", governs=[{"type": "table", "ref": "s.order"}], enforced_at=[point])
        same = TEXT.text(dict(rule, condition="(closed_at IS NULL)"), conditions=["(closed_at IS NULL)", "closed_at IS NULL"])
        self.assertIn("require closed_at == null else stop", same.get("dsl", ""))
        self.assertIn("different", TEXT.text(dict(rule, condition="(closed_at IS NULL)"), conditions=["(closed_at IS NULL)", "closed_at IS NOT NULL"]).get("dsl_gap", ""))
        tmp, src = with_extra(TD.FIXTURE, "Access/OrderAccess.cs", "")
        self.addCleanup(tmp.cleanup)
        hits = [p for p in src.rglob("*.cs") if "ck_order_closed" in p.read_text(encoding="utf-8")]
        self.assertTrue(hits)
        text = hits[0].read_text(encoding="utf-8")
        changed = text.replace("closed_at IS NULL OR status = 'Closed'", "closed_at IS NOT NULL OR status = 'Open'")
        self.assertNotEqual(changed, text)
        hits[0].write_text(changed, encoding="utf-8")
        ws = TD.Workspace(source=src)
        self.addCleanup(ws.close)
        self.assertEqual(ws.run()[0], 0)
        self.assertIn("different", TD.rule(ws.model(), "invariant:Order@ck_order_closed").get("dsl_gap", ""))
        tmp, src = with_extra(TD.FIXTURE, "Access/OrderAccess.cs", """
    public void Cap(Order order)
    {
        if (order.Paid > order.Total + 7) { order.Total = 7; }
        order.Status = OrderStatus.Approved;
    }
""")
        self.addCleanup(tmp.cleanup)
        ws = TD.Workspace(source=src)
        self.addCleanup(ws.close)
        self.assertEqual(ws.run()[0], 0)
        found = [r for r in ws.model()["rules"] if r.get("condition") == "order.Paid > order.Total + 7"]
        self.assertEqual(len(found), 1)
        self.assertIn("a part of the method", found[0].get("dsl_gap", ""))  # the method goes on: it does not skip

    def left_out(self, ws, value, found):
        """Run the command: no file has the value, in any form, and the fixed word is there when the code had the value."""
        code, _, err = ws.run()
        self.assertEqual(code, 0, f"{value!r}: {err}")
        text = "\n".join(" ".join(p.read_text(encoding="utf-8").split()) for p in ws.folder.rglob("*") if p.is_file())
        once = json.dumps(value)[1:-1]
        for form in (value, once, json.dumps(once)[1:-1]):
            self.assertNotIn(" ".join(form.split()), text)
            self.assertNotIn(form, err)
        self.assertEqual("configuration_value_left_out" in text, found, value)

    # 2026-12-24.rule_dsl_column/T-25
    def test_escaped_configuration_value(self):
        for module, file in ((TD, "Access/OrderAccess.cs"), (TB, "Managers/OrderManager.cs")):
            act = "order.Status = OrderStatus.Approved;" if module is TD else "if (order.Paid > 1) { await _mail.Send(order.Id); }"
            for value, found in (("C:\\exports\\orders-7f3", True), ("C:\\other\\place-1", False)):
                extra = f'\n    public async Task Export(Order order, string path)\n    {{\n        if (path == @"C:\\exports\\orders-7f3") {{ order.Total = 1; return; }}\n        {act}\n    }}\n'
                tmp, src = with_extra(module.FIXTURE, file, extra)
                self.addCleanup(tmp.cleanup)
                (src / "appsettings.Export.json").write_text(json.dumps({"Export": {"Folder": value}}), encoding="utf-8")
                ws = module.Workspace(source=src)
                self.addCleanup(ws.close)
                self.left_out(ws, value, found)

    # 2026-12-24.rule_dsl_column/T-26
    def test_a_value_from_a_call(self):
        whole = {"Plain": "_pricing.Quote(q, t)", "Waited": "await _pricing.Quote(q, t)", "Bare": "(await _pricing.Quote(q, t).ConfigureAwait(false))"}
        partly = {"Times": "_pricing.Quote(q, t) * 1.21m", "Round": "Math.Round(_pricing.Quote(q, t), 2)", "Part": "(await _customers.Get(1)).Total",
                  "Not": "!_pricing.Quote(q, t)", "Else": "_pricing.Quote(q, t) ?? 0", "Member": "_pricing.Quote(q, t).Total", "Cast": "(int)_pricing.Quote(q, t)"}
        code = "".join(f"\n    public async Task {n}(int q, string t)\n    {{\n        var price = {v};\n        await _payments.Charge(1, price);\n    }}\n"
                       for n, v in {**whole, **partly}.items())
        code += """
    public async Task Twice(List<int> qs)
    {
        foreach (var q in qs) { var price = _pricing.Quote(q, "a"); await _payments.Charge(1, price); }
        foreach (var q in qs) { var price = _customers.Get(q); await _orders.Create(q, price); }
    }
    public async Task Later(List<int> qs)
    {
        var price = _pricing.Quote(1, "a");
        foreach (var q in qs) { await _payments.Charge(q, price); price = 0; }
    }
    public async Task Above(int q, bool a)
    {
        if (a) return;
        var price = _pricing.Quote(q, "a");
        if (q > 1) { await _payments.Charge(1, price); }
    }
"""
        model = self.behaviour(code)
        for name in whole:
            self.assertEqual(self.one(model, f"derive:OrderManager.{name}->PaymentAccess.Charge").get("dsl"),
                             f"on OrderManager.{name}\ncall price = PricingEngine.Quote\ncall PaymentAccess.Charge(amount: price)")
        for name in partly:
            self.assertIn("calculates `price`", self.one(model, f"derive:OrderManager.{name}->PaymentAccess.Charge").get("dsl_gap", ""), name)
        for target in ("PaymentAccess.Charge", "OrderAccess.Create"):
            self.assertIn("more than one `price`", self.one(model, f"derive:OrderManager.Twice->{target}").get("dsl_gap", ""))
        self.assertEqual(self.one(model, "derive:OrderManager.Above->PaymentAccess.Charge").get("dsl"),
                         "on OrderManager.Above\ncall price = PricingEngine.Quote\nwhen q > 1:\n  call PaymentAccess.Charge(amount: price)")
        self.assertIn("changes `price`", self.one(model, "derive:OrderManager.Later->PaymentAccess.Charge").get("dsl_gap", ""))

    # 2026-12-24.rule_dsl_column/T-27
    def test_more_forms_of_a_path(self):
        model, write = self.domain("""
    public void Guarded(Order order, OrderStatus to)
    {
        switch (to)
        {
            case OrderStatus.Closed when order.Paid < 5: order.Total = 1; break;
            case OrderStatus.Closed: order.Status = OrderStatus.Approved; break;
        }
    }
    public void Apart(Order order, OrderStatus to)
    {
        switch (to)
        {
            case OrderStatus.Draft when order.Paid < 5: order.Total = 1; break;
            case OrderStatus.Closed: order.Status = OrderStatus.Approved; break;
        }
    }
    public void Kept(Order order) { Action mark = () => { order.Status = OrderStatus.Approved; }; if (order.Paid > 0) mark(); }
    public void Kept2(Order order) { Action mark; mark = () => order.Status = OrderStatus.Approved; if (order.Paid > 0) mark(); }
    public void Hooked(Order order) { _bus.Received += (s, e) => { order.Status = OrderStatus.Approved; }; }
    public void Found(List<Order> orders) { orders.FindAll(IsOpen).ForEach(order => { order.Status = OrderStatus.Approved; }); }
    public void Passed(Order order) { _db.Run(() => { order.Status = OrderStatus.Approved; }); }
"""), "set Order.Status = OrderStatus.Approved"
        found = {m: TD.rule(model, f"transition:Order.Status->Approved@OrderAccess.{m}") for m in ("Guarded", "Apart", "Kept", "Kept2", "Hooked", "Found", "Passed")}
        self.assertEqual(found["Apart"].get("dsl"), f"on OrderAccess.Apart\nwhen to == OrderStatus.Closed\n{write}")
        self.assertEqual(found["Passed"].get("dsl"), f"on OrderAccess.Passed\n{write}")
        for m, part in {"Guarded": "earlier `case`", "Kept": "lambda", "Kept2": "lambda", "Hooked": "lambda", "Found": "list"}.items():
            self.assertIn(part, found[m].get("dsl_gap", ""), m)
        model = self.behaviour("""
    public async Task Again(Order order, bool a, bool b)
    {
        if (b) { do { if (a) break; order.Total++; } while (await _mail.Send(order.Id)); }
    }
    public async Task Notify(Order order, bool a, bool b)
    {
        Func<Task> notify = async () => { if (a) { await _mail.Send(order.Id); } };
        if (b) await notify();
    }
""")
        self.assertIn("can leave", self.one(model, "gate:OrderManager.Again->MailAccess.Send").get("dsl_gap", ""))
        self.assertIn("lambda", self.one(model, "gate:OrderManager.Notify->MailAccess.Send").get("dsl_gap", ""))

    # 2026-12-24.rule_dsl_column/T-28
    def test_request_checks_through_the_scanners(self):
        model = self.behaviour("", {"Contracts/PlaceOrderRequest.cs": """using System.ComponentModel.DataAnnotations;
namespace Shop.Contracts;
public class PlaceOrderRequest
{
    [Range(1, 100)]
    public int Quantity { get; set; }
    [Range(1, 9)]
    public int? Rank { get; set; }
    public decimal? Discount { get; set; }
    public int? Code { get; set; }
    public int Count { get; set; }
}
""", "Contracts/MoreValidators.cs": """using FluentValidation;
namespace Shop.Contracts;
public class MoreValidator : AbstractValidator<PlaceOrderRequest>
{
    public MoreValidator()
    {
        RuleFor(x => x.Discount).LessThanOrEqualTo(40);
        RuleFor(x => x.Code).NotEmpty();
        RuleFor(x => x.Count).NotEmpty();
        RuleFor(x => x.Quantity).LessThan(Limits.P);
    }
}
"""})
        self.assertEqual(self.one(model, "reject:PlaceOrderRequest.Quantity@Range").get("dsl"), "every PlaceOrderRequest:\n  require Quantity >= 1 && Quantity <= 100 else stop")
        self.assertEqual(self.one(model, "reject:PlaceOrderRequest.Rank@Range").get("dsl"), "every PlaceOrderRequest:\n  require Rank == null || (Rank >= 1 && Rank <= 9) else stop")
        self.assertEqual(self.one(model, "reject:PlaceOrderRequest@MoreValidator").get("dsl"), "every PlaceOrderRequest:\n  require Discount == null || Discount <= 40 else stop\n"
                         "  require Code != null else stop\n  require Count != 0 else stop\n  require Quantity < Limits.P else stop")

    # 2026-12-24.rule_dsl_column/T-29
    def test_checks_and_events_after_other_statements(self):
        model = self.domain("""
    public void Settle(Order order, bool force)
    {
        if (force) { order.Status = OrderStatus.Closed; return; }
        if (order.Paid > order.Total + 1) throw new InvalidOperationException("x");
        order.Status = OrderStatus.Closed;
    }
    public void Sort(Order order, OrderStatus to)
    {
        switch (to)
        {
            case OrderStatus.Closed:
                if (order.Paid > order.Total + 2) throw new InvalidOperationException("x");
                order.Status = OrderStatus.Closed;
                break;
            case OrderStatus.Draft:
                order.Status = OrderStatus.Draft;
                break;
        }
    }
    public void Decide(Order order, bool ok)
    {
        if (ok) { order.Status = OrderStatus.Approved; _mediator.Publish(new Accepted(1)); }
        else { order.Status = OrderStatus.Draft; _mediator.Publish(new Refused(1)); }
    }
    public void Over(Order order) { order.Status = OrderStatus.Approved; order.Status = OrderStatus.Closed; _mediator.Publish(new Ended(1)); }
    public void Before(Order order) { _mediator.Publish(new Started(1)); order.Status = OrderStatus.Approved; }
    public void Caught(Order order)
    {
        try { if (order.Paid > order.Total + 3) throw new InvalidOperationException("x"); order.Status = OrderStatus.Cancelled; }
        catch (InvalidOperationException) { order.Total = 0; }
    }
    public void Again(Order order)
    {
        try { if (order.Paid > order.Total + 4) throw new InvalidOperationException("x"); order.Status = OrderStatus.Cancelled; }
        catch (InvalidOperationException) { order.Total = 0; throw; }
    }
    public void Perhaps(Order order, bool a) { if (a) { order.Status = OrderStatus.Approved; } _mediator.Publish(new Seen(1)); }
""")
        checks = {r["condition"][-1]: r for r in model["rules"] if r["kind"] == "invariant" and r.get("condition", "").startswith("order.Paid > order.Total +")}
        self.assertEqual(checks["1"].get("dsl"), "on OrderAccess.Settle\nwhen !force\nrequire !(order.Paid > order.Total + 1) else throw InvalidOperationException")
        self.assertEqual(checks["2"].get("dsl"), "on OrderAccess.Sort\nwhen to == OrderStatus.Closed\nrequire !(order.Paid > order.Total + 2) else throw InvalidOperationException")
        self.assertIn("`catch`", checks["3"].get("dsl_gap", ""))
        self.assertIn("else throw InvalidOperationException", checks["4"].get("dsl", ""))
        self.assertEqual(TD.rule(model, "transition:Order.Status->Cancelled@OrderAccess.Caught").get("dsl"),
                         "on OrderAccess.Caught\nwhen !(order.Paid > order.Total + 3)\nset Order.Status = OrderStatus.Cancelled")
        self.assertEqual(TD.rule(model, "transition:Order.Status->Cancelled@OrderAccess.Again").get("dsl"),
                         "on OrderAccess.Again\nrequire !(order.Paid > order.Total + 4) else throw InvalidOperationException\nset Order.Status = OrderStatus.Cancelled")
        event = lambda value, name: TD.rule(model, f"reaction:Order.Status->{value}=>{name}")
        text = "on OrderAccess.{}\nwhen Order.Status == OrderStatus.{}\n{}publish {}"
        self.assertEqual(event("Approved", "Accepted").get("dsl"), text.format("Decide", "Approved", "when ok\n", "Accepted"))
        self.assertEqual(event("Draft", "Refused").get("dsl"), text.format("Decide", "Draft", "when !ok\n", "Refused"))
        self.assertEqual(event("Closed", "Ended").get("dsl"), text.format("Over", "Closed", "", "Ended"))
        self.assertIn("before the event", event("Approved", "Seen").get("dsl_gap", ""))
        ids = [r["id"] for r in model["rules"]]
        for value, name in (("Draft", "Accepted"), ("Approved", "Refused"), ("Approved", "Ended"), ("Approved", "Started")):
            self.assertNotIn(f"reaction:Order.Status->{value}=>{name}", ids)

    # 2026-12-24.rule_dsl_column/T-30
    def test_code_that_the_text_cannot_show(self):
        filtered = "modelBuilder.Entity<Order>().HasQueryFilter(o => !o.IsDeleted);"
        model = self.domain("""
    public int Kinds(Order order) { switch (order.Status) { case OrderStatus.Draft: return 1; case OrderStatus.Closed or OrderStatus.Submitted: return 2; } return 3; }
    public int Nested(Order order, int k) { switch (order.Status) { case OrderStatus.Draft: switch (k) { case Limits: return 1; } return 1; } return 3; }
    public int Compared(Order order) { if (order.Status == OrderStatus.Draft) return 1; if (order.Status is OrderStatus.Closed or OrderStatus.Submitted) return 2; return 3; }
    public int Read(Order order) { if (order.Status == OrderStatus.Draft) return 1; Write(order.Status); return 3; }
""", context=lambda text: text.replace(filtered, "if (Database.IsSqlite()) { " + filtered + " }"),
                            schema=lambda text: text.replace("= 'Closed'::text))\", \"enforced\": true", "= 'Closed'::text))\", \"enforced\": false"))
        self.assertIn("own condition", TD.rule(model, "visibility:Order@query-filter").get("dsl_gap", ""))
        self.assertIn("does not enforce", TD.rule(model, "invariant:Order@ck_order_closed").get("dsl_gap", ""))
        state = lambda m: TD.rule(model, f"state-dependent:Order.Status@OrderAccess.{m}")
        self.assertIn("other values", state("Kinds").get("dsl_gap", ""))
        self.assertIn("other values", state("Compared").get("dsl_gap", ""))
        for m in ("Nested", "Read"):
            self.assertEqual(state(m).get("dsl"), f"on OrderAccess.{m}\ndepends on Order.Status: OrderStatus.Draft")

        model = self.behaviour("""
    public async Task Layers(Order order)
    {
        try
        {
            try { await _payments.Charge(order.Id, 1); } catch (TimeoutException) { await _mail.Send(order.Id); }
            await _shipping.Ship(order.Id);
        }
        catch (Exception) { await _orders.Cancel(order.Id); }
    }
    public async Task Own(Order order)
    {
        try { await _payments.Charge(order.Id, 1); if (order.Total > 5) throw new InvalidOperationException("x"); }
        catch (InvalidOperationException) { await _orders.Cancel(order.Id); }
    }
    public async Task Also(Order order)
    {
        try { await _payments.Charge(order.Id, 1); }
        catch (Exception) { await _orders.Cancel(order.Id); await Undo(order); }
    }
    private async Task Undo(Order order) { await _mail.Send(order.Id); }
""")
        inner, outer = sorted((r for r in model["rules"] if r["id"].startswith("sequence:OrderManager.Layers")), key=lambda r: "OrderAccess.Cancel" in r["undoes"])
        self.assertIn("on exception TimeoutException", inner.get("dsl", ""))
        for r in (outer, self.one(model, "sequence:OrderManager.Own"), self.one(model, "sequence:OrderManager.Also")):
            self.assertIn("more than the record holds", r.get("dsl_gap", ""), r["id"])
        self.assertIn("`catch`", self.one(model, "reject:OrderManager.Own").get("dsl_gap", ""))

        for module, file in ((TD, "Access/OrderAccess.cs"), (TB, "Managers/OrderManager.cs")):
            act = "order.Status = OrderStatus.Approved;" if module is TD else "if (order.Paid > 1) { await _mail.Send(order.Id); }"
            tmp, src = with_extra(module.FIXTURE, file, f'\n    public async Task Export(Order order, string path)\n    {{\n        if (path == "tab\\there-77xyz") {{ order.Total = 1; return; }}\n        {act}\n    }}\n')
            self.addCleanup(tmp.cleanup)
            (src / "appsettings.Export.json").write_text(json.dumps({"Export": {"Folder": "tab\there-77xyz"}}), encoding="utf-8")
            ws = module.Workspace(source=src)
            self.addCleanup(ws.close)
            self.left_out(ws, "tab\there-77xyz", True)

    # 2026-12-24.rule_dsl_column/T-31
    def test_facts_that_are_not_certain_in_the_domain_layer(self):
        model = self.domain("""
    public OrderDto Copy(long id) { return new OrderDto { Status = OrderStatus.Draft }; }
    public void Fill(OrderDto dto) { dto.Status = OrderStatus.Closed; if (dto.Status == OrderStatus.Draft) return; _mediator.Publish(new Filled(1)); }
    public void Check(OrderDto dto) { if (dto.Paid < dto.Total) throw new InvalidOperationException("x"); dto.Status = OrderStatus.Closed; }
    public async Task Either(int k, long id)
    {
        if (k == 1) { var e = await _db.Orders.FindAsync(id); e.Status = OrderStatus.Approved; }
        else { var e = await _db.Invoices.FindAsync(id); e.StatusCode = "paid"; }
    }
    public async Task Three(int k, long id)
    {
        if (k == 1) { var e = await _db.Orders.FindAsync(id); e.Status = OrderStatus.Approved; }
        else if (k == 2) { var e = await _db.Invoices.FindAsync(id); e.StatusCode = "paid"; }
        else { var e = await _db.Orders.FindAsync(id); e.Paid = 0; }
    }
    public async Task Parent(long id) { var o = await _db.Orders.Where(x => x.Id == id).Select(x => x.Copy).FirstAsync(); o.Status = OrderStatus.Approved; }
    public void Asked(Request request) { var o = request.Orders.First(); o.Status = OrderStatus.Approved; }
    public async Task Known(long id) { var o = await _db.Orders.Include(x => x.Lines).Where(x => x.Id == id).FirstOrDefaultAsync() ?? throw new KeyNotFoundException(); o.Status = OrderStatus.Approved; }
    public void Later(Order order) { order.Status = OrderStatus.Approved; order.Status++; _mediator.Publish(new Counted(1)); }
    public void Failed(Order order, Task t) { t.ContinueWith(x => { order.Status = OrderStatus.Cancelled; }, TaskContinuationOptions.OnlyOnFaulted); }
    public int Held(Order order) { var s = order.Status; if (order.Status == OrderStatus.Draft) return 1; if (s == OrderStatus.Closed) return 2; return 3; }
    public int Shape(Order order) { if (order is { Status: OrderStatus.Closed }) return 2; if (order.Status == OrderStatus.Draft) return 1; return 3; }
    public int Kind(Order order, object k) { switch (k) { case Invoice: order.Status = OrderStatus.Submitted; break; } return 1; }
""")
        gap = lambda rid: TD.rule(model, rid).get("dsl_gap", "")
        for rid in ("transition:Order.Status->Approved@OrderAccess.Parent", "transition:Order.Status->Approved@OrderAccess.Asked"):
            self.assertIn("which entity", gap(rid), rid)
        self.assertFalse([r["id"] for r in model["rules"] if r["id"].endswith(("@OrderAccess.Copy", "@OrderAccess.Fill", "@OrderAccess.Check", "=>Filled")) or r.get("condition") == "dto.Paid < dto.Total"])
        self.assertFalse([r["id"] for r in model["rules"] if r["id"].endswith("OrderAccess.Either") and "dsl" in r])
        self.assertIn("which entity", gap("transition:Order.Status->Approved@OrderAccess.Three"))
        self.assertEqual(TD.rule(model, "transition:Order.Status->Approved@OrderAccess.Known").get("dsl"),
                         "on OrderAccess.Known\nrequire o != null else throw KeyNotFoundException\nset Order.Status = OrderStatus.Approved")
        self.assertIn("before the event", gap("reaction:Order.Status->Approved=>Counted"))
        self.assertIn("lambda", gap("transition:Order.Status->Cancelled@OrderAccess.Failed"))
        self.assertIn("`Invoice`", gap("transition:Order.Status->Submitted@OrderAccess.Kind"))
        for m in ("Held", "Shape"):
            self.assertIn("other values", gap(f"state-dependent:Order.Status@OrderAccess.{m}"), m)

        hook = """
public class SaveInterceptor : SaveChangesInterceptor
{
    public override InterceptionResult<int> SavingChanges(DbContextEventData eventData, InterceptionResult<int> result)
    {
        foreach (var entry in eventData.Context!.ChangeTracker.Entries())
        {
            if (entry.State == EntityState.Deleted) { if (entry.Entity is Order o) { o.ClosedAt = DateTimeOffset.UtcNow; } }
            if (entry.Entity is Order p) { entry.Context.Add(new Invoice { StatusCode = "new" }); }
        }
        return result;
    }
}
public class OutboxInterceptor : SaveChangesInterceptor
{
    public override InterceptionResult<int> SavingChanges(DbContextEventData eventData, InterceptionResult<int> result)
    {
        foreach (var entry in eventData.Context!.ChangeTracker.Entries<Order>()) { eventData.Context.Add(new Invoice { StatusCode = "new" }); }
        return result;
    }
}
public class SavedInterceptor : SaveChangesInterceptor
{
    public override int SavedChanges(SaveChangesCompletedEventData eventData, int result)
    {
        foreach (var entry in eventData.Context!.ChangeTracker.Entries<Order>()) { entry.Entity.Paid = 0; }
        return result;
    }
}
public class SoftInterceptor : SaveChangesInterceptor
{
    public override InterceptionResult<int> SavingChanges(DbContextEventData eventData, InterceptionResult<int> result)
    {
        foreach (var entry in eventData.Context!.ChangeTracker.Entries<Order>())
        {
            if (entry.State == EntityState.Deleted)
            {
                if (entry.Entity.Paid > 0) { entry.State = EntityState.Modified; }
                entry.Entity.IsDeleted = true;
            }
        }
        return result;
    }
}
public struct Option<T> { public bool HasValue => true; public bool All { get; set; } }
public static class ListExtensions { public static bool Any(this IEnumerable<long> list) => false; }
public class OptionAccess
{
    public void One(Order order, Option<int> x) { if (x.HasValue) { order.Status = OrderStatus.Closed; } }
    public void Two(Order order, List<long> x) { if (x.Any()) { order.Status = OrderStatus.Closed; } }
    public void Three(Order order, List<long> x) { if (x.All(y => y > 1)) { order.Status = OrderStatus.Closed; } }
}
public interface IResetAccess { Task Reset(Order order, OrderStatus status); }
public class ResetAccess : IResetAccess
{
    public async Task Reset(Order order, OrderStatus status) { if (status == OrderStatus.Draft) status = OrderStatus.Closed; order.Status = status; }
}
public class ResetManager
{
    private readonly IResetAccess _resets;
    public ResetManager(IResetAccess resets) { _resets = resets; }
    public Task Restart(Order order) => _resets.Reset(order, OrderStatus.Draft);
}
public class OrderMap : IEntityTypeConfiguration<Order>
{
    public void Configure(EntityTypeBuilder<Order> builder)
    {
        builder.OwnsOne(o => o.Address, a => { a.Property(x => x.Total).HasDefaultValue(3m); });
        builder.Property(o => o.ClosedAt).HasDefaultValue(DateTimeOffset.UtcNow);
        builder.Property(o => o.IsDeleted).HasDefaultValueSql("0");
        builder.Property(o => o.Paid).IsConcurrencyToken(false);
        builder.HasCheckConstraint("ck_joined", "paid <= total " + "OR status = 'Closed'");
        builder.HasCheckConstraint("ck_never", "paid <= total OR status <> 'Broken'");
    }
}
"""
        model = self.domain("", context=lambda text: text.replace("public class AppDbContext", hook + "\npublic class AppDbContext"))
        gap = lambda rid: TD.rule(model, rid).get("dsl_gap", "")
        self.assertNotIn("side-effect:Order.Paid@SavedInterceptor.SavedChanges", [r["id"] for r in model["rules"]])
        self.assertIn("stays in the table", gap("side-effect:Order.IsDeleted@SoftInterceptor.SavingChanges"))
        for r in model["rules"]:
            if r["id"].startswith(("side-effect:Invoice.StatusCode@SaveInterceptor", "side-effect:Order.ClosedAt@SaveInterceptor")):
                self.assertNotIn("dsl", r, r["id"])
        self.assertIn("which entity", gap("side-effect:Invoice.StatusCode@OutboxInterceptor.SavingChanges"))
        for name, member in (("One", "HasValue"), ("Two", "Any()")):
            self.assertIn(f"own `{member}`", gap(f"transition:Order.Status->Closed@OptionAccess.{name}"))
        self.assertIn("when x.all(y, y > 1)", TD.rule(model, "transition:Order.Status->Closed@OptionAccess.Three")["dsl"])
        self.assertIn("also changes `status`", gap("transition:Order.Status->Draft@ResetAccess.Reset"))
        self.assertNotIn("side-effect:Order.Total@default", [r["id"] for r in model["rules"]])
        self.assertIn("one time", gap("side-effect:Order.ClosedAt@default"))
        self.assertIn("set Order.IsDeleted = false", TD.rule(model, "side-effect:Order.IsDeleted@default").get("dsl", ""))
        self.assertIn("IsConcurrencyToken(false)", gap("side-effect:Order.Paid@concurrency-token"))
        self.assertIn("parts", gap("invariant:Order@ck_joined"))
        self.assertNotIn("Broken", TD.rule(model, "lifecycle:Order.Status")["dsl"])
        self.assertIn("OrderStatus.Closed", TD.rule(model, "lifecycle:Order.Status")["dsl"])

    # 2026-12-24.rule_dsl_column/T-32
    def test_facts_that_are_not_certain_in_the_behaviour_layer(self):
        first = lambda what: f"if (a) {what} else if (b) await _orders.Cancel(1); else await _reviews.Flag(1);"
        hidden = {"This": "await this.Fulfil(order);", "Late": "_late.Value.Send(1);", "Each": "ids.ForEach(_mail.Send);",
                  "Group": "_bus.Received += _mail.Send;", "Handed": "order.Use(_mail);", "Inherits": "Mailer.Send(1);"}
        code = "".join(f"\n    public async Task {n}(Order order, List<long> ids, bool a, bool b)\n    {{\n        {first(x)}\n    }}\n" for n, x in {**hidden, "Null": "_mail?.Send(1);", "Sure": "await _mail!.Send(1);"}.items())
        code += "\n    public async Task Quiet(Order order, bool a, bool b)\n    {\n        " + first("order.Total = 1;") + "\n    }\n"
        quiet = {"Logs": '_logger.LogInformation("x {Id}", order.Id);', "Joins": 'var t = string.Join(",", ids);', "Pauses": "await Task.Delay(5);"}
        code += "\n    private readonly ILogger<OrderManager> _logger;\n"
        code += "".join(f"\n    public async Task {n}(Order order, List<long> ids, bool a, bool b)\n    {{\n        {first(x)}\n    }}\n" for n, x in quiet.items())
        code += """
    public async Task Listed(List<Order> orders, bool all) { if (all) { orders.Add(new Order()); } await _mail.Send(1); }
    public async Task Made(bool a) { var customers = new List<string>(); if (a) { customers.Add("x"); } await _mail.Send(1); }
    public async Task Overload(Order order) { await _customers.Touch(order.Code + "x"); }
    public async Task Asks(Order order) { if (!_customers.Any()) await _mail.Send(1); }
    public async Task AsksFor(Order order) { if (_customers.Any(c => c.IsVip)) await _mail.Send(1); }
    public async Task Row(Order order) { try { var price = _pricing.Quote(1, "a"); await _payments.Charge(order.Id, price); } catch (Exception) { await _orders.Cancel(1); await _audit.Log(1); throw; } }
    public async Task Typed(object customer) { switch (customer) { case VipCustomer: await _vipDesk.Notify(1); break; } }
    public async Task TypedRoute(object customer) { switch (customer) { case VipCustomer: await _vipDesk.Notify(1); break; default: await _mail.Send(1); break; } }
    public Task Lazy(Order order) { try { return _payments.Charge(order.Id, 1m); } catch (PaymentFailedException) { _orders.Cancel(order.Id); throw; } }
    public async Task Several(Order order) { await _customers.Save(1, order.Id + 1); }
    public async Task Undo(Order order) { try { await _payments.Charge(order.Id, 1m); } catch (Exception) { await _news.Tell(1); await _orders.Cancel(order.Id); throw; } }
    public async Task Tells(Order order, bool a, bool b) { if (a) { await _news.Tell(1); } else if (b) { await _orders.Cancel(1); } else { await _reviews.Flag(1); } }
    public async Task TellsToo(Order order, bool a, bool b) { if (a) { await _news.Tell(1); await _mail.Send(1); } else if (b) { await _orders.Cancel(1); } else { await _reviews.Flag(1); } }
    public async Task Empties(Order order, Basket basket) { if (basket.Any()) await _orders.Cancel(1); }
    private readonly INews _news;
    public async Task Waits(Order order) { try { await Task.WhenAll(_payments.Charge(order.Id, 1m), _audit.Log(1)); } catch (PaymentFailedException) { await _orders.Cancel(order.Id); throw; } }
"""
        source = (TB.FIXTURE / "src" / "Access" / "CustomerAccess.cs").read_text(encoding="utf-8")
        source = source.replace("public async Task Add(string email)", "public Task Touch(int priority, string email) => null;\n    public Task Touch(string email) => null;\n    public async Task Add(string email)")
        source = source.replace("Task Add(string email);", "Task Save(params long[] ids);\n    Task Touch(int priority, string email);\n    Task Touch(string email);\n    Task Add(string email);")
        news = """namespace Shop.Access;
public class Basket { public bool Any() => true; }
public interface INews { Task Tell(long id); }
public class MailNewsAccess : INews { public async Task Tell(long id) { } }
public class TextNewsAccess : INews { public async Task Tell(long id) { } }
"""
        model = self.behaviour(code, {"Access/News.cs": news, "Access/CustomerAccess.cs": source, "Contracts/PlaceOrderRequest.cs": r"""using System.ComponentModel.DataAnnotations;
namespace Shop.Contracts;
public class PlaceOrderRequest
{
    [Range(0, 100)] public decimal Discount { get; set; }
    [Range(0.5, 100)] public decimal Weight { get; set; }
    [Range(0, 100)] public int Quantity { get; set; }
    [RegularExpression(@"\d{5}|\d{5}-\d{4}")] public string Zip { get; set; }
    [RegularExpression(@"^(\d{5}|\d{5}-\d{4})$")] public string Code { get; set; }
    [RegularExpression(@"[A-Z]{3}\d+")] public string Ref { get; set; }
    [MaxLength(-1)] public string Notes { get; set; }
}
""", "Contracts/TimeValidator.cs": """using FluentValidation;
namespace Shop.Contracts;
public class TimeValidator : AbstractValidator<PlaceOrderRequest> { public TimeValidator() { RuleFor(x => x.Start).GreaterThan(DateTime.UtcNow); } }
"""})
        for name in hidden:
            why = "more than the record holds" if name == "This" else "another call"  # `this.Fulfil(…)` is read as `Fulfil(…)`
            self.assertIn(why, self.one(model, f"route:OrderManager.{name}#").get("dsl_gap", ""), name)
        self.assertIn("more than the record holds", self.one(model, "route:OrderManager.Null#").get("dsl_gap", ""))  # a call with its own condition
        self.assertIn("a: call MailAccess.Send", self.one(model, "route:OrderManager.Sure#").get("dsl", ""))
        for name in ("Quiet", *quiet):
            self.assertIn("a: skip", self.one(model, f"route:OrderManager.{name}#").get("dsl", ""), name)
        for name, word in (("Listed", "orders"), ("Made", "customers")):
            rules = [r for r in model["rules"] if r["id"].startswith(f"gate:OrderManager.{name}->")]
            self.assertTrue(all(f"`{word}`" in r.get("dsl_gap", "") for r in rules), rules)
        self.assertIn("more than one `CustomerAccess.Touch`", self.one(model, "derive:OrderManager.Overload->").get("dsl_gap", ""))
        self.assertIn("own `Any()`", self.one(model, "gate:OrderManager.Empties->").get("dsl_gap", ""))
        for name in ("Asks", "AsksFor"):
            self.assertIn("`_customers.Any(…)`", self.one(model, f"gate:OrderManager.{name}->MailAccess.Send").get("dsl_gap", ""))
        self.assertEqual(self.one(model, "sequence:OrderManager.Row").get("dsl"), "on OrderManager.Row\ncall PricingEngine.Quote\ncall PaymentAccess.Charge\n"
                         "on exception Exception:\n  call OrderAccess.Cancel\n  call AuditAccess.Log\n  throw")
        self.assertIn("`VipCustomer`", self.one(model, "gate:OrderManager.Typed->").get("dsl_gap", ""))
        self.assertIn("`VipCustomer`", self.one(model, "route:OrderManager.TypedRoute").get("dsl_gap", ""))
        self.assertIn("at a later time", self.one(model, "sequence:OrderManager.Lazy").get("dsl_gap", ""))
        self.assertIn("parameter", self.one(model, "derive:OrderManager.Several->").get("dsl_gap", ""))
        self.assertIn("more than the record holds", self.one(model, "sequence:OrderManager.Undo").get("dsl_gap", ""))
        for name in ("Tells", "TellsToo"):
            self.assertIn("another call", self.one(model, f"route:OrderManager.{name}#").get("dsl_gap", ""), name)
        self.assertIn("on exception PaymentFailedException", self.one(model, "sequence:OrderManager.Waits").get("dsl", ""))
        check = lambda p, a: self.one(model, f"reject:PlaceOrderRequest.{p}@{a}")
        self.assertIn("`Range`", check("Discount", "Range").get("dsl_gap", ""))
        self.assertIn("Weight >= 0.5 && Weight <= 100", check("Weight", "Range").get("dsl", ""))
        self.assertIn("Quantity >= 0 && Quantity <= 100", check("Quantity", "Range").get("dsl", ""))
        self.assertIn("dsl_gap", check("Zip", "RegularExpression"))
        self.assertIn("Code.matches", check("Code", "RegularExpression").get("dsl", ""))
        self.assertIn("Ref.matches", check("Ref", "RegularExpression").get("dsl", ""))
        self.assertIn("dsl_gap", check("Notes", "MaxLength"))
        self.assertIn("one time", self.one(model, "reject:PlaceOrderRequest@TimeValidator").get("dsl_gap", ""))

    # 2026-12-24.rule_dsl_column/T-33
    def test_a_condition_inside_an_expression(self):
        call = "await _customers.Get(order.Id)"
        decided = {"Types": f"var d = b ? new Dictionary<int, string>() : {call};", "Nested": f"var d = b ? new Dictionary<int, List<string>>() : {call};",
                   "Argument": f"Keep(b ? Make<int, string>() : {call});", "Second": f"Keep(1, b ? Make<int, string>() : {call});",
                   "Tuple": f"Keep(b ? new Dictionary<(int, int), string>() : {call});", "Two": f"int x = 1, y = b ? Make<int, string>(x) : {call};",
                   "Or": f"var d = b || Make<int, string>(1) || {call};", "Else": f"var d = found ?? Make<int, string>(1) ?? {call};",
                   "Query": f"var d = from x in xs where x.Open orderby x.Date, x.Id select {call};",
                   "InCall": f"Keep(from x in xs where x.Open orderby x.Date, x.Id select {call});",
                   "Cached": "var d = await _cache.GetOrCreateAsync(order.Id, _ => _customers.Get(order.Id));", "Added": "var d = map.GetOrAdd(order.Id, _ => _customers.Get(order.Id));",
                   "Updated": "map.AddOrUpdate(order.Id, _ => _customers.Get(order.Id), (k, v) => v);", "Lazy": "var d = LazyInitializer.EnsureInitialized(ref cache, () => _customers.Get(order.Id));",
                   "Own": "await _policy.WhenOpen(() => _customers.Get(order.Id));", "Hooked": "builder.Configure(o => _customers.Get(order.Id));",
                   "Typed": f"Keep(from Pair<int, string> x in xs where x.Open orderby x.Date, x.Id select {call});", "Self": "await Execute(() => _customers.Get(order.Id));"}
        always = {"Plain": f"var d = {call};", "Before": f"Keep(b ? 1 : 2, {call});", "Generic": f"var d = new Dictionary<int, string>({call});",
                  "Smaller": f"Keep(order.Total < 3, order.Total > 2, {call});", "Object": f"var d = new Pair {{ A = b ? 1 : 2, B = {call} }};",
                  "Ran": "await Task.Run(() => _customers.Get(order.Id));", "Tried": "await _retry.ExecuteAsync(() => _customers.Get(order.Id));",
                  "Items": "var d = ids.Select(i => _customers.Get(i)).ToList();"}
        own = "\n    private async Task Execute(Func<Task> work) { if (_open) await work(); }\n    public void Run() { }\n"
        model = self.behaviour(own + "".join(f"\n    public async Task {n}(Order order, bool a, bool b) {{ if (a) {{ {x} }} }}\n" for n, x in {**decided, **always}.items()))
        gate = lambda n: self.one(model, f"gate:OrderManager.{n}->CustomerAccess.Get")
        for name in decided:
            self.assertIn("dsl_gap", gate(name), f"{name}: {gate(name).get('dsl')}")
        for name in always:
            self.assertEqual(gate(name).get("dsl"), f"on OrderManager.{name}\nwhen a\ncall CustomerAccess.Get", f"{name}: {gate(name).get('dsl_gap')}")
        given = {"One": "Make<int, string>(order.Id), order.Total * 2", "Deep": "new Dictionary<int, List<string>>(), order.Total * 2", "Less": "order.Total < 3, order.Total * 2", "Between": "order.Total < 3, order.Paid > 2"}
        model = self.behaviour("".join(f"\n    public async Task {n}(Order order) {{ await _payments.Charge({x}); }}\n" for n, x in given.items()))
        for name in given:
            rules = {r["id"].split(".")[-1]: r for r in model["rules"] if r["id"].startswith(f"derive:OrderManager.{name}->")}
            self.assertEqual(set(rules), {"orderId", "amount"}, name)
            self.assertEqual(rules["amount"].get("dsl"), f"on OrderManager.{name}\ncall PaymentAccess.Charge(amount: {given[name].rsplit(', ', 1)[1]})")
            self.assertEqual(rules["orderId"]["argument"], given[name].rsplit(", ", 1)[0])
        made = "new Order { Status = OrderStatus.Draft }"
        decided = {"Types": f"var o = b ? Lookup<long, Order>(1) : {made};", "Query": f"var o = (from x in xs where x.Open orderby x.Date, x.Id select {made}).ToList();",
                   "Added": f"var o = map.GetOrAdd(1, _ => {made});"}
        always = {"Plain": f"var o = {made};", "Before": f"Keep(b ? 1 : 2, {made});", "Items": f"var o = ids.Select(i => {made}).ToList();"}
        model = self.domain("".join(f"\n    public void {n}(bool b) {{ {x} }}\n" for n, x in {**decided, **always}.items()))
        write = lambda n: TD.rule(model, f"transition:Order.Status->Draft@OrderAccess.{n}")
        for name in decided:
            self.assertIn("dsl_gap", write(name), f"{name}: {write(name).get('dsl')}")
        for name in always:
            self.assertEqual(write(name).get("dsl"), f"on OrderAccess.{name}\nset Order.Status = OrderStatus.Draft", f"{name}: {write(name).get('dsl_gap')}")

    # 2026-12-24.rule_dsl_column/T-34
    def test_random_expressions(self):
        rnd = random.Random(20261225)
        always = ["Keep({}, order.Id)", "Keep(order.Id, {})", "Keep(b ? 1 : 2, {})", "Keep<int, string>({})", "new Pair<int, string>({})", "new Dictionary<int, object> {{ [1] = {} }}",
                  "({})", "Keep(new List<int>(), {})", "new[] {{ {} }}", "Keep(order.Total < 3, order.Paid > 2, {})", "Keep(Make<int, string>(), {})", "Keep(x => x > 1, {})", "(1, {})"]
        decided = ["b ? {} : null", "b ? new Dictionary<int, string>() : {}", "b ? Make<int, List<string>>(1, 2) : {}", "found ?? {}", "b && {}", "b || Make<int, string>(1) || {}",
                   "map.GetOrAdd(1, _ => {})", "ids.Where(i => i > 1).Select(i => {})", "from d in ds where d.Open orderby d.Date, d.Id select {}", "b switch {{ true => 1, _ => {} }}",
                   "found?.Keep({})", "Keep(b ? Make<int, string>() : {}, 1)", "(b, order.Total > 1 && {})"]
        parts = ["var v = {};", "Keep({});", "v = {};", "int w = 1, v = {};", "var v = Make<int, string>({});", "return {};"]
        bodies, truth = [], {}
        for i in range(300):
            text, runs = "await _customers.Get(order.Id)", True
            for _ in range(rnd.randint(1, 4)):
                form = rnd.choice(always + always + decided)
                text, runs = form.format(f"({text})" if rnd.random() < 0.3 else text), runs and form in always
            truth[f"Made{i}"] = (runs, text)
            bodies.append(f"\n    public async Task<object> Made{i}(Order order, bool a, bool b) {{ if (a) {{ {rnd.choice(parts).format(text)} }} return null; }}\n")
        model = self.behaviour("".join(bodies))
        gates = {r["id"].split("->")[0].split(".")[-1]: r for r in model["rules"] if r["kind"] == "gate" and ".Made" in r["id"]}
        self.assertEqual(set(gates), set(truth))
        stated = 0
        for name, (runs, text) in truth.items():
            if "dsl" in gates[name]:
                self.assertTrue(runs, f"{text}\n{gates[name]['dsl']}")
                self.assertEqual(gates[name]["dsl"], f"on OrderManager.{name}\nwhen a\ncall CustomerAccess.Get")
                stated += 1
        self.assertGreater(stated, 60)
        self.assertGreater(sum(not runs for runs, _ in truth.values()), 100)

    # 2026-12-24.rule_dsl_column/T-35
    def test_white_space_in_a_text(self):
        lines = '@"in\n        progress"'
        wide = {"Wide": '"A  B"', "Tab": '"A\\t B"', "Verbatim": '@"A  B"', "Raw": '"""A  B"""', "Lines": lines, "Narrow": '"A B"'}
        code = "".join(f"\n    public void {n}(Invoice invoice, string code) {{ if (code   ==\n        {x}) {{ invoice.StatusCode = {x}; }} }}\n" for n, x in wide.items())
        model = self.domain(code)
        writes = {n: next(r for r in model["rules"] if r["id"].startswith("transition:Invoice.StatusCode->") and r["id"].endswith(f"@OrderAccess.{n}")) for n in wide}
        for name, text in (("Wide", '"A  B"'), ("Narrow", '"A B"')):
            self.assertEqual(writes[name].get("dsl"), f"on OrderAccess.{name}\nwhen code == {text}\nset Invoice.StatusCode = {text}", name)
        self.assertNotIn('"A B"', writes["Raw"].get("dsl", ""))
        self.assertIn("dsl_gap", writes["Lines"])
        self.assertEqual(writes["Wide"]["id"], "transition:Invoice.StatusCode->A B@OrderAccess.Wide")  # an id ignores white space
        model = self.domain('\n    public void Twice(Invoice invoice, bool a) { if (a) { invoice.StatusCode = "A  B"; } else { invoice.StatusCode = "A B"; } }\n')
        self.assertIn("the details are not the same", TD.rule(model, "transition:Invoice.StatusCode->A B@OrderAccess.Twice").get("dsl_gap", ""))
        code = "".join(f"\n    public async Task {n}(Order order, string code) {{ if (code   ==\n        {x}) {{ await _mail.Send(order.Id); }} }}\n" for n, x in wide.items())
        model = self.behaviour(code, {"Contracts/PlaceOrderRequest.cs": 'using System.ComponentModel.DataAnnotations;\nnamespace Shop.Contracts;\n'
                                      'public class PlaceOrderRequest { [RegularExpression("^A  B$")] public string Code { get; set; } }\n'})
        gates = {n: self.one(model, f"gate:OrderManager.{n}->MailAccess.Send") for n in wide}
        self.assertIn('when code == "A  B"\n', gates["Wide"].get("dsl", ""))
        self.assertIn('when code == "A  B"\n', gates["Verbatim"].get("dsl", ""))
        self.assertIn('when code == "A B"\n', gates["Narrow"].get("dsl", ""))
        self.assertIn('when code == "A\\t B"\n', gates["Tab"].get("dsl", ""))
        self.assertIn("more than one line", gates["Lines"].get("dsl_gap", ""))
        self.assertEqual(gates["Wide"]["id"].split("#")[1], gates["Narrow"]["id"].split("#")[1])  # an id ignores white space
        self.assertNotIn("\n", gates["Lines"]["condition"])
        self.assertIn("^A  B$", self.one(model, "reject:PlaceOrderRequest.Code@").get("dsl", ""))
        for module, file in ((TD, "Access/OrderAccess.cs"), (TB, "Managers/OrderManager.cs")):
            act = "order.Status = OrderStatus.Approved;" if module is TD else "await _mail.Send(order.Id);"
            for value, source, found in (("s3cret  value-7f3", '"s3cret  value-7f3"', True), ("s3cret\n   value-7f3", '@"s3cret\n   value-7f3"', True), ("other  value-1", '"s3cret  value-7f3"', False)):
                tmp, src = with_extra(module.FIXTURE, file, f"\n    public async Task Export(Order order, string key) {{ if (key == {source}) {{ {act} }} }}\n")
                self.addCleanup(tmp.cleanup)
                (src / "appsettings.Export.json").write_text(json.dumps({"Export": {"Key": value}}), encoding="utf-8")
                ws = module.Workspace(source=src)
                self.addCleanup(ws.close)
                self.left_out(ws, value, found)

    # 2026-12-24.rule_dsl_column/T-36
    def test_exits_hidden_calls_and_times(self):
        thrown = 'throw new ArgumentException("x")'
        heads = {"Each": f"foreach (var l in xs ?? {thrown}) {{ order.Total += 1; }}", "Test": f"if ((xs ?? {thrown}).Count > 3) {{ order.Total = 1; }}", "Loop": f"while (Next(xs ?? {thrown})) {{ order.Total += 1; }}",
                 "Choice": f"switch (xs ?? {thrown}) {{ case null: order.Total = 1; break; }}", "Held": f"using (Open(xs ?? {thrown})) {{ order.Total = 1; }}",
                 "Known": "ExceptionDispatchInfo.Capture(error).Throw();", "Given": "ExceptionDispatchInfo.Throw(error);"}
        inside = {"Inside": f"foreach (var l in xs ?? {thrown}) {{ order.Status = OrderStatus.Approved; }}"}
        code = "".join(f"\n    public void {n}(Order order, List<int> xs) {{ {x} order.Status = OrderStatus.Approved; }}\n" for n, x in heads.items())
        code += "".join(f"\n    public void {n}(Order order, List<int> xs) {{ {x} }}\n" for n, x in inside.items())
        model = self.domain(code)
        for name in (*heads, *inside):
            rule = TD.rule(model, f"transition:Order.Status->Approved@OrderAccess.{name}")
            self.assertIn("can leave before", rule.get("dsl_gap", ""), f"{name}: {rule.get('dsl')}")
        ends = {"Captured": "ExceptionDispatchInfo.Capture(ex).Throw();", "Direct": "ExceptionDispatchInfo.Throw(ex);", "Kept": "var kept = ExceptionDispatchInfo.Capture(ex); kept.Throw();"}
        code = "".join(f"\n    public async Task {n}(Order order) {{ try {{ await _payments.Charge(order.Id, 1m); }} catch (Exception ex) {{ await _orders.Cancel(order.Id); {x} }} }}\n" for n, x in ends.items())
        code += """
    public async Task Both(Order order, bool a) { if (a) { await _mail.Send(order.Id); } else { await _audit.Log(order.Id); await Notify(order); } }
    public async Task Unknown(Order order, bool a) { if (a) { await _mail.Send(order.Id); } else { await _audit.Log(order.Id); Tell(order); } }
    public async Task Single(Order order, bool a) { if (a) { await _mail.Send(order.Id).ConfigureAwait(false); } else { await _audit.Log(order.Id); } }
    public async Task Result(Order order, bool a) { if (a) { await _mail.Send(order.Id); } else { (await _customers.Get(order.Id)).Tell(); } }
    public async Task Chained(Order order, bool a) { if (a) { await _mail.Send(order.Id); } else { _audit.Log(order.Id).Tell(order); } }
    private async Task Notify(Order order) { await _shipping.Ship(order.Id); }
"""
        checks = {"Now": "DateTime.Now", "Today": "DateTime.Today", "Offset": "DateTimeOffset.Now", "Day": "DateTime.Now.Date", "Utc": "DateTime.UtcNow", "Year": "DateTime.Today.AddYears(-18)", "Clock": "clock.Now"}
        model = self.behaviour(code, {f"Contracts/{n}Validator.cs": f"using FluentValidation;\nnamespace Shop.Contracts;\npublic class {n}Validator : AbstractValidator<PlaceOrderRequest> {{ public {n}Validator() {{ RuleFor(x => x.Due).GreaterThan({x}); }} }}\n"
                                      for n, x in checks.items()})
        for name in ends:
            self.assertIn("dsl_gap", self.one(model, f"sequence:OrderManager.{name}@catch"), name)
        for name, why in (("Both", "does more than the record holds"), ("Unknown", "another call"), ("Result", "another call"), ("Chained", "another call")):
            self.assertIn(why, self.one(model, f"route:OrderManager.{name}#").get("dsl_gap", ""), name)
        self.assertIn("other: call AuditAccess.Log", self.one(model, "route:OrderManager.Single#").get("dsl", ""))
        for name in checks:
            self.assertIn("dsl_gap", self.one(model, f"reject:PlaceOrderRequest@{name}Validator"), name)

    # 2026-12-24.rule_dsl_column/T-37
    def test_a_long_comment(self):
        parts = ["services . AddThing ( 1 ) ;", "Dictionary < int , string > map = new Dictionary < int , string > ( ) ;", "var name = order . Name ?? throw new ArgumentException ( ) ;",
                 "foreach ( var l in order . Lines . Where ( z => z > 1 ) ) { order . Total += 1 ; }", "order . Status = OrderStatus . Approved ;"]
        comment = "\n" + "        // the reason for this line, in a comment that a person wrote with care and with many words in it\n" * 20
        model = {}
        for name, between in (("short", " "), ("long", comment)):
            tmp, src = with_extra(TD.FIXTURE, "Access/OrderAccess.cs", "\n    public void Note(Order order)\n    {\n" + "\n".join(x.replace(" ", between) for x in parts) + "\n    }\n")
            self.addCleanup(tmp.cleanup)
            load = f"import importlib.util as u; s = u.spec_from_file_location('scan', {str(ARCH / 'arch-ontology-components-domain/scripts/scan_domain.py')!r}); m = u.module_from_spec(s); s.loader.exec_module(m); m.scan({str(src)!r})"
            try:
                subprocess.run([sys.executable, "-c", load], check=True, capture_output=True, timeout=10)
            except subprocess.TimeoutExpired:
                self.fail(f"the scan with a {name} comment takes more than ten seconds")
            ws = TD.Workspace(source=src)
            self.addCleanup(ws.close)
            self.assertEqual(ws.run()[0], 0)
            model[name] = {r["id"]: r.get("dsl", "a gap") for r in ws.model()["rules"]}
        self.assertEqual(model["short"], model["long"])
        self.assertIn("require name != null else throw ArgumentException", model["long"]["transition:Order.Status->Approved@OrderAccess.Note"])

    # 2026-12-24.rule_dsl_column/T-38
    def test_a_list_from_an_earlier_statement(self):
        late = "orders.Where(o => o.Paid < o.Total)"
        make = {"Var": f"var late = {late}.ToList(); foreach (Order order in late) {{ ACT }}", "Lazy": f"var late = {late}; foreach (Order order in late) {{ ACT }}",
                "Typed": f"List<Order> late = {late}.ToList(); foreach (Order order in late) {{ ACT }}", "Again": f"orders = {late}.ToList(); foreach (Order order in orders) {{ ACT }}",
                "Two": f"var a = {late}; var late = a.ToList(); foreach (Order order in late) {{ ACT }}", "Query": "var late = from o in orders where o.Paid < o.Total select o; foreach (Order order in late) { ACT }",
                "First": "var late = orders.Take(3); foreach (Order order in late) { ACT }", "Choice": "var late = all ? orders : other; foreach (Order order in late) { ACT }",
                "Emptied": "orders.RemoveAll(o => o.Paid < o.Total); foreach (Order order in orders) { ACT }", "Filled": "var late = new List<Order>(); foreach (var o in orders) { if (o.Paid < o.Total) late.Add(o); } foreach (Order order in late) { ACT }",
                "Counted": f"var late = {late}.ToList(); for (var i = 0; i < late.Count; i++) {{ Order order = late[i]; ACT }}", "Each": f"var late = {late}.ToList(); late.ForEach(x => {{ Order order = x; ACT }});",
                "Static": f"var late = {late}.ToList(); Parallel.ForEach(late, x => {{ Order order = x; ACT }});", "Member": "customer.Orders.RemoveAll(o => o.Paid < o.Total); foreach (Order order in customer.Orders) { ACT }",
                "Maybe": f"if (all) {{ orders = {late}.ToList(); }} foreach (Order order in orders) {{ ACT }}", "Head": "foreach (Order order in orders.Skip(1)) { ACT }",
                "Either": "var late = new List<Order>(); if (all) { late = LoadAll(); } foreach (Order order in late) { ACT }", "Grown": "var n = 0; if (all) { n += 3; } for (var i = 0; i < n; i++) { Order order = orders[i]; ACT }", "Step": "for (var i = 0; i < 9; i += all ? 1 : 9) { Order order = orders[i]; ACT }",
                "Ref": "var late = orders.ToArray(); Array.Resize(ref late, 2); foreach (Order order in late) { ACT }", "Sql": 'var late = _db.Orders.FromSqlRaw("select * from o where paid < 1"); foreach (Order order in late) { ACT }', "Many": "var late = orders.SelectMany(o => o.Paid < 1 ? new[] { o } : other.ToArray()); foreach (Order order in late) { ACT }",
                "Copy": f"var late = new List<Order>({late}); var copy = late; foreach (Order order in copy) {{ ACT }}", "Alias": "var own = customer.Orders; own.RemoveAll(o => o.Paid < 1); foreach (Order order in customer.Orders) { ACT }",
                "Span": "foreach (Order order in orders.ToArray().AsSpan(0, 3)) { ACT }", "Memory": "var late = orders.ToArray().AsMemory(1); foreach (Order order in late.ToArray()) { ACT }", "NewSpan": "foreach (Order order in new Span<Order>(orders.ToArray(), 0, 3)) { ACT }", "Read": "var late = new ReadOnlyMemory<Order>(orders.ToArray(), 0, 3).ToArray(); foreach (Order order in late) { ACT }", "Segment": "foreach (Order order in new ArraySegment<Order>(orders.ToArray(), 0, 3)) { ACT }",
                "Second": "for (var i = 1; i < orders.Count; i++) { Order order = orders[i]; ACT }", "Size": f"var late = {late}.ToList(); var n = late.Count; for (var i = 0; i < n; i++) {{ Order order = late[i]; ACT }}",
                "Is": f"if ({late}.ToList() is List<Order> late) {{ foreach (Order order in late) {{ ACT }} }}", "Pair": f"var (late, n) = ({late}.ToList(), 1); foreach (Order order in late) {{ ACT }}", "Key": "var by = orders.ToLookup(o => o.Paid); foreach (Order order in by[3]) { ACT }", "Part": f"var late = {late}.ToList(); foreach (Order order in late.ToArray()) {{ ACT }}"}
        free = {"Given": "foreach (Order order in orders) { ACT }", "Loaded": "var found = LoadAll(); foreach (Order order in found) { ACT }", "Property": "foreach (Order order in customer.Orders) { ACT }",
                "Copied": "var found = orders.ToList(); foreach (Order order in found) { ACT }", "Sorted": "var found = orders.OrderBy(o => o.Total).ToList(); foreach (Order order in found) { ACT }",
                "Wider": "var found = _db.Orders.Include(o => o.Lines).ToList(); foreach (Order order in found) { ACT }", "One": "var parent = customers.First(x => x.Id == 1); foreach (Order order in parent.Orders) { ACT }",
                "Empty": "foreach (Order order in orders ?? new List<Order>()) { ACT }", "Down": "for (var i = orders.Count - 1; i >= 0; i--) { Order order = orders[i]; ACT }",
                "AllSpan": "foreach (Order order in orders.ToArray().AsSpan()) { ACT }", "ListSpan": "foreach (Order order in CollectionsMarshal.AsSpan(orders)) { ACT }", "Later": "foreach (Order order in orders) { ACT } orders.Clear();", "Beside": "var other2 = orders.Where(o => o.Paid > 1).ToList(); other.Add(other2[0]); foreach (Order order in orders) { ACT }"}
        head = "(List<Order> orders, List<Order> other, Customer customer, List<Customer> customers, bool all)"
        for layer, act, rid, done in ((self.domain, "order.Status = OrderStatus.Cancelled;", "transition:Order.Status->Cancelled@OrderAccess.{}", "set Order.Status = OrderStatus.Cancelled"),
                                      (self.behaviour, "if (all) { await _mail.Send(order.Id); }", "gate:OrderManager.{}->MailAccess.Send", "when all\ncall MailAccess.Send")):
            owner = "OrderAccess" if layer == self.domain else "OrderManager"
            code = "\n    private List<Order> LoadAll() => null;\n" + "".join(f"\n    public async Task {n}{head} {{ {x.replace('ACT', act)} }}\n" for n, x in {**make, **free}.items())
            model = layer(code)
            for name in make:
                self.assertIn("list", self.one(model, rid.format(name)).get("dsl_gap", ""), f"{owner}.{name}: {self.one(model, rid.format(name)).get('dsl')}")
            for name in free:
                self.assertEqual(self.one(model, rid.format(name)).get("dsl"), f"on {owner}.{name}\n{done}", f"{owner}.{name}: {self.one(model, rid.format(name)).get('dsl_gap')}")

    # 2026-12-24.rule_dsl_column/T-39
    def test_a_save_hook_for_some_rows(self):
        gone, rows, mark = "e => e.State == EntityState.Deleted", "ChangeTracker.Entries<Order>()", "entry.Entity.Paid = 1;"
        some = {"Var": f"var x = {rows}.Where({gone}).ToList(); foreach (var entry in x) {{ {mark} }}", "Lazy": f"var x = {rows}.Where({gone}); foreach (var entry in x) {{ {mark} }}",
                "Entity": f"var x = {rows}.Where({gone}).Select(e => e.Entity).ToList(); foreach (var order in x) {{ order.Paid = 1; }}", "First": f"var entry = {rows}.First(); {mark}",
                "Take": f"foreach (var entry in {rows}.Take(2)) {{ {mark} }}", "Single": f"var entry = {rows}.SingleOrDefault({gone}); if (entry != null) {{ {mark} }}",
                "Removed": f"var x = {rows}.ToList(); x.RemoveAll({gone}); foreach (var entry in x) {{ {mark} }}", "Other": f"foreach (var entry in ChangeTracker.Entries().Where({gone})) {{ if (entry.Entity is Order order) {{ order.Paid = 1; }} }}",
                "OtherVar": f"var x = ChangeTracker.Entries().Where({gone}).ToList(); foreach (var entry in x) {{ if (entry.Entity is Order order) {{ order.Paid = 1; }} }}",
                "OtherOne": "var entry = ChangeTracker.Entries().First(); if (entry.Entity is Order order) { order.Paid = 1; }", "OfType": "foreach (var order in ChangeTracker.Entries().Select(e => e.Entity).OfType<Order>().Skip(1)) { order.Paid = 1; }"}
        some.update({"Break": f"foreach (var entry in {rows}) {{ {mark} break; }}", "Return": f"foreach (var entry in {rows}) {{ {mark} if (entry.Entity.Total > 5) {{ return 0; }} }}",
                     "Context": f"foreach (var entry in _other.{rows}) {{ {mark} }}", "Helper": f"foreach (var entry in Recent({rows.split('.')[0]}).{rows.split('.')[1]}) {{ {mark} }}",
                     "Caught": f"try {{ foreach (var entry in {rows}) {{ {mark} if (entry.Entity.Total > 5) throw new InvalidOperationException(); }} }} catch (InvalidOperationException) {{ }}",
                     "Second": f"DbContext context = this; context = _other; foreach (var entry in context.ChangeTracker.Entries<Order>()) {{ {mark} }}", "ContextVar": f"var tracker = _other.ChangeTracker; foreach (var entry in tracker.Entries<Order>()) {{ {mark} }}"})
        every = {"Tracker": f"var tracker = this.ChangeTracker; foreach (var entry in tracker.Entries<Order>()) {{ {mark} }}", "Next": f"foreach (var entry in {rows}) {{ {mark} switch (entry.State) {{ case EntityState.Added: break; default: continue; }} }}",
                 "All": f"foreach (var entry in {rows}) {{ {mark} }}", "List": f"foreach (var entry in {rows}.ToList()) {{ {mark} }}", "InVar": f"var x = {rows}.ToList(); foreach (var entry in x) {{ {mark} }}",
                 "Entities": f"foreach (var order in {rows}.Select(e => e.Entity)) {{ order.Paid = 1; }}"}
        for name, body in {**some, **every}.items():
            def context(text):
                at = text.index("return base.SaveChangesAsync")
                return text[:at] + body + "\n        " + text[at:]
            rule = [r for r in self.domain("", context)["rules"] if r["id"].startswith("side-effect:Order.Paid@")]
            if name in every:
                self.assertEqual([r.get("dsl") for r in rule], ["on Order.save\nset Order.Paid = 1"], f"{name}: {rule}")
            else:
                self.assertFalse([r["dsl"] for r in rule if "dsl" in r], name)
        hook = "public class {0} : SaveChangesInterceptor\n{{\n    public override InterceptionResult<int> SavingChanges(DbContextEventData eventData, InterceptionResult<int> result)\n    {{\n        {1} foreach (var entry in {2}.ChangeTracker.Entries<Order>()) {{ entry.Entity.Paid = 1; }}\n        return result;\n    }}\n}}\n"
        forms = {"Plain": ("", "eventData.Context!"), "Maybe": ("", "eventData.Context?"), "Cast": ("var context = eventData.Context as AppDbContext;", "context!"), "Paren": ("var context = (AppDbContext)eventData.Context!;", "context"), "Given": ("eventData = _saved;", "eventData.Context!"), "Is": ("if (eventData.Context is not DbContext context) return result;", "context")}
        model = self.domain("", lambda text: text + "\n" + "\n".join(hook.format(n, *x) for n, x in forms.items()))
        for name in forms:
            self.assertEqual(TD.rule(model, f"side-effect:Order.Paid@{name}.SavingChanges").get("dsl", ""), "on Order.save\nset Order.Paid = 1" if name not in ("Given", "Is") else "", name)  # `is not DbContext` has no form

    # 2026-12-24.rule_dsl_column/T-40
    def test_a_throw_in_an_earlier_lambda(self):
        stop = 'throw new InvalidOperationException("x")'
        first = {"Each": f"order.Lines.ForEach(l => {{ if (l.Quantity <= 0) {stop}; }});", "Retry": f"await _strategy.ExecuteAsync(async () => {{ if (order.Total > 7) {stop}; await Task.Yield(); }});",
                 "Short": f"order.Lines.ForEach(l => Check(l.Quantity > 0 ? 1 : {stop}));", "Arrow": f"order.Lines.ForEach(l => {stop});", "Unknown": f"Guarded(() => {{ if (order.Total > 7) {stop}; }});",
                 "Value": f"var n = order.Lines.Select(l => {{ if (l.Quantity <= 0) {stop}; return 1; }}).ToList();", "Old": f"Guarded(delegate {{ if (order.Total > 7) {stop}; }});", "Head": f"foreach (var l in order.Lines.Select(x => x ?? {stop})) {{ order.Total += 1; }}"}
        model = self.domain("".join(f"\n    public async Task {n}(Order order) {{ {x} order.Status = OrderStatus.Approved; }}\n" for n, x in first.items()))
        for name in first:
            rule = TD.rule(model, f"transition:Order.Status->Approved@OrderAccess.{name}")
            self.assertIn("can leave before", rule.get("dsl_gap", ""), f"{name}: {rule.get('dsl')}")
        model = self.behaviour("".join(f"\n    public async Task {n}(Order order, bool a) {{ {x} if (a) {{ await _mail.Send(order.Id); }} }}\n" for n, x in first.items()))
        for name in first:
            rule = self.one(model, f"gate:OrderManager.{name}->MailAccess.Send")
            self.assertIn("can leave before", rule.get("dsl_gap", ""), f"{name}: {rule.get('dsl')}")

    # 2026-12-24.rule_dsl_column/T-41
    def test_a_break_at_each_place(self):
        chain = "\n    public void Copy(Order order) { if (order.Status == OrderStatus.Draft) { order.Total = 1; } var q = new Row { A = order.Customer.Address.City.Country.Region.Name, S = order.Status }; order.Status = OrderStatus.Approved; }\n"
        token = re.compile(r'//[^\n]*\n|@?"(?:[^"\\\n]|\\.)*"|\w+|=>|\?\?=?|\?\.|&&|\|\||[=!<>+*/-]=|\+\+|--|\S')
        comment = "\n" + "        // the reason for this part, in a comment that a person wrote with care\n" * 6
        for module, file in ((TD, "Access/OrderAccess.cs"), (TB, "Managers/OrderManager.cs")):
            model = {}
            for name, between in (("short", " "), ("lines", "\n"), ("long", comment)):
                tmp, src = with_extra(module.FIXTURE, file, chain)
                self.addCleanup(tmp.cleanup)
                text = (src / file).read_text(encoding="utf-8")
                body = lambda m: "    {" + between + between.join(x[0] for x in token.finditer(m[1])) + "\n    }\n"
                changed = re.sub(r"(?ms)^    \{\n(.*?)^    \}\n", body, text.replace(chain, chain.replace("{ if", "\n    {\n if").replace("; }\n", ";\n    }\n")))
                self.assertGreater(changed.count(between), 100)
                (src / file).write_text(changed, encoding="utf-8")
                scan = "arch-ontology-components-domain/scripts/scan_domain.py" if module is TD else "arch-ontology-components-behaviour/scripts/scan_behaviour.py"
                load = f"import importlib.util as u; s = u.spec_from_file_location('scan', {str(ARCH / scan)!r}); m = u.module_from_spec(s); s.loader.exec_module(m); m.scan({str(src)!r})"
                try:
                    subprocess.run([sys.executable, "-c", load], check=True, capture_output=True, timeout=10)
                except subprocess.TimeoutExpired:
                    self.fail(f"the scan of {file} with {name} breaks takes more than ten seconds")
                ws = module.Workspace(source=src)
                self.addCleanup(ws.close)
                self.assertEqual(ws.run()[0], 0)
                model[name] = {r["id"]: re.sub(r"line \d+", "line", r.get("dsl", r.get("dsl_gap", ""))) for r in ws.model()["rules"]}
            self.assertEqual(model["short"], model["lines"])
            self.assertEqual(model["short"], model["long"])

    # 2026-12-24.rule_dsl_column/T-42
    def test_an_expression_at_each_place(self):
        part = ["batch[..3]", "batch[1..]", "batch[^3..]", "batch[..batch.Length]", "orders[customer.Id].Where(o => o.Paid < o.Total)", "byId[customer.Id][..2]"]
        whole = ["orders[customer.Id]", "byId[customer.Id].Items", "byId[(customer.Id, 1)]", 'byName["a.b(c"]', "byId[customer.Id]!", "Load(customer.Id)[0]", "Load<List<Order>>(customer.Id)", "await LoadAsync(customer.Id)",
                 "(List<Order>)byId[customer.Id]", "byId[customer.Id] as List<Order>", "byId?[customer.Id]", "new Dictionary<int, List<Order>>()[customer.Id]", "all ? orders : byId[customer.Id]", "maps[customer.Id](1)",
                 "[first, customer.Last]", "customer.Kind switch { Kind.A => first, _ => byId[customer.Id] }", "from o in byId[customer.Id] select o", "_db.Orders[customer.Id]", "_all[customer.Id].Orders", "(customer.Orders)[customer.Id]",
                 "byId[i++]", "new[] { customer.First }[0]", "this[customer.Id]", "@class.Items[customer.Id]", "byId[customer.Id] ?? first", "*customer.Pointer", "*first", "byId[@\"a\\b\"]", "customer.Orders[customer.Orders.Count - 1]"]
        places = {"Loop": "foreach (var order in X) { ACT }", "Typed": "foreach (Order order in X) { ACT }", "Var": "var order = X; ACT", "Own": "Order order = X; ACT", "Later": "Order order; order = X; ACT", "Through": "var list = X; foreach (var order in list) { ACT }",
                  "Is": "if (X is Order order) { ACT }", "Out": "if (byId.TryGetValue(X, out var order)) { ACT }", "Pair": "var (order, n) = (X, 1); ACT", "Compared": "var other = X; if (other.Status == OrderStatus.Draft) { Order order = first; ACT }",
                  "Row": "var row = X; row.Entity.Status = OrderStatus.Approved;", "Direct": "(X).Status = OrderStatus.Approved;"}
        forms = [(f"{place}{i}", body.replace("X", x), x in part) for i, x in enumerate(part + whole) for place, body in places.items()]
        for layer, act, owner, last in ((self.domain, "order.Status = OrderStatus.Approved; order.Total = 5;", "OrderAccess", "set Order.Status = OrderStatus.Approved"),
                                        (self.behaviour, "if (all) { await _mail.Send(order.Id); }", "OrderManager", "call MailAccess.Send")):
            model = layer("".join(f"\n    public async Task {n}(Customer customer, Order first, bool all) {{ {x.replace('ACT', act)} }}\n" for n, x, _ in forms))
            for name, body, cut in forms:
                rules = [r for r in model["rules"] if re.search(rf"\b{owner}\.{name}\b", r["id"])]
                if name.startswith("Typed"):
                    self.assertTrue(rules, name)
                for r in rules:
                    if cut and name.startswith(("Loop", "Typed", "Through")):
                        self.assertIn("dsl_gap", r, f"{body}: {r.get('dsl')}")
                    elif "dsl" in r and r["kind"] in ("transition", "gate"):
                        self.assertEqual(r["dsl"].split("\n")[-1], last, body)
        hook = "public class {0} : SaveChangesInterceptor\n{{\n    public override InterceptionResult<int> SavingChanges(DbContextEventData eventData, InterceptionResult<int> result)\n    {{\n        {1}\n        return result;\n    }}\n}}\n"
        places = {"Rows": "foreach (var entry in X.Entries<Order>()) { ACT }", "Tracker": "var tracker = X; foreach (var entry in tracker.Entries<Order>()) { ACT }", "Context": "var context = X; foreach (var entry in context.ChangeTracker.Entries<Order>()) { ACT }",
                  "List": "foreach (var entry in X) { ACT }", "One": "var entry = X; ACT", "Named": "foreach (EntityEntry<Order> entry in X) { ACT }"}
        hooks = {f"{place}{i}": body.replace("X", x).replace("ACT", "entry.Entity.Paid = 1; entry.State = EntityState.Modified;") for i, x in enumerate(part + whole) for place, body in places.items()}
        model = self.domain("", lambda text: text + "\n" + "\n".join(hook.format(n, x) for n, x in hooks.items()))
        for r in model["rules"]:
            name = r["id"].split("@")[-1].split(".")[0]
            if r["kind"] == "side-effect" and name in hooks:
                self.assertNotIn("dsl", r, f"{hooks[name]}: {r.get('dsl')}")

    # 2026-12-24.rule_dsl_column/T-45
    def test_many_loops_in_one_method(self):
        lines = "".join(f"        foreach (Order order in orders) {{ if (order.Total > {i}) {{ order.Status = OrderStatus.Approved; order.Total = {i}; }} }}\n" for i in range(120))
        tmp, src = with_extra(TD.FIXTURE, "Access/OrderAccess.cs", f"\n    public void Many(List<Order> orders)\n    {{\n{lines}    }}\n")
        self.addCleanup(tmp.cleanup)
        load = f"import importlib.util as u; s = u.spec_from_file_location('scan', {str(ARCH / 'arch-ontology-components-domain/scripts/scan_domain.py')!r}); m = u.module_from_spec(s); s.loader.exec_module(m); m.scan({str(src)!r})"
        try:
            subprocess.run([sys.executable, "-c", load], check=True, capture_output=True, timeout=30)
        except subprocess.TimeoutExpired:
            self.fail("the scan of a method with 120 loops takes more than 30 seconds")

    # 2026-12-24.rule_dsl_column/T-46
    def test_each_statement_in_each_member(self):
        act, call, statements, members = "order.Status = OrderStatus.Approved;", "await _mail.Send(order.Id);", STATEMENTS, MEMBERS
        def types(rule):
            out = [f"public class SvcRules{i} : {base} {{ public SvcRules{i}(IClock c) : base({with_}) {{ {rule} }} }}" for i, with_ in enumerate(("c", "o => o.Now", "Opt.With(o => o.Now), c"))]
            for n, member in members.items():
                for i, text in enumerate(statements):
                    text = text.replace("ACT", act).replace("CALL", call)
                    short = text.rstrip(";") if text.count(";") == 1 and "{" not in text else f"Run(() => {{ {text} }})"
                    out.append(f"public class Svc{n}{i}Manager : Base\n{{\n    private readonly IMailAccess _mail;\n    " + member.replace("Svc", f"Svc{n}{i}Manager").replace("BODY", text).replace("SHORT", short) + "\n}\n")
            return "\n".join(out)
        base = "AbstractValidator<PlaceOrderRequest>"
        for layer, least in (("domain", 200), ("behaviour", 30)):
            code = types("RuleFor(x => x.CustomerId).NotEmpty();")
            model = self.domain("", lambda text: text + "\n" + code) if layer == "domain" else self.behaviour("", {"Managers/All.cs": "namespace Shop.Managers;\n" + code})
            self.assertGreater(len([r for r in model["rules"] if "Svc" in r["id"]]), least, layer)
            has = {}
            for r in model["rules"]:
                m = re.search(r"\bSvc([A-Za-z]+)(\d+)Manager\.", r["id"])
                if m and r["kind"] in ("transition", "gate"):
                    has[m[1], int(m[2])] = r.get("dsl")
                    if m[1] in ("CtorBase", "Explicit", "Choice", "Chain", "Attribute", "Delegate", "DelegateArg", "DelegateRegion"):
                        self.assertIn("dsl_gap", r, f"{r['id']}: {r.get('dsl')}")
            self.assertEqual({i: text for (n, i), text in has.items() if n == "Arrow"}, {i: text and text.replace("SvcWrapped", "SvcArrow") for (n, i), text in has.items() if n == "Wrapped"})
            for (n, i), text in has.items():  # a body is a body, also after a `=>` in a base call or in the name of a region
                if n == "Block":
                    for other in ("Region", "RegionEnd", "RegionOpen"):
                        self.assertEqual(text is None, has[other, i] is None, f"{layer} {other} {i}")
            self.assertNotIn("Inject", {n for n, _ in has})  # `[Inject] public Svc(…)` is a constructor, as it is without the attribute
            if layer == "behaviour":
                checks = [r for r in model["rules"] if "SvcRules" in json.dumps(r)]
                self.assertTrue(checks)
                self.assertEqual([r.get("dsl_gap") for r in checks], [None] * len(checks))

    # 2026-12-24.rule_dsl_column/T-47
    def test_a_check_of_the_value_of_a_variable(self):
        stop = "?? throw new InvalidOperationException();"
        other = {"Lambda": f"Func<string, string> get = n => _cfg[n] {stop}", "Static": f"Func<string, string> get = static n => _cfg[n] {stop}", "Pair": f"Func<int, int, string> get = (n, m) => _cfg[n] {stop}", "Query": f"var q = from o in os select o.Name {stop}",
                 "Second": f"string x = order.Name?.Trim(), y = b {stop}", "Third": f"string x = a, y = c?.Trim(), z = b {stop}", "Calls": f"string x = Of(a, b), y = Of(b) {stop}", "Field": f"_get = n => _cfg[n] {stop}", "Sum": f"var x = a + b {stop}", "Test": f"var x = a is null {stop}"}
        first = {"Plain": ("var name = order.Name " + stop, "name != null"), "Waits": ("var name = await Load(order.Id, 1) " + stop, "name != null"), "Types": ("Dictionary<int, string> map = Map<int, List<string>>(order, 1) " + stop, "map != null"),
                 "Last": ("string x, y = b " + stop, "y != null"), "Parts": ("_name = order.Name?.Trim().Replace(a, b)!.Split(c)[0] " + stop, "_name != null"), "Cast": ("var x = (string?)order.Tag " + stop, "x != null"), "As": ("var c = order.Tag as Customer " + stop, "c != null"),
                 "New": ("var c = new Reader(a, b).Next() " + stop, "c != null"), "Drop": ("_ = order.Name " + stop, "order.Name != null"), "Cell": ("var x = order?.Lines?[0] " + stop, "x != null"), "Inside": ("var x = (from o in os select o).First() " + stop, "x != null")}
        code = {**other, **{n: x for n, (x, _) in first.items()}}
        domain = self.domain("".join(f"\n    public async Task {n}(Order order, string? a, string? b, string? c) {{ {x} order.Status = OrderStatus.Approved; }}\n" for n, x in code.items()))
        behaviour = self.behaviour("".join(f"\n    public async Task {n}(Order order, string? a, string? b, string? c, bool z) {{ {x} if (z) {{ await _mail.Send(order.Id); }} }}\n" for n, x in code.items()))
        for n in code:
            for rule, start, end in ((TD.rule(domain, f"transition:Order.Status->Approved@OrderAccess.{n}"), f"on OrderAccess.{n}\n", "\nset Order.Status = OrderStatus.Approved"),
                                     (self.one(behaviour, f"gate:OrderManager.{n}->MailAccess.Send"), f"on OrderManager.{n}\n", "\nwhen z:\n  call MailAccess.Send")):
                if n in other:
                    self.assertIn("can leave before", rule.get("dsl_gap", ""), f"{n}: {rule.get('dsl')}")
                else:
                    self.assertEqual(rule.get("dsl"), f"{start}require {first[n][1]} else throw InvalidOperationException{end}", f"{n}: {rule.get('dsl_gap')}")

    # 2026-12-24.rule_dsl_column/T-48
    def test_a_call_in_a_handler_that_the_record_does_not_hold(self):
        fields = "private readonly IMailAccess _mail; private readonly IOrderAccess _orders; private readonly IPaymentAccess _payments; private readonly ILogger<{0}> _log; private readonly IServiceProvider _sp; private readonly decimal _limit; private readonly Action<int> _undo;"
        hidden = {"Delegate": "_undo.Invoke(1);", "Maybe1": "_undo?.Invoke(1);", "Maybe": "_ = this._orders?.Cancel(1);", "Service": "await _sp.GetRequiredService<IOrderAccess>().Cancel(1);", "Given": "await order.CancelAsync(this._orders);",
                  "Base": "RollbackOrder(order);", "Undo": "base.Undo(order);", "Bare": "await order.CancelAsync(_orders);", "Work": "await _uow.Orders.Cancel(1);"}
        held = {"This": "await this._orders.Cancel(1);", "Sure": "await this._orders!.Cancel(1);"}  # the scan reads this call, so the record holds it
        plain = {"None": "", "Log": '_log.LogError(ex, "no");', "LogThis": 'this._log.LogError(ex, "no");', "Own": "order.Total = Math.Max(1, 2);", "Text": "var s = string.Join(1, 2);", "Clock": "var n = DateTime.UtcNow.AddDays(1);"}
        def manager(name, first, handler):
            return (f"public class {name}Manager : ManagerBase\n{{\n    {fields.format(name + 'Manager')}\n    public {name}Manager(IMailAccess mail, IOrderAccess orders, IPaymentAccess payments) {{ _mail = mail; _orders = orders; _payments = payments; }}\n"
                    f"    public async Task Run(Order order)\n    {{\n        try {{ await _payments.Charge(1, 2); {first} }}\n        {handler}\n    }}\n}}\n")
        forms = {"Caught": ("", "catch (PaymentFailedException ex) {{ await _mail.Send(1); {0} throw; }}", "call PaymentAccess.Charge\n  on exception PaymentFailedException:\n    call MailAccess.Send\n    throw"), "Before": ("", "catch (PaymentFailedException ex) {{ {0} await _mail.Send(1); throw; }}", None),
                 "Always": ("", "finally {{ await _mail.Send(1); {0} }}", "call PaymentAccess.Charge\n  always:\n    call MailAccess.Send"), "Tried": ("{0}", "catch (PaymentFailedException ex) {{ await _mail.Send(1); throw; }}", None)}
        code, names = "using Shop.Access;\nusing Shop.Data;\nnamespace Shop.Managers;\n", {}
        for f, (first, handler, text) in forms.items():
            for n, x in {**hidden, **plain, **held}.items():
                if f != "Tried" or n in ("This", "Sure", "Maybe", "Given", "Bare", "None", "Own"):  # another call in the `try` can be of a library
                    code += manager(f + n, first.format(x), handler.format(x.replace("ex, ", "") if f == "Always" else x))
                    names[f + n] = (n in hidden, text)
        model = self.behaviour("", {"Managers/Handlers.cs": code})
        for name, (gap, text) in names.items():
            rule = self.one(model, f"sequence:{name}Manager.Run@")
            if gap:
                self.assertIn("does more than the record holds", rule.get("dsl_gap", ""), f"{name}: {rule.get('dsl')}")
            else:
                self.assertIn("dsl", rule, f"{name}: {rule.get('dsl_gap')}")
                if name in {f + n for f in forms for n in held}:
                    self.assertIn("call OrderAccess.Cancel", rule["dsl"], name)
                elif text:
                    self.assertEqual(rule["dsl"], f"on {name}Manager.Run\n{text}")

    # 2026-12-24.rule_dsl_column/T-49
    def test_where_a_branch_ends(self):
        call = "await _audit.Log(1);"
        forms = ["CALL", "foreach (var x in xs) { CALL }", "foreach (var x in xs) CALL", "await foreach (var x in feed) { CALL }", "await foreach (var x in feed) CALL", "try { CALL } catch (Exception) { order.Total = 1; }", "try { CALL } finally { order.Total = 1; }",
                 "try { order.Total = 2; } catch (FormatException) { order.Total = 1; } catch (Exception e) when (e.HResult == 1) { order.Total = 3; } finally { CALL }", "checked { CALL }", "unchecked { CALL }", "unsafe { CALL }", "lock (_l) { CALL }", "using (var t = new Scope()) { CALL }",
                 "await using (var t = new Scope()) { CALL }", "fixed (int* p = order.Data) { CALL }", "while (z) CALL", "do { CALL } while (z);", "for (var i = 0; i < 3; i++) { CALL }", "switch (order.Total) { case 1: CALL break; default: break; }", "await Run(async () => { CALL });", "{ CALL }"]
        places = {"Else": "if (k == 1) await _mail.Send(1); else {0} await _reviews.Flag(1);", "Middle": "if (k == 1) await _mail.Send(1); else if (k == 2) {0} else await _shipping.Ship(1); await _reviews.Flag(1);",
                  "First": "if (k == 1) {0} else await _mail.Send(1); await _reviews.Flag(1);", "Inner": "if (z) {{ if (k == 1) await _mail.Send(1); else {0} await _reviews.Flag(1); }}"}
        chain = "if (k == 1){0} {{ await _mail.Send(1); }}{1} else{2} if (k == 2){0} {{ await _audit.Log(1); }}{1} else{2} {{ await _shipping.Ship(1); }} await _reviews.Flag(1);"
        lines = {"Region": "\n#region rest\n", "EndRegion": "\n#endregion\n", "Pragma": "\n    #pragma warning disable CS0168\n", "Two": "\n#endregion\n\n  #region b; else\n"}
        section = "switch (k) {{ case 1: var v = {0}; await _mail.Send(v); break; case 2: await _audit.Log(1); break; }} await _reviews.Flag(1);"
        values = {"Default": "z ? default : order.Id", "Inner": "z ? k == 1 ? 1 : default : order.Id", "Typed": "z ? default(long) : order.Id", "Case": "z ? @default : order.Id"}
        methods, pairs = {}, []
        for p, text in places.items():
            for i, form in enumerate(forms):
                form = form.replace("CALL", call)
                methods[f"{p}{i}Open"], methods[f"{p}{i}Block"] = text.format(form), text.format("{ " + form + " }")
                pairs.append((f"{p}{i}Open", f"{p}{i}Block"))
        methods["ChainBase"], methods["SectionBase"] = chain.format("", "", ""), section.format("order.Id")
        for n, x in lines.items():
            for i in range(3):
                methods[f"Chain{n}{i}"] = chain.format(*(x if i == j else "" for j in range(3)))
                pairs.append((f"Chain{n}{i}", "ChainBase"))
        for n, x in values.items():
            methods["Section" + n] = section.format(x)
            pairs.append(("Section" + n, "SectionBase"))
        code = "".join(f"\n    public async Task {n}(Order order, int k, bool z, List<int> xs, IAsyncEnumerable<int> feed)\n    {{\n        {x}\n    }}\n" for n, x in methods.items())
        model = self.behaviour(code)
        def shown(name):
            rules = [r for r in model["rules"] if r["id"].startswith(f"route:OrderManager.{name}#")]
            self.assertLessEqual(len(rules), 1, methods[name])
            rule = rules[0] if rules else None
            return rule and {"text": (rule.get("dsl") or "").replace(f"OrderManager.{name}\n", "\n"), "gap": re.sub(r"\d+", "N", rule.get("dsl_gap", "")), "calls": [(b["when"], b["calls"]) for b in rule["branches"]]}
        for name, same in pairs:
            self.assertEqual(shown(name), shown(same), f"{name}: {methods[name]}")
            self.assertNotIn("ReviewAccess", json.dumps(shown(name)), methods[name])
        tmp, src = with_extra(TB.FIXTURE, "Managers/OrderManager.cs", code)
        self.addCleanup(tmp.cleanup)
        load = f"import json, importlib.util as u; s = u.spec_from_file_location('scan', {str(ARCH / 'arch-ontology-components-behaviour/scripts/scan_behaviour.py')!r}); m = u.module_from_spec(s); s.loader.exec_module(m); print(json.dumps([(x['method'], [[b['when'] for b in c['branches']] for c in x['chains']]) for x in m.scan({str(src)!r})['methods']]))"
        chains = {n: c for n, c in json.loads(subprocess.run([sys.executable, "-c", load], check=True, capture_output=True, text=True).stdout) if n.startswith("Chain")}
        self.assertEqual(chains, {n: [["k == 1", "k == 2", "else"]] for n in methods if n.startswith("Chain")})
        without = {m[1] for m in (re.fullmatch(r"[A-Z][a-z]+(\d+)Open", n) for n, _ in pairs if not shown(n)) if m}
        self.assertEqual(without, {"18"})  # a branch with only a `switch` has no call of its own
        self.assertEqual(shown("ChainBase")["text"], "on \nroute\n  k == 1: call MailAccess.Send\n  k == 2: call AuditAccess.Log\n  other: call ShippingAccess.Ship")
        self.assertEqual(shown("SectionBase")["text"], "on \nroute k\n  1: call MailAccess.Send\n  2: call AuditAccess.Log")
        self.assertEqual(shown("Else5Open")["text"], "on \nroute\n  k == 1: call MailAccess.Send\n  other: call AuditAccess.Log")

    # 2026-12-24.rule_dsl_column/T-50
    def test_a_condition_with_a_word_of_the_dsl(self):
        chain, section = "if (phone) await _mail.Send(1); else if ({0}) await _audit.Log(1); else if (post) await _reviews.Flag(1);", "switch (k) {{ case 1: await _mail.Send(1); break; case {0}: await _audit.Log(1); break; }}"
        code = {"Last": "if (phone) await _mail.Send(1); else if (other) await _audit.Log(1);"}
        code |= {f"{p}{i}": text.format(x) for p, text in (("Chain", chain), ("Section", section)) for i, x in enumerate(("other", "unknown", "(other)", "others", "other2")) if p == "Chain" or i < 3}
        code["Part"] = chain.format("other && unknown")
        model = self.behaviour("".join(f"\n    public async Task {n}(int k, bool phone, bool other, bool unknown, bool post, bool others, bool other2) {{ {x} }}\n" for n, x in code.items()))
        for n in code:
            rule = self.one(model, f"route:OrderManager.{n}#")
            if n.startswith("Section"):
                self.assertIn("dsl_gap", rule, f"{n}: {rule.get('dsl')}")
            elif n == "Last" or n[-1] in "012" and n != "Part":
                self.assertIn("a word of the DSL", rule.get("dsl_gap", ""), f"{n}: {rule.get('dsl')}")
            else:
                self.assertIn("dsl", rule, f"{n}: {rule.get('dsl_gap')}")
        self.assertIn("\n  other && unknown: call AuditAccess.Log\n", TD.rule(model, self.one(model, "route:OrderManager.Part#")["id"])["dsl"])

    def managers(self, bodies, types=""):
        """The behaviour model of one manager for each body of `Run`; `types` is more code of the same file."""
        fields = "private readonly IMailAccess _mail; private readonly IOrderAccess _orders; private readonly IPaymentAccess _payments; private readonly IReviewAccess _reviews; private readonly IShippingAccess _shipping; private readonly AppDbContext _db; private readonly RateEngine _pricing; private readonly Dictionary<string, Func<Task>> _steps; private readonly Func<int, Task> _two; private readonly IUnitOfWork _unit; private readonly OrderStore _store; private readonly Holder<IShippingAccess> _holder;"
        code = "using Shop.Access;\nusing Shop.Data;\nusing Shop.Engines;\nusing static Shop.Managers.StaticTools;\nnamespace Shop.Managers;\npublic class CrudBase<TAccess> { protected TAccess Access { get; } }\npublic class BaseManager : CrudBase<IShippingAccess> { protected ISender Mediator { get; } protected readonly IShippingAccess Debug; protected Options Settings { get; } protected async Task Restore(int id) { } protected Func<int, Task> Hook { get; } protected ToolBox Tools { get; } protected HttpClient Client { get; } protected IShippingAccess Thread { get; } }\npublic class RateEngine { public decimal Rate { get; } public decimal Quote(int id) => id; }\n" + types
        code += """public static class StaticTools { public static Task Wipe(int id) => Task.CompletedTask; }
public class ToolBox { public Task Clean(int id) => Task.CompletedTask; }
public delegate Task UndoStep();
public class Options { public Options Sub { get; } public decimal Total { get; } }
public interface ITenant { string Name { get; } }
public class Holder<T> { public T Inner { get; } }
public interface IStockAccess { Task<int> Count(); decimal Total(); }
public class StockAccess : IStockAccess { public async Task<int> Count() => 1; public decimal Total() => 1; }
public interface IUnitOfWork { ISender Bus { get; } IShippingAccess Shipping { get; } int Count { get; } }
public class UnitOfWork : IUnitOfWork { public ISender Bus { get; } public IShippingAccess Shipping { get; } public int Count { get; } }
public class OrderStore { private readonly IPaymentAccess _p; public OrderStore(IPaymentAccess p) { _p = p; } public DbSet<Order> Rows { get; set; } public async Task Revert(int id) { await _p.Charge(id, 1); } }
"""
        for name, body in bodies.items():
            code += (f"public class {name}Manager : BaseManager\n{{\n    {fields}\n    public {name}Manager(IMailAccess mail) {{ _mail = mail; }}\n    private async Task RefundAsync(int id) {{ await _payments.Charge(id, 1); }}\n    private void Validate(Order order) {{ }}\n    private Func<Task> MakeUndo(Order order) => null;\n    private int Double(int x) => x * 2;\n"
                     f"    public async Task Run(Order order, int k, List<int> xs, ITenant tenant)\n    {{\n        {body}\n    }}\n}}\n")
        return self.behaviour("", {"Managers/More.cs": code})

    # 2026-12-24.rule_dsl_column/T-51
    def test_code_that_runs_without_its_name_and_a_bracket(self):
        tools = "public static class OrderTools { public static Task Undo(int id) => Task.CompletedTask; }\n"
        hidden = {"Name": "await Task.WhenAll(xs.Select(RefundAsync));", "This": "xs.ForEach(this.RefundAsync);", "Base": "xs.ForEach(Restore);", "Tool": "xs.ForEach(OrderTools.Undo);", "Choice": "Task.Run(k == 3 ? RefundAsync : null);", "Local": "xs.ForEach(Back);", "Variable": "await Task.Run(back);",
                  "Pop": "while (undo.Count > 0) await undo.Pop()();", "Index": "await undo.ToArray()[0]();", "PopInvoke": "await undo.Pop().Invoke();", "Field": "await _steps[order.Tier]();", "Ships": "await ships[0].Ship(1);", "First": "await ships.First().Ship(1);", "Map": "await map[k].Ship(1);",
                  "Two": "xs.ForEach(_two);", "TwoThis": "xs.ForEach(this._two);", "Property": "xs.ForEach(Hook);", "BaseTool": "xs.ForEach(Tools.Clean);", "Imported": "xs.ForEach(Wipe);", "Group": "xs.ForEach(group);", "Made": "await Task.Run(made);", "Step": "await Task.Run(step);", "Popped": "await Task.Run(popped);",
                  "Around": "await (order.NextStep())();", "Returned": "await order.NextStep()();", "Item": "await order.Steps[0]();", "Invoked": "await order.NextStep().Invoke();", "Pair": "await pair.Undo();", "Type": "await Task.Run(last);", "Old": "xs.ForEach(old);", "Fixed": "xs.ForEach(one);", "Named": "await pairs.Pop().Undo();", "Later": "later.Start();", "Legs": "await legs[0].Leg.Ship(1);", "Keys": "await keys[(1, 2)].Ship(1);"}
        plain = {"None": "", "NameOf": "var n = nameof(RefundAsync);", "Method": "var h = HttpMethod.Get;", "Cast": "var c = (decimal)(k + 1);", "Status": "order.Status = OrderStatus.Placed;", "Ids": "ids.Add(1);", "Test": "if (k == 3) (order.Total, k) = (1, 2);",
                 "Count": "order.Total = xs.Count;", "Listed": "k = ids.Count;", "Size": "k = undo.Count;", "Push": "undo.Push(() => Task.CompletedTask);",
                 "Event": "order.Changed -= Validate;", "NameOfOther": "var n = nameof(IShippingAccess.Ship);", "Line": "order.Total += order.Lines[0].Total;", "Each": "foreach (var l in xs) { order.Total += l.Total; }", "Action": "k = action;", "Settings": "order.Total = Settings.Sub.Total;", "Tenant": "order.Use(tenant);", "Compare": "if (order.Total > (decimal)(k * 2)) { k = 1; }", "Results": "ids.AddRange(done);", "Result": "k = total;"}
        before = "void Back(int id) { } var undo = new Stack<Func<Task>>(); Func<Task> back = () => Task.CompletedTask; var ships = new List<IShippingAccess> { _shipping }; var map = new Dictionary<int, IShippingAccess>(); var ids = new List<int>(); "
        before += "var group = RefundAsync; var made = MakeUndo(order); var step = _steps[\"a\"]; var popped = undo.Peek(); UndoStep last = null; var old = delegate (int id) { }; var one = static async (int id) => { }; Stack<(string Name, Func<Task> Undo)> pairs = new(); (string Name, Func<Task> Undo) pair = default; "
        before += "var later = new Task(() => { }); var legs = new List<(int Id, IShippingAccess Leg)>(); var keys = new Dictionary<(int, int), IShippingAccess>(); var done = xs.Select(Double).ToList(); var total = Double(k); var action = order.Action; "
        forms = {"Branch": "if (k == 1) {{ await _mail.Send(1); }} else if (k == 2) {{ await _reviews.Flag(1); }} else {{ {0} }}", "Caught": "try {{ await _payments.Charge(1, 2); }} catch (PaymentFailedException) {{ {0} await _mail.Send(1); throw; }}",
                 "Always": "try {{ await _payments.Charge(1, 2); }} finally {{ await _mail.Send(1); {0} }}"}
        texts = {"Branch": "route\n  k == 1: call MailAccess.Send\n  k == 2: call ReviewAccess.Flag\n  other: skip", "Caught": "call PaymentAccess.Charge\n  on exception PaymentFailedException:\n    call MailAccess.Send\n    throw", "Always": "call PaymentAccess.Charge\n  always:\n    call MailAccess.Send"}
        code = {f + n: before + form.format(x) for f, form in forms.items() for n, x in {**hidden, **plain}.items()}
        model = self.managers(code, tools)
        for f in forms:
            for n in {**hidden, **plain}:
                rule = self.one(model, f"{'route' if f == 'Branch' else 'sequence'}:{f}{n}Manager.Run")
                if n in hidden:
                    self.assertRegex(rule.get("dsl_gap", ""), "does more than the record holds|does not show which component it uses", f"{f}{n}: {rule.get('dsl')}")
                else:
                    self.assertEqual(rule.get("dsl"), f"on {f}{n}Manager.Run\n{texts[f]}", f"{f}{n}: {rule.get('dsl_gap')}")

    # 2026-12-24.rule_dsl_column/T-52
    def test_ordinary_code_next_to_a_call(self):
        tried = {"Add": "_db.Orders.Add(order);", "Save": "await _db.SaveChangesAsync();", "Find": "var o = await _db.Orders.FindAsync(order.Id);", "This": "this.Validate(order);", "Own": "Validate(order);", "Begin": "await using var t = await _db.Database.BeginTransactionAsync();", "Rate": "order.Total = _pricing.Rate;", "Count": "order.Total = _unit.Count;"}
        caught = {"Rollback": "await tx.RollbackAsync();", "Log": 'Log.Error(ex, "x");', "Activity": "Activity.Current?.SetStatus(ActivityStatusCode.Error);", "Watch": "sw.Stop();", "Mark": 'order.MarkFailed("x");', "Lines": "var l = order.Lines.First();", "Remove": "_db.Orders.Remove(order); await _db.SaveChangesAsync();", "Rate": "order.Total = _pricing.Rate;"}
        before = "var sw = Stopwatch.StartNew(); await using var tx = await _db.Database.BeginTransactionAsync(); var late = DateTime.UtcNow.Hour < 12 ? _shipping : null; var other = DateTime.UtcNow.Hour < 12 ? order.Carrier(1) : null; var fast = DateTime.UtcNow.Hour switch {{ 1 => order.Carrier(1), _ => null }}; var ship = _shipping; var part = _unit.Shipping; "
        form = before + "try {{ {0} await _payments.Charge(1, 2); }} catch (PaymentFailedException ex) {{ {1} await _mail.Send(1); throw; }}"
        still = {"Method": ("await Task.WhenAll(xs.Select(_orders.Cancel));", ""), "Given": ("order.Use(_orders);", ""), "Inside": ("", "tx.Use(_orders);"), "Unknown": ("", "await job.Undo();"), "BaseCall": ("", "this.Validate(order);"),
                 "Unit": ("var p = _unit.Shipping; await p.Ship(1);", ""), "UnitGiven": ("order.Use(_unit.Shipping);", ""), "UnitCaught": ("", "order.Use(_unit.Shipping);"), "Store": ("order.Use(_store);", ""), "StoreCaught": ("", "xs.ForEach(_store.Revert);"),
                 "Thread": ("", "await Thread.Ship(1);"), "Access": ("", "await Access.Ship(1);"), "Mediator": ("", "await Mediator.Send(1);"), "Client": ("", "await Client.GetAsync(url);"), "Debug": ("", "await Debug.Ship(1);"), "Bus": ("var m = _unit.Bus; await m.Send(1);", ""),
                 "Holder": ("var s = _holder.Inner; await s.Ship(1);", ""), "HolderGiven": ("", "order.Use(_holder.Inner);"), "Context": ("", "await _db.Shipping.Ship(1);"), "Switch": ("", "await fast.Ship(1);"), "Late": ("", "await late.Ship(1);"), "LateMade": ("", "await other.Ship(1);"), "Alias": ("await ship.Ship(1);", ""), "AliasUnit": ("await part.Ship(1);", "")}
        code = {**{"Tried" + n: form.format(x, "") for n, x in tried.items()}, **{"Caught" + n: form.format("", x) for n, x in caught.items()}, **{"Still" + n: form.format(*x) for n, x in still.items()}}
        model = self.managers(code, "")
        for name in code:
            rule = self.one(model, f"sequence:{name}Manager.Run")
            if name.startswith("Still"):
                self.assertIn("does more than the record holds", rule.get("dsl_gap", ""), f"{name}: {rule.get('dsl')}")
            else:
                self.assertEqual(rule.get("dsl"), f"on {name}Manager.Run\ncall PaymentAccess.Charge\n  on exception PaymentFailedException:\n    call MailAccess.Send\n    throw", f"{name}: {rule.get('dsl_gap')}")

    # 2026-12-24.rule_dsl_column/T-53
    def test_a_lambda_parameter_with_the_name_of_a_result(self):
        first, last = "foreach (var x in xs) {{ var id = await _orders.Create(x, 1); await _mail.Send(id); }} ", {"Bare": "id => _reviews.Flag(id)", "Brackets": "(id) => _reviews.Flag(id)", "Second": "(n, id) => _reviews.Flag(id)", "Async": "async id => await _reviews.Flag(id)", "Typed": "(int id) => _reviews.Flag(id)"}
        code = {n: first.format() + f"await Task.WhenAll(xs.Select({x}));" for n, x in last.items()}
        code["Pair"] = first.format() + "foreach (var (n, id) in order.Pairs) { await _reviews.Flag(id); }"
        code.update({n: first.format() + x for n, x in {"Query": "var q = from id in xs select _reviews.Flag(id);", "Into": "var q = from x in xs group x by x into id select _reviews.Flag(id);", "Let": "var q = from x in xs let id = x + 1 select _reviews.Flag(id);", "Pattern": "var n = order.Next is { } id; await _reviews.Flag(id);", "Nested": "foreach (var ((a, b), id) in order.Pairs) { await _reviews.Flag(id); }",
                                                         "Tuple": "await Task.WhenAll(order.Pairs.Select(((int A, int B) id) => _reviews.Flag(id)));"}.items()})
        code["Other"] = first.format() + "await Task.WhenAll(xs.Select(n => _reviews.Flag(n)));"
        model = self.managers(code)
        for name in code:
            hits = [r for r in model["rules"] if r["id"].startswith(f"derive:{name}Manager.Run->ReviewAccess.Flag")]
            for rule in hits:
                self.assertIn("dsl_gap", rule, f"{name}: {rule.get('dsl')}")
            self.assertEqual(len(hits), 0 if name == "Other" else 1, name)
        code = {"Once": "var id = await _orders.Create(k, 1); var n = k switch { 1 when order.Has(id) => 1, _ => 2 }; await _mail.Send(id);"}
        rule = self.one(self.managers(code), "derive:OnceManager.Run->MailAccess.Send")
        self.assertEqual(rule.get("dsl"), "on OnceManager.Run\ncall id = OrderAccess.Create\ncall MailAccess.Send(orderId: id)", rule.get("dsl_gap"))
        rule = self.one(model, "derive:OtherManager.Run->MailAccess.Send")
        self.assertEqual(rule.get("dsl"), "on OtherManager.Run\ncall id = OrderAccess.Create\ncall MailAccess.Send(orderId: id)", rule.get("dsl_gap"))

    # 2026-12-24.rule_dsl_column/T-54
    def test_a_long_chain_of_type_arguments(self):
        chain = "A<B>" + "".join(f".C{i}<D, List<E>>" for i in range(28))
        load = f"import sys; sys.path.insert(0, {str(ARCH)!r}); import csharp_path as p; print([bool(p.OR_THROW.fullmatch(f'var x = {chain}{{end}} ?? throw new E()')) for end in (' + 1', '.F()')])"
        try:
            done = subprocess.run([sys.executable, "-c", load], check=True, capture_output=True, text=True, timeout=10)
        except subprocess.TimeoutExpired:
            self.fail("a value with 28 type arguments takes more than ten seconds")
        self.assertEqual(done.stdout.strip(), "[False, True]")

    # 2026-12-24.rule_dsl_column/T-43
    def test_a_deleted_row_that_does_not_always_stay(self):
        hook = "public class {0} : SaveChangesInterceptor\n{{\n    public override InterceptionResult<int> SavingChanges(DbContextEventData eventData, InterceptionResult<int> result)\n    {{\n        foreach (var e in eventData.Context!.ChangeTracker.Entries<Order>()) {{ {1} }}\n        return result;\n    }}\n}}\n"
        keep, flag = "e.State = EntityState.Modified;", "e.Entity.IsDeleted = true;"
        gone = {"Again": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} if (e.Entity.Paid > 5) {{ e.State = EntityState.Deleted; }} }}", "After": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} }} if (_hard) e.State = EntityState.Deleted;",
                "Remove": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} if (_hard) {{ eventData.Context.Remove(e.Entity); }} }}", "Range": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} if (_hard) {{ eventData.Context.Set<Order>().RemoveRange(e.Entity); }} }}",
                "Value": f"if (e.State == EntityState.Deleted) {{ e.State = _hard ? EntityState.Deleted : EntityState.Modified; {flag} }}", "Free": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} e.State = _next; }}",
                "Entry": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} if (_hard) {{ eventData.Context.Entry(e.Entity).State = EntityState.Deleted; }} }}", "Pair": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} if (_hard) {{ (e.State, _n) = (EntityState.Deleted, 1); }} }}",
                "Related": f"if (e.State == EntityState.Deleted) {{ {flag} var c = eventData.Context.Entry(e.Entity.Customer); c.State = EntityState.Modified; }}", "Lines": f"if (e.State == EntityState.Deleted) {{ {flag} foreach (var line in eventData.Context.ChangeTracker.Entries<OrderLine>()) {{ line.State = EntityState.Modified; }} }}",
                "Helper": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} Purge(e); }}", "Reload": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} e.Reload(); }}", "Sql": f'if (e.State == EntityState.Deleted) {{ {keep} {flag} }} eventData.Context.Database.ExecuteSqlRaw("delete from Orders where IsDeleted = 1");',
                "Inner": f"if (e.State == EntityState.Deleted) {{ foreach (var line in e.Entity.Lines) {{ {keep} }} {flag} }}", "Tried": f"if (e.State == EntityState.Deleted) {{ try {{ Check(line); {keep} }} catch (Exception) {{ }} {flag} }}",
                "Bits": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} if (_hard) e.State |= EntityState.Deleted; }}", "Typed": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} if (_hard) {{ eventData.Context.Remove<Order>(e.Entity); }} }}",
                "Bulk": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} if (_hard) {{ eventData.Context.BulkDelete(new[] {{ e.Entity }}); }} }}",
                "Others": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} }} eventData.Context.RemoveRange(_old);",
                "OfEntity": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} Purge(e.Entity); }}", "OfVar": f"if (e.State == EntityState.Deleted) {{ var order = e.Entity; {keep} {flag} Purge(order); }}",
                "Sure": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} Purge(e!); }}", "Label": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} Purge(entry: e); }}", "ByRef": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} Purge(ref e); }}",
                "Items": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} PurgeAll(new[] {{ e }}); }}", "Copy": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} var x = e; Purge(x); }}", "Own": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} e.Purge(); }}",
                "Moved": f"if (e.State == EntityState.Deleted) {{ var c = e; c = eventData.Context.Entry(e.Entity.Customer); c.State = EntityState.Modified; {flag} }}", "Nested": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} (_a[Next()], e.State) = (1, EntityState.Deleted); }}",
                "Detached": f"if (e.State == EntityState.Deleted) {{ {keep} {flag} if (_hard) e.State = EntityState.Detached; }}"}
        stays = {"Usual": (f"if (e.State == EntityState.Deleted) {{ {keep} {flag} }}", ""), "Order": (f"if (e.State == EntityState.Deleted) {{ {flag} {keep} }}", ""), "Twice": (f"if (e.State == EntityState.Deleted) {{ {keep} {flag} e.State = EntityState.Modified; }}", ""),
                 "Case": (f"switch (e.State) {{ case EntityState.Added: e.Entity.Paid = 1; break; case EntityState.Deleted: {keep} {flag} break; }}", "when e.State == EntityState.Deleted\n"), "Entity": (f"if (e.State == EntityState.Deleted) {{ var order = e.Entity; {keep} order.IsDeleted = true; }}", ""), "Around": (f"try {{ if (e.State == EntityState.Deleted) {{ {keep} {flag} }} }} catch (Exception) {{ }}", ""), "Told": (f"if (e.State == EntityState.Deleted) {{ {keep} {flag} _log.LogDeleted(e.Entity.Id); }}", ""), "Read": (f"if (e.State == EntityState.Deleted) {{ {keep} {flag} e.Property(x => x.Total).IsModified = false; }}", ""), "Seen": (f"if (e.State == EntityState.Deleted) {{ {keep} {flag} _seen.Remove(e.Entity.Id); }}", ""),
                 "Checked": (f"if (e.State == EntityState.Deleted && !_hard) {{ {keep} {flag} }}", "when e.State == EntityState.Deleted && !_hard\n")}
        model = self.domain("", lambda text: text + "\n" + "\n".join(hook.format(n, x) for n, x in {**gone, **{n: x for n, (x, _) in stays.items()}}.items()))
        for name in gone:
            rule = TD.rule(model, f"side-effect:Order.IsDeleted@{name}.SavingChanges")
            self.assertIn("always stays in the table", rule.get("dsl_gap", ""), f"{name}: {rule.get('dsl')}")
        for name, (_, when) in stays.items():
            rule = TD.rule(model, f"side-effect:Order.IsDeleted@{name}.SavingChanges")
            self.assertEqual(rule.get("dsl"), f"on Order.delete\n{when}set Order.IsDeleted = true\ndo keepRow(Order)", f"{name}: {rule.get('dsl_gap')}")

    # 2026-12-24.rule_dsl_column/T-44
    def test_a_constant_with_the_name_of_a_property(self):
        def rules(check, own=""):
            files = {"Contracts/PlaceOrderRequest.cs": "namespace Shop.Contracts;\npublic class RequestBase\n{\n    public int Inherited { get; set; }\n}\npublic class PlaceOrderRequest : RequestBase\n{\n    public Limits Limits { get; set; }\n    public long CustomerId { get; set; }\n    public int Quantity { get; set; }\n    public int MaxItems { get; set; }\n    public int Items { get; set; }\n    public OrderStatus OrderStatus { get; set; }\n}\n",
                     "Validators/PlaceOrderValidator.cs": f"using FluentValidation;\nusing Shop.Contracts;\nnamespace Shop.Validators;\npublic class PlaceOrderValidator : AbstractValidator<PlaceOrderRequest>\n{{\n    public PlaceOrderValidator()\n    {{\n        {check}\n    }}\n    {own}\n}}\n"}
            return self.one(self.behaviour("", files), "reject:PlaceOrderRequest@PlaceOrderValidator")
        const, prop = "private const int MaxItems = 50;", "private int MaxItems { get; } = 50;"
        for check, own in (("RuleFor(x => x.Items).LessThanOrEqualTo(MaxItems);", const), ("RuleFor(x => x.MaxItems).LessThanOrEqualTo(MaxItems);", const), ("RuleFor(x => x.Items).InclusiveBetween(1, MaxItems);", prop),
                           ("RuleFor(x => x.Items).GreaterThan(0).Equal(MaxItems);", const), ("RuleFor(x => x.Items).LessThan(this.MaxItems);", prop), ("RuleFor(x => x.Items).LessThan(Inherited);", "private const int Inherited = 50;"),
                           ("RuleFor(x => x.Items).GreaterThan(-MaxItems);", const), ("RuleFor(x => x.Items).LessThan((MaxItems));", const), ("RuleFor(x => x.Items).LessThan(Limits.MaxItems);", "")):
            rule = rules(check, own)
            self.assertNotIn("dsl", rule, f"{check} {rule.get('dsl')}")
        for check, own, text in (("RuleFor(x => x.Items).LessThanOrEqualTo(MaxCount);", "private const int MaxCount = 50;", "Items <= MaxCount"), ("RuleFor(x => x.Items).LessThanOrEqualTo(50);", "", "Items <= 50"),
                                 ("RuleFor(x => x.Items).LessThan(Sizes.MaxItems);", "", "Items < Sizes.MaxItems"),
                                 ("RuleFor(x => x.OrderStatus).Equal(OrderStatus.Draft);", "", "OrderStatus == OrderStatus.Draft")):
            rule = rules(check, own)
            self.assertEqual(rule.get("dsl"), f"every PlaceOrderRequest:\n  require {text} else stop", rule.get("dsl_gap"))


def cells(row):
    """The cells of a table row of a view: (label, inner HTML)."""
    return re.findall(r'<td data-label="([^"]*)"[^>]*>(.*?)</td>', row, re.S)


def view_row(page, rid):
    start = page.index(f'id="r={html.escape(rid, quote=True)}"')
    return page[start:page.index("</tr>", start)]


def check_view(test, page, model, special):
    """Each rule row has the STE cell and directly after it the DSL cell with the text or the reason."""
    rows = 0
    for r in model["rules"]:
        shown = html.escape(r.get("dsl") or r.get("dsl_gap", ""), quote=True)
        if special(r):
            test.assertIn(shown, page, r["id"])
            continue
        rows += 1
        got = cells(view_row(page, r["id"]))
        labels = [label for label, _ in got]
        test.assertIn("Simplified Technical English", labels, r["id"])
        at = labels.index("Simplified Technical English")
        test.assertEqual(labels[at + 1], "DSL", r["id"])
        test.assertIn("Operations", labels)
        if "dsl" in r:
            test.assertIn(f"<pre><code>{shown}</code></pre>", got[at + 1][1], r["id"])
        else:
            test.assertIn("No DSL text.", got[at + 1][1], r["id"])
            for word in html.escape(r["dsl_gap"], quote=True).split("`")[0].split():
                test.assertIn(word, got[at + 1][1], r["id"])
        test.assertTrue(got[at][1].strip(), r["id"])
    test.assertGreater(rows, 0)
    test.assertIn("@media (max-width:900px)", page)
    test.assertIn("content:attr(data-label)", page)
    test.assertNotIn("<script", page)


class ViewTests(unittest.TestCase):
    # 2026-12-24.rule_dsl_column/T-15
    def test_domain_view(self):
        ws, model = TD.shared()
        page = (ws.folder / "view.html").read_text(encoding="utf-8")
        check_view(self, page, model, lambda r: r["kind"] == "lifecycle")
        sample = EXAMPLES / "components-domain-ontology" / "ontology"
        folder = next((sample / "domain").glob("*/view.html")).parent
        grouped = json.loads((folder / "domain.json").read_text(encoding="utf-8"))
        rendered = TD.inspect_domain._load(ARCH / "arch-ontology-components-domain" / "scripts" / "render_domain_view.py", "view_t").render(
            dict(grouped, rules=[dict(r, dsl=f"on {r['id'].split(':')[1].split('@')[0]}\nskip") for r in grouped["rules"]]))
        for r in grouped["rules"]:
            if r["id"].endswith("@default"):
                self.assertIn(html.escape(f"on {r['id'].split(':')[1].split('@')[0]}\nskip"), rendered)

    # 2026-12-24.rule_dsl_column/T-16
    def test_behaviour_view(self):
        ws, model = TB.shared()
        page = (ws.folder / "view.html").read_text(encoding="utf-8")
        check_view(self, page, model, lambda r: False)
        for r in model["rules"]:
            for g in r["governs"]:
                if g["type"] == "operation":
                    self.assertIn(g["ref"], dict(cells(view_row(page, r["id"])))["Operations"], r["id"])

    # 2026-12-24.rule_dsl_column/T-17
    def test_pages(self):
        for ws, model, folder, prefix in ((*TD.shared(), "entities", "entity"), (*TB.shared(), "operations", "operation")):
            summary = (ws.folder / "summary.md").read_text(encoding="utf-8")
            for r in model["rules"]:
                self.assertTrue("dsl" in r or "dsl_gap" in r, r["id"])
                if folder == "entities":
                    names = [re.split(r"[.@#]", r["id"].split(":", 1)[1], maxsplit=1)[0]]
                else:
                    names = [o["id"] for o in model["operations"] if r["id"] in o["rules"]]
                pages = [summary] + [(ws.folder / folder / f"{n}.md").read_text(encoding="utf-8") for n in names]
                for page in pages:
                    if "dsl" in r:
                        blocks = [re.sub(r"(?m)^  ", "", b) if b.startswith("  ") else b for b in re.findall(r"(?ms)^ *```text\n(.*?)^ *```$", page)]
                        self.assertTrue(any(r["dsl"] in b for b in blocks), f"{prefix} {r['id']}")
                    else:
                        self.assertIn(r["dsl_gap"], page, r["id"])

    # 2026-12-24.rule_dsl_column/T-18
    def test_older_model(self):
        for module, model in ((TD.inspect_domain, TD.shared()[1]), (TB.inspect_behaviour, TB.shared()[1])):
            old = copy.deepcopy(model)
            for r in old["rules"]:
                r.pop("dsl", None)
                r.pop("dsl_gap", None)
                self.assertEqual(RM.validate(r), [])
            name = "domain" if module is TD.inspect_domain else "behaviour"
            scripts = ARCH / f"arch-ontology-components-{name}" / "scripts"
            view = load(scripts / f"render_{name}_view.py", f"old_view_{name}").render(old)
            pages = load(scripts / f"{name}_model.py", f"old_model_{name}").pages(old)
            row = next(r for r in old["rules"] if r["kind"] != "lifecycle")
            self.assertEqual(dict(cells(view_row(view, row["id"]))).get("DSL"), "—")
            self.assertNotIn("```", "".join(pages.values()))


class SampleAndDocumentTests(unittest.TestCase):
    # 2026-12-24.rule_dsl_column/T-19
    def test_samples_show_the_dsl(self):
        for layer in ("domain", "behaviour"):
            folder = next((EXAMPLES / f"components-{layer}-ontology" / "ontology" / layer).glob("*/view.html")).parent
            model = json.loads((folder / f"{layer}.json").read_text(encoding="utf-8"))
            one_of_two(self, model)
            page, summary = ((folder / n).read_text(encoding="utf-8") for n in ("view.html", "summary.md"))
            self.assertGreater(sum("dsl" in r for r in model["rules"]), len(model["rules"]) // 2)
            for r in model["rules"]:
                if "dsl" in r:
                    self.assertIn(html.escape(r["dsl"], quote=True), page, r["id"])
                    self.assertIn(r["dsl"], summary, r["id"])

    # 2026-12-24.rule_dsl_column/T-20
    def test_documents(self):
        model_doc = (ARCH / "rule-model.md").read_text(encoding="utf-8")
        for kind, family in RM.KINDS.items():
            self.assertIn(f"| {family} | `{kind}` |", model_doc)
        for kind in NEW_KINDS:
            self.assertRegex(model_doc, rf"- `{kind}:")
        for key in ("`dsl`", "`dsl_gap`", "rule-dsl.md"):
            self.assertIn(key, model_doc)
        doc = (ARCH / "rule-dsl.md").read_text(encoding="utf-8")
        for word in DSL.STATEMENTS:
            self.assertIn(f"`{word}", doc, word)
        for name in (*TEXT.FUNCTIONS, *TEXT.ACTIONS):
            self.assertIn(f"`{name}(", doc, name)
        examples = re.findall(r"(?ms)^```text\n(.*?)^```$", doc)
        self.assertGreaterEqual(len(examples), 8)
        for e in examples:
            self.assertEqual(DSL.check(e), [], e)


if __name__ == "__main__":
    unittest.main()
