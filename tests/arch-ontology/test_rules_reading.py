"""Tests for the layer of rules that an agent read from code and comments (skills/arch/arch-ontology-rules-reading), and for
the module that finds the line of a proof (skills/arch/proof.py).

Run: python -I -m unittest discover -s tests/arch-ontology -p test_rules_reading.py
"""

import contextlib
import hashlib
import html
import html.parser
import importlib.util
import io
import itertools
import json
import os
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
SKILL = ARCH / "arch-ontology-rules-reading"
EXAMPLE = ROOT / "examples" / "components-behaviour-ontology"
WITHOUT_LAYER = ROOT / "examples" / "components-domain-ontology" / "ontology"
UP = "../../../../../"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


proof = load(ARCH / "proof.py", "proof_t")
build_rules = load(SKILL / "scripts" / "build_rules.py", "build_rules_t")
ontology_index = load(ARCH / "ontology_index.py", "ontology_index_t")


class Node:
    """An element of a page, with its elements and texts."""

    def __init__(self, tag="", attrs=(), parent=None):
        self.tag, self.attrs, self.parent, self.kids = tag, dict(attrs), parent, []

    def all(self, *tags):
        for kid in self.kids:
            if isinstance(kid, Node):
                if not tags or kid.tag in tags:
                    yield kid
                yield from kid.all(*tags)

    def text(self):
        parts = [k if isinstance(k, str) else k.text() for k in self.kids if self.tag not in ("script", "style")]
        return " ".join(" ".join(parts).split())

    def hidden(self):
        return "hidden" in self.attrs or bool(self.parent and self.parent.hidden())

    def ids(self):
        return [n.attrs["id"] for n in self.all() if n.attrs.get("id")]

    def hrefs(self):
        return [n.attrs["href"] for n in self.all("a") if n.attrs.get("href")]


class Parser(html.parser.HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.root = self.at = Node()
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.at)
        self.at.kids.append(node)
        if tag not in ("meta", "link", "br", "hr", "img", "input", "col", "wbr"):
            self.at = node

    def handle_endtag(self, tag):
        node = self.at
        while node.parent and node.tag != tag:
            node = node.parent
        self.at = node.parent or self.at

    def handle_data(self, data):
        self.at.kids.append(data)


def page(path):
    return Parser(path.read_text(encoding="utf-8")).root


def plain(markdown):
    """Markdown with its escaped signs as the reader sees them."""
    return html.unescape(re.sub(r"\\([!-/:-@\[-`{-~])", r"\1", markdown))


def links(markdown):
    return re.findall(r"\]\(([^)]+)\)", markdown)


def rule_id(subject, text):
    return "read:" + hashlib.sha1(f"{subject}\n{text}".encode("utf-8")).hexdigest()[:8]


LOCK = """namespace Shop.Core;
// A locked document can be saved by its owner.
class Lock {
    void Save() {
        if (locked) throw new Error();
    }
    void Close() {
        if (locked) return;
    }
    int Old() { return 90; }
}
"""
SAVE = "A locked document cannot be saved"
SAVE_PROOF = "src/Lock.cs ~ void Save() >> if (locked)"  # line 5
RULE = f"rule | {SAVE} | {SAVE_PROOF}"


def diff(key, conclusion="code", title="The owner", last="", code_proof=SAVE_PROOF):
    """A difference; its comment is on line 2."""
    return (f"diff | {key} | {title} | {conclusion} | The owner can save | Nobody can save | A user loses work | "
            f"src/Lock.cs ~ by its owner | {code_proof}{last}")


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name).resolve()
        self.onto = self.root / ".speccen" / "architecture" / "ontology"
        self.write("src/Lock.cs", LOCK)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))

    def folder(self, codebase="shop"):
        return self.onto / "rules" / codebase

    def rules(self, *lines, codebase="shop"):
        self.write(self.folder(codebase).relative_to(self.root) / "rules.txt", "\n".join(lines) + "\n")

    def run_script(self, *args, codebase="shop"):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = build_rules.main([codebase, "--root", str(self.root), *args])
        self.printed = out.getvalue() + err.getvalue()
        return code, err.getvalue()

    def build(self, *lines, codebase="shop"):
        """A build that must work without a warning."""
        if lines:
            self.rules(*lines, codebase=codebase)
        self.assertEqual(self.run_script(codebase=codebase), (0, ""))

    def doc(self, codebase="shop"):
        return json.loads((self.folder(codebase) / "rules.json").read_text(encoding="utf-8"))

    def markdown(self, codebase="shop"):
        return (self.folder(codebase) / "rules.md").read_text(encoding="utf-8")

    def view(self, codebase="shop"):
        return page(self.folder(codebase) / "view.html")

    def files(self):
        return {p.relative_to(self.onto).as_posix(): p.read_bytes() for p in self.onto.rglob("*") if p.is_file()}

    def assert_stops(self, code, *lines, args=()):
        """The build gives this exit code, names each of these lines of rules.txt, and changes no file."""
        before = self.files()
        got, err = self.run_script(*args)
        self.assertEqual(got, code, err)
        for line in lines:
            self.assertRegex(err, rf"rules\.txt:{line}\b")
        self.assertEqual(self.files(), before)
        return err

    def add_layers(self, *layers):
        for layer in layers:
            shutil.copytree(EXAMPLE / "ontology" / layer / "harbour_events", self.onto / layer / "harbour_events")


