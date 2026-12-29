"""Tests for the check that shows which layers are out of date (skills/arch/ontology_status.py).

Run: python -I -m unittest discover -s tests/arch-ontology

The layers are built one time with the real commands over a copy of the invented sample code; each test works on its own copy.
"""

import contextlib
import hashlib
import importlib.util
import io
import json
import pathlib
import shutil
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCH = ROOT / "skills" / "arch"
EXAMPLES = ROOT / "examples"
NAME = "shop"
CODE = "src/Shop"
RULES = f"""## Booking

rule | A booking has at most 10 seats. | {CODE}/Managers/BookingManager.cs ~ request.Quantity > 10)
"""


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


COMMANDS = {
    "components": load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_status"),
    "domain": load(ARCH / "arch-ontology-components-domain" / "scripts" / "inspect_domain.py", "inspect_domain_status"),
    "behaviour": load(ARCH / "arch-ontology-components-behaviour" / "scripts" / "inspect_behaviour.py", "inspect_behaviour_status"),
    "rules": load(ARCH / "arch-ontology-rules-reading" / "scripts" / "build_rules.py", "build_rules_status"),
}


def quiet(call, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = call(argv)
    return code, out.getvalue(), err.getvalue()


def run(root, layer, *more):
    argv = [NAME, "--root", str(root)] if layer == "rules" else [str(root / CODE), "--name", NAME, "--root", str(root)]
    code, _, err = quiet(COMMANDS[layer].main, argv + list(more))
    if code:
        raise AssertionError(f"{layer}: exit {code}: {err}")


def setUpModule():
    tmp = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(tmp.cleanup)
    cls = Case
    cls.built = pathlib.Path(tmp.name) / "repo"
    shutil.copytree(EXAMPLES / "components-ontology" / "src", cls.built / CODE)
    onto = cls.built / ".speccen" / "architecture" / "ontology"
    shutil.copytree(EXAMPLES / "components-behaviour-ontology" / "ontology" / "data-stores", onto / "data-stores")
    (onto / "rules" / NAME).mkdir(parents=True)
    (onto / "rules" / NAME / "rules.txt").write_bytes(RULES.encode())
    for layer in ("components", "domain", "behaviour", "domain", "rules"):
        run(cls.built, layer)
    cls.status = load(ARCH / "ontology_status.py", "ontology_status_t")


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name) / "repo"
        shutil.copytree(self.built, self.root)
        self.onto = self.root / ".speccen" / "architecture" / "ontology"
        self.code = self.root / CODE
        self.manager = self.code / "Managers" / "BookingManager.cs"

    def check(self):
        """(exit code, {layer: its row}, the whole answer)"""
        code, out, err = quiet(self.status.main, ["--root", str(self.root), "--json"])
        self.assertEqual(err, "")
        doc = json.loads(out)
        return code, {r["layer"]: r for r in doc["layers"]}, doc

    def results(self):
        code, rows, _ = self.check()
        return code, {k: r["result"] for k, r in rows.items() if k != "data-stores"}

    def change(self, path, old, new):
        text = path.read_bytes().decode("utf-8")
        self.assertIn(old, text)
        path.write_bytes(text.replace(old, new, 1).encode("utf-8"))


class CurrentTests(Case):
    ALL = {"components": "current", "domain": "current", "behaviour": "current", "rules": "current"}

    def test_all_is_current_after_a_build_and_the_data_store_does_not_count(self):
        code, rows, doc = self.check()
        self.assertEqual((code, self.results()[1], doc["next"]), (0, self.ALL, []))
        self.assertEqual(rows["data-stores"]["result"], "not known")
        self.assertIn("migration", " ".join(rows["data-stores"]["reasons"]))

    def test_a_checkout_with_other_line_ends_is_current(self):
        for p in [*self.code.rglob("*.cs"), *self.onto.rglob("*.json"), *self.onto.rglob("*.txt")]:
            p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        self.assertEqual(self.results(), (0, self.ALL))

    def test_the_hash_does_not_depend_on_the_order_of_the_file_system(self):
        for name in ("b.cs", "C.cs", "a.cs"):
            (self.code / name).write_bytes(b"// x\n")
        run(self.root, "components")
        have = json.loads((self.onto / "components" / NAME / "sources.json").read_text(encoding="utf-8"))
        lines = sorted((p.relative_to(self.code).as_posix(), hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()) for p in self.code.rglob("*.cs"))
        self.assertEqual(have["source_sha256"], hashlib.sha256("".join(f"{p}\0{h}\n" for p, h in lines).encode()).hexdigest())
        self.assertEqual((have["source_root"], have["source_files"], list(have["files"])), (CODE, len(lines), [p for p, _ in lines]))

    def test_settings_and_left_out_files_do_not_count(self):
        (self.code / "Old").mkdir()
        (self.code / "Old" / "Old.cs").write_text("class Old { }", encoding="utf-8")
        for layer, more in (("components", ("--exclude", "Old/**")), ("domain", ()), ("behaviour", ()), ("rules", ())):
            run(self.root, layer, *more)
        (self.code / "Old" / "Old.cs").write_text("class Older { }", encoding="utf-8")
        (self.code / "appsettings.Local.json").write_text('{"New": "value"}', encoding="utf-8")
        (self.code / "obj").mkdir(exist_ok=True)
        (self.code / "obj" / "Made.cs").write_text("class Made { }", encoding="utf-8")
        self.assertEqual(self.results(), (0, self.ALL))

    def test_the_command_writes_nothing(self):
        self.change(self.manager, "at most 10", "at most ten")
        before = {p: (p.read_bytes() if p.is_file() else None) for p in self.root.rglob("*")}
        self.check()
        quiet(self.status.main, ["--root", str(self.root)])
        self.assertEqual({p: (p.read_bytes() if p.is_file() else None) for p in self.root.rglob("*")}, before)


