"""Tests for the navigable ontology views: links between the layers, anchors, state changes on behaviour steps.

Run: python -I -m unittest discover -s tests/arch-ontology
"""

import html
import html.parser
import importlib.util
import json
import pathlib
import re
import unittest
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCH = ROOT / "skills" / "arch"
SNAPSHOTS = HERE / "fixtures" / "navigation"
SAMPLE = ROOT / "examples" / "components-behaviour-ontology" / "ontology"
BUNDLE = "2026-12-20.behaviour_ontology_navigation"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


TB = load(HERE / "test_behaviour_ontology.py", "test_behaviour_for_navigation")
quiet = TB.quiet
inspect_domain = TB.inspect_domain


def links():
    return load(ARCH / "ontology_links.py", "ontology_links_t")


class Page(html.parser.HTMLParser):
    """The ids and hrefs of an HTML page, and its visible text; script, style and tooltip (`title`) content is not text."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids, self.hrefs, self.text, self._skip = [], [], [], 0
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "title"):
            self._skip += 1
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "a" and a.get("href"):
            self.hrefs.append(a["href"])

    def handle_endtag(self, tag):
        if tag in ("script", "style", "title"):
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)

    def visible(self):
        return " ".join(self.text)


def enc(x):
    return urllib.parse.quote(x, safe="")


def card(page, op):
    """The raw HTML of one operation card of the behaviour view."""
    start = page.find(f'id="o={html.escape(op, quote=True)}"')
    if start < 0:
        raise AssertionError(f"no card id=\"o={op}\"")
    nxt = page.find('class="op"', start + 1)
    return page[start:nxt if nxt > 0 else len(page)]


def row(page, rid):
    start = page.find(f'id="r={html.escape(rid, quote=True)}"')
    if start < 0:
        raise AssertionError(f"no row id=\"r={rid}\"")
    return page[start:page.index("</tr>", start)]


def strip_state(steps):
    out = []
    for s in steps:
        s = {k: v for k, v in s.items() if k not in ("state_changes", "steps_id")}
        s["steps"] = strip_state(s.get("steps", []))
        out.append(s)
    return out


def without_dsl(rules):
    """The rule records without the two keys that 2026-12-24.rule_dsl_column adds; everything else stays pinned."""
    return [{k: v for k, v in r.items() if k not in ("dsl", "dsl_gap")} for r in rules]


def behaviour_snapshot(model):
    """The records of the five kinds that existed when the snapshot was made."""
    later = {r["id"] for r in model["rules"] if r["kind"] in ("failure", "permission")}

    def earlier(x):
        if isinstance(x, dict):
            return {k: [i for i in v if i not in later] if k == "rules" else earlier(v) for k, v in x.items()}
        return [earlier(i) for i in x] if isinstance(x, list) else x

    model = dict(model, rules=[r for r in model["rules"] if r["id"] not in later], operations=earlier(model["operations"]))
    return {"rules": without_dsl(model["rules"]),
            "operations": [{"id": o["id"], "rules": o["rules"], "tables": o["tables"], "apis": o["apis"], "in_play": o["in_play"],
                            "steps": strip_state(o["steps"])} for o in model["operations"]]}


def domain_snapshot(ws):
    d = json.loads((ws.onto / "domain" / "behaviour" / "domain.json").read_text(encoding="utf-8"))
    return {"rules": without_dsl(d["rules"]), "state_properties": d["state_properties"]}


def find_step(steps, to):
    for s in steps:
        if s.get("to") == to:
            return s
        hit = find_step(s.get("steps", []), to)
        if hit:
            return hit
    return None


def all_steps(steps):
    for s in steps:
        yield s
        yield from all_steps(s.get("steps", []))


def called(steps):
    return sorted({s["to"].split(".")[0] for s in all_steps(steps) if s.get("to")})


class SafetyNetTests(unittest.TestCase):
    # 2026-12-20.behaviour_ontology_navigation/T-1
    def test_behaviour_records_unchanged(self):
        ws, model = TB.shared()
        want = json.loads((SNAPSHOTS / "behaviour_before.json").read_text(encoding="utf-8"))
        self.assertEqual(behaviour_snapshot(model), want)

    # 2026-12-20.behaviour_ontology_navigation/T-2
    def test_domain_records_unchanged(self):
        ws, _ = TB.shared()
        want = json.loads((SNAPSHOTS / "domain_before.json").read_text(encoding="utf-8"))
        self.assertEqual(domain_snapshot(ws), want)


class StateChangeTests(unittest.TestCase):
    # 2026-12-20.behaviour_ontology_navigation/T-3
    def test_state_changes_on_steps(self):
        _, model = TB.shared()
        fulfil = TB.operation(model, "OrderManager.Fulfil")
        ship = find_step(fulfil["steps"], "ShippingAccess.Ship")
        changes = {c["rule"]: c for c in ship.get("state_changes", [])}
        self.assertIn("transition:Order.Status->Shipped@ShippingAccess.Ship", changes)
        self.assertIn("reaction:Order.Status->Shipped=>OrderShipped", changes)
        t = changes["transition:Order.Status->Shipped@ShippingAccess.Ship"]
        self.assertEqual((t["kind"], t["property"], t["value"]), ("transition", "Order.Status", "Shipped"))
        r = changes["reaction:Order.Status->Shipped=>OrderShipped"]
        self.assertEqual((r["kind"], r["property"], r["value"], r["event"]), ("reaction", "Order.Status", "Shipped", "OrderShipped"))
        cancel = find_step(fulfil["steps"], "OrderAccess.Cancel")
        self.assertIn("transition:Order.Status->Cancelled@OrderAccess.Cancel", [c["rule"] for c in cancel.get("state_changes", [])])

    # 2026-12-20.behaviour_ontology_navigation/T-4
    def test_no_state_changes_without_domain(self):
        _, with_domain = TB.shared()
        ship = find_step(TB.operation(with_domain, "OrderManager.Fulfil")["steps"], "ShippingAccess.Ship")
        self.assertTrue(ship.get("state_changes"), "the same step has state changes when the domain layer exists")
        _, model = TB.shared(with_domain=False)
        for o in model["operations"]:
            for s in all_steps(o["steps"]):
                self.assertNotIn("state_changes", s, o["id"])

    # 2026-12-20.behaviour_ontology_navigation/T-5
    def test_explanation_names_state_changes(self):
        _, model = TB.shared()
        text = TB.operation(model, "OrderManager.Fulfil")["explanation"]
        self.assertIn("It sets `Order.Status` to `Shipped`.", text)
        self.assertIn("This raises `OrderShipped`.", text)
        for o in model["operations"]:
            for sentence in re.split(r"(?<=\.)\s+", re.sub(r"`[^`]*`", "X", o["explanation"])):
                self.assertLessEqual(len(sentence.split()), 20, f"{o['id']}: {sentence}")


class BehaviourViewTests(unittest.TestCase):
    # 2026-12-20.behaviour_ontology_navigation/T-6
    def test_view_links_out(self):
        ws, model = TB.shared()
        page = (ws.folder / "view.html").read_text(encoding="utf-8")
        place = TB.operation(model, "OrderManager.Place")
        hrefs = Page(card(page, "OrderManager.Place")).hrefs
        comp = "../../components/behaviour/view.html"
        self.assertIn(f"{comp}#o=OrderManager.Place", hrefs)
        for c in called(place["steps"]):
            self.assertIn(f"{comp}#c={enc(c)}", hrefs, c)
        for p in place["in_play"]:
            if p["layer"] == "domain":
                self.assertIn(f"../../domain/behaviour/view.html#r={enc(p['id'])}", hrefs, p["id"])
        for r in model["rules"]:
            if r["id"] in place["rules"] and (r.get("attribute") or r.get("validator")):
                model_name = r["id"].split(":", 1)[1].split("@")[0].split(".")[0]
                self.assertIn(f"{comp}#m={enc(model_name)}", hrefs, r["id"])

    # 2026-12-20.behaviour_ontology_navigation/T-7
    def test_no_link_to_a_missing_view(self):
        ws, _ = TB.shared()
        hrefs = Page((ws.folder / "view.html").read_text(encoding="utf-8")).hrefs
        self.assertTrue([h for h in hrefs if h.startswith("../../components/behaviour/view.html#")], "the components view exists")
        self.assertTrue([h for h in hrefs if h.startswith("../../domain/behaviour/view.html#")], "the domain view exists")
        self.assertFalse([h for h in hrefs if "data-stores/" in h])
        ws2, _ = TB.shared(with_domain=False)
        hrefs2 = Page((ws2.folder / "view.html").read_text(encoding="utf-8")).hrefs
        self.assertFalse([h for h in hrefs2 if "domain/" in h])

    # 2026-12-20.behaviour_ontology_navigation/T-8
    def test_marks_and_rows(self):
        ws, model = TB.shared()
        page = (ws.folder / "view.html").read_text(encoding="utf-8")
        ids = Page(page).ids
        for o in model["operations"]:
            hrefs = Page(card(page, o["id"])).hrefs
            for rid in o["rules"]:
                self.assertIn(f"#r={enc(rid)}", hrefs, f"{o['id']}: {rid}")
        for r in model["rules"]:
            self.assertEqual(ids.count(f"r={r['id']}"), 1, r["id"])
            back = Page(row(page, r["id"])).hrefs
            for g in r["governs"]:
                if g["type"] == "operation":
                    self.assertIn(f"#o={enc(g['ref'])}", back, f"{r['id']} → {g['ref']}")

    # 2026-12-20.behaviour_ontology_navigation/T-10
    def test_card_reads_for_a_person(self):
        ws, model = TB.shared()
        page = (ws.folder / "view.html").read_text(encoding="utf-8")
        self.assertNotIn("<script", page)
        place = TB.operation(model, "OrderManager.Place")
        raw = card(page, "OrderManager.Place")
        visible = Page(raw).visible()
        for rid in place["rules"]:
            self.assertNotIn(rid, visible)
        self.assertIn(f'title="{html.escape(place["rules"][0], quote=True)}"', raw)
        self.assertNotRegex(visible, r"\.cs:\d+")
        checks = raw[raw.index("Entry checks"):]
        checks = checks[:checks.index("</ul>")]
        entry = [r["id"] for r in model["rules"] if r["id"] in place["rules"] and (r.get("attribute") or r.get("validator"))]
        self.assertTrue(entry)
        for rid in entry:
            self.assertIn(f"#r={enc(rid)}", Page(checks).hrefs, rid)
        legend = page[page.index('class="legend"'):]
        legend = legend[:legend.index("</div>")]
        for kind in {r["kind"] for r in model["rules"]}:
            self.assertIn(f"k-{kind}", legend, kind)
        index = page[page.index('id="index"'):page.index('id="operations"')]
        for o in model["operations"]:
            self.assertIn(f"#o={enc(o['id'])}", Page(index).hrefs, o["id"])
        sample = (SAMPLE / "behaviour" / "harbour_events" / "view.html").read_text(encoding="utf-8")
        book = card(sample, "BookingManager.Book")
        defaults = re.findall(r"<details[^>]*>.*?</details>", book, re.S)
        sample_model = json.loads((SAMPLE / "behaviour" / "harbour_events" / "behaviour.json").read_text(encoding="utf-8"))
        book_play = [p["id"] for p in TB.operation(sample_model, "BookingManager.Book")["in_play"] if p.get("id", "").endswith("@default")]
        self.assertTrue(book_play)
        for rid in book_play:
            self.assertTrue(any(f"r={enc(rid)}" in d for d in defaults), rid)


class DomainViewTests(unittest.TestCase):
    # 2026-12-20.behaviour_ontology_navigation/T-9
    def test_domain_anchors_and_back_links(self):
        ws, _ = TB.shared()
        folder = ws.onto / "domain" / "behaviour"
        dom = json.loads((folder / "domain.json").read_text(encoding="utf-8"))
        page = (folder / "view.html").read_text(encoding="utf-8")
        ids = Page(page).ids
        for r in dom["rules"]:
            self.assertEqual(ids.count(f"r={r['id']}"), 1, r["id"])
        entities = sorted(p.stem for p in (folder / "entities").glob("*.md"))
        for e in entities:
            self.assertIn(f"e={e}", ids, e)
        named = [r for r in dom["rules"] if any(g["type"] == "operation" for g in r["governs"])]
        self.assertTrue(named)
        for r in named:
            back = Page(row(page, r["id"])).hrefs
            for g in r["governs"]:
                if g["type"] == "operation":
                    self.assertIn(f"../../components/behaviour/view.html#o={enc(g['ref'])}", back, r["id"])
        for e in entities:
            lines = (folder / "entities" / f"{e}.md").read_text(encoding="utf-8").splitlines()
            for i, line in enumerate(lines):
                m = re.match(r"### `(.+)`$", line)
                if m:
                    self.assertEqual(lines[i - 1], f'<a id="r={html.escape(m.group(1), quote=True)}"></a>', f"{e}: {m.group(1)}")
        code, _, err = quiet(inspect_domain.main, [str(ws.source), "--name", "behaviour", "--root", str(ws.root)])
        self.assertEqual(code, 0, err)
        page = (folder / "view.html").read_text(encoding="utf-8")
        for r in named:
            back = Page(row(page, r["id"])).hrefs
            for g in r["governs"]:
                if g["type"] == "operation":
                    self.assertIn(f"../../behaviour/behaviour/view.html#o={enc(g['ref'])}", back, r["id"])


class SampleLinkTests(unittest.TestCase):
    # 2026-12-20.behaviour_ontology_navigation/T-11
    def test_every_link_resolves(self):
        views = sorted(SAMPLE.glob("*/*/view.html"))
        self.assertEqual(len(views), 5)
        comp = json.loads((SAMPLE / "components" / "harbour_events" / "components.json").read_text(encoding="utf-8"))
        schema = json.loads((SAMPLE / "data-stores" / "harbour_events" / "schema.json").read_text(encoding="utf-8"))
        names = {"c": {c["name"] for c in comp["components"]},
                 "o": set(comp["method_chains"]) | {f"{c['name']}.{o['name']}" for c in comp["components"] for o in c["operations"]},
                 "m": {m["name"] for m in comp["models"]},
                 "t": {f"{t['schema']}.{t['name']}" for t in schema["tables"]}}
        ids = {}
        checked = 0
        for view in views:
            for h in Page(view.read_text(encoding="utf-8")).hrefs:
                if "://" in h:
                    self.fail(f"{view}: absolute link {h}")
                path, _, frag = h.partition("#")
                target = (view.parent / path).resolve() if path else view
                self.assertTrue(target.exists(), f"{view.relative_to(SAMPLE)}: {h}")
                if not frag:
                    continue
                frag = urllib.parse.unquote(frag)
                if not target.is_relative_to(SAMPLE.resolve()):  # the proof of a rule: a line of the source
                    self.assertRegex(frag, r"^L[1-9]\d*$", f"{view.relative_to(SAMPLE)}: {h}")
                    self.assertLessEqual(int(frag[1:]), len(target.read_text(encoding="utf-8").splitlines()), h)
                    checked += 1
                    continue
                layer = target.relative_to(SAMPLE.resolve()).parts[0] if path else view.relative_to(SAMPLE).parts[0]
                if layer in ("behaviour", "domain", "rules"):
                    if target not in ids:
                        ids[target] = set(Page(target.read_text(encoding="utf-8")).ids)
                    self.assertIn(frag, ids[target], f"{view.relative_to(SAMPLE)}: {h}")
                else:
                    key, _, name = frag.partition("=")
                    self.assertIn(name, names.get(key, set()), f"{view.relative_to(SAMPLE)}: {h}")
                checked += 1
        self.assertGreater(checked, 100)


class PageTests(unittest.TestCase):
    # 2026-12-20.behaviour_ontology_navigation/T-12
    def test_pages_link(self):
        ws, model = TB.shared()
        fulfil = TB.operation(model, "OrderManager.Fulfil")
        text = (ws.folder / "operations" / "OrderManager.Fulfil.md").read_text(encoding="utf-8")
        for c in called(fulfil["steps"]):
            self.assertIn(f"](../../../components/behaviour/components/{c}.md)", text, c)
        lines = text.splitlines()
        ship = next(i for i, line in enumerate(lines) if line.lstrip().startswith("- calls") and "`ShippingAccess.Ship`" in line)
        self.assertIn("sets `Order.Status` to `Shipped`", lines[ship + 1])
        for p in fulfil["in_play"]:
            if p["layer"] == "domain":
                entity = p["id"].split(":", 1)[1].split(".")[0].split("@")[0].split("-")[0]
                self.assertIn(f"](../../../domain/behaviour/entities/{entity}.md#r={enc(p['id'])})", text, p["id"])


class LinkHelperTests(unittest.TestCase):
    # 2026-12-20.behaviour_ontology_navigation/T-13
    def test_link_helpers(self):
        import tempfile
        L = links()
        rid = "transition:Order.Status->Shipped@ShippingAccess.Ship#ab12"
        self.assertEqual(L.anchor("r", rid), "r=" + rid)
        h = L.href("../../domain/x/view.html", "r", rid)
        self.assertEqual(h, "../../domain/x/view.html#r=transition%3AOrder.Status-%3EShipped%40ShippingAccess.Ship%23ab12")
        self.assertEqual(L.href("", "o", "A.B"), "#o=A.B")
        self.assertEqual(urllib.parse.unquote(h.split("#", 1)[1]), "r=" + rid)
        self.assertNotIn("=", h.split("#r=", 1)[1])
        with tempfile.TemporaryDirectory() as tmp:
            onto = pathlib.Path(tmp)
            (onto / "components" / "cb").mkdir(parents=True)
            (onto / "components" / "cb" / "view.html").write_text("x")
            (onto / "data-stores" / "db").mkdir(parents=True)
            self.assertEqual(L.view_targets(onto, "cb", "db"), {"components": "../../components/cb/view.html"})
            (onto / "data-stores" / "db" / "view.html").write_text("x")
            self.assertEqual(L.view_targets(onto, "cb", "db")["data-store"], "../../data-stores/db/view.html")
            self.assertNotIn("data-store", L.view_targets(onto, "cb", None))
            self.assertEqual(L.store_tables(onto, "db"), set())
            (onto / "data-stores" / "db" / "schema.json").write_text(json.dumps({"tables": [{"schema": "s", "name": "t"}]}))
            self.assertEqual(L.store_tables(onto, "db"), {"s.t"})


if __name__ == "__main__":
    unittest.main()