# 2026-12-29.rules_read_from_code_and_comments/T-1
class ProofTest(Case):
    def find(self, text):
        return proof.Reader(self.root).find(text)

    def assert_line(self, text, line):
        got = self.find(text)
        self.assertEqual((got["path"], got["line"], got["gone"]), (text.split(" ~ ")[0], line, None))
        return got

    def test_one_text_gives_its_line_also_with_other_white_space(self):
        self.write("a.cs", "one\n\tif  (locked)\t{\nthree\n")
        for text in ("if (locked) {", "if   (locked) {"):
            with self.subTest(text):
                self.assertFalse(self.assert_line(f"a.cs ~ {text}", 2)["warning"])

    def test_an_anchor_gives_the_nearest_line_in_its_direction(self):
        lines = [f"line {n}" for n in range(1, 21)]
        for n in (3, 9, 15):
            lines[n - 1] = "if (locked)"
        lines[8] += " // same"
        lines[9] = "void Save()"
        self.write("a.cs", "\n".join(lines))
        for text, line in (("// same >> if (locked)", 9), ("// same << if (locked)", 9),
                           ("void Save() >> if (locked)", 15), ("void Save() << if (locked)", 9)):
            with self.subTest(text):
                self.assertFalse(self.assert_line(f"a.cs ~ {text}", line)["warning"])

    def test_more_than_one_hit_takes_the_first_with_a_warning(self):
        self.write("a.cs", "void Save()\nreturn 1;\nvoid Save()\nreturn 1;\n")
        for text, line in (("return 1;", 2), ("void Save() >> return 1;", 2)):
            with self.subTest(text):
                self.assertRegex(self.assert_line(f"a.cs ~ {text}", line)["warning"] or "", "anchor|longer")

    def test_angle_brackets_of_code_are_no_operator(self):
        self.write("a.cs", "int x;\nList<List<int>> all;\nvar c = a>>b;\n")
        for text, line in (("List<List<int>>", 2), ("a>>b", 3)):
            with self.subTest(text):
                self.assert_line(f"a.cs ~ {text}", line)

    def test_each_kind_of_file_is_read(self):
        text = "first\r\ncaf\u00e9 locked\r\n"
        for name, content in (("mark", b"\xef\xbb\xbf" + text.encode("utf-8")), ("crlf", text.encode("utf-8")),
                              ("utf-16 le", b"\xff\xfe" + text.encode("utf-16-le")), ("utf-16 be", b"\xfe\xff" + text.encode("utf-16-be")),
                              ("windows-1252", text.encode("cp1252")), ("form feed", "first\x0c\ncaf\u00e9 locked\n".encode("utf-8"))):
            with self.subTest(name):
                self.write("a.txt", content)
                self.assert_line("a.txt ~ caf\u00e9 locked", 2)

    def test_a_proof_that_is_gone_says_why(self):
        for text in ("src/None.cs ~ if (locked)", "src/Lock.cs ~ void Delete() >> if (locked)", "src/Lock.cs ~ void Close() >> by its owner",
                     "src/Lock.cs ~ not there", "src/lock.cs ~ void Save()", "SRC/Lock.cs ~ void Save()"):
            with self.subTest(text):
                got = self.find(text)
                self.assertIsNone(got["line"])
                self.assertTrue(got["gone"])

    def test_a_wrong_form_is_not_gone(self):
        with tempfile.TemporaryDirectory() as outside:
            pathlib.Path(outside, "a.cs").write_text("void Save()\n", encoding="utf-8")
            link = self.root / "linked"
            try:
                os.symlink(outside, link, target_is_directory=True)
            except OSError:  # Windows without the right to make a symbolic link
                import _winapi
                _winapi.CreateJunction(outside, str(link))
            try:
                for text in (f"{(self.root / 'src/Lock.cs').as_posix()} ~ void Save()", "/src/Lock.cs ~ void Save()", "../a.cs ~ void Save()",
                             "src/../src/Lock.cs ~ void Save()", "linked/a.cs ~ void Save()", "src/Lock.cs ~ class Lock >> void Save() >> if (locked)",
                             "src/Lock.cs ~ class Lock >> void Close() << if (locked)", "src/Lock.cs", "src/Lock.cs ~ ", " ~ void Save()",
                             "src/Lock.cs ~ void Save() >> ", "src/Lock.cs ~  >> if (locked)"):
                    with self.subTest(text), self.assertRaises(proof.Wrong):
                        self.find(text)
            finally:
                os.rmdir(link) if os.name == "nt" else link.unlink()


