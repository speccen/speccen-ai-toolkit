"""Tests for the shared rule model and arch-ontology-components-domain.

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

ROOT = pathlib.Path(__file__).resolve().parents[2]
ARCH = ROOT / "skills" / "arch"
DOMAIN_SKILL = ARCH / "arch-ontology-components-domain"
COMPONENTS_SCRIPTS = ARCH / "arch-ontology-components" / "scripts"
FIXTURE = pathlib.Path(__file__).resolve().parent / "fixtures" / "domain"
BUNDLE = "2026-12-19.components_domain"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


rule_model = load(ARCH / "rule_model.py", "rule_model_t")
ontology_index = load(ARCH / "ontology_index.py", "ontology_index_t")
inspect_components = load(COMPONENTS_SCRIPTS / "inspect_components.py", "inspect_components_t")
inspect_domain = load(DOMAIN_SKILL / "scripts" / "inspect_domain.py", "inspect_domain_t")


def quiet(fn, *args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = fn(*args)
    return code, out.getvalue(), err.getvalue()


class Workspace:
    """A temporary repository root with the fixture's data store and components layer."""

    def __init__(self, source=FIXTURE / "src", with_components=True):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.source = source
        self.onto = self.root / ".speccen" / "architecture" / "ontology"
        store = self.onto / "data-stores" / "domainfixture"
        store.mkdir(parents=True)
        shutil.copy(FIXTURE / "schema.json", store / "schema.json")
        if with_components:
            code, _, err = quiet(inspect_components.main, [str(source), "--name", "domain", "--root", str(self.root)])
            assert code == 0, err
        self.folder = self.onto / "domain" / "domain"

    def run(self, *extra):
        return quiet(inspect_domain.main, [str(self.source), "--name", "domain", "--root", str(self.root), *extra])

    def model(self):
        return json.loads((self.folder / "domain.json").read_text(encoding="utf-8"))

    def close(self):
        self.tmp.cleanup()


_SHARED = {}


def shared():
    """One domain run on the fixture, shared by the read-only tests."""
    if "ws" not in _SHARED:
        ws = Workspace()
        (ws.folder).mkdir(parents=True, exist_ok=True)
        (ws.folder / "proposals.json").write_text(json.dumps({
            "state_properties": {"Order.Paid": {"reason": "payment progress decides whether an order may close"},
                                 "Order.Nope": {"reason": "does not exist"}}}), encoding="utf-8")
        code, out, err = ws.run()
        assert code == 0, err
        _SHARED["ws"] = ws
        _SHARED["model"] = ws.model()
    return _SHARED["ws"], _SHARED["model"]


def rules(model, kind=None):
    return [r for r in model["rules"] if kind is None or r["kind"] == kind]


def rule(model, rid):
    hits = [r for r in model["rules"] if r["id"] == rid]
    if not hits:
        raise AssertionError(f"no rule {rid}; have {[r['id'] for r in model['rules']]}")
    return hits[0]


def operations(r):
    return sorted(g["ref"] for g in r["governs"] if g["type"] == "operation")


class RuleModelTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-1
    def test_ids_validation_and_provenance(self):
        a = rule_model.rule_id("transition", "Order.Status->Submitted", where="OrderAccess.Submit")
        b = rule_model.rule_id("transition", "Order.Status->Submitted", where="OrderAccess.Submit")
        self.assertEqual(a, "transition:Order.Status->Submitted@OrderAccess.Submit")
        self.assertEqual(a, b)
        h1 = rule_model.rule_id("invariant", "Order", text="order.Paid <  order.Total")
        h2 = rule_model.rule_id("invariant", "Order", text="order.Paid\n< order.Total")
        self.assertRegex(h1, r"^invariant:Order#[0-9a-f]{8}$")
        self.assertEqual(h1, h2)
        with self.assertRaises(ValueError):
            rule_model.rule_id("nonsense", "Order")

        good = rule_model.make_rule("transition", "Order.Status->Submitted", where="OrderAccess.Submit",
                                    enforced_at=[{"source": "code", "file": "A.cs", "line": 3, "text": "x", "provenance": "declared"}])
        self.assertEqual(rule_model.validate(good), [])
        self.assertEqual(good["family"], "state")
        self.assertEqual(good["provenance"], "declared")

        unknown = dict(good, kind="nonsense")
        self.assertTrue(any("kind" in p for p in rule_model.validate(unknown)))
        outside = dict(good, family="integration")
        self.assertTrue(rule_model.validate(outside))
        guessed = dict(good, enforced_at=[{"source": "code", "file": "A.cs", "line": 3, "text": "x", "provenance": "guessed"}])
        self.assertTrue(any("provenance" in p for p in rule_model.validate(guessed)))
        no_line = dict(good, enforced_at=[{"source": "code", "file": "A.cs", "text": "x", "provenance": "declared"}])
        self.assertTrue(any("line" in p for p in rule_model.validate(no_line)))

        gate = rule_model.make_rule("gate", "OrderManager.Submit->OrderAccess.Submit")
        self.assertEqual(gate["family"], "integration")
        self.assertEqual(rule_model.validate(gate), [])
        self.assertTrue(rule_model.validate(dict(gate, family="state")))

        self.assertEqual(rule_model.strongest(["inferred", "declared"]), "declared")
        self.assertEqual(rule_model.weakest(["inferred", "declared"]), "inferred")


class PreconditionTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-2
    def test_components_layer_required_and_hashed(self):
        ws = Workspace(with_components=False)
        try:
            code, _, err = ws.run()
            self.assertEqual(code, 2)
            self.assertIn("/speccen:arch-ontology-components", err)
            self.assertFalse((ws.onto / "domain").exists())
        finally:
            ws.close()
        ws, model = shared()
        components = (ws.onto / "components" / "domain" / "components.json").read_bytes()
        self.assertEqual(model["components_sha256"], hashlib.sha256(components).hexdigest())


class StatePropertyTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-3
    def test_state_properties(self):
        _, model = shared()
        props = {f"{p['entity']}.{p['property']}": p for p in model["state_properties"]}
        for name in ("Order.Status", "Invoice.StatusCode", "Order.IsDeleted"):
            self.assertIn(name, props)
            self.assertEqual(props[name]["provenance"], "declared")
        self.assertNotIn("Order.Total", props)
        self.assertEqual(props["Order.Paid"]["provenance"], "inferred")
        self.assertIn("payment progress", props["Order.Paid"]["reason"])
        self.assertTrue(any("Order.Nope" in n for n in model["needs_attention"]))


class TransitionTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-4
    def test_transitions_guards_operations_and_tracing(self):
        _, model = shared()
        t = rule(model, "transition:Order.Status->Submitted@OrderAccess.Submit")
        self.assertEqual(t["provenance"], "declared")
        guard = [g for g in t["guards"] if "order!.Status != OrderStatus.Draft" in g["text"]
                 or "order.Status != OrderStatus.Draft" in g["text"]]
        self.assertTrue(guard, t["guards"])
        self.assertEqual(guard[0]["throws"], "InvalidOperationException")
        self.assertIsInstance(guard[0]["line"], int)
        self.assertIn("OrderManager.Submit", operations(t))

        issued = [r for r in rules(model, "transition") if r["id"].startswith("transition:Invoice.StatusCode->issued@")]
        self.assertTrue(issued, [r["id"] for r in rules(model, "transition")])
        self.assertIn("InvoiceManager.Issue", operations(issued[0]))
        approved = [r for r in rules(model, "transition") if r["id"].startswith("transition:Order.Status->Approved@")]
        self.assertTrue(approved)
        self.assertIn("OrderManager.Approve", operations(approved[0]))

        unknown = [r for r in rules(model, "transition") if r["id"].startswith("transition:Order.Status->unknown@")]
        self.assertTrue(unknown)
        self.assertTrue(any("OrderManager.Reopen" in n for n in model["needs_attention"]))


class StateTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-5
    def test_states_and_held_as_data(self):
        ws, model = shared()
        order = rule(model, "lifecycle:Order.Status")
        states = {s["value"]: s for s in order["states"]}
        self.assertEqual(set(states), {"Draft", "Submitted", "Approved", "Closed", "Cancelled"})
        self.assertTrue(any("ck_order_closed" in src for src in states["Closed"]["sources"]))
        invoice = rule(model, "lifecycle:Invoice.StatusCode")
        self.assertEqual({s["value"] for s in invoice["states"]}, {"issued", "void"})
        self.assertEqual(invoice["held_as_data"], "billing.invoice_status")


class InvariantTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-6
    def test_cross_field_invariants_only(self):
        _, model = shared()
        inv = rules(model, "invariant")
        texts = [e["text"] for r in inv for e in r["enforced_at"]]
        self.assertTrue(any("order.Paid < order.Total" in t or "order!.Paid < order.Total" in t for t in texts), texts)
        self.assertTrue(any(r["id"].endswith("@ck_order_closed") or "ck_order_closed" in r["id"] for r in inv))
        self.assertFalse(any("ck_order_total" in r["id"] for r in inv))


class SideEffectTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-7
    def test_side_effects(self):
        _, model = shared()
        se = rules(model, "side-effect")
        ids = [r["id"] for r in se]
        modified = [r for r in se if r["id"].startswith("side-effect:Order.ModifiedAt@")]
        wheres = {r["id"].split("@", 1)[1] for r in modified}
        self.assertTrue(any("SaveChangesAsync" in w for w in wheres), ids)
        self.assertTrue(any("AuditInterceptor" in w for w in wheres), ids)
        self.assertTrue(any("default" in w for w in wheres), ids)
        self.assertTrue(any(r["id"].startswith("side-effect:Order.IsDeleted@") and "soft delete" in json.dumps(r).lower() for r in se), ids)
        self.assertTrue(any(r["id"].startswith("side-effect:Order.RowVersion@") for r in se), ids)
        self.assertTrue(any("balance" in r["id"] for r in se), ids)


class VisibilityTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-8
    def test_visibility(self):
        _, model = shared()
        qf = rule(model, "visibility:Order@query-filter")
        self.assertTrue(any("o => !o.IsDeleted" in e["text"] and isinstance(e.get("line"), int) for e in qf["enforced_at"]))
        ix = rule(model, "visibility:Order@order_open_idx")
        self.assertTrue(any("'Closed'" in e["text"] for e in ix["enforced_at"]))


class StateDependentTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-9
    def test_switch_on_state(self):
        _, model = shared()
        r = rule(model, "state-dependent:Order.Status@ShippingEngine.Quote")
        self.assertIn("Approved", r["values"])
        self.assertFalse([g for g in r["governs"] if g["type"] == "component" and g["ref"] != "ShippingEngine"])
        self.assertNotIn("calls", r)


class ReactionTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-10
    def test_reaction(self):
        _, model = shared()
        r = rule(model, "reaction:Order.Status->Submitted=>OrderSubmitted")
        self.assertEqual(r["handlers"], ["OrderSubmittedHandler"])


class OutputTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-11
    def test_files_determinism_leak_and_certification(self):
        ws = Workspace()
        try:
            code, _, err = ws.run()
            self.assertEqual(code, 0, err)
            for rel in ("domain.json", "summary.md", "entities/Order.md", "entities/Invoice.md", "view.html"):
                self.assertTrue((ws.folder / rel).is_file(), rel)
            first = {p.relative_to(ws.folder).as_posix(): p.read_bytes() for p in ws.folder.rglob("*") if p.is_file()}
            (ws.folder / "entities" / "Gone.md").write_text("old", encoding="utf-8")
            code, _, err = ws.run()
            self.assertEqual(code, 0, err)
            second = {p.relative_to(ws.folder).as_posix(): p.read_bytes() for p in ws.folder.rglob("*") if p.is_file()}
            self.assertEqual(first, second)
            model = ws.model()
            for r in model["rules"]:
                self.assertEqual(rule_model.validate(r), [], r["id"])

            certified = "transition:Order.Status->Submitted@OrderAccess.Submit"
            (ws.folder / "certified.json").write_text(json.dumps({"certified": [certified, "transition:Gone.Status->x@A.B"]}), encoding="utf-8")
            code, _, err = ws.run()
            self.assertEqual(code, 0, err)
            model = ws.model()
            self.assertEqual(rule(model, certified)["provenance"], "certified")
            self.assertIn("transition:Gone.Status->x@A.B", model["stale"])
        finally:
            ws.close()

        tmp = tempfile.TemporaryDirectory()
        try:
            src = pathlib.Path(tmp.name) / "src"
            shutil.copytree(FIXTURE / "src", src)
            (src / "appsettings.json").write_text(json.dumps({"Billing": {"Token": "tok-98765432"}}), encoding="utf-8")
            access = src / "Access" / "InvoiceAccess.cs"
            access.write_text(access.read_text(encoding="utf-8").replace('"void"', '"tok-98765432"'), encoding="utf-8")
            ws = Workspace(source=src)
            try:
                code, _, err = ws.run()
                self.assertEqual(code, 0, err)
                pages = {p.name: p.read_bytes() for p in ws.folder.rglob("*") if p.is_file()}
                self.assertFalse([name for name, data in pages.items() if b"tok-98765432" in data])
                self.assertIn(b"configuration_value_left_out", pages["domain.json"])
            finally:
                ws.close()
        finally:
            tmp.cleanup()


class IndexTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-12
    def test_domain_section_and_store_line(self):
        ws, _ = shared()
        index = (ws.onto / "index.md").read_text(encoding="utf-8")
        self.assertIn("## Domain", index)
        self.assertIn("domain/domain/summary.md", index)
        tmp = tempfile.TemporaryDirectory()
        try:
            copy = pathlib.Path(tmp.name) / "ontology"
            shutil.copytree(ws.onto, copy)
            shutil.rmtree(copy / "domain")
            without = ontology_index.build_index(copy)

            def section(text, name):
                m = re.search(rf"^## {name}\n.*?(?=^## |\Z)", text, re.S | re.M)
                return m.group(0).rstrip("\n") if m else None
            for name in ("Data stores", "Components"):
                self.assertEqual(section(index, name), section(without, name))
        finally:
            tmp.cleanup()
        self.assertTrue(ontology_index.store_line(ws.onto).endswith("1 data store, 1 codebase, 1 domain inventory"))


class ReaderTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-13
    def test_readers_know_the_domain_layer(self):
        so = (ROOT / "skills/sdd/sdd-governing-workflow/references/system-ontology.md").read_text(encoding="utf-8")
        self.assertIn("domain/<codebase>/", so)
        self.assertIn("For the domain layer", so)
        recon = (ROOT / "skills/code/code-review/references/RECON.md").read_text(encoding="utf-8")
        step3 = re.search(r"## 3\. Find the intent\n(.*?)(?=\n## )", recon, re.S).group(1)
        self.assertIn("ontology/domain/", step3)
        probe = (ROOT / "skills/arch/arch-data-probe/SKILL.md").read_text(encoding="utf-8")
        step2 = re.search(r"## Step 2 — Read\n(.*?)(?=\n## )", probe, re.S).group(1)
        self.assertIn("visibility", step2)
        self.assertIn("arch-ontology-components-domain",
                      (ROOT / "skills/sdd/sdd-governing-workflow/references/durable-store.md").read_text(encoding="utf-8"))
        self.assertIn("arch-ontology-components-domain", (ROOT / "scripts/guardrails.lock").read_text(encoding="utf-8"))
        skill = (DOMAIN_SKILL / "SKILL.md").read_text(encoding="utf-8")
        cannot = re.search(r"What it cannot see(.*?)(?=\n## |\Z)", skill, re.S).group(1)
        self.assertIn("trigger", cannot.lower())
        self.assertIn("one call", cannot.lower())
        done = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_guardrails.py")], cwd=ROOT,
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


class ViewTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-14
    def test_view_is_self_contained_with_state_diagrams(self):
        ws, model = shared()
        page = (ws.folder / "view.html").read_text(encoding="utf-8")
        self.assertNotIn("http", page)
        self.assertNotIn("<script src", page)
        self.assertNotIn("<link", page)
        svgs = re.findall(r"<svg[^>]*data-lifecycle=\"([^\"]+)\"[\s\S]*?</svg>", page)
        lifecycles = [r["id"] for r in rules(model, "lifecycle")]
        self.assertEqual(sorted(svgs), sorted(lifecycles))
        order_svg = re.search(r"<svg[^>]*data-lifecycle=\"lifecycle:Order.Status\"[\s\S]*?</svg>", page).group(0)
        for state in ("Draft", "Submitted", "Approved", "Closed", "Cancelled"):
            self.assertIn(f">{state}<", order_svg)
        for t in rules(model, "transition"):
            if t["id"].startswith("transition:Order.Status->"):
                self.assertIn(t["id"].split("@", 1)[1], order_svg)


class SampleTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-15
    def test_sample_is_current(self):
        sample = load(ROOT / "examples" / "components-domain-ontology" / "make_sample.py", "domain_make_sample")
        committed = ROOT / "examples" / "components-domain-ontology" / "ontology"
        tmp = tempfile.TemporaryDirectory()
        try:
            fresh_root = pathlib.Path(tmp.name)
            sample.build(fresh_root)
            fresh = {p.relative_to(fresh_root).as_posix(): p.read_bytes() for p in fresh_root.rglob("*") if p.is_file()}
            have = {p.relative_to(committed).as_posix(): p.read_bytes() for p in committed.rglob("*") if p.is_file()}
            self.assertEqual(sorted(fresh), sorted(have), "rerun examples/components-domain-ontology/make_sample.py")
            for rel in fresh:
                self.assertEqual(fresh[rel], have[rel], f"{rel} is out of date")
        finally:
            tmp.cleanup()
        model = json.loads((committed / "domain" / "harbour_events" / "domain.json").read_text(encoding="utf-8"))
        published = [r for r in model["rules"] if r["id"].startswith("transition:Event.StatusCode->published@")]
        self.assertTrue(published)
        self.assertIn("EventManager.Publish", operations(published[0]))
        self.assertEqual(rule(model, "lifecycle:Event.StatusCode")["held_as_data"], "events.event_status")


