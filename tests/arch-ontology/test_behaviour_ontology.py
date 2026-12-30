"""Tests for arch-ontology-components-behaviour.

Run: python -I -m unittest discover -s tests/arch-ontology
"""

import contextlib
import hashlib
import importlib.util
import io
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
ARCH = ROOT / "skills" / "arch"
SKILL = ARCH / "arch-ontology-components-behaviour"
COMPONENTS_SCRIPTS = ARCH / "arch-ontology-components" / "scripts"
DOMAIN_SCRIPTS = ARCH / "arch-ontology-components-domain" / "scripts"
FIXTURE = pathlib.Path(__file__).resolve().parent / "fixtures" / "behaviour"
ORDER_MANAGER = FIXTURE / "src" / "Managers" / "OrderManager.cs"
BUNDLE = "2026-12-20.components_behaviour"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


rule_model = load(ARCH / "rule_model.py", "rule_model_b")
ontology_index = load(ARCH / "ontology_index.py", "ontology_index_b")
inspect_components = load(COMPONENTS_SCRIPTS / "inspect_components.py", "inspect_components_b")
inspect_domain = load(DOMAIN_SCRIPTS / "inspect_domain.py", "inspect_domain_b")
inspect_behaviour = load(SKILL / "scripts" / "inspect_behaviour.py", "inspect_behaviour_b")
behaviour_model = load(SKILL / "scripts" / "behaviour_model.py", "behaviour_model_b")