# 2026-12-29.rules_read_from_code_and_comments/T-2
class InputTest(Case):
    def test_one_run_names_all_errors(self):
        self.build("## Lock", RULE)
        self.rules("## Lock", RULE,
                   "A line without a kind",
                   "rule | Too few parts",
                   diff("R-1", conclusion="maybe"),
                   RULE.replace("saved", "deleted") + " | owner: me",
                   diff("R-2"),
                   diff("R-2", title="Another title"),
                   "rule | A path outside the repository | ../Lock.cs ~ void Save()",
                   "rule | A text that is gone | src/Lock.cs ~ not there",
                   "diff | R-3 | Too few parts | code")
        err = self.assert_stops(1, 3, 4, 5, 6, 8, 9, 10, 11)
        self.assertNotRegex(err, r"rules\.txt:2\b")

    def test_a_key_of_another_codebase_stops_the_build(self):
        self.build("## Lock", RULE)
        closed = "closed | R-9 | The comment is correct now"
        for mine, other in ((diff("R-9"), diff("R-9")), (diff("R-9"), closed), (closed, diff("R-9"))):
            with self.subTest(mine=mine[:6], other=other[:6]):
                self.rules("## Lock", mine)
                self.rules("## Bill", "", "", "", other, codebase="billing")
                err = self.assert_stops(1, 2, 5)
                self.assertIn("billing", err)
                self.assertIn("R-9", err)

    def test_a_closed_key_and_a_rule_that_is_there_twice_stop_the_build(self):
        self.build("## Lock", RULE)
        for line, *lines in ((3, "closed | R-1 | The comment is correct now", diff("R-1")),
                             (5, RULE, "## Close", "## Lock", f"rule | {SAVE} | src/Lock.cs ~ class Lock")):
            with self.subTest(line):
                self.rules("## Lock", *lines)
                self.assert_stops(1, line)

    def test_a_normal_file_works(self):
        lines = ["## Lock of a document", "", RULE, "## Invoice", RULE, "", "## Lock of a document", "rule | A close does nothing | src/Lock.cs ~ if (locked)", ""]
        self.write(self.folder().relative_to(self.root) / "rules.txt", b"\xef\xbb\xbf" + "\r\n".join(lines).encode("utf-8"))
        code, err = self.run_script()
        self.assertEqual(code, 0, err)
        self.assertEqual(set(re.findall(r"rules\.txt:(\d+)", err)), {"8"}, "only the text that is on two lines has a warning")
        self.assertCountEqual(self.doc()["subjects"], ["Lock of a document", "Invoice"])
        self.assertEqual(self.doc()["counts"]["rules"], 3)
        self.assertEqual(len(re.findall(r"(?m)^#+ .*Lock of a document", self.markdown())), 1)
        self.assertEqual(sum("Lock of a document" in h.text() for h in self.view().all("h2", "h3", "h4")), 1)