class SourceChangedTests(Case):
    def test_changed_added_and_deleted_files_have_their_name(self):
        self.change(self.manager, "at most 10", "at most ten")
        (self.code / "New.cs").write_text("class New { }", encoding="utf-8")
        gone = next(p for p in sorted(self.code.rglob("*.cs")) if p.parent.name == "Engines")
        gone.unlink()
        code, rows, doc = self.check()
        want = {"count": 3, "first": [{"path": f"{CODE}/{p}", "change": c} for p, c in sorted((
            ("Managers/BookingManager.cs", "changed"), ("New.cs", "added"), (gone.relative_to(self.code).as_posix(), "deleted")))]}
        self.assertEqual(code, 3)
        for layer in ("components", "domain", "behaviour"):
            with self.subTest(layer=layer):
                self.assertEqual((rows[layer]["result"], rows[layer]["files"]), ("source changed", want))
        self.assertEqual([x["skill"].rpartition("ontology-")[2] for x in doc["next"]],
                         ["components", "components-domain", "components-behaviour", "components-domain", "rules-reading"])

    def test_only_the_first_ten_files_are_named(self):
        for n in range(12):
            (self.code / f"New{n:02}.cs").write_text("class New { }", encoding="utf-8")
        files = self.check()[1]["components"]["files"]
        self.assertEqual((files["count"], len(files["first"])), (12, 10))
        out = quiet(self.status.main, ["--root", str(self.root)])[1]
        self.assertIn("New09.cs", out)
        self.assertIn("2 more", out)

    def test_a_file_of_a_person_counts(self):
        (self.onto / "domain" / NAME / "certified.json").write_text("{}", encoding="utf-8")
        _, rows, doc = self.check()
        self.assertEqual((rows["components"]["result"], rows["domain"]["result"]), ("current", "source changed"))
        self.assertEqual(rows["domain"]["files"]["first"], [{"path": f".speccen/architecture/ontology/domain/{NAME}/certified.json", "change": "added"}])
        self.assertEqual([x["skill"].rpartition("ontology-")[2] for x in doc["next"]],
                         ["components-domain", "components-behaviour", "components-domain", "rules-reading"])

    def test_an_own_taxonomy_counts(self):
        own = self.root / "taxonomy.json"
        shutil.copy(ARCH / "arch-ontology-components" / "taxonomies" / "idesign.json", own)
        run(self.root, "components", "--taxonomy", str(own))
        self.assertEqual(self.check()[1]["components"]["result"], "current")
        self.change(own, "IDesign", "Own")
        self.assertEqual(self.check()[1]["components"]["files"]["first"], [{"path": "taxonomy.json", "change": "changed"}])

    def test_a_path_that_is_a_configuration_value_is_not_written(self):
        (self.code / "Secret-Name-42.cs").write_text("class Hidden { }", encoding="utf-8")
        (self.code / "appsettings.json").write_text('{"Key": "Secret-Name-42"}', encoding="utf-8")
        run(self.root, "components")
        self.assertNotIn("Secret-Name-42", (self.onto / "components" / NAME / "sources.json").read_text(encoding="utf-8"))
        self.assertEqual(self.check()[1]["components"]["result"], "current")
        (self.code / "Secret-Name-42.cs").write_text("class Hidden2 { }", encoding="utf-8")
        self.assertEqual(self.check()[1]["components"]["files"]["count"], 1)