SAMPLE_VIEW = ROOT / "examples" / "components-domain-ontology" / "ontology" / "domain" / "harbour_events" / "view.html"


class ViewRepairTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-17
    def test_needs_attention_renders_code_spans(self):
        page = SAMPLE_VIEW.read_text(encoding="utf-8")
        self.assertIn("<code>Booking.StatusCode</code>", page)
        self.assertNotIn("`", page)

    # 2026-12-19.components_domain/T-18
    def test_repeated_defaults_are_grouped(self):
        page = SAMPLE_VIEW.read_text(encoding="utf-8")
        model = json.loads((SAMPLE_VIEW.parent / "domain.json").read_text(encoding="utf-8"))
        grouped = [r["id"] for r in model["rules"] if r["id"].endswith(".created_at@default")]
        self.assertEqual(len(grouped), 14)
        self.assertEqual(len(re.findall(r"database default of <code>created_at</code> on 14 entities", page)), 1)
        for rid in grouped:
            self.assertIn(rid, page)
            self.assertNotIn(f'"><td><code>{rid}</code>', page)
        self.assertIn('<tr id="r=side-effect:Booking.BookedAt@default"><td><code>side-effect:Booking.BookedAt@default</code>', page)


def _sentences_without_code(text):
    plain = re.sub(r"`[^`]*`", "X", text)
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+", plain) if x.strip()]


class ExplanationTests(unittest.TestCase):
    # 2026-12-19.components_domain/T-19
    def test_every_rule_explained_in_ste(self):
        _, model = shared()
        for r in model["rules"]:
            self.assertTrue(r.get("explanation"), r["id"])
            for sentence in _sentences_without_code(r["explanation"]):
                self.assertLessEqual(len(sentence.split()), 20, f"{r['id']}: {sentence}")
        self.assertEqual(rule(model, "transition:Order.Status->Submitted@OrderAccess.Submit")["explanation"],
                         "`OrderAccess.Submit` sets `Order.Status` to `Submitted`. It throws `InvalidOperationException` "
                         "when `order!.Status != OrderStatus.Draft` is true. The operation `OrderManager.Submit` starts it.")
        self.assertEqual(rule(model, "visibility:Order@query-filter")["explanation"],
                         "Every EF Core query on `Order` reads only rows where `o => !o.IsDeleted` is true.")
        self.assertIn("The database holds the full list of states in `billing.invoice_status`. The ontology does not read it.",
                      rule(model, "lifecycle:Invoice.StatusCode")["explanation"])

    # 2026-12-19.components_domain/T-20
    def test_explanations_shown_and_statements_ste(self):
        ws, model = shared()
        submitted = rule(model, "transition:Order.Status->Submitted@OrderAccess.Submit")["explanation"]
        self.assertIn(submitted, (ws.folder / "entities" / "Order.md").read_text(encoding="utf-8"))
        self.assertIn("| Explanation |", (ws.folder / "summary.md").read_text(encoding="utf-8"))
        page = (ws.folder / "view.html").read_text(encoding="utf-8")
        self.assertIn("Every EF Core query on <code>Order</code> reads only rows where <code>o =&gt; !o.IsDeleted</code> is true.", page)
        sample = json.loads((SAMPLE_VIEW.parent / "domain.json").read_text(encoding="utf-8"))
        published = [r for r in sample["rules"] if r["id"] == "transition:Event.StatusCode->published@EventAccess.SetStatus"][0]
        self.assertIsNotNone(published["statement"])
        self.assertEqual(published["statement"]["provenance"], "inferred")
        self.assertIn(html_escape(published["statement"]["text"]), SAMPLE_VIEW.read_text(encoding="utf-8"))
        skill = (DOMAIN_SKILL / "SKILL.md").read_text(encoding="utf-8")
        step3 = re.search(r"## Step 3(.*?)(?=\n## )", skill, re.S).group(1)
        self.assertIn("STE", step3)
        self.assertIn("ste-style.md", step3)
        self.assertIn("`explanation`", (ARCH / "rule-model.md").read_text(encoding="utf-8"))


def html_escape(text):
    import html as _html
    return _html.escape(text, quote=True)


if __name__ == "__main__":
    unittest.main()
