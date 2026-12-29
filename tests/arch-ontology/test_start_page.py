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
LAYER_FILES = {"data-stores": "schema.json", "components": "components.json", "domain": "domain.json", "behaviour": "behaviour.json"}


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
        if target.parent.parent.name in ("components", "data-stores"):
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
        self.assertRegex(text, rf"Components harbour_events {points} points")
        self.assertRegex(text, r"Behaviour harbour_events 4 points")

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
        for name, _, unit, key in data["items"]:
            view = data["units"][unit]["view"]
            self.assert_opens(f"{view}#{key}={urllib.parse.quote(name, safe='')}" if key else view)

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
        self.assertEqual(self.search("BillingManager")[0]["href"], "ontology/components/harbour_events/summary.md")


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
        self.assertIn("release/release.md", page.hrefs)
        self.assertIn("How do we release?", (self.arch / "index.md").read_text(encoding="utf-8"))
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
        return {p.name: p.read_bytes() for p in self.arch.glob("index*")}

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

    def test_files_have_the_same_line_ends_on_each_computer(self):
        self.add_all()
        self.build()
        self.assertFalse([n for n, b in self.files().items() if b"\r" in b])


if __name__ == "__main__":
    unittest.main()