class LayerChangedTests(Case):
    def test_a_new_components_layer_makes_the_later_layers_old(self):
        (self.code / "New.cs").write_text("public class NewManager { public void Go() { } }", encoding="utf-8")
        run(self.root, "components")
        code, results = self.results()
        self.assertEqual((code, results["components"], results["domain"], results["behaviour"]), (3, "current", "layer changed", "layer changed"))
        for layer in ("domain", "behaviour", "domain", "rules"):
            run(self.root, layer)
        self.assertEqual(self.results(), (0, CurrentTests.ALL))

    def test_a_comment_changes_no_layer_file_but_the_later_layers_still_have_to_run(self):
        self.change(self.manager, "at most 10", "at most ten")
        main = self.onto / "components" / NAME / "components.json"
        before = main.read_bytes()
        run(self.root, "components")
        self.assertEqual(main.read_bytes(), before)
        rows = self.check()[1]
        self.assertEqual((rows["components"]["result"], rows["domain"]["result"], rows["domain"]["files"]["count"]), ("current", "source changed", None))

    def test_a_new_data_store_layer_makes_the_code_layers_old(self):
        schema = next((self.onto / "data-stores").glob("*/schema.json"))
        self.change(schema, "{", '{"new": 1, ')
        _, results = self.results()
        self.assertEqual({results[k] for k in ("components", "domain", "behaviour")}, {"layer changed"})


class NotKnownTests(Case):
    def test_a_layer_from_before_this_check(self):
        for p in self.onto.rglob("sources.json"):
            p.unlink()
        code, results = self.results()
        self.assertEqual((code, set(results.values())), (3, {"not known"}))

    def test_a_layer_file_that_is_not_from_the_same_build(self):
        self.change(self.onto / "behaviour" / NAME / "behaviour.json", "{", '{"merged": 1, ')
        self.assertEqual(self.check()[1]["behaviour"]["result"], "not known")

    def test_a_source_folder_that_is_not_there(self):
        shutil.rmtree(self.code)
        code, rows, doc = self.check()
        self.assertEqual((code, rows["components"]["result"]), (3, "not known"))
        self.assertIn(CODE, " ".join(rows["components"]["reasons"]))
        self.assertNotIn("/speccen:arch-ontology-components", [x["skill"] for x in doc["next"]])

    def test_usage_errors(self):
        self.assertEqual(quiet(self.status.main, ["--root", str(self.root / "nothing")])[0], 2)
        self.assertEqual(quiet(self.status.main, ["--root", str(self.code)])[0], 2)
        with self.assertRaises(SystemExit) as e:
            quiet(self.status.main, ["--wrong"])
        self.assertEqual(e.exception.code, 2)


class ProofTests(Case):
    def test_a_proof_that_is_gone_is_in_the_list(self):
        self.change(self.manager, "request.Quantity > 10)", "request.Quantity > 12)")
        code, rows, _ = self.check()
        self.assertEqual((code, rows["rules"]["result"], len(rows["rules"]["gone"])), (3, "source changed", 1))
        self.assertIn("request.Quantity > 10)", rows["rules"]["gone"][0]["proof"])
        self.assertIn("request.Quantity > 10)", quiet(self.status.main, ["--root", str(self.root)])[1])
        # kept with its mark: the page is the same as the code says, but a person must look
        self.assertEqual(quiet(COMMANDS["rules"].main, [NAME, "--root", str(self.root), "--update"])[0], 3)
        code, rows, _ = self.check()
        self.assertEqual((code, rows["rules"]["result"], len(rows["rules"]["gone"])), (3, "current", 1))

    def test_a_proof_on_another_line_makes_the_page_old(self):
        self.manager.write_bytes(b"// one more line\n" + self.manager.read_bytes())
        rows = self.check()[1]
        self.assertEqual((rows["rules"]["result"], rows["rules"]["gone"]), ("source changed", []))

    def test_new_rules_that_are_not_built(self):
        path = self.onto / "rules" / NAME / "rules.txt"
        path.write_bytes(path.read_bytes() + b"\n")
        self.assertEqual(self.check()[1]["rules"]["result"], "source changed")


class StartPageTests(Case):
    def test_the_start_page_shows_the_status(self):
        start = load(ARCH / "render_start_page.py", "render_start_page_status")
        self.assertEqual(quiet(start.main, ["--root", str(self.root)])[0], 0)
        page = self.root / ".speccen" / "architecture" / "index.html"
        self.assertEqual(page.read_text(encoding="utf-8").count('<span class="status current">current</span>'), 4)
        first = page.read_bytes()
        quiet(start.main, ["--root", str(self.root)])
        self.assertEqual(page.read_bytes(), first)
        self.change(self.manager, "at most 10", "at most ten")
        quiet(start.main, ["--root", str(self.root)])
        text = page.read_text(encoding="utf-8")
        self.assertEqual(text.count('<span class="status source-changed">source changed</span>'), 3)
        self.assertIn("1 file", text)


if __name__ == "__main__":
    unittest.main()
