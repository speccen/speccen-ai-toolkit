"""Tests for the architecture start page (skills/arch/render_start_page.py).

Run: python -I -m unittest discover -s tests/arch-ontology
"""

import contextlib
import html.parser
import importlib.util
import io
import json
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCH = ROOT / "skills" / "arch"
SAMPLE = ROOT / "examples" / "components-behaviour-ontology" / "ontology"
LAYER_FILES = {"data-stores": "schema.json", "components": "components.json", "domain": "domain.json", "behaviour": "behaviour.json", "rules": "rules.json"}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Page(html.parser.HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids, self.hrefs, self.tags, self.text, self._skip = set(), [], [], [], 0
        self.feed(text)
        self.text = " ".join(" ".join(self.text).split())

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        self._skip += tag in ("script", "style")
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("href"):
            self.hrefs.append(a["href"])

    def handle_endtag(self, tag):
        self._skip -= tag in ("script", "style")

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.arch = self.root / ".speccen" / "architecture"
        self.onto = self.arch / "ontology"
        self.mod = load(ARCH / "render_start_page.py", "render_start_page_t")

    def add(self, *layers, codebase="harbour_events"):
        """Layers of the sample; with another codebase name, its JSON says that name too."""
        for layer in layers:
            target = self.onto / layer / codebase
            shutil.copytree(SAMPLE / layer / "harbour_events", target)
            if codebase != "harbour_events":
                path = target / LAYER_FILES[layer]
                doc = json.loads(path.read_text(encoding="utf-8"))
                doc["codebase"] = codebase
                path.write_text(json.dumps(doc), encoding="utf-8")

        shutil.copyfile(SAMPLE / "index.md", self.onto / "index.md")

    def add_all(self):
        self.add(*LAYER_FILES)

    def edit(self, layer, change):
        path = self.onto / layer / "harbour_events" / LAYER_FILES[layer]
        doc = json.loads(path.read_text(encoding="utf-8"))
        change(doc)
        path.write_text(json.dumps(doc), encoding="utf-8")

    def write(self, name, value):
        path = self.arch / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8")

    def run_script(self):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = self.mod.main(["--root", str(self.root)])
        return code, err.getvalue()

    def build(self):
        code, err = self.run_script()
        self.assertEqual((code, err), (0, ""))
        return self.html()

    def html(self):
        return (self.arch / "index.html").read_text(encoding="utf-8")

    def data(self):
        """The search data, as the browser gets them."""
        beside = self.arch / "index-data.js"
        text = beside.read_text(encoding="utf-8") if beside.exists() else self.html()
        return json.loads(re.search(r"START_DATA\s*=\s*(\{.*?\});?\s*(?:</script>|$)", text, re.S).group(1))

    def search(self, query):
        """The results of the page's own search code, run in node."""
        script = (ARCH / "start-page" / "start.js").read_text(encoding="utf-8")
        script += f"\nconsole.log(JSON.stringify(StartPage.search({json.dumps(self.data())}, {json.dumps(query)}, 50).results));"
        path = self.root / "run.js"
        path.write_text(script, encoding="utf-8")
        done = subprocess.run(["node", str(path)], capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def assert_opens(self, href):
        """The file exists, and an anchor is an element of a static view or a name that a scripted viewer knows."""
        path, _, fragment = href.partition("#")
        target = (self.arch / urllib.parse.unquote(path)).resolve() if path else self.arch / "index.html"
        self.assertTrue(target.exists(), href)
        if not fragment:
            return
        anchor = urllib.parse.unquote(fragment)
        if target.suffix == ".md":
            heads = re.findall(r"(?m)^#+ (.*)$", target.read_text(encoding="utf-8"))
            return self.assertIn(anchor, [h.lower().replace(" ", "-") for h in heads], href)
        if "pages" not in target.parts and target.parent.parent.name in ("components", "data-stores"):
            doc = json.loads((target.parent / LAYER_FILES[target.parent.parent.name]).read_text(encoding="utf-8"))
            if "tables" in doc:
                known = {f"t={t['schema']}.{t['name']}" for t in doc["tables"] + doc["views"]}
            else:
                known = ({f"c={c['name']}" for c in doc["components"]} | {f"m={m['name']}" for m in doc["models"]}
                         | {f"o={c['name']}.{o['name']}" for c in doc["components"] for o in c["operations"]})
            self.assertIn(anchor, known, href)
        else:
            self.assertIn(anchor, Page(target.read_text(encoding="utf-8")).ids, href)


class LayersTest(Case):
    def test_one_layer_shows_only_that_layer(self):
        self.add("data-stores")
        page = Page(self.build())
        self.assertIn("ontology/data-stores/harbour_events/view.html", page.hrefs)
        self.assertFalse([h for h in page.hrefs if re.search(r"ontology/(components|domain|behaviour)/", h)])

    def test_each_link_of_the_page_opens(self):
        self.add_all()
        self.add("components", codebase="second shop")
        hrefs = Page(self.build()).hrefs
        self.assertIn("ontology/components/second%20shop/view.html", hrefs)
        for href in hrefs:
            self.assert_opens(href)

    def test_each_link_of_the_markdown_opens(self):
        self.add_all()
        self.build()
        links = re.findall(r"\]\(([^)]+)\)", (self.arch / "index.md").read_text(encoding="utf-8"))
        self.assertIn("ontology/index.md", links)
        self.assertIn("ontology/behaviour/harbour_events/summary.md", links)
        for href in links:
            self.assert_opens(href)

    def test_counts_and_attention_come_from_the_layers(self):
        self.add_all()
        text = Page(self.build()).text
        self.assertIn("21 components", text)
        self.assertIn("24 tables", text)
        summary = (self.onto / "components" / "harbour_events" / "summary.md").read_text(encoding="utf-8")
        points = re.search(r"## Needs attention\n\n(.*?)\n\n", summary, re.S).group(1).count("\n") + 1
        self.assertIn(f"Components: harbour_events {points}", text)
        self.assertIn("Behaviour: harbour_events 4", text)

    def test_the_status_is_not_known_without_the_check(self):
        self.add("components")
        self.assertIn("not known", Page(self.build()).text)

    def test_no_layer_is_an_error_with_a_message(self):
        code, err = self.run_script()
        self.assertEqual(code, 1)
        self.assertIn("no ontology layer", err)

    def test_a_layer_file_that_cannot_be_read_stops_the_build(self):
        self.add("components", "domain")
        for bad in ("{", "[]", '{"format": "speccen.ontology.domain/9"}'):
            (self.onto / "domain" / "harbour_events" / "domain.json").write_text(bad, encoding="utf-8")
            code, err = self.run_script()
            self.assertEqual(code, 1, bad)
            self.assertIn("domain.json", err)
        self.assertFalse((self.arch / "index.html").exists())


@unittest.skipUnless(shutil.which("node"), "node is not on PATH")
class SearchTest(Case):
    def test_each_kind_opens_the_right_place(self):
        self.add_all()
        self.build()
        for query, kind, href in (
                ("BillingManager", "component", "ontology/components/harbour_events/view.html#c=BillingManager"),
                ("BookingManager.Book", "operation", "ontology/behaviour/harbour_events/view.html#o=BookingManager.Book"),
                ("billing.invoice", "table", "ontology/data-stores/harbour_events/view.html#t=billing.invoice"),
                ("Booking", "entity", "ontology/domain/harbour_events/view.html#e=Booking"),
                ("event_period_check", "rule", "ontology/domain/harbour_events/view.html#r=invariant%3AEvent%40event_period_check")):
            hit = next(r for r in self.search(query) if r["kind"] == kind)
            self.assertEqual(hit["href"], href)
            self.assertEqual(hit["codebase"], "harbour_events")

    def test_an_exact_name_comes_first_and_case_does_not_matter(self):
        self.add_all()
        self.build()
        self.assertEqual(self.search("bookingmanager")[0]["name"], "BookingManager")

    def test_each_result_opens(self):
        self.add_all()
        self.build()
        data = self.data()
        seen = {self.search(name)[0]["href"] for name in ("BillingManager", "core.person", "Booking")}
        for href in seen:
            self.assert_opens(href)
        for name, _, unit, key, own, *_ in (i + [0] * 7 for i in data["items"]):
            view = data["units"][unit]["view"]
            self.assert_opens(f"{view}#{key}={urllib.parse.quote(own or name, safe='')}" if key else view)

    def test_an_operation_without_a_behaviour_layer_opens_the_components_view(self):
        self.add("components")
        self.build()
        self.assertEqual(self.search("BookingManager.Book")[0]["href"], "ontology/components/harbour_events/view.html#o=BookingManager.Book")

    def test_a_rule_without_an_anchor_opens_the_page_of_its_layer(self):
        self.add("domain")
        self.edit("domain", lambda d: d["rules"].append({"id": "invariant:Late@new", "kind": "invariant"}))
        self.build()
        self.assertEqual(self.search("invariant:Late@new")[0]["href"], "ontology/domain/harbour_events/view.html")

    def test_a_layer_without_a_view_opens_its_summary(self):
        self.add("components")
        (self.onto / "components" / "harbour_events" / "view.html").unlink()
        self.build()
        self.assertEqual(self.search("BillingManager")[0]["href"], "pages/ontology/components/harbour_events/summary.html")
        self.assert_opens("pages/ontology/components/harbour_events/summary.html")


class DashboardTest(Case):
    def cards(self, plain):
        return re.findall(r'<article class="card".*?</article>', plain, re.S)

    def test_a_block_appears_only_with_its_data(self):
        """One layer: its card and its charts. All layers: each block. No empty panel, no place or comment of the template."""
        blocks = {"components": [], "data-stores": ["Tables per schema"], "behaviour": ["The operations with the most rules", "Integration rules by kind"],
                  "domain": ["State rules by kind"], "rules": ["Where code and comments disagree"]}
        for layer, titles in blocks.items():
            with self.subTest(layer):
                shutil.rmtree(self.onto, ignore_errors=True)
                self.add(layer)
                plain = self.build()
                heads = re.findall(r"<h2>(.*?)</h2>", plain)
                self.assertEqual(len(self.cards(plain)), 1)
                for other, theirs in blocks.items():
                    for x in theirs:
                        self.assertEqual(any(h.startswith(x) for h in heads), other == layer, x)
        shutil.rmtree(self.onto)
        self.add_all()
        plain = self.build()
        self.assertEqual(len(self.cards(plain)), 5)
        heads = re.findall(r"<h2>(.*?)</h2>", plain)
        for x in [y for z in blocks.values() for y in z] + ["Needs attention", "Read this first"]:
            self.assertTrue(any(h.startswith(x) for h in heads), x)
        self.assertNotRegex(plain, r"\{\{|<!--|<ul(?! id="r")[^>]*></ul>|<section[^>]*></section>")

    def test_no_empty_chart_when_a_number_is_zero(self):
        self.add_all()
        self.edit("behaviour", lambda d: (d.update(needs_attention=[]), [o.update(rules=[]) for o in d["operations"]]))
        self.edit("rules", lambda d: d.update(differences=[]))
        plain = self.build()
        self.assertNotIn("most rules", plain)
        self.assertNotIn("disagree", plain)
        self.assertNotIn("Behaviour: harbour_events", re.search(r"<h2>Needs attention.*?</section>", plain, re.S)[0])

    def test_the_operations_with_the_most_rules(self):
        self.add_all()
        plain = self.build()
        panel = re.search(r"<h2>The operations with the most rules.*?</section>", plain, re.S)[0]
        bars = re.findall(r'<a href="([^"]*)".*?width:([\d.]+)%.*?class="bv">(\d+)<', panel)
        self.assertEqual([int(n) for _, _, n in bars], [11, 8, 5, 4, 4, 3, 3, 1])
        self.assertEqual((bars[0][0], bars[0][1], bars[2][1]), ("ontology/behaviour/harbour_events/view.html#o=BookingManager.Book", "82.0", "37.3"))
        self.assertIn("| 11 |", (self.arch / "index.md").read_text(encoding="utf-8"))

    def test_the_differences(self):
        self.add_all()
        def more(d):
            for n in range(8):
                d["differences"].append({**d["differences"][0], "key": f"HE-2{n}", "conclusion": "unused"})
            d["differences"][0]["issue"] = "SHOP-7"
        self.edit("rules", more)
        plain = self.build()
        panel = re.search(r"<h2>Where code and comments disagree.*?</section>", plain, re.S)[0]
        text = Page(panel).text
        self.assertIn("11 differences. The probable code error has an issue.", text)
        self.assertEqual(re.findall(r"flex:(\d+)", panel), ["1", "1", "9"])
        self.assertEqual(panel.count("<li><a "), 6)
        self.assertLess(text.index("HE-1"), text.index("HE-3"))
        self.assertIn("<em>SHOP-7</em>", panel)
        self.assertIn("All 11 differences", text)

    def test_the_key_of_an_issue_finds_its_difference(self):
        self.add("rules")
        self.edit("rules", lambda d: next(x for x in d["differences"] if x["key"] == "HE-1").update(issue="SHOP-7"))
        self.build()
        found = self.search("shop-7")
        self.assertEqual([(r["kind"], r["href"].partition("#")[2]) for r in found], [("difference", "d=HE-1")])

    def test_a_difference_without_an_error_in_the_code_says_nothing_about_issues(self):
        self.add("rules")
        self.edit("rules", lambda d: d.update(differences=[x for x in d["differences"] if x["conclusion"] != "code"]))
        text = Page(self.build()).text
        self.assertNotIn("probable code error", text)
        self.assertNotIn("Code is probably wrong", text)

    def test_two_codebases_are_two_links_of_one_card_each_with_its_status(self):
        self.add("components")
        self.add("components", codebase="second")
        card, = self.cards(self.build())
        self.assertIn("<b>42</b> components", card)
        self.assertEqual(re.findall(r'<a href="(ontology[^"]*)">(\w+)</a><em class="status [\w-]+">([\w ]+)</em>', card),
                         [("ontology/components/harbour_events/view.html", "harbour_events", "layer changed"), ("ontology/components/second/view.html", "second", "not known")])

    def test_a_data_store_has_no_status(self):
        self.add("data-stores")
        self.assertNotIn('class="status', self.build())

    def test_no_style_moves_anything(self):
        css = (ARCH / "start-page" / "start.css").read_text(encoding="utf-8")
        self.assertNotRegex(css, r"transform|transition|animation|\.card:hover|\.p:hover")

    def test_cards_of_the_team(self):
        self.add("components")
        self.write("docs/how-it-works.md", "# How")
        self.write("docs/release.html", "x")
        pages = [{"question": "How are the pages made?", "path": "docs/how-it-works.md", "card": "About", "icon": "map", "number": 2, "unit": "pages"},
                 {"question": "How do we release?", "path": "docs/release.html", "card": "About"}, {"question": "Who helps?", "path": "docs/release.html"}]
        self.write("start-page.json", {"pages": pages})
        plain = self.build()
        card = self.cards(plain)[1]
        self.assertEqual(Page(card).hrefs, ["pages/docs/how-it-works.html", "pages/docs/how-it-works.html", "docs/release.html"])
        for text in ("About", "How are the pages made? How do we release?", "2 pages", "How it works", "Release"):
            self.assertIn(text, Page(card).text)
        self.assertNotIn("Who helps?", card)
        self.assertIn("Who helps?", plain)
        for wrong in ({"icon": "nothing"}, {"number": "2"}, {"card": ""}, {"number": 2}):
            with self.subTest(wrong):
                self.write("start-page.json", {"pages": [{**pages[2], "card": "About", **wrong}]})
                code, err = self.run_script()
                self.assertEqual(code, 1)
                self.assertIn("start-page.json", err)


@unittest.skipUnless(shutil.which("node"), "node is not on PATH")
class SentenceSearchTest(Case):
    def rules(self, *rules):
        self.add("domain")
        self.edit("domain", lambda d: d["rules"].extend(rules))
        self.build()

    def test_words_that_are_only_in_the_sentence_find_the_rule(self):
        self.add_all()
        self.edit("domain", lambda d: next(r for r in d["rules"] if r["id"] == "invariant:Event@event_period_check").update(
            statement={"text": "A period `cannot` be turned around.", "provenance": "inferred"}))
        self.build()
        hit = self.search("cannot turned")[0]
        self.assertEqual((hit["sentence"], hit["name"], hit["inferred"]), ("A period cannot be turned around.", "invariant:Event@event_period_check", True))
        self.assert_opens(hit["href"])

    def test_the_sentence_is_the_statement_or_else_the_explanation_and_is_short(self):
        self.rules({"id": "a:1", "kind": "x", "statement": {"text": "First one", "provenance": "certified"}, "explanation": "zebra"},
                   {"id": "a:2", "kind": "x", "statement": None, "explanation": "Second " + "word " * 100})
        self.assertEqual(self.search("zebra"), [])
        one, two = self.search("a:1")[0], self.search("a:2")[0]
        self.assertEqual((one["sentence"], one["inferred"], two["inferred"]), ("First one", False, False))
        self.assertLessEqual(len(two["sentence"]), 201)
        self.assertTrue(two["sentence"].endswith("word…"))

    def test_the_order_of_the_results(self):
        self.rules(*({"id": i, "kind": "x", "explanation": e} for i, e in (
            ("zz other", "the qux of fox"), ("fox a qux", ""), ("sentence", "a qux fox here"), ("a qux fox", ""), ("qux fox more", ""), ("qux fox", ""))))
        self.assertEqual([r["name"] for r in self.search("qux fox")], ["qux fox", "qux fox more", "a qux fox", "sentence", "fox a qux", "zz other"])

    def test_a_name_gives_the_same_first_result_as_before(self):
        self.add_all()
        self.build()
        for query, name in (("Manager.Book", "BookingManager.Book"), ("booking", "Booking"), ("invoice", "Invoice"), ("billing invoice", "billing.invoice")):
            with self.subTest(query):
                self.assertEqual(self.search(query)[0]["name"], name)


class CopyTest(Case):
    PAGE = """---
type: x
---
# Release

| Step | Who |
|---|---|
| Build | `List<int>` |

- one
  - two <b>not bold</b>

```sh
echo "<x>"
```

[Summary](../ontology/components/harbour_events/summary.md#needs-attention) · [Other](other.md) · [Part](#release) · [Top](../../../README.md) ·
[Bad](javascript:alert(1)) · [Web](https://example.com/a?b=1&c=2) · [Out](../../../../x.md) · [Mail](mailto:a@example.com)
"""

    def setUp(self):
        super().setUp()
        self.add("components")
        self.write("docs/release.md", self.PAGE)
        self.write("docs/other.md", "# Other")
        self.write("start-page.json", {"pages": [{"question": "How do we release?", "path": "docs/release.md#release"}]})
        self.copy = self.arch / "pages" / "docs" / "release.html"

    def test_a_copy_shows_the_page_and_its_links_work(self):
        plain = self.build()
        self.assertIn('href="pages/docs/release.html#release"', plain)
        text = self.copy.read_text(encoding="utf-8")
        page = Page(text)
        self.assertNotIn("type: x", page.text)
        self.assertTrue({"table", "pre", "ul"} <= set(page.tags))
        self.assertIn("two <b>not bold</b>", page.text)
        self.assertEqual(page.hrefs, ["../../index.html", "../ontology/components/harbour_events/summary.html#needs-attention",
                                      "../../docs/other.md", "#release", "../../../../README.md", "https://example.com/a?b=1&c=2", "../../docs/release.md"])
        summary = Page((self.arch / "pages/ontology/components/harbour_events/summary.html").read_text(encoding="utf-8"))
        self.assertIn("needs-attention", summary.ids)
        self.assertNotIn("commit", text)

    def test_the_first_page_links_to_no_markdown(self):
        self.add("data-stores", "domain", "behaviour", "rules")
        self.write("start-page.json", {"reading_order": ["docs/other.md"], "pages": [{"question": "q", "path": "docs/release.md", "card": "About"}]})
        hrefs = Page(self.build()).hrefs
        self.assertFalse([h for h in hrefs if ".md" in h])
        for h in hrefs:
            self.assert_opens(h)

    def test_a_page_outside_the_architecture_folder(self):
        (self.root / "README.md").write_text("# Read\n\n[a](docs/a.md) [r](.speccen/architecture/docs/release.md)", encoding="utf-8")
        self.write("start-page.json", {"pages": [{"question": "q", "path": "../../README.md"}, {"question": "r", "path": "docs/release.md"}]})
        self.assertIn("pages/_repository/README.html", Page(self.build()).hrefs)
        page = Page((self.arch / "pages/_repository/README.html").read_text(encoding="utf-8"))
        self.assertEqual(page.hrefs, ["../../index.html", "../../../../docs/a.md", "../docs/release.html", "../../../../README.md"])

    def test_a_copy_that_is_not_used_goes_and_an_own_file_stays(self):
        self.build()
        own = self.arch / "pages" / "docs" / "own.html"
        own.write_text("<p>ours, not generated by render_start_page</p>", encoding="utf-8")
        self.write("start-page.json", {})
        self.build()
        self.assertFalse(self.copy.exists())
        self.assertTrue(own.exists())
        own.unlink()
        self.write("start-page.json", {"pages": [{"question": "q", "path": "docs/release.md"}]})
        self.copy.write_text("ours", encoding="utf-8")
        code, err = self.run_script()
        self.assertEqual((code, self.copy.read_text(encoding="utf-8")), (1, "ours"))
        self.assertIn("release.html", err)


class SafetyTest(Case):
    EVIL = '<img src=x onerror="alert(1)"></script><script>alert(2)</script>'

    def test_html_in_a_text_is_shown_as_text(self):
        self.add_all()
        self.edit("domain", lambda d: d["rules"][0].update(id=self.EVIL))
        self.edit("behaviour", lambda d: d.update(codebase=self.EVIL))
        self.write("progress.json", {"format": "speccen.architecture.progress/1", "subjects": [{"layer": "rules", "name": self.EVIL, "state": "open"}]})
        plain = self.build()
        page = Page(plain)
        self.assertNotIn("img", page.tags)
        self.assertNotIn("alert(2)</script>", plain)
        self.assertIn(self.EVIL, page.text)
        self.assertNotIn("img", Page(re.sub(r'data-tip="([^"]*)"', lambda m: "", plain)).tags)
        self.assertIn(self.EVIL, [i[0] for i in self.data()["items"]])
        self.assertNotIn("<img", (self.arch / "index.md").read_text(encoding="utf-8"))

    def test_the_page_asks_nothing_of_the_network(self):
        self.add_all()
        plain = self.build()
        self.assertNotRegex(plain, r"(?i)(src|href)=[\"']?(https?:)?//|\bfetch\(|@import|XMLHttpRequest")

    def test_a_hand_written_file_is_not_overwritten(self):
        for name in ("index.md", "index.html"):
            with self.subTest(name):
                self.add_all() if not self.onto.exists() else None
                for old in ("index.md", "index.html"):
                    (self.arch / old).unlink(missing_ok=True)
                self.write(name, "# Our own page\n")
                code, err = self.run_script()
                self.assertEqual(code, 1)
                self.assertIn("start-page.json", err)
                self.assertEqual((self.arch / name).read_text(encoding="utf-8"), "# Our own page\n")
                self.assertEqual([p.name for p in self.arch.glob("index*")], [name])


class TeamTest(Case):
    def test_own_title_pages_and_reading_order(self):
        self.add_all()
        self.write("release/release.md", "x")
        own = {"title": "Architecture of our system", "reading_order": ["release/release.md"],
               "pages": [{"question": "How do we release?", "path": "release/release.md"}]}
        self.write("start-page.json", own)
        page = Page(self.build())
        self.assertIn("Architecture of our system", page.text)
        self.assertEqual(page.text.count("How do we release?"), 2)
        self.assertIn("pages/release/release.html", page.hrefs)
        text = (self.arch / "index.md").read_text(encoding="utf-8")
        self.assertIn("How do we release?", text)
        self.assertIn("(release/release.md)", text, "a git website shows the Markdown page itself")
        self.assertEqual(json.loads((self.arch / "start-page.json").read_text(encoding="utf-8")), own)

    def test_a_wrong_file_of_the_team_stops_the_build(self):
        self.add("components")
        (self.root.parent / "outside.md").touch()
        self.addCleanup((self.root.parent / "outside.md").unlink)
        for own in ({"reading_order": ["gone.html"]}, {"pages": [{"question": "q", "path": "gone.md"}]}, {"pages": [{"path": "x"}]},
                    {"reading_order": ["../../../outside.md"]}, {"pages": {}}, [], "{"):
            with self.subTest(own):
                self.write("start-page.json", own)
                code, err = self.run_script()
                self.assertEqual(code, 1)
                self.assertIn("start-page.json", err)
                self.assertFalse((self.arch / "index.html").exists())

    def test_progress_shows_the_reason_of_a_subject_left_out(self):
        self.add("components")
        self.assertNotIn("Progress", Page(self.build()).text)
        self.write("progress.json", {"format": "speccen.architecture.progress/1", "subjects": [
            {"layer": "rules", "codebase": "shop", "name": "Lock of an order", "state": "done"},
            {"layer": "frontend", "codebase": "shop", "name": "Drawing", "state": "left out", "reason": "A person does this later"}]})
        for text in (Page(self.build()).text, (self.arch / "index.md").read_text(encoding="utf-8")):
            self.assertIn("Lock of an order", text)
            self.assertIn("A person does this later", text)

    def test_a_wrong_progress_file_stops_the_build(self):
        self.add("components")
        for subject in ({"layer": "rules", "name": "x", "state": "left out"}, {"layer": "rules", "name": "x", "state": "later"}, {"state": "done"}):
            self.write("progress.json", {"format": "speccen.architecture.progress/1", "subjects": [subject]})
            code, err = self.run_script()
            self.assertEqual(code, 1)
            self.assertIn("progress.json", err)


class RepeatTest(Case):
    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *args],
                       check=True, capture_output=True)

    def head(self):
        return subprocess.run(["git", "-C", str(self.root), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()

    def files(self):
        return {p.relative_to(self.arch).as_posix(): p.read_bytes() for p in [*self.arch.glob("index*"), *self.arch.glob("pages/**/*.html")]}

    def test_the_commit_changes_only_together_with_the_content(self):
        self.add_all()
        self.git("init")
        self.git("commit", "--allow-empty", "-m", "one")
        first = self.head()
        self.assertIn(first[:12], Page(self.build()).text)
        before = self.files()
        self.git("commit", "--allow-empty", "-m", "two")
        self.build()
        self.assertEqual(self.files(), before)
        self.edit("domain", lambda d: d["needs_attention"].append("new"))
        self.assertIn(self.head()[:12], Page(self.build()).text)

    def test_large_data_go_to_a_file_beside_the_page_and_back(self):
        self.add_all()
        limit = self.mod.MAX_PAGE
        self.mod.MAX_PAGE = len(self.build().encode("utf-8")) - 1
        plain = self.build()
        self.assertLess(len(plain.encode("utf-8")), self.mod.MAX_PAGE)
        self.assertIn('src="index-data.js"', plain)
        self.assertIn("BillingManager", [i[0] for i in self.data()["items"]])
        before = self.files()
        self.build()
        self.assertEqual(self.files(), before)
        self.mod.MAX_PAGE = limit
        self.build()
        self.assertFalse((self.arch / "index-data.js").exists())

    def test_other_line_ends_alone_change_no_file(self):
        self.add_all()
        self.git("init")
        self.git("commit", "--allow-empty", "-m", "one")
        self.build()
        for p in [*self.arch.glob("index*"), *self.arch.glob("pages/**/*.html")]:
            p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
        before = self.files()
        self.git("commit", "--allow-empty", "-m", "two")
        self.build()
        self.assertEqual(self.files(), before)

    def test_files_have_the_same_line_ends_on_each_computer(self):
        self.add_all()
        self.build()
        self.assertFalse([n for n, b in self.files().items() if b"\r" in b])


if __name__ == "__main__":
    unittest.main()