# 2026-12-29.rules_read_from_code_and_comments/T-3
class PagesTest(Case):
    CLOSE = "A closed document stays closed"
    LIMIT = "The limit is 90 days"
    LINES = ("## Lock", RULE, diff("R-1", last=" | issue: SHOP-7"), diff("R-2", "comment"),
             "## Close", f"rule | {CLOSE} | src/Lock.cs ~ void Close()", diff("R-3"), diff("R-4", "unused", code_proof="src/Lock.cs ~ int Old()"),
             "closed | R-5 | The comment is correct now",
             "## Lock", f"rule | {LIMIT} | src/Lock.cs ~ return 90")

    def test_the_data_have_each_rule_and_difference(self):
        self.build(*self.LINES)

        def found(text, line):
            return {"proof": text, "path": "src/Lock.cs", "line": line, "gone": None}

        def rule(subject, text, *where):
            return {"id": rule_id(subject, text), "subject": subject, "text": text, "provenance": "inferred", "rule_id": None, "proof": found(*where)}

        def difference(key, subject, conclusion, issue=None, where=(SAVE_PROOF, 5)):
            return {"key": key, "subject": subject, "title": "The owner", "conclusion": conclusion, "comment_says": "The owner can save",
                    "code_does": "Nobody can save", "effect": "A user loses work", "issue": issue, "provenance": "inferred",
                    "comment_proof": found("src/Lock.cs ~ by its owner", 2), "code_proof": found(*where)}

        doc = self.doc()
        self.assertCountEqual(doc.pop("subjects"), ["Lock", "Close"])
        self.assertCountEqual(doc.pop("rules"), [rule("Lock", SAVE, SAVE_PROOF, 5), rule("Close", self.CLOSE, "src/Lock.cs ~ void Close()", 7),
                                                 rule("Lock", self.LIMIT, "src/Lock.cs ~ return 90", 10)])
        self.assertCountEqual(doc.pop("differences"), [
            difference("R-1", "Lock", "code", "SHOP-7"), difference("R-2", "Lock", "comment"), difference("R-3", "Close", "code"),
            difference("R-4", "Close", "unused", where=("src/Lock.cs ~ int Old()", 10))])
        self.assertEqual(doc, {
            "format": "speccen.ontology.rules-reading/1", "codebase": "shop", "closed": [{"key": "R-5", "reason": "The comment is correct now"}],
            "counts": {"subjects": 2, "rules": 3, "differences": 4, "code": 2, "comment": 1, "unused": 1, "closed": 1, "check_again": 0}})

    def test_the_pages_have_the_differences_first_and_then_the_rules(self):
        self.build(*self.LINES)
        group = {**{f"d={k}": c for k, c in (("R-1", "code"), ("R-2", "comment"), ("R-3", "code"), ("R-4", "unused"))},
                 f"r={rule_id('Lock', SAVE)}": "Lock", f"r={rule_id('Lock', self.LIMIT)}": "Lock", f"r={rule_id('Close', self.CLOSE)}": "Close"}
        view = self.view()
        pages = {"rules.md": (plain(self.markdown()), re.findall(r'<a id="([^"]+)">', self.markdown()), re.findall(r"(?m)^#+ (.+)", self.markdown())),
                 "view.html": (view.text(), view.ids(), [h.text() for h in view.all("h1", "h2", "h3", "h4", "summary")])}
        for name, (text, ids, headings) in pages.items():
            with self.subTest(name):
                for words in (r"(?i)\bagent\b", r"(?i)nobody ran the application", r"(?i)\bscope\b", "SHOP-7", "R-5", "The comment is correct now"):
                    self.assertRegex(text, words)
                anchors = [i for i in ids if i in group]
                self.assertCountEqual(anchors, group)
                self.assertEqual([a[0] for a in anchors], list("ddddrrr"))
                runs = [k for k, _ in itertools.groupby(group[a] for a in anchors)]
                self.assertEqual(len(runs), 5, f"one group for each conclusion and each subject: {runs}")
                self.assertTrue([h for h in headings if "closed" in h.lower() and "document" not in h], headings)

    def test_each_link_goes_to_the_line_of_the_proof(self):
        self.write("web/Lock rules#1.ts", "\n\nconst days = 90;\n")
        self.build(*self.LINES, "rule | The page says 90 days | web/Lock rules#1.ts ~ const days")
        lines = {("src/Lock.cs", n) for n in (2, 5, 7, 10)} | {("web/Lock rules#1.ts", 3)}
        view = self.view()
        for name, text, hrefs in (("rules.md", plain(self.markdown()), links(self.markdown())), ("view.html", view.text(), view.hrefs())):
            with self.subTest(name):
                got = set()
                for href in (h for h in hrefs if h.startswith(UP)):
                    self.assertNotIn(" ", href)
                    path, _, line = href.partition("#L")
                    target = (self.folder() / urllib.parse.unquote(path)).resolve()
                    self.assertTrue(target.is_file(), href)
                    got.add((target.relative_to(self.root).as_posix(), int(line)))
                self.assertEqual(got, lines)
                for path, line in lines:
                    self.assertIn(f"{path}:{line}", text)

    def test_two_builds_give_the_same_bytes(self):
        self.build(*self.LINES)
        before = self.files()
        self.assertLessEqual({"index.md", "rules/shop/rules.json", "rules/shop/rules.md", "rules/shop/view.html"}, set(before))
        self.build()
        self.assertEqual(self.files(), before)
        self.assertFalse([name for name, content in before.items() if b"\r" in content])

    def test_signs_of_html_and_markdown_are_shown_as_text(self):
        evil = "<blink>x</blink> *bold* [link](x.md) `code`"
        texts = [f"{evil} {n}" for n in ("subject", "rule", "title", "comment", "effect", "reason")]
        self.write("src/Evil.cs", f"// {evil}\n")
        self.build(f"## {texts[0]}", f"rule | {texts[1]} | src/Evil.cs ~ {evil}",
                   f"diff | R-1 | {texts[2]} | code | {texts[3]} | Nothing | {texts[4]} | src/Evil.cs ~ {evil} | {SAVE_PROOF}",
                   f"closed | R-2 | {texts[5]}")
        view, markdown = self.view(), self.markdown()
        self.assertFalse(list(view.all("blink")))
        self.assertNotIn("x.md", view.hrefs())
        for text in texts:
            self.assertIn(text, view.text())
            self.assertIn(text, plain(markdown))
        active = re.sub(r"(``+).*?\1|\\[!-/:-@\[-`{-~]", "", markdown)  # without code in `` and escaped signs
        for sign in ("<blink>", "*bold*", "](x.md)", "`code`"):
            self.assertNotIn(sign, active)


