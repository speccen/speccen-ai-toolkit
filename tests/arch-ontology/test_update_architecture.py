"""Tests for the update of an existing analysis without a person (skills/arch/update_architecture.py, architecture_settings.py).

Run: python -I -m unittest discover -s tests/arch-ontology

The layers are built one time with the real commands over a copy of the invented sample code; each test works on its own copy. A database is
replaced by a small driver module that the real data store command loads; it answers with the tables of a file.
"""

import contextlib
import importlib.util
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCH = ROOT / "skills" / "arch"
EXAMPLES = ROOT / "examples"
NAME, STORE = "shop", "harbour_events"
CODE = "src/Shop"
PASSWORD = "Very-Secret-Pass-77"
CONNECTION = f"host=db.internal.example dbname=harbour_events user=reader_account password={PASSWORD}"
RULES = f"""## Booking

rule | A booking has at most 10 seats. | {CODE}/Managers/BookingManager.cs ~ request.Quantity > 10)
"""
DRIVER = '''
import json, os, sys

class Connection:
    read_only = False
    def rollback(self): pass
    def close(self): pass

def connect(text, **more):
    answer = json.load(open(os.environ["FAKE_DATABASE"], encoding="utf-8"))
    if answer.get("error"):
        raise RuntimeError(answer["error"] + " " + text)
    sys.modules["__main__"].inspect_postgresql = lambda c: (answer["database"], answer["version"], answer["objects"], [])
    return Connection()
'''


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


COMMANDS = {
    "components": load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_update"),
    "domain": load(ARCH / "arch-ontology-components-domain" / "scripts" / "inspect_domain.py", "inspect_domain_update"),
    "behaviour": load(ARCH / "arch-ontology-components-behaviour" / "scripts" / "inspect_behaviour.py", "inspect_behaviour_update"),
    "rules": load(ARCH / "arch-ontology-rules-reading" / "scripts" / "build_rules.py", "build_rules_update"),
}
START = load(ARCH / "render_start_page.py", "render_start_page_update")
UPDATE = load(ARCH / "update_architecture.py", "update_architecture_t")
VERSION = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]


