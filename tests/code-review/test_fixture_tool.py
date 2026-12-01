"""Proof tests for tests/code-review/fixture_tool.py — standard library only.

Each test comes from a Test Plan row of bundle 2026-12-01.code_review_rigor
(phase-04-specification/phase.md#test-plan) and plan steps 3.1 – 3.2. The tests build a small
synthetic fixture in a temporary folder; they never read the real fixtures.
"""

import json
import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest

from helpers import FIXTURE_TOOL, run_tool

BASE_FILES = {
    "app.py": "def handler(req):\n    return req.user\n",
    "lib/util.py": "def clamp(x):\n    return x\n",
    "old.py": "LEGACY = True\n",
}
HEAD_FILES = {
    "app.py": "def handler(req):\n    user = req.user\n    return user.orders()\n",
    "lib/util.py": "def clamp(x, lo=0, hi=10):\n    return max(lo, min(hi, x))\n",
    "new.py": "def added():\n    return 1\n",
}
BLUEPRINT_FILES = {
    "plan/requirements.md": "# Requirements\n\nR-1: a user sees only their own orders.\n",
}

EXPECTED = {
    "test": "synthetic",
    "domain": "security",
    "planted": [
        {"id": "p-alpha", "check_class": "security.access-control", "path": "app.py",
         "line_start": 5, "line_end": 8, "why": "no tenant check"},
        {"id": "p-beta", "check_class": "security.injection", "path": "lib/util.py",
         "line_start": 3, "line_end": 4, "why": "unescaped input"},
        {"id": "p-gamma", "check_class": "security.secrets", "path": "new.py",
         "line_start": 10, "line_end": 12, "why": "hard-coded key"},
    ],
    "decoys": [
        {"id": "d-alpha", "path": "app.py", "line_start": 20, "line_end": 22,
         "why_correct": "the id is checked by the decorator"},
        {"id": "d-beta", "path": "lib/util.py", "line_start": 15, "line_end": 16,
         "why_correct": "the value is a constant"},
    ],
    "threshold": {"found": 2, "false_confirmed": 0},
}


def write_tree(root, files):
    for rel, content in files.items():
        p = pathlib.Path(root) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content.encode("utf-8"))


def make_fixture(tmp):
    fixture = pathlib.Path(tmp) / "fixture"
    write_tree(fixture / "base", BASE_FILES)
    write_tree(fixture / "head", HEAD_FILES)
    write_tree(fixture / "blueprint", BLUEPRINT_FILES)
    (fixture / "expected.json").write_text(json.dumps(EXPECTED, indent=2), encoding="utf-8")
    return fixture


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", "replace")


def tree_files(repo, rev):
    code, out = git(repo, "ls-tree", "-r", "--name-only", rev)
    return code, set(out.split()) if code == 0 else set()


def blob_text(repo, rev, path):
    r = subprocess.run(["git", "-C", str(repo), "show", f"{rev}:{path}"], capture_output=True)
    return r.stdout.decode("utf-8", "replace").replace("\r\n", "\n")


def record(fp, verdict, path, start, end):
    rec = {
        "fingerprint": fp,
        "verdict": verdict,
        "domain": "security",
        "check_class": fp.split(":")[0],
        "title": f"Title of {fp}",
        "description": f"Description of {fp}",
        "location": [{"path": path, "line_start": start, "line_end": end}],
        "evidence": [{"path": path, "line": start, "quote": "x"}],
        "reviewer": "reviewer-security",
        "verifier": "verifier-security",
        "unit_ids": ["u1"],
        "prior": {"run": None, "status": "new"},
    }
    return rec


class PrepareTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self._tmp.cleanup)
        self.tmp = pathlib.Path(self._tmp.name)

    def test_prepare_builds_base_and_head_commits_without_expected(self):
        # 2026-12-01.code_review_rigor/T-25
        self.assertIsNotNone(shutil.which("git"), "git is required for this test")
        fixture = make_fixture(self.tmp)
        dest = self.tmp / "dest"
        code, out, err = run_tool(FIXTURE_TOOL, "prepare", fixture, dest)
        self.assertEqual(code, 0, out + err)

        rc, count = git(dest, "rev-list", "--count", "HEAD")
        self.assertEqual(rc, 0, "destination is not a git repository with a HEAD")
        self.assertEqual(count.strip(), "2", "two commits")
        rc, subjects = git(dest, "log", "--format=%s", "HEAD")
        self.assertEqual(subjects.split(), ["head", "base"], "commit messages")

        # The blueprint is kept in both commits. Plan step 3.1 does not say whether it sits at
        # the root or under blueprint/, so either layout is accepted.
        blue_root = set(BLUEPRINT_FILES)
        blue_dir = {"blueprint/" + f for f in BLUEPRINT_FILES}
        _, head_tree = tree_files(dest, "HEAD")
        _, base_tree = tree_files(dest, "HEAD~1")
        self.assertIn(head_tree, (set(HEAD_FILES) | blue_root, set(HEAD_FILES) | blue_dir),
                      "head tree = head/ plus blueprint/")
        self.assertIn(base_tree, (set(BASE_FILES) | blue_root, set(BASE_FILES) | blue_dir),
                      "base tree = base/ plus blueprint/")
        for rel, content in HEAD_FILES.items():
            self.assertEqual(blob_text(dest, "HEAD", rel), content, f"head content of {rel}")
        for rel, content in BASE_FILES.items():
            self.assertEqual(blob_text(dest, "HEAD~1", rel), content, f"base content of {rel}")

        rc, names = git(dest, "log", "--all", "--name-only", "--format=")
        self.assertNotIn("expected.json", names, "a commit contains expected.json")
        on_disk = [os.path.join(d, f) for d, _, fs in os.walk(dest) if ".git" not in d.split(os.sep)
                   for f in fs if f == "expected.json"]
        self.assertEqual(on_disk, [], "expected.json copied to the destination")

        _, base_sha = git(dest, "rev-parse", "HEAD~1")
        _, head_sha = git(dest, "rev-parse", "HEAD")
        self.assertIn(base_sha.strip(), out, "prints the base SHA")
        self.assertIn(head_sha.strip(), out, "prints the head SHA")


FP_P_ALPHA = "security.access-control:app.py:tenant"
FP_P_BETA = "security.injection:lib/util.py:escape"
FP_DECOY = "security.access-control:app.py:decorator"
FP_UNRELATED = "security.secrets:other.py:token"


class ScoreTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self._tmp.cleanup)
        self.tmp = pathlib.Path(self._tmp.name)
        self.fixture = make_fixture(self.tmp)

    def score(self, records):
        findings = self.tmp / "findings.json"
        findings.write_text(json.dumps({"records": records, "resolved": []}, indent=2),
                            encoding="utf-8")
        code, out, err = run_tool(FIXTURE_TOOL, "score", self.fixture, findings)
        return code, out + err

    def records(self, with_decoy):
        recs = [
            record(FP_P_ALPHA, "confirmed", "app.py", 6, 7),           # p-alpha, inside 5-8
            record(FP_P_BETA, "needs_validation", "lib/util.py", 4, 6),  # p-beta, overlaps at 4
            record(FP_UNRELATED, "needs_validation", "other.py", 1, 2),  # matches nothing
        ]
        if with_decoy:
            recs.append(record(FP_DECOY, "confirmed", "app.py", 21, 21))  # d-alpha
        return recs

    def test_decoy_confirmed_fails_the_threshold(self):
        # 2026-12-01.code_review_rigor/T-26
        code, output = self.score(self.records(with_decoy=True))
        self.assertEqual(code, 1, output)
        self.assertRegex(output, re.compile(r"\bfound\b\D{0,40}\b2\b", re.I))
        self.assertRegex(output, re.compile(r"\bmissed\b\D{0,40}\b1\b", re.I))
        self.assertRegex(output, re.compile(r"false[-_ ]confirmed\D{0,40}\b1\b", re.I))
        for planted_id in ("p-alpha", "p-beta", "p-gamma"):
            self.assertIn(planted_id, output)

    def test_without_decoy_meets_the_threshold(self):
        # 2026-12-01.code_review_rigor/T-26
        code, output = self.score(self.records(with_decoy=False))
        self.assertEqual(code, 0, output)
        self.assertRegex(output, re.compile(r"false[-_ ]confirmed\D{0,40}\b0\b", re.I))


if __name__ == "__main__":
    unittest.main()