def quiet(fn, *args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = fn(*args)
    return code, out.getvalue(), err.getvalue()


def line_of(path, text):
    for n, line in enumerate(pathlib.Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if text in line:
            return n
    raise AssertionError(f"{text!r} not in {path}")


class Workspace:
    """A temporary repository root with the fixture's data store, components layer and (optionally) domain layer."""

    def __init__(self, source=FIXTURE / "src", with_components=True, with_domain=True):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.source = source
        self.onto = self.root / ".speccen" / "architecture" / "ontology"
        store = self.onto / "data-stores" / "behaviourfixture"
        store.mkdir(parents=True)
        shutil.copy(FIXTURE / "schema.json", store / "schema.json")
        if with_components:
            code, _, err = quiet(inspect_components.main, [str(source), "--name", "behaviour", "--root", str(self.root)])
            assert code == 0, err
        if with_domain:
            code, _, err = quiet(inspect_domain.main, [str(source), "--name", "behaviour", "--root", str(self.root)])
            assert code == 0, err
        self.folder = self.onto / "behaviour" / "behaviour"

    def run(self, *extra):
        return quiet(inspect_behaviour.main, [str(self.source), "--name", "behaviour", "--root", str(self.root), *extra])

    def model(self):
        return behaviour_model.unpack(json.loads((self.folder / "behaviour.json").read_text(encoding="utf-8")))

    def files(self):
        return {p.relative_to(self.folder).as_posix(): p.read_bytes() for p in self.folder.rglob("*") if p.is_file()}

    def close(self):
        self.tmp.cleanup()


_SHARED = {}


def shared(with_domain=True):
    """One behaviour run on the fixture, shared by the read-only tests."""
    key = "domain" if with_domain else "plain"
    if key not in _SHARED:
        ws = Workspace(with_domain=with_domain)
        code, out, err = ws.run()
        assert code == 0, err
        _SHARED[key] = (ws, ws.model())
    return _SHARED[key]


def rules(model, kind=None):
    return [r for r in model["rules"] if kind is None or r["kind"] == kind]


def rule(model, rid):
    hits = [r for r in model["rules"] if r["id"] == rid]
    if not hits:
        raise AssertionError(f"no rule {rid}; have {[r['id'] for r in model['rules']]}")
    return hits[0]


def governs(r, kind):
    return [g for g in r["governs"] if g["type"] == kind]


def refs(r, kind):
    return sorted(g["ref"] for g in governs(r, kind))


def operation(model, op_id):
    hits = [o for o in model["operations"] if o["id"] == op_id]
    if not hits:
        raise AssertionError(f"no operation {op_id}")
    return hits[0]


def sentences(text):
    plain = re.sub(r"`[^`]*`", "X", text)
    return [s for s in re.split(r"(?<=[.!?])\s+", plain.strip()) if s]


class RuleModelTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-1
    def test_call_element_type(self):
        r = rule_model.make_rule("gate", "OrderManager.Place->ReviewAccess.Flag", text="order.Total > 1000",
                                 governs=[{"type": "call", "ref": "OrderManager.Place->ReviewAccess.Flag"},
                                          {"type": "operation", "ref": "OrderManager.Place"}],
                                 enforced_at=[{"source": "code", "file": "Managers/OrderManager.cs", "line": 51,
                                               "text": "order.Total > 1000", "provenance": "declared"}])
        self.assertEqual(rule_model.validate(r), [])
        doc = (ARCH / "rule-model.md").read_text(encoding="utf-8")
        record = doc.split("## The record", 1)[1].split("\n## ", 1)[0]
        self.assertIn("`call`", record)
        ids = doc.split("## Ids", 1)[1].split("\n## ", 1)[0]
        for kind in ("gate", "route", "reject", "sequence", "derive"):
            self.assertRegex(ids, rf"`{kind}:[^`]+`")
        self.assertNotIn("(planned)", doc)


class PreconditionTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-2
    def test_components_layer_required(self):
        ws = Workspace(with_components=False, with_domain=False)
        try:
            code, _, err = ws.run()
            self.assertEqual(code, 2)
            self.assertIn("/speccen:arch-ontology-components", err)
            self.assertFalse(ws.folder.exists())
        finally:
            ws.close()

    def test_foreign_domain_layer(self):
        ws = Workspace(with_domain=False)
        try:
            folder = ws.onto / "domain" / "behaviour"
            folder.mkdir(parents=True)
            (folder / "domain.json").write_text(json.dumps({"format": "something.else/1"}), encoding="utf-8")
            code, _, err = ws.run()
            self.assertEqual(code, 2)
            self.assertFalse(ws.folder.exists())
        finally:
            ws.close()

    def test_without_domain_layer(self):
        _, model = shared(with_domain=False)
        self.assertIsNone(model["domain_sha256"])
        self.assertTrue(any("domain layer" in n for n in model["needs_attention"]))

    def test_hashes_of_the_layers_read(self):
        ws, model = shared()
        comp = (ws.onto / "components" / "behaviour" / "components.json").read_bytes()
        dom = (ws.onto / "domain" / "behaviour" / "domain.json").read_bytes()
        self.assertEqual(model["components_sha256"], hashlib.sha256(comp).hexdigest())
        self.assertEqual(model["domain_sha256"], hashlib.sha256(dom).hexdigest())


class CallSiteTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-3
    def test_every_site_of_one_pair(self):
        _, model = shared()
        sites = [s for s in model["sites"] if s["to"] == "OrderAccess.Cancel"
                 and "call:OrderManager.Place->OrderAccess.Cancel" in s["calls"]]
        lines = sorted(s["line"] for s in sites)
        expected = [line_of(ORDER_MANAGER, "catch (PaymentFailedException)") + 2, line_of(ORDER_MANAGER, "case OrderStatus.Draft:") + 1]
        self.assertEqual(lines, sorted(expected))
        self.assertTrue(all(s["file"] == "Managers/OrderManager.cs" for s in sites))
        catch = rule(model, rule_model.rule_id("sequence", "OrderManager.Place", "catch", "catch (PaymentFailedException)"))
        cancel = [g for g in governs(catch, "call") if g["ref"] == "OrderManager.Place->OrderAccess.Cancel"]
        self.assertEqual(len(cancel), 1)
        self.assertEqual(cancel[0]["provenance"], "declared")


class GateTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-4
    def test_review_gate(self):
        _, model = shared()
        r = rule(model, rule_model.rule_id("gate", "OrderManager.Place->ReviewAccess.Flag", text="order.Total > 1000"))
        self.assertEqual(r["family"], "integration")
        self.assertEqual(r["provenance"], "declared")
        self.assertEqual(r["condition"], "order.Total > 1000")
        point = r["enforced_at"][0]
        self.assertEqual((point["file"], point["line"]), ("Managers/OrderManager.cs", line_of(ORDER_MANAGER, "if (order.Total > 1000)")))
        self.assertIn("OrderManager.Place", refs(r, "operation"))
        self.assertIn("OrderManager.Place->ReviewAccess.Flag", refs(r, "call"))


class RouteTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-5
    def test_routes(self):
        _, model = shared()
        vip = rule(model, rule_model.rule_id("route", "OrderManager.Place", text="customer.IsVip"))
        self.assertEqual(len(vip["branches"]), 2)
        callees = sorted(c for b in vip["branches"] for c in b["calls"])
        self.assertEqual(callees, ["MailAccess.Send", "VipDeskAccess.Notify"])
        fulfil = rule(model, rule_model.rule_id("route", "OrderManager.Fulfil", text="order.Status"))
        by_when = {b["when"]: b["calls"] for b in fulfil["branches"]}
        paid = [w for w in by_when if "Paid" in w]
        draft = [w for w in by_when if "Draft" in w]
        self.assertEqual(by_when[paid[0]], ["ShippingAccess.Ship"])
        self.assertEqual(by_when[draft[0]], ["OrderAccess.Cancel"])
        self.assertEqual(refs(fulfil, "operation"), ["OrderManager.Fulfil", "OrderManager.Place"])
        for callee in ("VipDeskAccess.Notify", "MailAccess.Send", "ShippingAccess.Ship", "OrderAccess.Cancel"):
            self.assertFalse([r["id"] for r in rules(model, "gate") if r["id"].split("#")[0].endswith("->" + callee)], callee)


class RejectTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-6
    def test_rejects(self):
        _, model = shared()
        throw = rule(model, rule_model.rule_id("reject", "OrderManager.Place", text="req.Quantity > 50"))
        self.assertEqual(throw["throws"], "ArgumentException")
        early = rule(model, rule_model.rule_id("reject", "OrderManager.Place", text="customer.IsBlocked"))
        self.assertTrue(early["returns"])
        validator = rule(model, "reject:PlaceOrderRequest@PlaceOrderValidator")
        self.assertEqual(validator["provenance"], "declared")
        self.assertIn("OrderManager.Place", refs(validator, "operation"))
        attr = rule(model, "reject:PlaceOrderRequest.Quantity@Range")
        self.assertEqual(attr["enforced_at"][0]["provenance"], "declared")
        link = [g for g in governs(attr, "operation") if g["ref"] == "OrderManager.Place"][0]
        self.assertEqual(link["provenance"], "inferred")
        self.assertIn("model binding", link["reason"])
        self.assertFalse([r for r in model["rules"] if "Orphan" in r["id"]])
        self.assertTrue(any("OrphanValidator" in n for n in model["needs_attention"]))


class SequenceTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-7
    def test_sequences(self):
        _, model = shared()
        catch = rule(model, rule_model.rule_id("sequence", "OrderManager.Place", "catch", "catch (PaymentFailedException)"))
        self.assertEqual(catch["protects"], ["PaymentAccess.Charge"])
        self.assertEqual(catch["undoes"], ["OrderAccess.Cancel"])
        event = rule(model, "sequence:OrderShipped=>OrderShippedHandler.Handle")
        self.assertIn("MailAccess.Send", event["reaches"])
        self.assertFalse([r for r in rules(model, "sequence") if "AuditAccess.Log" in r.get("protects", [])])
        self.assertTrue(any("AuditAccess.Log" in n and "catch" in n for n in model["needs_attention"]))


class DeriveTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-8
    def test_derived_price(self):
        _, model = shared()
        r = rule(model, "derive:OrderManager.Place->OrderAccess.Create.total")
        self.assertEqual(r["argument"], "price")
        self.assertEqual(r["parameter"], "total")
        self.assertEqual(r["source"], "PricingEngine.Quote")
        self.assertFalse([x for x in rules(model, "derive") if x["id"].endswith(".customerId")])


class DomainLinkTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-9
    def test_links(self):
        rid = rule_model.rule_id("route", "OrderManager.Fulfil", text="order.Status")
        _, model = shared()
        linked = sorted(l["id"] for l in rule(model, rid).get("links", []))
        self.assertIn("lifecycle:Order.Status", linked)
        self.assertIn("state-dependent:Order.Status@OrderManager.Fulfil", linked)
        _, plain = shared(with_domain=False)
        self.assertFalse(rule(plain, rid).get("links"))


class InPlayTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-10
    def test_in_play_for_place(self):
        ws, model = shared()
        domain = json.loads((ws.onto / "domain" / "behaviour" / "domain.json").read_text(encoding="utf-8"))
        prov = {r["id"]: r["provenance"] for r in domain["rules"]}
        play = operation(model, "OrderManager.Place")["in_play"]
        by_id = {p["id"]: p for p in play if p["layer"] == "domain"}
        shipped = "transition:Order.Status->Shipped@ShippingAccess.Ship"
        self.assertEqual(by_id[shipped]["provenance"], prov[shipped])
        self.assertEqual(by_id["state-dependent:Order.Status@OrderManager.Fulfil"]["provenance"], "declared")
        self.assertEqual(by_id["lifecycle:Order.Status"]["provenance"], "inferred")
        self.assertIn("the chain reaches its table", by_id["lifecycle:Order.Status"]["reason"])
        store = {(p["table"], p["constraint"]): p for p in play if p["layer"] == "data-store"}
        self.assertEqual(store[("sales.order", "ck_order_total")]["provenance"], "inferred")
        self.assertEqual(store[("sales.order", "order_customer_id_fkey")]["provenance"], "inferred")


class PageTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-11
    def test_operation_page_and_explanations(self):
        ws, model = shared()
        page = (ws.folder / "operations" / "OrderManager.Place.md").read_text(encoding="utf-8")
        for heading in ("## Steps", "## Rules triggering the behaviour", "## Conditions and constraints", "## Invariants in play"):
            self.assertIn(heading, page)
        text = operation(model, "OrderManager.Place")["explanation"]
        self.assertIn("ReviewAccess.Flag", text)
        self.assertIn("order.Total > 1000", text)
        self.assertIn(text, page)
        explanations = [r.get("explanation") for r in model["rules"]] + [o["explanation"] for o in model["operations"]]
        self.assertTrue(all(explanations))
        for e in explanations:
            for s in sentences(e):
                self.assertLessEqual(len(s.split()), 20, s)


class OutputTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-12
    def test_files_and_determinism(self):
        ws = Workspace()
        try:
            self.assertEqual(ws.run()[0], 0)
            model = ws.model()
            names = set(ws.files())
            for need in ("behaviour.json", "summary.md", "view.html"):
                self.assertIn(need, names)
            for op in model["operations"]:
                self.assertIn(f"operations/{op['id']}.md", names)
            first = ws.files()
            (ws.folder / "operations" / "Gone.Op.md").write_text("old", encoding="utf-8")
            self.assertEqual(ws.run()[0], 0)
            self.assertEqual(ws.files(), first)
            for r in model["rules"]:
                self.assertEqual(rule_model.validate(r), [], r["id"])
        finally:
            ws.close()

    def test_configuration_value_is_not_written(self):
        tmp = tempfile.TemporaryDirectory()
        try:
            src = pathlib.Path(tmp.name) / "src"
            shutil.copytree(FIXTURE / "src", src)
            secret = "sk-live-0123456789abcdef"
            (src / "appsettings.json").write_text(json.dumps({"Shop": {"ApiKey": secret}}), encoding="utf-8")
            mgr = src / "Managers" / "CustomerManager.cs"
            mgr.write_text(mgr.read_text(encoding="utf-8").replace(
                "public Task Register(RegisterCustomerRequest req) => _customers.Add(req.Email);",
                "public async Task Register(RegisterCustomerRequest req)\n    {\n        if (req.Email != \"" + secret
                + "\") await _customers.Add(req.Email);\n    }"), encoding="utf-8")
            ws = Workspace(source=src, with_domain=False)
            try:
                code, _, err = ws.run()
                self.assertEqual(code, 0, err)
                pages = ws.files()
                self.assertFalse([name for name, data in pages.items() if secret.encode() in data])
                self.assertIn(b"configuration_value_left_out", pages["behaviour.json"])
                self.assertNotIn(secret, err)
            finally:
                ws.close()
        finally:
            tmp.cleanup()

    def test_certification(self):
        ws = Workspace()
        try:
            gate = rule_model.rule_id("gate", "OrderManager.Place->ReviewAccess.Flag", text="order.Total > 1000")
            ws.folder.mkdir(parents=True)
            (ws.folder / "certified.json").write_text(json.dumps({"certified": [gate, "gate:Nope"]}), encoding="utf-8")
            self.assertEqual(ws.run()[0], 0)
            model = ws.model()
            self.assertEqual(rule(model, gate)["provenance"], "certified")
            self.assertIn("gate:Nope", model["stale"])
        finally:
            ws.close()


class IndexTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-13
    def test_index_section(self):
        ws, _ = shared()
        with_layer = (ws.onto / "index.md").read_text(encoding="utf-8")
        self.assertIn("## Behaviour", with_layer)
        self.assertIn("behaviour/behaviour/summary.md", with_layer)
        tmp = tempfile.TemporaryDirectory()
        try:
            copy = pathlib.Path(tmp.name) / "ontology"
            shutil.copytree(ws.onto, copy)
            shutil.rmtree(copy / "behaviour")
            without = ontology_index.build_index(copy)
            self.assertEqual(with_layer.split("## Behaviour", 1)[0].rstrip("\n") + "\n", without)
        finally:
            tmp.cleanup()
        self.assertIn("1 behaviour inventory", ontology_index.store_line(ws.onto))


class ViewTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-14
    def test_view(self):
        ws, model = shared()
        page = (ws.folder / "view.html").read_text(encoding="utf-8")
        for banned in ("http", "<script", "<link"):
            self.assertNotIn(banned, page)
        self.assertNotRegex(page, r"body\s*\{[^}]*max-width")
        self.assertEqual(page.count('class="op"'), len(model["operations"]))
        place = operation(model, "OrderManager.Place")
        for rid in place["rules"]:
            self.assertIn(rid.replace(">", "&gt;"), page)


class ReaderTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-15
    def test_readers(self):
        def read(*parts):
            return (ROOT.joinpath(*parts)).read_text(encoding="utf-8")
        ref = read("skills", "sdd", "sdd-governing-workflow", "references", "system-ontology.md")
        self.assertIn("behaviour/<codebase>/", ref)
        self.assertIn("operations/<Component>.<Operation>.md", ref)
        self.assertIn("behaviour/<codebase>/operations/", read("skills", "code", "code-review", "references", "RECON.md"))
        probe = read("skills", "arch", "arch-data-probe", "SKILL.md")
        self.assertIn("`gate`", probe)
        self.assertIn("`reject`", probe)
        for text in (read("skills", "sdd", "sdd-governing-workflow", "references", "durable-store.md"),
                     read("skills", "arch", "arch-ontology-components-domain", "SKILL.md")):
            self.assertIn("arch-ontology-components-behaviour", text)
        self.assertNotIn("planned `arch-ontology-components-behaviour`", read("skills", "arch", "arch-ontology-components-domain", "SKILL.md"))
        skill = read("skills", "arch", "arch-ontology-components-behaviour", "SKILL.md")
        cannot = skill.split("## What it cannot see", 1)[1]
        self.assertIn("Polly", cannot)
        self.assertIn("one call", cannot)
        done = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "check_guardrails.py")], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