# 2026-12-29.rules_read_from_code_and_comments/T-4
class UpdateTest(Case):
    LINES = ("## Lock", RULE, "rule | The limit is 90 days | src/Lock.cs ~ return 90", diff("R-1", code_proof="src/Lock.cs ~ int Old()"), diff("R-2"))

    def setUp(self):
        super().setUp()
        self.rules(*self.LINES)

    def change_the_code(self):
        """One new line at the top, and the line of `int Old()` is gone."""
        self.write("src/Lock.cs", "// new\n" + LOCK.replace("    int Old() { return 90; }\n", ""))

    def test_a_proof_that_is_gone_stays_with_a_mark(self):
        self.build()
        marks = self.markdown().count("check again"), self.view().text().count("check again")
        self.change_the_code()
        self.assert_stops(1, 3, 4)
        code, err = self.run_script("--update")
        self.assertEqual(code, 3, err)
        doc = self.doc()
        self.assertEqual({r["text"]: r["proof"]["line"] for r in doc["rules"]}, {SAVE: 6, "The limit is 90 days": None})
        self.assertEqual({d["key"]: (d["comment_proof"]["line"], d["code_proof"]["line"]) for d in doc["differences"]}, {"R-1": (3, None), "R-2": (3, 6)})
        self.assertTrue(next(r for r in doc["rules"] if r["text"] != SAVE)["proof"]["gone"])
        self.assertEqual(doc["counts"]["check_again"], 2)
        view = self.view()
        self.assertGreaterEqual(self.markdown().count("check again"), marks[0] + 2)
        self.assertGreaterEqual(view.text().count("check again"), marks[1] + 2)
        self.assertLessEqual({"d=R-1", f"r={rule_id('Lock', 'The limit is 90 days')}"}, set(view.ids()))
        for hrefs in (links(self.markdown()), view.hrefs()):
            self.assertEqual({h for h in hrefs if h.startswith(UP)}, {f"{UP}src/Lock.cs#L3", f"{UP}src/Lock.cs#L6"})

    def test_another_error_still_stops_the_update(self):
        self.build()
        self.change_the_code()
        self.rules(*self.LINES, diff("R-2"))
        self.assert_stops(1, 6, args=["--update"])


