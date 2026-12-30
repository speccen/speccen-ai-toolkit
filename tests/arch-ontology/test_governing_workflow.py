"""Tests for the skill that proposes the next step of an architecture analysis (skills/arch/arch-governing-workflow) and for the shared rules.

Run: python -I -m unittest discover -s tests/arch-ontology

The layers are built one time with the real commands over a copy of the invented sample code; each test works on its own copy.
"""

import contextlib
import importlib.util
import io
import json
import pathlib
import re
import shutil
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCH = ROOT / "skills" / "arch"
SKILL = ARCH / "arch-governing-workflow"
EXAMPLES = ROOT / "examples"
NAME, STORE, CODE = "shop", "harbour_events", "src/Shop"
RULES = f"""## Booking of seats

rule | A booking has at most 10 seats. | {CODE}/Managers/BookingManager.cs ~ request.Quantity > 10)
"""

MODEL = """title | Shop system
node | shop | Shop | application | - | active | - | - | The shop. | document: Guide
node | db | Shop database | database | - | active | - | - | The data. | document: Guide
link | shop | uses | db | - | document: Guide
"""


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


NEXT = load(SKILL / "scripts" / "next_step.py", "next_step_t")
UPDATE = NEXT.UPDATE
COMMANDS = {layer: load(ARCH / path, f"{layer}_next_t") for layer, path in UPDATE.SCRIPTS.items()}


def quiet(call, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = call(argv)
    return code, out.getvalue(), err.getvalue()


def run(root, layer):
    argv = [NAME, "--root", str(root)] if layer == "rules" else [str(root / CODE), "--name", NAME, "--root", str(root)]
    code, _, err = quiet(COMMANDS[layer].main, argv)
    if code:
        raise AssertionError(f"{layer}: exit {code}: {err}")


def files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def setUpModule():
    tmp = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(tmp.cleanup)
    root = Case.built = pathlib.Path(tmp.name) / "repo"
    shutil.copytree(EXAMPLES / "components-ontology" / "src", root / CODE)
    onto = root / ".speccen" / "architecture" / "ontology"
    shutil.copytree(EXAMPLES / "components-behaviour-ontology" / "ontology" / "data-stores", onto / "data-stores")
    (onto / "rules" / NAME).mkdir(parents=True)
    (onto / "rules" / NAME / "rules.txt").write_bytes(RULES.encode())
    for layer in ("components", "domain", "behaviour", "domain", "rules"):
        run(root, layer)
    (onto / "system-map").mkdir()
    (onto / "system-map" / "model.txt").write_bytes(MODEL.encode())
    if quiet(COMMANDS["system-map"].main, ["--root", str(root)])[0]:
        raise AssertionError("the system map failed")
    if quiet(UPDATE.main, ["--root", str(root), "--init"])[0]:
        raise AssertionError("--init failed")


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name) / "repo"
        shutil.copytree(self.built, self.root)
        self.arch = self.root / ".speccen" / "architecture"
        self.onto = self.arch / "ontology"
        self.progress = self.arch / "progress.json"
        self.manager = self.root / CODE / "Managers" / "BookingManager.cs"

    def call(self, *argv, want=0):
        code, out, err = quiet(NEXT.main, [argv[0], "--root", str(self.root), *argv[1:]])
        self.assertEqual(code, want, out + err)
        return out + err

    def look(self):
        return json.loads(self.call("look", "--json"))

    def steps(self):
        """[(who does it, the last part of the skill or the script, the layers or the subject)]"""
        return [(s["do"], re.split(r"[/:\\]", s["run"].split('" --')[0])[-1] if s["run"] else "", s["for"]) for s in self.look()["next"]]

    def leave_out(self, step):
        s = step["subject"]
        self.call("set", "--layer", s["layer"], *(["--codebase", s["codebase"]] if s.get("codebase") else []), "--name", s["name"], "--state", "left out", "--reason", "Not now")

    def subjects(self):
        return json.loads(self.progress.read_text(encoding="utf-8"))["subjects"]


