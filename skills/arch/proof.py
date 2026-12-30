#!/usr/bin/env python3
"""A proof: a file of the repository and a text that is on one line of it. The line number is found again at each build.

    <path> ~ <text>                  the line with this text
    <path> ~ <anchor> >> <text>      the first line with the text, at or below the line with the anchor
    <path> ~ <anchor> << <text>      the nearest line with the text, at or above the line with the anchor

The path starts at the root of the repository and has `/` between its parts. ` ~ `, ` >> ` and ` << ` have a space on both
sides, so `List<List<int>>` is a text. White space in a text counts as one space.

    Reader(root).find(proof, branch=None) -> {"path", "line", "gone", "warning"}

`line` is a number, or None when the proof is gone; `gone` then says why. `warning` says that a text or an anchor is on more than
one line, so that the first one counted. A proof with a wrong form raises Wrong: it is a mistake, and not a change of the code.

With a `branch`, the file is read from that branch of this clone, and not from the disk. Nothing is fetched: a branch that is not in the clone is a
proof that is gone.

This module knows nothing about rules. Standard library only.
"""

import codecs
import os
import pathlib
import re
import subprocess


class Wrong(ValueError):
    pass


def _one_space(text):
    return " ".join(text.split())


def _lines(data):
    """The lines of a text file, or None for a file that is not text."""
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        text = data.decode("utf-16", errors="replace")
    elif b"\0" in data:
        return None
    else:
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("cp1252", errors="replace")
    return [_one_space(x) for x in re.split(r"\r\n|\n|\r", text)]


def _parts(proof):
    """(path, anchor or None, operator or None, text) of a proof."""
    path, tilde, rest = proof.partition(" ~ ")
    path, rest = path.strip(), f" {rest.strip()} "
    if not tilde or not path or not rest.strip():
        raise Wrong("a proof has the form `path ~ text`")
    if len(re.findall(r" (?=(?:>>|<<) )", rest)) > 1:
        raise Wrong("a proof has at most one ` >> ` or ` << `; use a shorter text without it")
    anchor, operator, text = (re.split(r" (>>|<<) ", rest) + [None, None])[:3]
    if operator is None:
        anchor, text = None, rest
    elif not anchor.strip() or not text.strip():
        raise Wrong(f"a proof with `{operator}` has a text before and after it")
    if "\\" in path or re.match(r"/|[A-Za-z]:", path) or {"", ".", ".."} & set(path.split("/")):
        raise Wrong("the path of a proof starts at the root of the repository, has `/` between its parts, and has no `.` or `..`")
    return path, anchor and _one_space(anchor), operator, _one_space(text)


class Reader:
    """The files of one repository. Each file is read one time."""

    def __init__(self, root):
        self.root = pathlib.Path(root)
        self._names, self._files, self._branches = {}, {}, {}

    def _file(self, path, branch=None):
        """(the lines, None) or (None, why there are none). The case of the path is exact, also on Windows."""
        if (branch, path) not in self._files:
            self._files[branch, path] = self._read_branch(branch, path) if branch else self._read(path)
        return self._files[branch, path]

    def _git(self, *args):
        """The output of a command of git that only reads, or None when it fails."""
        try:
            got = subprocess.run(["git", "-C", str(self.root), *args], stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
        except (OSError, subprocess.SubprocessError):
            return None
        return got.stdout if got.returncode == 0 else None

    def _read_branch(self, branch, path):
        if not re.fullmatch(r"[\w][\w./+#-]*", branch) or ".." in branch:
            raise Wrong("the name of the branch is not correct")
        if branch not in self._branches:
            self._branches[branch] = self._git("rev-parse", "--verify", "--quiet", f"{branch}^{{commit}}") is not None
        if not self._branches[branch]:
            return None, f"the branch {branch} is not in this clone; fetch it first"
        data = self._git("cat-file", "blob", f"{branch}:./{path}")
        lines = None if data is None else _lines(data)
        return (lines, None) if lines is not None else (None, f"the text file {path} is not on the branch {branch}")

    def _read(self, path):
        at = self.root
        for part in path.split("/"):
            if at not in self._names:
                self._names[at] = set(os.listdir(at)) if at.is_dir() else set()
            if part not in self._names[at]:
                near = sorted(n for n in self._names[at] if n.casefold() == part.casefold())
                return None, f"the file {path} is not there" + (f"; the name on disk is `{near[0]}`" if near else "")
            at = at / part
        if not at.resolve().is_relative_to(self.root.resolve()):
            raise Wrong(f"the path {path} goes outside the repository")
        if not at.is_file():
            return None, f"{path} is not a file"
        lines = _lines(at.read_bytes())
        return (lines, None) if lines is not None else (None, f"{path} is not a text file")

    def find(self, proof, branch=None):
        path, anchor, operator, text = _parts(proof)
        out = {"path": path, "line": None, "gone": None, "warning": None}
        lines, out["gone"] = self._file(path, branch)
        if lines is None:
            return out
        hits = [n for n, line in enumerate(lines, 1) if text in line]
        if anchor is None:
            if not hits:
                return {**out, "gone": f"the text `{text}` is not in {path}"}
            if len(hits) > 1:
                out["warning"] = f"the text is on {len(hits)} lines of {path}, and line {hits[0]} counts; add an anchor (`anchor >> text`) or use a longer text"
            return {**out, "line": hits[0]}
        anchors = [n for n, line in enumerate(lines, 1) if anchor in line]
        if not anchors:
            return {**out, "gone": f"the anchor `{anchor}` is not in {path}"}
        near = [n for n in hits if n >= anchors[0]] if operator == ">>" else [n for n in reversed(hits) if n <= anchors[0]]
        if not near:
            return {**out, "gone": f"the text `{text}` is not in {path} {'below' if operator == '>>' else 'above'} the anchor `{anchor}`"}
        if len(anchors) > 1:
            out["warning"] = f"the anchor is on {len(anchors)} lines of {path}, and line {anchors[0]} counts; use a longer anchor"
        return {**out, "line": near[0]}