# 2026-12-29.rules_read_from_code_and_comments/T-5
class ConfigurationValueTest(Case):
    def test_a_value_is_refused_and_not_repeated(self):
        value = "Zx9-kkQ2-77"
        self.write("src/Api/appsettings.json", json.dumps({"Store": {"Password": value}}))
        self.write("src/Login.cs", f'var word = "{value}";\n')
        self.build("## Lock", RULE)
        for line in (f"rule | The password is {value} | {SAVE_PROOF}", f"rule | The password is in the code | src/Login.cs ~ {value}",
                     f"closed | R-1 | The password was {value}", f"The password is {value}"):
            with self.subTest(line):
                self.rules("## Lock", RULE, line)
                self.assert_stops(4, 3)
                self.assertNotIn(value, self.printed)

    def test_a_name_of_the_code_is_no_value(self):
        for value, name, content in (("harbour-desk-7", "src/harbour-desk-7/a.txt", "x\n"), ("Harbour.Desk.Core", "src/Desk.cs", "namespace Harbour.Desk.Core;\n")):
            with self.subTest(value):
                self.write("src/appsettings.json", json.dumps({"Part": value}))
                self.rules("## Lock", f"rule | The part {value} does the lock | {SAVE_PROOF}")
                self.assertEqual(self.run_script()[0], 4, "without that name in the code, it is a value")
                self.write(name, content)
                self.build()


# 2026-12-29.rules_read_from_code_and_comments/T-6
class LayersTest(Case):
    EVENT = "invariant:Event@event_period_check"

    def test_the_index_has_the_layer_only_when_it_exists(self):
        shutil.copytree(WITHOUT_LAYER, self.onto)
        before = (self.onto / "index.md").read_bytes()
        self.build("## Lock", RULE, "rule | The limit is 90 days | src/Lock.cs ~ return 90", diff("R-1"), diff("R-2"), diff("R-3", "comment"))
        index = (self.onto / "index.md").read_text(encoding="utf-8")
        self.assertEqual(ontology_index.build_index(self.onto), index)
        intro, _, section = index.partition("## Rules read from code and comments")
        self.assertIn("rules.md", intro.partition("## Data stores")[0])
        row = next(line for line in section.splitlines() if "shop" in line)
        self.assertLessEqual({"rules/shop/rules.md", "rules/shop/rules.json", "rules/shop/view.html"}, set(links(row)))
        self.assertLessEqual({"2", "3"}, {cell.strip() for cell in row.split("|")})
        self.assertIn("1 rules inventory", ontology_index.store_line(self.onto))
        shutil.rmtree(self.onto / "rules")
        self.assertEqual(ontology_index.build_index(self.onto).encode("utf-8"), before)
        self.assertNotIn("rules inventory", ontology_index.store_line(self.onto))

    def test_a_rule_links_to_the_rule_of_another_layer(self):
        self.add_layers("domain", "behaviour")
        behaviour = json.loads((self.onto / "behaviour" / "harbour_events" / "behaviour.json").read_text(encoding="utf-8"))["rules"][0]["id"]
        self.build("## Lock", f"{RULE} | rule: {self.EVENT}", f"rule | The limit is 90 days | src/Lock.cs ~ return 90 | rule: {behaviour}", codebase="harbour_events")
        self.assertCountEqual([r["rule_id"] for r in self.doc("harbour_events")["rules"]], [self.EVENT, behaviour])
        for layer, other in (("domain", self.EVENT), ("behaviour", behaviour)):
            with self.subTest(layer):
                self.assertIn(f"r={other}", page(self.onto / layer / "harbour_events" / "view.html").ids())
                self.assertIn(f"../../{layer}/harbour_events/view.html#r={urllib.parse.quote(other, safe='')}", self.view("harbour_events").hrefs())
                self.assertIn(f"](../../{layer}/harbour_events/", self.markdown("harbour_events"))

    def test_an_unknown_rule_gives_a_warning_and_no_link(self):
        for layers in ((), ("domain",)):
            with self.subTest(layers):
                self.add_layers(*layers)
                self.rules("## Lock", f"{RULE} | rule: invariant:None@gone", codebase="harbour_events")
                code, err = self.run_script(codebase="harbour_events")
                self.assertEqual(code, 0, err)
                self.assertRegex(err, r"rules\.txt:2\b")
                hrefs = self.view("harbour_events").hrefs() + links(self.markdown("harbour_events"))
                self.assertFalse([h for h in hrefs if "None" in h])

    def test_the_other_views_name_the_layer_only_when_it_exists(self):
        self.add_layers("components", "data-stores", "domain", "behaviour")
        views = {}
        for layer in ("domain", "behaviour"):
            script = load(ARCH / f"arch-ontology-components-{layer}" / "scripts" / f"inspect_{layer}.py", f"inspect_{layer}_t")
            folder = self.onto / layer / "harbour_events"
            model = json.loads((folder / f"{layer}.json").read_text(encoding="utf-8"))
            views[layer] = lambda s=script, m=model, f=folder: (s.write_layer(self.onto, m, set()), (f / "view.html").read_bytes())[1]
        before = {layer: write() for layer, write in views.items()}
        self.build("## Lock", RULE, codebase="harbour_events")
        for layer, write in views.items():
            with self.subTest(layer):
                write()
                view = page(self.onto / layer / "harbour_events" / "view.html")
                self.assertIn("Other layers", view.text())
                self.assertEqual([a.text() for a in view.all("a") if a.attrs.get("href") == "../../rules/harbour_events/view.html"], ["Rules"])
        shutil.rmtree(self.onto / "rules")
        self.assertEqual({layer: write() for layer, write in views.items()}, before)


