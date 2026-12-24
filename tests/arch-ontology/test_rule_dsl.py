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
    ("order?.Status == 1", "?."), ("(a ?? b) > 1", "??"), ("(int)x > 1", "(int)"), ("new[] { 1, 2 }.Any()", "new"),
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