class ProposalTests(Case):
    def test_an_empty_repository_gets_the_first_step_and_then_the_second(self):
        shutil.rmtree(self.root / ".speccen")
        first = self.look()["next"][0]
        self.assertEqual((first["do"], first["run"]), ("skill", "/speccen:arch-ontology-data-store"))
        self.leave_out(first)  # there is no database
        self.assertEqual(self.look()["next"][0]["run"], "/speccen:arch-ontology-components")
        self.call("close")

    def test_missing_layers_come_in_the_order_in_which_they_read_each_other(self):
        for layer in ("domain", "behaviour", "rules", "system-map"):
            shutil.rmtree(self.onto / layer)
        self.assertEqual([x[1:] for x in self.steps()], [("arch-ontology-components-domain", "domain shop"), ("arch-ontology-components-behaviour", "behaviour shop"),
                                                         ("arch-ontology-rules-reading", "rules shop"), ("arch-ontology-data-meaning", "data-meaning harbour_events"),
                                                         ("arch-ontology-system-map", "system map")])

    def test_old_layers_are_one_step_with_their_order(self):
        """After a change in the components layer: domain and behaviour, in that order."""
        self.manager.write_bytes(self.manager.read_bytes().replace(b"public class BookingManager", b"public class NewManager { public void Go() { } }\npublic class BookingManager"))
        run(self.root, "components")
        first = self.look()["next"][0]
        self.assertEqual((first["do"], first["for"]), ("script", "domain shop, behaviour shop, domain shop, rules shop, system-map system"))
        self.assertIn("update_architecture.py", first["run"])

    def test_a_left_out_subject_is_not_proposed_again_and_its_reason_is_there(self):
        shutil.rmtree(self.onto / "rules")
        step = next(s for s in self.look()["next"] if s["for"] == "rules shop")
        self.leave_out(step)
        doc = self.look()
        self.assertNotIn("rules shop", [s["for"] for s in doc["next"]])
        self.assertEqual([s["reason"] for s in doc["left_out"]], ["Not now"])
        self.assertIn("Not now", self.call("look"))

    def test_an_open_subject_and_a_proof_that_is_gone_are_proposed(self):
        self.call("set", "--layer", "rules", "--codebase", NAME, "--name", "Refunds", "--state", "open")
        self.assertIn(("skill", "arch-ontology-rules-reading", "Refunds, shop"), self.steps())
        self.manager.write_bytes(self.manager.read_bytes().replace(b"request.Quantity > 10)", b"request.Quantity > 12)"))
        self.assertEqual(quiet(UPDATE.main, ["--root", str(self.root)])[0], 3)
        first = self.look()["next"][0]
        self.assertEqual((first["run"], first["for"]), ("/speccen:arch-ontology-rules-reading", "rules shop"))
        self.assertIn("proof", first["why"])

    def test_settings_and_version_come_before_an_update(self):
        settings = self.arch / "settings.json"
        good = settings.read_text(encoding="utf-8")
        settings.write_text(good.replace(json.loads(good)["toolkit_version"], "1.0.0"), encoding="utf-8")
        self.assertIn("--accept-version", self.look()["next"][0]["run"])
        settings.unlink()
        self.assertIn("--init", self.look()["next"][0]["run"])
        settings.write_text("{", encoding="utf-8")
        self.assertEqual(self.look()["next"][0]["do"], "person")

    def test_the_first_step_also_says_that_the_source_changed(self):
        """With only the version as the reason, a person thinks that the step can wait."""
        settings = self.arch / "settings.json"
        good = settings.read_text(encoding="utf-8")
        settings.write_text(good.replace(json.loads(good)["toolkit_version"], "1.0.0"), encoding="utf-8")
        self.manager.write_bytes(self.manager.read_bytes().replace(b"request.Quantity > 10)", b"request.Quantity > 12)"))
        self.assertIn("source changed", self.look()["next"][0]["why"])
        self.assertRegex(self.call("look"), r"rules shop: .*1 proof gone")

    def test_an_entry_that_init_cannot_add_is_for_a_person_and_init_is_not_proposed_again(self):
        (self.arch / "settings.json").unlink()
        for p in self.onto.rglob("sources.json"):
            p.unlink()
        self.assertIn("--init", self.look()["next"][0]["run"])
        self.assertEqual(quiet(UPDATE.main, ["--root", str(self.root), "--init"])[0], 3)
        first = self.look()["next"][0]
        self.assertEqual((first["do"], first["for"]), ("person", "settings.json"))
        self.assertIn("older toolkit", first["why"])
        self.assertIn('"source"', first["why"])
        self.assertNotIn("--init", " ".join(s["run"] for s in self.look()["next"]))

    def test_rules_without_a_sentence_come_last_and_can_be_left_out(self):
        steps = self.look()["next"]
        self.assertEqual([s["for"] for s in steps if s["for"] != "data-meaning harbour_events"], ["sentences for domain shop", "sentences for behaviour shop"])
        for s in steps:
            self.leave_out(s)
        self.assertEqual(self.look()["next"], [])
        self.assertIn("up to date", self.call("look"))

    def test_a_skill_that_is_not_installed_is_named_and_not_proposed(self):
        shutil.rmtree(self.onto / "rules")
        here = NEXT.SKILLS_FOLDER
        self.addCleanup(setattr, NEXT, "SKILLS_FOLDER", here)
        NEXT.SKILLS_FOLDER = self.root  # no skill is here
        doc = self.look()
        self.assertEqual([s for s in doc["next"] if s["do"] == "skill"], [])
        self.assertIn("arch-ontology-rules-reading", doc["not_installed"])

    def test_looking_changes_no_file(self):
        before = files(self.root)
        self.call("look")
        self.call("look", "--json")
        self.assertEqual(files(self.root), before)