def quiet(call, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = call(argv)
    return code, out.getvalue(), err.getvalue()


def run(root, layer, *more, name=NAME, code=CODE, want=0):
    argv = [name, "--root", str(root)] if layer == "rules" else [str(root / code), "--name", name, "--root", str(root)]
    got, _, err = quiet(COMMANDS[layer].main, argv + list(more))
    if got != want:
        raise AssertionError(f"{layer}: exit {got}: {err}")
    return err


def files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def setUpModule():
    tmp = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(tmp.cleanup)
    root = Case.built = pathlib.Path(tmp.name) / "repo"
    shutil.copytree(EXAMPLES / "components-ontology" / "src", root / CODE)
    (root / "src" / "Other").mkdir()
    (root / "src" / "Other" / "Other.cs").write_text("namespace Other;\npublic class OtherManager { public void Go() { } }\n", encoding="utf-8")
    onto = root / ".speccen" / "architecture" / "ontology"
    shutil.copytree(EXAMPLES / "components-behaviour-ontology" / "ontology" / "data-stores", onto / "data-stores")
    (onto / "rules" / NAME).mkdir(parents=True)
    (onto / "rules" / NAME / "rules.txt").write_bytes(RULES.encode())
    for layer in ("components", "domain", "behaviour", "domain", "rules"):
        run(root, layer)
    run(root, "components", "--data-store", STORE, name="other", code="src/Other")
    if quiet(UPDATE.main, ["--root", str(root), "--init"])[0]:
        raise AssertionError("--init failed")
    quiet(START.main, ["--root", str(root)])


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = pathlib.Path(tmp.name)
        self.root = self.tmp / "repo"
        shutil.copytree(self.built, self.root)
        self.arch = self.root / ".speccen" / "architecture"
        self.onto = self.arch / "ontology"
        self.settings = self.arch / "settings.json"
        self.manager = self.root / CODE / "Managers" / "BookingManager.cs"

    def update(self, *more, want=0):
        code, out, err = quiet(UPDATE.main, ["--root", str(self.root), *more])
        self.assertEqual(code, want, out + err)
        return out + err

    def change(self, path, old, new):
        text = path.read_bytes().decode("utf-8")
        self.assertIn(old, text)
        path.write_bytes(text.replace(old, new, 1).encode("utf-8"))

    def set(self, change):
        doc = json.loads(self.settings.read_text(encoding="utf-8"))
        change(doc)
        self.settings.write_text(json.dumps(doc), encoding="utf-8")

    def changed(self, before):
        now = files(self.root)
        return {p for p in {*before, *now} if before.get(p) != now.get(p)}


class SettingsTests(Case):
    def test_a_first_build_writes_the_settings_that_an_update_needs(self):
        self.settings.unlink()
        run(self.root, "components", "--exclude", "Clients/**")
        doc = json.loads(self.settings.read_text(encoding="utf-8"))
        self.assertEqual(doc, {"format": "speccen.architecture.settings/1", "toolkit_version": VERSION, "data_stores": [],
                               "codebases": [{"name": NAME, "source": CODE, "exclude": ["Clients/**"], "taxonomy": None, "data_store": STORE}]})

    def test_an_entry_of_a_person_never_changes(self):
        self.set(lambda d: d["codebases"][0].update(exclude=["Mine/**"]) or d.update(note="mine"))
        before = self.settings.read_bytes()
        self.assertIn("settings.json", run(self.root, "components"))  # a warning: the next update uses the other value
        self.assertEqual(self.settings.read_bytes(), before)

    def test_init_makes_the_settings_of_an_analysis_from_before(self):
        self.settings.unlink()
        self.update("--init")
        doc = json.loads(self.settings.read_text(encoding="utf-8"))
        self.assertEqual([(c["name"], c["source"], c["data_store"]) for c in doc["codebases"]], [("other", "src/Other", STORE), (NAME, CODE, STORE)])
        self.assertEqual([(s["name"], s["connection_env"]) for s in doc["data_stores"]], [(STORE, None)])

    def test_an_own_taxonomy_that_cannot_be_named_is_not_forgotten(self):
        """Without this, the next update builds the layer with the default taxonomy, and nobody sees why all roles changed."""
        self.settings.unlink()
        own = self.tmp / "far" / "away"
        (self.tmp / "deep" / "er").mkdir(parents=True)
        shutil.move(self.root, self.tmp / "deep" / "er" / "repo")
        self.root = self.tmp / "deep" / "er" / "repo"
        own.mkdir(parents=True)
        shutil.copy(ARCH / "arch-ontology-components" / "taxonomies" / "idesign.json", own / "own.json")
        self.assertIn("taxonomy", run(self.root, "components", "--taxonomy", str(own / "own.json")))
        self.assertFalse((self.root / ".speccen" / "architecture" / "settings.json").exists())

    def test_settings_that_are_wrong_stop_with_code_2_and_change_nothing(self):
        cases = {
            "no file": lambda: self.settings.unlink(),
            "no JSON": lambda: self.settings.write_text("{", encoding="utf-8"),
            "other format": lambda: self.set(lambda d: d.update(format="x")),
            "source is not there": lambda: self.set(lambda d: d["codebases"][0].update(source="src/Nothing")),
            "exclude is a text": lambda: self.set(lambda d: d["codebases"][0].update(exclude="x")),
            "a layer without an entry": lambda: self.set(lambda d: d["codebases"].pop()),
            "a data store without an entry": lambda: self.set(lambda d: d["data_stores"].clear()),
            "a connection in the file": lambda: self.set(lambda d: d["data_stores"][0].update(connection_env=CONNECTION)),
        }
        good = self.settings.read_bytes()
        for name, break_it in cases.items():
            with self.subTest(name):
                self.settings.write_bytes(good)
                break_it()
                before = files(self.root)
                out = self.update(want=2)
                self.assertIn("settings.json", out)
                self.assertNotIn(PASSWORD, out)
                self.assertEqual(self.changed(before), set())

    def test_options_that_do_not_go_together(self):
        for more in (("--check", "--accept-version"), ("--init", "--check")):
            self.update(*more, want=2)


class UpdateTests(Case):
    def test_without_a_change_no_file_changes(self):
        before = files(self.root)
        self.update()
        self.assertEqual(self.changed(before), set())

    def test_an_update_gives_the_same_files_as_the_separate_skills(self):
        self.change(self.manager, "public class BookingManager", "public class NewManager { public void Go() { } }\n\npublic class BookingManager")
        (self.root / CODE / "Engines" / "PricingEngine.cs").unlink()
        by_hand = self.tmp / "by-hand"
        shutil.copytree(self.root, by_hand)
        before = files(self.root)
        self.update()
        for layer in ("components", "domain", "behaviour", "domain"):
            run(by_hand, layer)
        run(by_hand, "rules", "--update")
        quiet(START.main, ["--root", str(by_hand)])
        have, want = files(self.root), files(by_hand)
        self.assertEqual(have.keys(), want.keys())
        self.assertEqual([p for p in have if have[p] != want[p]], [])
        changed = self.changed(before)
        self.assertIn(f".speccen/architecture/ontology/components/{NAME}/components.json", changed)
        self.assertEqual([p for p in changed if "/other/" in p or "/data-stores/" in p], [])

    def test_the_report_says_what_changed(self):
        self.change(self.manager, "public class BookingManager", "public class NewManager { public void Go() { } }\n\npublic class BookingManager")
        report = self.tmp / "report.md"
        out = self.update("--report", str(report))
        text = report.read_text(encoding="utf-8")
        self.assertIn(text.strip(), out)
        self.assertRegex(text, r"\| Components \| shop \| .*components \d+ -> \d+")
        self.assertIn("connection_env", text)  # why the data store is left out

    def test_new_and_removed_operations_and_permissions_at_most_20(self):
        lines = UPDATE.difference("operations", {f"A.Old{n:02}" for n in range(25)} | {"A.Same"}, {"A.Same", "A.New"})
        text = "\n".join(lines)
        self.assertIn("`A.New`", text)
        self.assertNotIn("A.Same", text)
        self.assertEqual(text.count("A.Old"), 20)
        self.assertIn("5 more", text)

    def test_changed_settings_make_a_layer_old(self):
        self.set(lambda d: d["codebases"][0].update(exclude=["Clients/**"]))
        self.update("--check", want=3)
        self.update()
        doc = json.loads((self.onto / "components" / NAME / "components.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["exclude"], ["Clients/**"])
        self.update("--check")

    def test_check_changes_no_file(self):
        self.change(self.manager, "request.Quantity > 10)", "request.Quantity > 12)")
        before = files(self.root)
        out = self.update("--check", want=3)
        self.assertIn("request.Quantity > 10)", out)
        self.assertEqual(self.changed(before), set())

    def test_a_proof_that_is_gone_asks_for_a_person_and_the_rest_is_up_to_date(self):
        self.change(self.manager, "request.Quantity > 10)", "request.Quantity > 12)")
        out = self.update(want=3)
        self.assertIn("A booking has at most 10 seats.", out)
        self.assertIn("check again", (self.onto / "rules" / NAME / "rules.md").read_text(encoding="utf-8"))
        before = files(self.root)
        self.update(want=3)
        self.assertEqual(self.changed(before), set())

    def test_a_certified_rule_that_no_longer_exists_asks_for_a_person(self):
        path = self.onto / "domain" / NAME / "certified.json"
        path.write_text('{"certified": ["invariant:Gone@nowhere"]}', encoding="utf-8")
        before = path.read_bytes()
        self.assertIn("invariant:Gone@nowhere", self.update(want=3))
        self.assertEqual(path.read_bytes(), before)
        self.update("--check", want=3)

    def test_the_files_of_a_person_stay(self):
        mine = {"certified.json": '{"certified": []}\r\n', "classification.json": '{"components": {}}\r\n', "notes.md": "mine\r\n"}
        for name, text in mine.items():
            (self.onto / "components" / NAME / name).write_bytes(text.encode())
        self.update()
        for name, text in mine.items():
            self.assertEqual((self.onto / "components" / NAME / name).read_bytes(), text.encode())


class VersionTests(Case):
    def test_another_version_stops_until_a_person_accepts_it(self):
        self.set(lambda d: d.update(toolkit_version="1.0.0"))
        before = files(self.root)
        self.assertIn("--accept-version", self.update(want=2))
        self.assertEqual(self.changed(before), set())
        self.assertIn("1.0.0", run(self.root, "domain"))  # a separate skill only warns
        (self.onto / "components" / NAME / "summary.md").write_bytes(b"of an old version")
        self.update("--accept-version")
        self.assertEqual(json.loads(self.settings.read_text(encoding="utf-8"))["toolkit_version"], VERSION)
        self.assertNotEqual((self.onto / "components" / NAME / "summary.md").read_bytes(), b"of an old version")

    def test_the_version_stays_when_a_layer_fails(self):
        self.set(lambda d: d.update(toolkit_version="1.0.0"))
        (self.onto / "domain" / NAME / "proposals.json").write_text("{", encoding="utf-8")
        self.update("--accept-version", want=1)
        self.assertEqual(json.loads(self.settings.read_text(encoding="utf-8"))["toolkit_version"], "1.0.0")


class FailureTests(Case):
    def test_a_layer_that_fails_keeps_its_files_and_stops_only_what_reads_it(self):
        self.change(self.manager, "public class BookingManager", "public class NewManager { public void Go() { } }\n\npublic class BookingManager")
        (self.root / "src" / "Other" / "Other.cs").write_text("namespace Other;\npublic class SecondManager { public void Go() { } }\n", encoding="utf-8")
        (self.onto / "domain" / NAME / "proposals.json").write_text("{", encoding="utf-8")
        before = files(self.root)
        out = self.update(want=1)
        changed = {p.split("/")[3] + "/" + p.split("/")[4] for p in self.changed(before) if p.startswith(".speccen/architecture/ontology/") and p.count("/") > 4}
        self.assertEqual(changed, {f"components/{NAME}", "components/other"})
        self.assertIn("proposals.json", out)
        self.assertIn(f".speccen/architecture/index.html", self.changed(before))

    def test_a_configuration_value_stops_the_layer_with_code_4_and_is_not_in_the_log(self):
        value = "Hidden-Value-4711"
        (self.root / CODE / "appsettings.json").write_text(json.dumps({"Key": value}), encoding="utf-8")
        path = self.onto / "rules" / NAME / "rules.txt"
        path.write_bytes(path.read_bytes() + f"rule | The key is {value}. | {CODE}/Managers/BookingManager.cs ~ request.Quantity > 10)\n".encode())
        before = files(self.root)
        self.assertNotIn(value, self.update(want=4))
        self.assertEqual([p for p in self.changed(before) if "/rules/" in p], [])

    def test_an_unexpected_error_does_not_show_its_text(self):
        self.assertNotIn(PASSWORD, UPDATE.message(f'Traceback (most recent call last):\n  File "x.py", line 1\nValueError: {CONNECTION}\n'))
        self.assertIn("ValueError", UPDATE.message(f"Traceback (most recent call last):\nValueError: {CONNECTION}\n"))

    def test_two_updates_at_the_same_time_are_not_possible(self):
        lock = self.arch / "update.lock"
        lock.write_text("", encoding="utf-8")
        before = files(self.root)
        self.assertIn("update.lock", self.update(want=1))
        self.assertEqual(self.changed(before), set())
        self.update("--check")
        lock.unlink()
        self.update()
        self.assertFalse(lock.exists())


class DataStoreTests(Case):
    def setUp(self):
        super().setUp()
        self.set(lambda d: d["data_stores"][0].update(connection_env="SHOP_DB", engine="postgresql"))
        driver = self.tmp / "driver"
        driver.mkdir()
        (driver / "psycopg.py").write_text(DRIVER, encoding="utf-8")
        self.schema = self.onto / "data-stores" / STORE / "schema.json"
        doc = json.loads(self.schema.read_text(encoding="utf-8"))
        self.answer = {"database": doc["database"], "version": doc["engine_version"], "objects": [
            {**o, "kind": kind} for kind, key in (("table", "tables"), ("view", "views")) for o in doc[key]]}
        patch = mock.patch.dict(os.environ, {"SHOP_DB": CONNECTION, "PYTHONPATH": str(driver), "FAKE_DATABASE": str(self.tmp / "database.json")})
        patch.start()
        self.addCleanup(patch.stop)
        self.say()

    def say(self):
        (self.tmp / "database.json").write_text(json.dumps(self.answer), encoding="utf-8")

    def test_only_other_row_estimates_change_no_file(self):
        self.update()
        before = files(self.root)
        self.answer["version"] = "99.1"
        for n, o in enumerate(self.answer["objects"]):
            o["row_estimate"] = 1000 + n
        self.say()
        self.update()
        self.assertEqual(self.changed(before), set())

    def test_a_new_table_builds_the_store_and_the_layers_that_read_it(self):
        self.answer["objects"].append({"schema": "core", "name": "new_table", "kind": "table", "columns": [
            {"name": "id", "position": 1, "type": "integer", "nullable": False}]})
        self.say()
        out = self.update()
        self.assertTrue((self.schema.parent / "tables" / "core.new_table.md").is_file())
        for layer in ("Data store", "Components", "Domain", "Behaviour"):
            self.assertIn(f"| {layer} |", out)
        self.update("--check")
        self.answer["objects"].pop()
        self.say()
        self.update()
        self.assertFalse((self.schema.parent / "tables" / "core.new_table.md").exists())

    def test_without_the_variable_the_code_layers_are_still_updated(self):
        self.change(self.manager, "at most 10", "at most ten")
        with mock.patch.dict(os.environ):
            del os.environ["SHOP_DB"]
            self.assertIn("SHOP_DB", self.update())
        self.update("--check")

    def test_another_database_is_not_a_second_store(self):
        self.answer["database"] = "another_db"
        self.say()
        before = files(self.root)
        self.update(want=1)
        self.assertEqual([p for p in self.changed(before) if "/data-stores/" in p], [])

    def test_no_part_of_the_connection_is_in_the_log_or_in_a_file(self):
        self.answer["error"] = "cannot connect with"
        self.say()
        report = self.tmp / "report.md"
        out = self.update("--report", str(report), want=1)
        for part in (PASSWORD, "db.internal.example", "reader_account"):
            self.assertNotIn(part, out + report.read_text(encoding="utf-8"))
            self.assertEqual([p for p, b in files(self.root).items() if part.encode() in b], [])


class OwnNameTests(unittest.TestCase):
    """The name of the codebase with a slash before it is also a configuration value, and an own taxonomy file has that name."""
    NAME, VALUE = "harbour-shop", "/harbour-shop"

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = pathlib.Path(tmp.name) / "repo"
        shutil.copytree(EXAMPLES / "components-ontology" / "src", cls.root / CODE)
        (cls.root / CODE / "appsettings.json").write_text(json.dumps({"BasePath": cls.VALUE}), encoding="utf-8")
        cls.taxonomy = cls.root / "taxonomies" / f"{cls.NAME}.json"
        cls.taxonomy.parent.mkdir()
        shutil.copy(ARCH / "arch-ontology-components" / "taxonomies" / "idesign.json", cls.taxonomy)
        cls.onto = cls.root / ".speccen" / "architecture" / "ontology"
        (cls.onto / "rules" / cls.NAME).mkdir(parents=True)
        (cls.onto / "rules" / cls.NAME / "rules.txt").write_bytes(RULES.encode())
        run(cls.root, "components", "--taxonomy", str(cls.taxonomy), name=cls.NAME)
        for layer in ("domain", "behaviour", "rules", "domain", "behaviour", "domain", "rules"):  # the later ones have links to the rules layer
            run(cls.root, layer, name=cls.NAME)

    def update(self, *more, want=0):
        code, out, err = quiet(UPDATE.main, ["--root", str(self.root), *more])
        self.assertEqual(code, want, out + err)
        return out

    def test_all_layers_are_built_and_current_and_a_second_update_changes_nothing(self):
        self.assertIn(f"rules/{self.NAME}/view.html", (self.onto / "behaviour" / self.NAME / "view.html").read_text(encoding="utf-8"))
        self.update()
        before = files(self.root)
        self.update()
        self.assertEqual(files(self.root), before)
        self.update("--check")
        self.assertNotIn(self.VALUE, (self.onto / "components" / self.NAME / "sources.json").read_text(encoding="utf-8"))

    def test_a_change_in_the_taxonomy_still_shows(self):
        old = self.taxonomy.read_bytes()
        self.addCleanup(self.taxonomy.write_bytes, old)
        self.taxonomy.write_bytes(old.replace(b"IDesign", b"Own", 1))
        self.assertIn("source changed", self.update("--check", want=3))

    def test_init_finds_the_taxonomy_file(self):
        settings = self.root / ".speccen" / "architecture" / "settings.json"
        old = settings.read_bytes()
        self.addCleanup(settings.write_bytes, old)
        settings.unlink()
        self.update("--init")
        self.assertEqual(json.loads(settings.read_text(encoding="utf-8"))["codebases"][0]["taxonomy"], f"taxonomies/{self.NAME}.json")

    def test_the_value_is_still_found_in_each_other_place(self):
        values = load(ARCH / "config_values.py", "config_values_update")
        clean = lambda text: values.without_own_paths(text, (self.NAME, None))
        for layer in ("data-stores", "components", "domain", "behaviour", "rules"):
            self.assertFalse(values.found(clean(f'<a href="../../{layer}/{self.NAME}/view.html">'), {self.VALUE}), layer)
        for text in (f"GET {self.VALUE}/orders", f"https://example.com/rules{self.VALUE}/x", f"../other{self.VALUE}/x"):
            self.assertTrue(values.found(clean(text), {self.VALUE}), text)


class OlderLayersTests(Case):
    """An older toolkit built the layers: they have no sources.json."""

    def setUp(self):
        super().setUp()
        self.settings.unlink()
        for p in self.onto.rglob("sources.json"):
            p.unlink()

    def test_init_gives_the_reason_and_an_entry_to_fill_in_and_then_the_update_goes_on(self):
        out = self.update("--init", want=3)
        self.assertIn("older toolkit", out)
        self.assertNotIn("outside this repository", out)
        entries = [json.loads(x) for x in out.splitlines() if x.startswith("{")]
        self.assertEqual([(e["name"], e["exclude"], e["taxonomy"], e["data_store"]) for e in entries], [("other", [], None, STORE), (NAME, [], None, STORE)])
        self.assertIsNone(json.loads(self.settings.read_text(encoding="utf-8"))["toolkit_version"])
        self.update("--init", want=3)
        for e, source in zip(entries, ("src/Other", CODE)):
            self.set(lambda d: d["codebases"].append({**e, "source": source}))
        self.assertIn("--accept-version", self.update(want=2))
        self.update("--accept-version")
        self.assertEqual(json.loads(self.settings.read_text(encoding="utf-8"))["toolkit_version"], VERSION)
        self.update("--check")

    def test_one_new_layer_beside_older_ones_does_not_give_them_its_version(self):
        run(self.root, "components")
        self.assertIsNone(json.loads(self.settings.read_text(encoding="utf-8"))["toolkit_version"])


class TextsOnlyTests(Case):
    def test_a_new_sentence_does_not_read_the_source_again(self):
        rule = json.loads((self.onto / "behaviour" / NAME / "behaviour.json").read_text(encoding="utf-8"))["rules"][0]["id"]
        (self.onto / "behaviour" / NAME / "proposals.json").write_text(json.dumps({"statements": {rule: "A person checks this."}}), encoding="utf-8")
        calls, original = [], UPDATE.Update._run

        def run_(self_, layer, name, *args):
            calls.append((layer, "--texts-only" in args))
            return original(self_, layer, name, *args)
        with unittest.mock.patch.object(UPDATE.Update, "_run", run_):
            self.update()
        self.assertIn(("behaviour", True), calls)
        self.assertNotIn(("behaviour", False), calls)
        fast = files(self.onto)
        run(self.root, "behaviour")
        run(self.root, "domain")
        self.assertEqual(files(self.onto), fast)
        self.change(self.manager, "at most 10", "at most ten")
        (self.onto / "behaviour" / NAME / "proposals.json").write_text("{}", encoding="utf-8")
        calls.clear()
        with unittest.mock.patch.object(UPDATE.Update, "_run", run_):
            self.update()
        self.assertIn(("behaviour", False), calls)


class JobsTests(Case):
    def test_more_processes_give_the_same_files_and_the_same_report(self):
        self.change(self.manager, "public class BookingManager", "public class NewManager { public void Go() { } }\n\npublic class BookingManager")
        (self.root / "src" / "Other" / "Other.cs").write_text("namespace Other;\npublic class SecondManager { public void Go() { } }\n", encoding="utf-8")
        second = self.tmp / "second"
        shutil.copytree(self.root, second)
        one = self.update("--jobs", "1", "--report", str(self.tmp / "1.md"))
        code, _, err = quiet(UPDATE.main, ["--root", str(second), "--jobs", "3", "--report", str(self.tmp / "3.md")])
        self.assertEqual(code, 0, err)
        self.assertIn("SecondManager.Go", one)
        self.assertEqual((self.tmp / "3.md").read_bytes(), (self.tmp / "1.md").read_bytes())
        self.assertEqual(files(second), files(self.root))


class IgnoredFilesTests(Case):
    def setUp(self):
        super().setUp()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / ".gitignore").write_text("packages/\nappsettings.Local.json\n", encoding="utf-8")
        self.code = self.root / CODE
        (self.code / "packages" / "deep").mkdir(parents=True)
        (self.code / "packages" / "deep" / "Restored.cs").write_text("namespace Pack;\npublic class RestoredManager { public void Go() { } }\n", encoding="utf-8")

    def test_an_ignored_file_changes_nothing_and_a_new_file_does(self):
        self.update("--check")
        before = files(self.onto)
        run(self.root, "components")
        self.assertEqual(files(self.onto), before)
        (self.code / "New.cs").write_text("namespace Shop;\npublic class NewManager { public void Go() { } }\n", encoding="utf-8")
        self.update("--check", want=3)
        self.update()
        text = (self.onto / "components" / NAME / "components.json").read_text(encoding="utf-8")
        self.assertIn("NewManager", text)
        self.assertNotIn("RestoredManager", text)

    def test_an_ignored_settings_file_is_only_for_the_check(self):
        (self.code / "appsettings.Local.json").write_text('{"OnlyHere": "Hidden-Value-4711"}', encoding="utf-8")
        facts = COMMANDS["components"]._modules()[0].scan(self.code)
        self.assertIn("Hidden-Value-4711", facts["config"]["values"])
        self.assertNotIn("OnlyHere", facts["config"]["keys"])
        self.change(self.manager, "at most 10", "at most Hidden-Value-4711")
        run(self.root, "components")
        run(self.root, "domain")
        run(self.root, "behaviour")
        self.assertEqual([p for p, b in files(self.onto).items() if b"Hidden-Value-4711" in b], [])

    def test_a_source_folder_that_is_ignored_itself_is_still_read(self):
        """A codebase in a folder that the outer repository ignores is what the person asks for."""
        (self.root / ".gitignore").write_text("src/\n", encoding="utf-8")
        self.assertIn("BookingManager", str(COMMANDS["components"]._modules()[0].scan(self.code)["types"].keys()))


class PipelineTests(Case):
    def test_it_never_waits_for_input(self):
        got = subprocess.run([sys.executable, str(ARCH / "update_architecture.py"), "--root", str(self.root)], stdin=subprocess.DEVNULL,
                             capture_output=True, timeout=60)
        self.assertEqual(got.returncode, 0, got.stderr)

    def test_a_checkout_with_other_line_ends_is_current(self):
        for p in self.root.rglob("*"):
            if p.suffix in (".cs", ".json", ".txt", ".md", ".html"):
                p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        before = files(self.root)
        self.update()
        self.assertEqual(self.changed(before), set())


if __name__ == "__main__":
    unittest.main()
