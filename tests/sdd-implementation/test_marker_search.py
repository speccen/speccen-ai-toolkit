"""Tests for the marker search in skills/sdd/sdd-implementation/scripts/test_register.py — standard library only.

`Bundle.markers` finds `<bundle id>/T-<n>` with one `git grep` and falls back to scanning every tracked
file. Each test builds a throwaway git repository with one bundle and checks one rule: git grep first
(R-1), fallback with one line on stderr (R-2), same marker map (R-3), same CLI output (R-4).
"""

import contextlib
import importlib.util
import io
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = REPO / "skills" / "sdd" / "sdd-implementation" / "scripts" / "test_register.py"
BUNDLE_ID = "2026-12-04.sample"

_spec = importlib.util.spec_from_file_location("test_register_under_test", SCRIPT)
tr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tr)

PLAN = """# Phase 04

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | rule | unit | proof-1 | R-1 | first | — | rule holds |
| T-2 | flow | integration | proof-1 | R-2 | first | — | flow holds |
| T-3 | old | unit | safety-net | — | before | refactor done | old holds |
"""
RUNS = """# Phase 05

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | green | pass | a2 | x |
"""


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def write(path, content, binary=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    if binary:
        path.write_bytes(content)
    else:
        path.write_text(content, encoding="utf-8", newline="")


class MarkerSearchTests(unittest.TestCase):
    def make(self, files=None, untracked=None):
        """A repository with one bundle. files: {relative path: str or bytes}, all tracked."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        repo = pathlib.Path(tmp.name)
        git(repo, "init", "-q")
        git(repo, "config", "core.autocrlf", "false")
        b = repo / ".speccen" / "bundles" / BUNDLE_ID
        write(b / "STATE.md", "---\ntype: State\n---\n")
        write(b / "phase-04-specification" / "phase.md", PLAN)
        write(b / "phase-04-specification" / "specification.md", "### Requirement R-1\n\n### Requirement R-2\n")
        write(b / "phase-05-implementation" / "phase.md", RUNS)
        for rel, content in (files or {}).items():
            write(repo / rel, content, binary=isinstance(content, bytes))
        git(repo, "add", "-A")
        for rel, content in (untracked or {}).items():
            write(repo / rel, content, binary=isinstance(content, bytes))
        return repo, b

    def markers(self, b, mode=""):
        env = {"SPECCEN_MARKER_SCAN": mode} if mode else {}
        err = io.StringIO()
        with mock.patch.dict(os.environ, env), contextlib.redirect_stderr(err):
            if not mode:
                os.environ.pop("SPECCEN_MARKER_SCAN", None)
            return tr.Bundle(b).markers, err.getvalue()

    def fixture(self):
        m = f"{BUNDLE_ID}/T-"
        return self.make(
            files={
                "src/a.py": f"x = 1\n# {m}1\n",
                ".speccen/notes.md": f"{m}1 in the bundle store\n",
                "src/two.py": f"# {m}1 and {m}2\n",
                "tést dir/ü file.py": f"# {m}2\n",
                "big.txt": "x" * 2_100_000 + f"\n{m}1\n",
                "blob.bin": b"\x89PNG\0\xff\xfe" + f"{m}1".encode() + b"\0",
                "other.py": f"# {BUNDLE_ID}-2/T-1\n",
                "crlf.py": f"a\r\n# {m}3\r\n",
            },
            untracked={"src/untracked.py": f"# {m}1\n"},
        )

    # R-1
    def test_git_grep_finds_markers_without_scanning(self):
        _, b = self.fixture()
        with mock.patch.object(tr.Bundle, "_markers_from_scan", side_effect=AssertionError("scanned")):
            found, err = self.markers(b)
        self.assertEqual(err, "")
        self.assertEqual(found, {"T-1": ["src/a.py:2", "src/two.py:1"],
                                 "T-2": ["src/two.py:1", "tést dir/ü file.py:1"],
                                 "T-3": ["crlf.py:2"]})

    # R-2
    def test_fallback_when_git_grep_fails(self):
        _, b = self.fixture()
        real_run = subprocess.run
        failures = {
            "exit 128": lambda *a, **k: subprocess.CompletedProcess(a[0], 128, b"", b"fatal: broken\n"),
            "git missing": mock.Mock(side_effect=FileNotFoundError("git")),
        }
        scan, _ = self.markers(b, "files")
        for name, fake in failures.items():
            def run(args, *a, **k):
                return fake(args, *a, **k) if "grep" in args else real_run(args, *a, **k)
            with self.subTest(name), mock.patch.object(tr.subprocess, "run", side_effect=run):
                found, err = self.markers(b)
            self.assertEqual(found, scan)
            self.assertEqual(len(err.strip().splitlines()), 1)
            self.assertIn("git grep unavailable", err)
            self.assertIn("scanning files", err)

    def test_no_match_is_not_a_failure(self):
        _, b = self.make(files={"src/a.py": "nothing here\n"})
        with mock.patch.object(tr.Bundle, "_markers_from_scan", side_effect=AssertionError("scanned")):
            found, err = self.markers(b)
        self.assertEqual((found, err), ({}, ""))

    def test_forced_git_fails_instead_of_falling_back(self):
        _, b = self.fixture()
        with mock.patch.object(tr, "_git_grep", side_effect=tr.GrepUnavailable("exit 128: x")):
            with self.assertRaises(tr.InputError):
                self.markers(b, "git")

    def test_unknown_mode_is_ignored_with_one_line(self):
        _, b = self.fixture()
        found, err = self.markers(b, "nonsense")
        self.assertEqual(len(err.strip().splitlines()), 1)
        self.assertEqual(found, self.markers(b, "files")[0])

    # R-3
    def test_both_strategies_give_the_same_map(self):
        _, b = self.fixture()
        by_git, by_scan = self.markers(b, "git")[0], self.markers(b, "files")[0]
        self.assertEqual(by_git, by_scan)
        every = [loc for locs in by_git.values() for loc in locs]
        for absent in (".speccen", "big.txt", "blob.bin", "untracked.py", "other.py"):
            self.assertFalse(any(absent in loc for loc in every), absent)

    def test_accepted_difference_non_utf8_text_file(self):
        _, b = self.make(files={"latin.txt": f"caf\xe9 {BUNDLE_ID}/T-1\n".encode("latin-1")})
        self.assertEqual(self.markers(b, "files")[0], {})
        self.assertEqual(self.markers(b, "git")[0], {"T-1": ["latin.txt:1"]})

    def test_accepted_difference_binary_file_that_is_valid_utf8(self):
        # git treats a file with a NUL byte as binary (-I skips it); the scan only skips what is not UTF-8
        _, b = self.make(files={"nul.dat": f"\0\0{BUNDLE_ID}/T-1\0".encode()})
        self.assertEqual(self.markers(b, "files")[0], {"T-1": ["nul.dat:1"]})
        self.assertEqual(self.markers(b, "git")[0], {})

    def test_line_numbers_count_newlines_only(self):
        # a form feed or a lone \r is not a line break for git; the scan must count the same way
        _, b = self.make(files={"ff.py": f"a\x0cb\rc\n# {BUNDLE_ID}/T-1\n"})
        self.assertEqual(self.markers(b, "files")[0], {"T-1": ["ff.py:2"]})
        self.assertEqual(self.markers(b, "git")[0], {"T-1": ["ff.py:2"]})

    def test_tracked_file_missing_from_disk_is_skipped_by_both(self):
        repo, b = self.make(files={"gone.py": f"# {BUNDLE_ID}/T-1\n"})
        (repo / "gone.py").unlink()
        self.assertEqual(self.markers(b, "git")[0], self.markers(b, "files")[0])

    # R-4
    def test_cli_output_is_identical_for_both_strategies(self):
        _, b = self.fixture()

        def cli(mode, *args):
            env = {**os.environ, "SPECCEN_MARKER_SCAN": mode}
            r = subprocess.run([sys.executable, "-I", str(SCRIPT), *args, str(b)], capture_output=True,
                               text=True, encoding="utf-8", env=env)
            written = (b / "test-register.md").read_text(encoding="utf-8") if (b / "test-register.md").exists() else ""
            return r.returncode, r.stdout, r.stderr, written

        for args in (("sync", "--write", "--final"), ("retire",), ("verify",)):
            with self.subTest(args=args):
                if args[0] == "sync":  # --write goes after the bundle path
                    run = lambda mode: cli(mode, "sync")[:3] + cli(mode, "sync", "--write", "--final")[3:]
                else:
                    run = lambda mode: cli(mode, *args)
                self.assertEqual(run("git"), run("files"))


if __name__ == "__main__":
    unittest.main()