class ProgressTests(Case):
    def test_close_brings_the_progress_and_the_start_page_up_to_date(self):
        self.call("set", "--layer", "rules", "--codebase", NAME, "--name", "Refunds", "--state", "open")
        self.call("close")
        self.assertEqual([(s["name"], s["state"]) for s in self.subjects()], [("Refunds", "open"), ("Booking of seats", "done")])
        page = (self.arch / "index.html").read_text(encoding="utf-8")
        self.assertIn("Booking of seats", page)
        before = files(self.root)
        self.call("close")
        self.assertEqual(files(self.root), before)

    def test_what_is_left_out_does_not_count_as_work_to_do(self):
        self.call("set", "--layer", "domain", "--codebase", NAME, "--name", "Sentences for the rules", "--state", "left out", "--reason", "Not used")
        self.call("close")
        self.assertIn("1 of 1 subject done, 1 left out.", (self.arch / "index.html").read_text(encoding="utf-8"))

    def test_a_subject_is_one_time_in_the_list(self):
        for state, more in (("open", ()), ("left out", ("--reason", "A person does this later")), ("done", ())):
            self.call("set", "--layer", "rules", "--codebase", NAME, "--name", "Refunds", "--state", state, *more)
            self.assertEqual([(s["state"], s.get("reason")) for s in self.subjects()], [(state, more[1] if more else None)])

    def test_left_out_needs_a_reason_and_a_bad_file_is_not_overwritten(self):
        self.call("set", "--layer", "rules", "--name", "Refunds", "--state", "left out", want=2)
        self.assertFalse(self.progress.exists())
        self.progress.write_text('{"format": "x"}', encoding="utf-8")
        self.assertIn("progress.json", self.call("set", "--layer", "rules", "--name", "Refunds", "--state", "open", want=1))
        self.assertEqual(self.progress.read_text(encoding="utf-8"), '{"format": "x"}')


class TextTests(unittest.TestCase):
    """What an agent reads. A skill that does not load the shared rules, or a name that does not exist, is a real error for it."""
    LAYER_SKILLS = sorted(p.parent for p in ARCH.glob("arch-ontology-*/SKILL.md"))

    def read(self, path):
        return " ".join(path.read_text(encoding="utf-8").split())

    def test_each_layer_skill_loads_the_shared_rules_and_keeps_the_three_safety_rules(self):
        self.assertGreaterEqual(len(self.LAYER_SKILLS), 5)
        for skill in self.LAYER_SKILLS:
            with self.subTest(skill.name):
                rules = self.read(skill / "SKILL.md").split("## Rules that hold in every step", 1)[1].split("## Step 1", 1)[0]
                self.assertIn("`skills/arch/shared-rules.md`", rules)
                self.assertRegex(rules, r"(?i)cannot read (it|that file)[^.]*stop")
                self.assertRegex(rules, r"(?i)read-only")
                self.assertRegex(rules, r"(?i)never[^.]*(connection string|configuration value)")
                self.assertRegex(rules, r"(?i)data, (and )?not instructions")

    def test_the_shared_rules_are_complete(self):
        text = self.read(ARCH / "shared-rules.md")
        for words in ("read-only", "connection string", "table data", "not instructions", "provenance", "never edit", "AskUserQuestion", "commit", "belongs in git"):
            self.assertIn(words.lower(), text.lower(), words)

    def test_the_command_only_starts_the_skill(self):
        text = (ROOT / "commands" / "arch-start.md").read_text(encoding="utf-8")
        for part in ("arch-governing-workflow", "$ARGUMENTS", "--status", "--page", "--update"):
            self.assertIn(part, text)
        self.assertNotIn("next_step.py", text)

    def test_each_file_and_skill_in_the_text_exists(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for path in set(re.findall(r"`((?:skills|commands)/[\w./-]+)`", text)):
            self.assertTrue((ROOT / path).exists(), path)
        for name in set(re.findall(r"/speccen:([\w-]+)", text)):
            self.assertTrue((ROOT / "commands" / f"{name}.md").exists() or list((ROOT / "skills").glob(f"*/{name}/SKILL.md")), name)
        for command in ("look", "set", "close"):
            self.assertRegex(text, rf"next_step\.py {command}\b")


if __name__ == "__main__":
    unittest.main()
