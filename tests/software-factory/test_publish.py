import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "skills", "factory", "engine"))

from factory import config  # noqa: E402
from publish import publish_git  # noqa: E402

NEW, OLD = ".speccen/factory/dashboard", ".factory/dashboard"
CFG = {"publish": {"gitFolder": NEW, "auditBranch": "factory/dashboard", "runBranchPrefix": "factory/dashboard-run/"}}
OLD_CFG = {"publish": {**CFG["publish"], "gitFolder": OLD}}
OUTPUT = ("README.md", "config.json", "data/jira.json", "index.html", "snapshot.json")


def git(cwd, *args):
    return subprocess.run(["git", "-C", cwd, *args], check=True, capture_output=True, text=True).stdout


class GuardTests(unittest.TestCase):
    def refused(self, changes, folder):
        with self.assertRaises(publish_git.GuardError, msg=f"{changes} in {folder}"):
            publish_git.guard_changes(changes, folder)

    def test_only_the_dashboard_folder_may_change(self):
        for folder in (NEW, OLD):
            good = [("A", f"{folder}/a.json"), ("M", f"{folder}/data/jira.json"), ("D", f"{folder}/b.json")]
            publish_git.guard_changes(good, folder)
            for path in ("src/x.cs", ".speccen/bundles/2026-12-01.x/STATE.md", ".speccen/speccen-config.yaml",
                         ".speccen/factoryx/a.json", ".speccen/factory", f"{folder}x/a.json",
                         f"{folder}/../../bundles/a.json", f"{folder}/..\\..\\bundles\\a.json", f"x/{folder}/a.json"):
                self.refused(good + [("M", path)], folder)
        self.refused([("M", f"{OLD}/a.json")], NEW)
        self.refused([("M", f"{NEW}/a.json")], OLD)

    def test_only_deletions_of_old_dashboard_files_are_allowed_after_the_switch(self):
        publish_git.guard_changes([("D", f"{OLD}/README.md"), ("D", f"{OLD}/data/azdo.json")], NEW)
        for change in (("M", f"{OLD}/README.md"), ("A", f"{OLD}/index.html"), ("D", f"{OLD}/notes.md"),
                       ("D", ".factory/README.md"), ("D", ".factory/other/index.html"),
                       ("D", ".speccen/bundles/2026-12-01.x/STATE.md")):
            self.refused([change], NEW)
        self.refused([("D", f"{OLD}/README.md")], ".factory/other")

    def test_the_config_cannot_widen_the_allowed_roots(self):
        for good in (NEW, OLD, NEW + "/", OLD + "/", ".speccen/factory/other"):
            self.assertEqual(publish_git.guard_folder(good), good.rstrip("/"))
        for bad in ("", "/", ".", "..", "src", ".speccen", ".speccen/", ".speccen/factory", ".speccen/factory/",
                    ".speccen/bundles", ".speccen/factoryx/dashboard", ".speccen/factory/..", ".speccen/factory/../bundles",
                    ".factory/../src", ".speccen/factory/./x", ".speccen/factory//x", "/" + NEW, "./" + NEW, "C:/" + NEW,
                    ".speccen\\factory\\dashboard", ".speccen/factory/..\\bundles", ".speccen/factory/.. /bundles",
                    ".speccen/factory/x.", ".speccen/factory/x\n", ".Speccen/factory/x"):
            with self.assertRaises(publish_git.GuardError, msg=repr(bad)):
                publish_git.guard_folder(bad)

    def test_empty_diff_is_refused(self):
        self.refused([], NEW)

    def test_only_run_branch_or_first_audit_branch_may_be_pushed(self):
        publish_git.guard_refspec("HEAD:refs/heads/factory/dashboard-run/20261220-0900", CFG)
        for bad in ("HEAD:refs/heads/main", "+HEAD:refs/heads/factory/dashboard-run/x",
                    "HEAD:refs/heads/factory/dashboard", "HEAD:refs/heads/stream/main"):
            with self.assertRaises(publish_git.GuardError):
                publish_git.guard_refspec(bad, CFG)

    def test_force_flags_are_refused(self):
        for args in (["push", "--force"], ["push", "-f"], ["push", "--force-with-lease"], ["reset", "--hard"]):
            with self.assertRaises(publish_git.GuardError):
                publish_git.check_git_args(args)


class PrepareTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """One remote with one commit, copied for every test: starting git is slow on Windows."""
        cls.template = tempfile.mkdtemp()
        cls.addClassCleanup(shutil.rmtree, cls.template, ignore_errors=True)
        remote, seed = os.path.join(cls.template, "remote.git"), os.path.join(cls.template, "seed")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", remote], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", seed], check=True)
        git(seed, "config", "user.email", "t@example.com")
        git(seed, "config", "user.name", "T")
        cls.write(seed, "src/code.cs", "class A {}")
        git(seed, "add", "-A")
        git(seed, "commit", "-q", "-m", "code")
        git(seed, "push", "-q", remote, "main")

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        shutil.copytree(self.template, self.tmp, dirs_exist_ok=True)
        self.remote = os.path.join(self.tmp, "remote.git")
        self.out = os.path.join(self.tmp, "out")
        for name in OUTPUT:
            self.write(self.out, name, "{}")
        self.write(self.out, "README.md", publish_git.README_TITLE + "\n\ntext\n")
        self.clone = os.path.join(self.tmp, "clone")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def write(root, name, text):
        path = os.path.join(root, *name.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def seed(self, files):
        """Commit files to main, as the team does."""
        seed = os.path.join(self.tmp, "seed")
        for name, text in files.items():
            self.write(seed, name, text)
        git(seed, "add", "-A")
        git(seed, "commit", "-q", "-m", "team")
        git(seed, "push", "-q", self.remote, "main")

    def publish(self, stamp, cfg, merge=True):
        result = publish_git.prepare(self.clone, self.remote, self.out, stamp, cfg, identity=("Bot", "b@e.com"))
        if merge and result["branch"]:  # the PR into factory/dashboard is completed
            git(self.remote, "update-ref", "refs/heads/factory/dashboard", "refs/heads/" + result["branch"])
        return result

    def files(self, ref, folder=""):
        return git(self.remote, "ls-tree", "-r", "--name-only", ref, "--", *([folder] if folder else [])).split()

    def test_old_setting_publishes_in_the_old_folder_only(self):
        self.seed({".speccen/factory/dashboard/index.html": "x", ".factory/notes.md": "team"})
        before = set(self.files("main"))
        self.publish("20261220-0900", OLD_CFG)
        self.write(self.out, "index.html", "second")
        result = self.publish("20261220-1300", OLD_CFG)
        changed = git(self.remote, "diff", "--name-status", "main", result["branch"]).split()
        self.assertEqual(changed[::2], ["A"] * len(OUTPUT))
        self.assertEqual(set(changed[1::2]), {f"{OLD}/{name}" for name in OUTPUT})
        self.assertEqual(set(self.files(result["branch"])) - before, {f"{OLD}/{name}" for name in OUTPUT})
        self.assertEqual(result["removedOldFiles"], 0)

    def test_the_first_run_after_the_switch_removes_the_old_dashboard_files(self):
        kept = {".factory/notes.md": "team", ".factory/other/index.html": "team", ".speccen/bundles/b/STATE.md": "team"}
        self.seed(kept)
        self.publish("20261220-0900", OLD_CFG)
        # the team adds a file next to the dashboard's
        work = os.path.join(self.tmp, "work")
        subprocess.run(["git", "clone", "-q", "-b", "factory/dashboard", self.remote, work], check=True)
        self.write(work, f"{OLD}/notes.md", "team")
        git(work, "add", "-A")
        git(work, "-c", "user.name=T", "-c", "user.email=t@e.com", "commit", "-q", "-m", "notes")
        git(work, "push", "-q", "origin", "HEAD")
        result = self.publish("20261220-1300", CFG, merge=False)  # same clone, with the old sparse checkout
        self.assertEqual(result["removedOldFiles"], len(OUTPUT))
        changed = git(self.remote, "diff", "--name-status", "--no-renames", "factory/dashboard", result["branch"])
        self.assertEqual(set(changed.splitlines()), {f"A\t{NEW}/{n}" for n in OUTPUT} | {f"D\t{OLD}/{n}" for n in OUTPUT})
        for path in [*kept, f"{OLD}/notes.md", "src/code.cs"]:
            self.assertIn(path, self.files(result["branch"]))
        # not merged yet: the next run does the same again; once merged there is nothing left to do
        self.assertEqual(self.publish("20261221-0900", CFG)["removedOldFiles"], len(OUTPUT))
        self.assertIsNone(self.publish("20261221-1300", CFG)["branch"])

    def test_an_old_folder_that_is_not_the_dashboards_stays(self):
        self.seed({f"{OLD}/README.md": "# Our own page\n", f"{OLD}/index.html": "team"})
        result = self.publish("20261220-0900", CFG)
        self.assertEqual(result["removedOldFiles"], 0)
        self.assertEqual(len(self.files(result["branch"], OLD)), 2)

    def test_a_clone_left_halfway_does_not_block_the_switch(self):
        self.publish("20261220-0900", OLD_CFG)
        for name in ("README.md", "index.html"):  # a switch that stopped after deleting
            os.remove(os.path.join(self.clone, *OLD.split("/"), name))
        git(self.clone, "add", "-A", "--", OLD)
        self.write(self.clone, f"{OLD}/data/git.json", "{}")  # an old run that stopped before its commit
        git(self.clone, "add", "--", OLD)
        result = self.publish("20261220-1300", CFG)
        self.assertEqual(result["removedOldFiles"], len(OUTPUT))
        self.assertEqual(self.files(result["branch"], ".factory"), [])

    def test_a_clone_of_a_first_run_left_halfway_does_not_block_the_switch(self):
        self.publish("20261220-0900", OLD_CFG, merge=False)
        git(self.clone, "checkout", "-q", "--detach", "origin/factory/dashboard")
        self.write(self.clone, f"{OLD}/index.html", "{}")
        git(self.clone, "add", "--", OLD)
        result = self.publish("20261220-1300", CFG)
        self.assertEqual(set(self.files(result["branch"])), {"src/code.cs", *(f"{NEW}/{name}" for name in OUTPUT)})

    def test_a_folder_outside_the_roots_stops_before_any_git_write(self):
        with self.assertRaises(publish_git.GuardError):
            self.publish("20261220-0900", {"publish": {**CFG["publish"], "gitFolder": ".speccen/bundles"}})
        self.assertFalse(os.path.exists(self.clone))
        self.assertNotIn("factory", git(self.remote, "for-each-ref", "--format=%(refname)"))

    def test_first_run_creates_audit_branch_and_pushes_run_branch(self):
        clone = os.path.join(self.tmp, "clone")
        result = publish_git.prepare(clone, self.remote, self.out, "20261220-0900", CFG,
                                     identity=("Bot", "bot@example.com"))
        heads = git(self.remote, "for-each-ref", "--format=%(refname)", "refs/heads")
        self.assertIn("refs/heads/factory/dashboard\n", heads)
        self.assertIn("refs/heads/factory/dashboard-run/20261220-0900", heads)
        self.assertEqual(result["branch"], "factory/dashboard-run/20261220-0900")
        files = git(self.remote, "diff", "--name-only", "factory/dashboard", result["branch"]).split()
        self.assertTrue(files and all(f.startswith(NEW + "/") for f in files), files)
        self.assertIn("[skip ci]", git(self.remote, "log", "-1", "--format=%s", result["branch"]))
        self.assertEqual(git(self.remote, "rev-parse", "main"), git(self.remote, "rev-parse", "factory/dashboard"))

    def test_no_change_means_no_push(self):
        clone = os.path.join(self.tmp, "clone")
        publish_git.prepare(clone, self.remote, self.out, "20261220-0900", CFG, identity=("Bot", "b@e.com"))
        # simulate the PR into factory/dashboard being completed
        git(self.remote, "update-ref", "refs/heads/factory/dashboard", "refs/heads/factory/dashboard-run/20261220-0900")
        result = publish_git.prepare(clone, self.remote, self.out, "20261220-1300", CFG, identity=("Bot", "b@e.com"))
        self.assertIsNone(result["branch"])


class ReadmeTests(unittest.TestCase):
    def readme(self, folder):
        with tempfile.TemporaryDirectory() as home:
            os.makedirs(os.path.join(home, "dashboard"))
            for name in ("snapshot.json", "index.html"):
                open(os.path.join(home, "dashboard", name), "w").close()
            path = os.path.join(home, "config.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"publish": {"gitFolder": folder}}, f)
            self.addCleanup(setattr, config, "_path", config._path)
            staging = publish_git.stage_output(config.load(path), os.path.join(home, "staging"))
            with open(os.path.join(staging, "README.md"), encoding="utf-8") as f:
                return f.read()

    def test_the_readme_says_why_the_folder_is_there(self):
        new, old = self.readme(NEW), self.readme(OLD)
        self.assertTrue(old.startswith(publish_git.README_TITLE + "\n"))
        self.assertTrue(new.startswith(old))
        self.assertIn("## Why this folder", new)
        self.assertNotIn(".speccen", old)


if __name__ == "__main__":
    unittest.main()