def _same_tree(test, make_sample_path, committed):
    sample = load(make_sample_path, "make_sample_" + make_sample_path.parent.name.replace("-", "_"))
    tmp = tempfile.TemporaryDirectory()
    try:
        fresh_root = pathlib.Path(tmp.name)
        sample.build(fresh_root)
        fresh = {p.relative_to(fresh_root).as_posix(): p.read_bytes() for p in fresh_root.rglob("*") if p.is_file()}
        have = {p.relative_to(committed).as_posix(): p.read_bytes() for p in committed.rglob("*") if p.is_file()}
        test.assertEqual(sorted(fresh), sorted(have), f"rerun {make_sample_path}")
        for rel in fresh:
            test.assertEqual(fresh[rel], have[rel], f"{rel} is out of date")
    finally:
        tmp.cleanup()


class SpeedTests(unittest.TestCase):
    """What makes a build of a large codebase slow, and what a person sees during it."""

    def test_a_build_reads_each_source_file_one_time_and_prints_its_progress(self):
        ws, read, original = Workspace(), [], pathlib.Path.read_text

        def counted(path, *args, **kwargs):
            read.append(path)
            return original(path, *args, **kwargs)
        with unittest.mock.patch.object(pathlib.Path, "read_text", counted):
            code, _, err = quiet(inspect_behaviour.main, [str(ws.source), "--name", "behaviour", "--root", str(ws.root)])
        self.assertEqual(code, 0, err)
        code_files = [p for p in read if p.suffix == ".cs"]
        self.assertEqual(sorted(code_files), sorted(ws.source.rglob("*.cs")))
        steps = re.findall(r"^\[ *(\d+) s\] (.+)$", err, re.M)
        self.assertEqual([text for _, text in steps], ["read the source", "find the domain facts", "find the calls and their conditions", "make the rules", "write the pages"])

    def test_the_index_of_names_finds_the_same_places_as_a_pattern(self):
        path = load(ARCH / "csharp_path.py", "csharp_path_b")
        texts = [p.read_text(encoding="utf-8-sig") for p in sorted((ROOT / "examples").rglob("*.cs"))]
        texts.append("a.name name @name name2 _name name.name (name) na name")
        for text in texts:
            for name in {*re.findall(r"\w+", text), "a.name", "@name"}:
                for start, end in ((0, len(text)), (len(text) // 3, len(text) // 2)):
                    want = [(m.start(), m.end()) for m in re.compile(rf"(?<![\w.]){re.escape(name)}\b").finditer(text, start, end)]
                    self.assertEqual(path.places_of(text, start, end, name), want, name)


class SampleTests(unittest.TestCase):
    # 2026-12-20.components_behaviour/T-16
    def test_sample_is_current(self):
        base = ROOT / "examples" / "components-behaviour-ontology"
        self.assertTrue((base / "make_sample.py").is_file(), "the behaviour sample does not exist")
        _same_tree(self, base / "make_sample.py", base / "ontology")
        model = json.loads((base / "ontology" / "behaviour" / "harbour_events" / "behaviour.json").read_text(encoding="utf-8"))
        book = [r for r in model["rules"] if "BookingManager.Book" in r["id"]]
        for kind in ("gate", "reject", "sequence", "derive"):
            self.assertTrue([r for r in book if r["kind"] == kind], kind)
        for name in ("components-ontology", "components-domain-ontology"):
            folder = ROOT / "examples" / name
            _same_tree(self, folder / "make_sample.py", folder / "ontology")


if __name__ == "__main__":
    unittest.main()