# 2026-12-29.rules_read_from_code_and_comments/T-7
class StartPageTest(Case):
    def start_page(self):
        self.add_layers("domain")
        self.build("## Lock", RULE, diff("R-1", title="The owner cannot save", last=" | issue: SHOP-7"), diff("R-2", "comment", "An old word"),
                   "closed | R-3 | The comment is correct now", codebase="harbour_events")
        self.build("## Lock", diff("R-4", "unused", "Nobody calls this"), codebase="second")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = load(ARCH / "render_start_page.py", "render_start_page_rules_t").main(["--root", str(self.root)])
        self.assertEqual((code, err.getvalue()), (0, ""))
        return page(self.onto.parent / "index.html")

    def data(self):
        beside = self.onto.parent / "index-data.js"
        text = (beside if beside.exists() else self.onto.parent / "index.html").read_text(encoding="utf-8")
        return json.loads(re.search(r"START_DATA\s*=\s*(\{.*?\});?\s*(?:</script>|$)", text, re.S).group(1))

    def node(self, expression):
        """The value of an expression with StartPage, the page's own code, and DATA."""
        script = (ARCH / "start-page" / "start.js").read_text(encoding="utf-8")
        self.write("run.js", f"{script}\nconst DATA = {json.dumps(self.data())};\nconsole.log(JSON.stringify({expression}));")
        done = subprocess.run(["node", str(self.root / "run.js")], capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_the_search_opens_the_rule_or_the_difference(self):
        self.start_page()
        for query, name, kind, element in (("locked saved", SAVE, "rule", f"r={rule_id('Lock', SAVE)}"),
                                           ("r-1", "R-1 The owner cannot save", "difference", "d=R-1")):
            with self.subTest(query):
                hit = self.node(f"StartPage.search(DATA, {json.dumps(query)}, 50).results")[0]
                key, _, value = element.partition("=")
                self.assertEqual(hit, {"name": name, "kind": kind, "layer": "Rules", "codebase": "harbour_events",
                                       "href": f"ontology/rules/harbour_events/view.html#{key}={urllib.parse.quote(value, safe='')}"})
                self.assertIn(element, self.view("harbour_events").ids())

    def test_the_list_has_each_difference_and_no_closed_key(self):
        section = next(n for n in self.start_page().all() if n.attrs.get("id") == "attention")
        table = next(t for t in section.all("table") if t.attrs.get("aria-label") == "Differences")
        rows = [r for r in table.all("tr") if "data-conclusion" in r.attrs]
        self.assertEqual(len(rows), 3)
        self.assertFalse([r for r in rows if "R-3" in r.text()])
        self.assertFalse([i for i in self.data()["items"] if i[0].startswith("R-3")])
        for parts in (("R-1", "The owner cannot save", "code", "harbour_events", "SHOP-7"), ("R-2", "An old word", "comment", "harbour_events"),
                      ("R-4", "Nobody calls this", "unused", "second")):
            with self.subTest(parts[0]):
                row = next(r for r in rows if parts[0] in r.text())
                self.assertEqual(row.attrs["data-conclusion"], parts[2])
                for part in parts:
                    self.assertIn(part, row.text())
        self.assertFalse([r for r in rows if r.hidden()], "all rows show without a script")
        choice = next(s for s in section.all("select") if s.attrs.get("id") == "conclusion")
        self.assertTrue(choice.hidden(), "the filter does nothing without a script")
        self.assertCountEqual([o.attrs.get("value") for o in choice.all("option")], ["", "code", "comment", "unused"])

    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_the_filter_shows_one_conclusion(self):
        self.start_page()
        got = self.node('["", "code", "comment", "unused"].map((c) => ["code", "comment", "unused"].filter((x) => StartPage.matches(x, c)))')
        self.assertEqual(got, [["code", "comment", "unused"], ["code"], ["comment"], ["unused"]])


# 2026-12-29.rules_read_from_code_and_comments/T-8
class SkillAndExampleTest(unittest.TestCase):
    def skill(self):
        path = SKILL / "SKILL.md"
        self.assertTrue(path.is_file(), "the skill has no SKILL.md")
        return path.read_text(encoding="utf-8")

    def test_the_skill_has_the_second_check_and_asks_for_a_go(self):
        text = self.skill()
        section = re.search(r"(?ims)^#+ [^\n]*second check[^\n]*\n(.*?)(?=^#|\Z)", text)
        self.assertTrue(section, "no heading for the second check")
        questions = re.split(r"(?m)^\s*\d\. ", section.group(1))[1:]
        self.assertEqual(len(questions), 4)
        for question, words in zip(questions, (r"\bcomment\b", r"\brun\b", r"\btest\b", r"\beffect\b")):
            self.assertRegex(question.lower(), words)
        self.assertRegex(" ".join(text.split()), r"(?i)(\b(no|never)\b[^.]*\bissues?\b[^.]*\bgo\b|\bonly after\b[^.]*\bgo\b)")

    def test_the_skill_works_without_a_tracker_and_names_no_product(self):
        text = self.skill()
        self.assertRegex(" ".join(text.split()), r"(?i)\b(without an|no) issue tracker\b")
        self.assertNotRegex(text, r"(?i)\b(jira|github issues|azure devops|gitlab|youtrack|bugzilla)\b")

    def test_the_example_is_current_and_shows_each_part(self):
        self.assertTrue((EXAMPLE / "rules.txt").is_file(), "the sample has no rules.txt")
        with tempfile.TemporaryDirectory() as tmp:
            load(EXAMPLE / "make_sample.py", "rules_make_sample_t").build(tmp)
            fresh, have = ({p.relative_to(base).as_posix(): p.read_bytes() for p in base.rglob("*") if p.is_file()}
                           for base in (pathlib.Path(tmp), EXAMPLE / "ontology"))
        self.assertLessEqual({f"rules/harbour_events/{n}" for n in ("rules.txt", "rules.json", "rules.md", "view.html")}, set(have))
        self.assertEqual(sorted(fresh), sorted(have))
        self.assertEqual([name for name in fresh if fresh[name] != have[name]], [], "rerun make_sample.py")
        doc = json.loads(have["rules/harbour_events/rules.json"].decode("utf-8"))
        self.assertEqual({d["conclusion"] for d in doc["differences"]}, {"code", "comment", "unused"})
        proofs = [r["proof"] for r in doc["rules"]] + [d[k] for d in doc["differences"] for k in ("comment_proof", "code_proof")]
        self.assertTrue([p for p in proofs if re.search(" (>>|<<) ", p["proof"])], "no anchor")
        self.assertTrue(doc["closed"])
        self.assertTrue([d for d in doc["differences"] if d["issue"]])
        self.assertTrue([r for r in doc["rules"] if r["rule_id"]])
        folder = EXAMPLE / "ontology" / "rules" / "harbour_events"
        hrefs = [h for h in page(folder / "view.html").hrefs() if "#L" in h]
        self.assertTrue(hrefs)
        for href in hrefs:
            path, _, line = href.partition("#L")
            target = (folder / urllib.parse.unquote(path)).resolve()
            self.assertTrue(target.is_file(), href)
            self.assertLessEqual(int(line), len(target.read_text(encoding="utf-8").splitlines()), href)


if __name__ == "__main__":
    unittest.main()
