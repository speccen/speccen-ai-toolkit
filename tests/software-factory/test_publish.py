import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "skills", "factory", "engine"))

from publish import publish_git  # noqa: E402

CFG = {"publish": {"gitFolder": ".factory/dashboard", "auditBranch": "factory/dashboard",
                   "runBranchPrefix": "factory/dashboard-run/"}}


def git(cwd, *args):
    return subprocess.run(["git", "-C", cwd, *args], check=True, capture_output=True, text=True).stdout


class GuardTests(unittest.TestCase):
    def test_paths_outside_factory_folder_are_refused(self):
        with self.assertRaises(publish_git.GuardError):
            publish_git.guard_paths([".factory/dashboard/a.json", "src/x.cs"])
        publish_git.guard_paths([".factory/dashboard/a.json", ".factory/dashboard/index.html"])

    def test_empty_diff_is_refused(self):
        with self.assertRaises(publish_git.GuardError):
            publish_git.guard_paths([])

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
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.remote = os.path.join(self.tmp, "remote.git")
        seed = os.path.join(self.tmp, "seed")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", self.remote], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", seed], check=True)
        git(seed, "config", "user.email", "t@example.com")
        git(seed, "config", "user.name", "T")
        os.makedirs(os.path.join(seed, "src"))
        open(os.path.join(seed, "src", "code.cs"), "w").write("class A {}")
        git(seed, "add", "-A")
        git(seed, "commit", "-q", "-m", "code")
        git(seed, "push", "-q", self.remote, "main")
        self.out = os.path.join(self.tmp, "out")
        os.makedirs(os.path.join(self.out, "data"))
        for name in ("data/jira.json", "snapshot.json", "index.html"):
            open(os.path.join(self.out, name), "w").write("{}")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_first_run_creates_audit_branch_and_pushes_run_branch(self):
        clone = os.path.join(self.tmp, "clone")
        result = publish_git.prepare(clone, self.remote, self.out, "20261220-0900", CFG,
                                     identity=("Bot", "bot@example.com"))
        heads = git(self.remote, "for-each-ref", "--format=%(refname)", "refs/heads")
        self.assertIn("refs/heads/factory/dashboard\n", heads)
        self.assertIn("refs/heads/factory/dashboard-run/20261220-0900", heads)
        self.assertEqual(result["branch"], "factory/dashboard-run/20261220-0900")
        files = git(self.remote, "diff", "--name-only", "factory/dashboard", result["branch"]).split()
        self.assertTrue(files and all(f.startswith(".factory/") for f in files), files)
        self.assertIn("[skip ci]", git(self.remote, "log", "-1", "--format=%s", result["branch"]))
        self.assertEqual(git(self.remote, "rev-parse", "main"), git(self.remote, "rev-parse", "factory/dashboard"))

    def test_no_change_means_no_push(self):
        clone = os.path.join(self.tmp, "clone")
        publish_git.prepare(clone, self.remote, self.out, "20261220-0900", CFG, identity=("Bot", "b@e.com"))
        # simulate the PR into factory/dashboard being completed
        git(self.remote, "update-ref", "refs/heads/factory/dashboard", "refs/heads/factory/dashboard-run/20261220-0900")
        result = publish_git.prepare(clone, self.remote, self.out, "20261220-1300", CFG, identity=("Bot", "b@e.com"))
        self.assertIsNone(result["branch"])


if __name__ == "__main__":
    unittest.main()
