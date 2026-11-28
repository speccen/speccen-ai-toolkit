#!/usr/bin/env python3
"""speccen test register — standard library only.

Reads three sources and never needs a parser per language:

  * the Test Plan    — every table headed | ID | Target | Type | Class | ... in
                       <bundle>/phase-04-specification/phase.md
  * the requirements — "Requirement R-<n>" headings in the Phase 04 specification.md
                       (phase.md when there is no specification.md)
  * the test runs    — every table headed | ID | Check | Result | Commit | Evidence | in
                       <bundle>/phase-05-implementation/phase.md (the last row per test and
                       check wins)
  * the test code    — the marker "<bundle id>/T-<n>" in any file git tracks outside .speccen/

Commands:

  plan    <bundle>            check the Test Plan alone (Phase 04); writes nothing
  sync    <bundle> [--write]  check plan, markers and runs (Phase 05); with --write, regenerate
                              <bundle>/test-register.md
  retire  <bundle>            list the Safety-net tests with their markers, and whether a marker
                              file changed after the close-out commit (sdd-remove-bundle)
  verify  <bundle>            after the Safety-net tests are removed: no Safety-net marker is
                              left, and every other planned test still has its marker

Exit code 0 when there is no divergence, 1 when there is one, 2 on a usage or input error.
"""

import argparse
import pathlib
import re
import subprocess
import sys

PLAN_HEADER = ["ID", "Target", "Type", "Class", "Traces to", "When", "Retire when", "What must be true"]
RUNS_HEADER = ["ID", "Check", "Result", "Commit", "Evidence"]
CLASSES = ["safety-net", "proof-1", "proof-2", "proof-3", "logic", "regression", "none"]
WHEN = {"safety-net": {"before"}, "proof-1": {"first"}, "proof-2": {"first"}, "proof-3": {"first"},
        "regression": {"first"}, "logic": {"first", "after"}, "none": {"—", "-", ""}}
CHECKS = {"safety-net": {"pass", "fail", "error"}, "red-first": {"red", "pass", "error"},
          "green": {"pass", "fail", "error"}, "mutant": {"killed", "survived", "error"},
          "waiver": {"waived"}}
EMPTY = {"", "—", "-"}


class InputError(Exception):
    pass


def cells(line):
    line = line.strip()
    if not (line.startswith("|") and line.endswith("|")):
        return None
    parts = re.split(r"(?<!\\)\|", line[1:-1])
    return [p.strip().replace("\\|", "|") for p in parts]


def tables(text, header):
    """Rows (as dicts) of every table in text whose header row equals header."""
    rows, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        c = cells(lines[i])
        if c == header and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            i += 2
            while i < len(lines) and cells(lines[i]) is not None:
                c = cells(lines[i])
                if len(c) != len(header):
                    raise InputError(f"table row has {len(c)} cells, expected {len(header)}: {lines[i].strip()}")
                rows.append(dict(zip(header, c)))
                i += 1
        else:
            i += 1
    return rows


def ids_in(text, prefix):
    return [f"{prefix}-{n}" for n in re.findall(rf"\b{prefix}-(\d+)\b", text)]


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise InputError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


class Bundle:
    def __init__(self, path, repo=None):
        self.dir = pathlib.Path(path).resolve()
        if not (self.dir / "STATE.md").exists():
            raise InputError(f"{self.dir} is not a bundle (no STATE.md)")
        self.id = self.dir.name
        self.repo = pathlib.Path(repo).resolve() if repo else pathlib.Path(
            git(self.dir, "rev-parse", "--show-toplevel").strip())
        p04 = self.dir / "phase-04-specification"
        plan_file = p04 / "phase.md"
        if not plan_file.exists():
            raise InputError(f"no Test Plan: {plan_file} does not exist")
        self.plan = tables(plan_file.read_text(encoding="utf-8"), PLAN_HEADER)
        spec = p04 / "specification.md"
        req_text = (spec if spec.exists() else plan_file).read_text(encoding="utf-8")
        self.requirements = sorted(set(re.findall(r"Requirement (R-\d+)\b", req_text)),
                                   key=lambda r: int(r[2:]))
        runs_file = self.dir / "phase-05-implementation" / "phase.md"
        runs = tables(runs_file.read_text(encoding="utf-8"), RUNS_HEADER) if runs_file.exists() else []
        self.runs = {}
        for r in runs:  # the last row per test and check wins
            self.runs[(r["ID"], r["Check"])] = r
        self._markers = None

    @property
    def markers(self):
        if self._markers is None:
            pat = re.compile(re.escape(self.id) + r"/(T-\d+)\b")
            found = {}
            for rel in git(self.repo, "ls-files", "-z").split("\0"):
                if not rel or rel.startswith(".speccen/"):
                    continue
                f = self.repo / rel
                try:
                    if f.stat().st_size > 2_000_000:
                        continue
                    text = f.read_text(encoding="utf-8")
                except (UnicodeDecodeError, OSError):
                    continue
                for n, line in enumerate(text.splitlines(), 1):
                    for tid in pat.findall(line):
                        found.setdefault(tid, []).append(f"{rel}:{n}")
            self._markers = found
        return self._markers

    def run(self, tid, check):
        r = self.runs.get((tid, check))
        return r["Result"] if r else "—"


def plan_divergences(b):
    out, seen = [], set()
    if not b.plan:
        return [f"[plan | no Test Plan table] phase-04-specification/phase.md has no table headed {' | '.join(PLAN_HEADER)}"]
    by_id = {}
    for row in b.plan:
        tid, cls = row["ID"], row["Class"]
        if not re.fullmatch(r"T-\d+", tid):
            out.append(f"[{tid} | bad id] a test id is T-<n>")
            continue
        if tid in seen:
            out.append(f"[{tid} | duplicate id] the id appears twice in the Test Plan")
        seen.add(tid)
        by_id[tid] = row
        if cls not in CLASSES:
            out.append(f"[{tid} | unknown class] '{cls}' is not one of {', '.join(CLASSES)}")
            continue
        if row["When"] not in WHEN[cls]:
            out.append(f"[{tid} | wrong timing] a {cls} test is written {' or '.join(sorted(WHEN[cls] - EMPTY)) or 'never'}, not '{row['When']}'")
        if cls == "safety-net" and row["Retire when"] in EMPTY:
            out.append(f"[{tid} | no retire condition] a safety-net test needs a Retire when condition")
        if cls != "safety-net" and row["Retire when"] not in EMPTY:
            out.append(f"[{tid} | retire condition on a durable test] only a safety-net test retires")
        if cls in ("proof-1", "proof-2", "proof-3", "logic", "regression") and not ids_in(row["Traces to"], "R"):
            out.append(f"[{tid} | no requirement] a {cls} test traces to R-<n>")
        if cls == "none" and not row["What must be true"].lower().startswith("none, because"):
            out.append(f"[{tid} | no reason] a none row says 'none, because …'")
    for tid, row in by_id.items():
        if row["Class"] in ("proof-2", "proof-3"):
            witnesses = [w for w, r in by_id.items() if r["Class"] == "proof-1"
                         and re.search(rf"witness of {re.escape(tid)}\b", r["Traces to"])]
            if not witnesses:
                out.append(f"[{tid} | no witness] a {row['Class']} test needs a proof-1 row that traces to 'witness of {tid}'")
    proven = {r for row in b.plan if row["Class"] in ("proof-1", "proof-2", "proof-3")
              for r in ids_in(row["Traces to"], "R")}
    for req in b.requirements:
        if req not in proven:
            out.append(f"[{req} | no proof] the requirement has no proof-* test")
    for req in sorted(proven - set(b.requirements), key=lambda r: int(r[2:])):
        out.append(f"[{req} | unknown requirement] a test traces to {req}, which the specification does not state")
    return out


def code_divergences(b, final):
    out = []
    planned = {row["ID"]: row for row in b.plan}
    for tid in sorted(set(b.markers) - set(planned), key=lambda t: int(t[2:])):
        out.append(f"[{tid} | unplanned test] marker in {', '.join(b.markers[tid])} has no Test Plan row — add it through the Deviation Protocol")
    for tid, row in planned.items():
        cls = row["Class"]
        if cls == "none" or cls not in CLASSES:
            continue
        waived = b.run(tid, "waiver") == "waived"
        if tid not in b.markers and not waived:
            out.append(f"[{tid} | missing test] planned {cls} test has no marker '{b.id}/{tid}' in the code")
        for (rid, check), r in b.runs.items():
            if rid == tid and r["Result"] not in CHECKS.get(check, set()):
                out.append(f"[{tid} | bad run] check '{check}' has result '{r['Result']}'")
        if not final or waived:
            continue
        if cls == "safety-net" and b.run(tid, "safety-net") != "pass":
            out.append(f"[{tid} | safety net not shown] no 'safety-net | pass' run against the unchanged code")
        if cls != "safety-net" and row["When"] == "first" and b.run(tid, "red-first") != "red":
            out.append(f"[{tid} | not seen red first] no 'red-first | red' run before the behaviour existed")
        if b.run(tid, "green") != "pass":
            out.append(f"[{tid} | not passing] no 'green | pass' run")
        if cls.startswith("proof-") and b.run(tid, "mutant") != "killed":
            out.append(f"[{tid} | not proof] mutant check is '{b.run(tid, 'mutant')}', not 'killed'")
    for (rid, check) in b.runs:
        if check not in CHECKS:
            out.append(f"[{rid} | unknown check] '{check}' is not one of {', '.join(CHECKS)}")
    return out


def render(b, divergences):
    counts = {c: 0 for c in CLASSES}
    for row in b.plan:
        if row["Class"] in counts:
            counts[row["Class"]] += 1
    summary = ", ".join(f"{n} {c}" for c, n in counts.items() if n)
    lines = [
        "---",
        "type: TestRegister",
        f"description: {len(b.plan)} planned tests ({summary or 'none'}); {len(divergences)} open divergences",
        "---",
        "",
        f"# {b.id} — Test register",
        "",
        "> Regenerated by `skills/sdd/sdd-implementation/scripts/test_register.py` from the Test Plan",
        "> (Phase 04), the `test-runs` table (Phase 05) and the test markers in the code. Do not edit it",
        f"> by hand. A test's marker is `{b.id}/T-<n>`.",
        "",
        "| ID | Class | Type | Traces to | When | Retire when | Location | Safety net | Red first | Green | Mutant |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for row in b.plan:
        tid = row["ID"]
        loc = "<br>".join(f"`{m}`" for m in b.markers.get(tid, [])) or "—"
        if b.run(tid, "waiver") == "waived":
            loc += " · waived"
        cell = lambda s: s.replace("|", "\\|")
        lines.append("| " + " | ".join([tid, row["Class"], cell(row["Type"]), cell(row["Traces to"]), row["When"],
                                       cell(row["Retire when"]), loc, b.run(tid, "safety-net"),
                                       b.run(tid, "red-first"), b.run(tid, "green"), b.run(tid, "mutant")]) + " |")
    lines += ["", "## Divergences", ""]
    lines += [f"- {d}" for d in divergences] or ["none"]
    return "\n".join(lines) + "\n"


def closeout_commit(b):
    rel = (b.dir / "phase-06-close-out" / "summary.md").relative_to(b.repo).as_posix()
    return git(b.repo, "log", "-1", "--format=%H", "--", rel).strip()


def cmd_retire(b):
    since = closeout_commit(b)
    print(f"bundle {b.id}; close-out commit: {since[:12] if since else 'none — close-out is not committed'}")
    durable_files = {m.split(':')[0] for row in b.plan if row["Class"] not in ("safety-net", "none")
                     for m in b.markers.get(row["ID"], [])}
    found = False
    for row in b.plan:
        if row["Class"] != "safety-net":
            continue
        found = True
        tid = row["ID"]
        print(f"\n[{tid} | {row['Target']}] retire when: {row['Retire when']}")
        locs = b.markers.get(tid, [])
        if not locs:
            print("  no marker in the code — already removed, or never written")
        for m in locs:
            f = m.split(":")[0]
            changed = git(b.repo, "log", "--format=%h %s", f"{since}..HEAD", "--", f).strip() if since else ""
            note = []
            if changed:
                note.append("file CHANGED after close-out (" + "; ".join(changed.splitlines())
                            + ") — check whether this test was adapted before you remove it")
            if f in durable_files:
                note.append("file also holds durable tests — remove this test only, not the file")
            print(f"  {m}" + (f"  — {' · '.join(note)}" if note else ""))
    if not found:
        print("\nno safety-net tests planned")
    return 0


def cmd_verify(b):
    out = []
    for row in b.plan:
        tid, cls = row["ID"], row["Class"]
        if cls == "safety-net" and tid in b.markers:
            out.append(f"[{tid} | still present] safety-net marker in {', '.join(b.markers[tid])}")
        if cls not in ("safety-net", "none") and tid not in b.markers and b.run(tid, "waiver") != "waived":
            out.append(f"[{tid} | durable test lost] planned {cls} test has no marker any more")
    for d in out:
        print("FAIL", d)
    print("ok" if not out else f"{len(out)} problem(s)")
    return 1 if out else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["plan", "sync", "retire", "verify"])
    ap.add_argument("bundle")
    ap.add_argument("--repo", help="repository root (default: the bundle's git top level)")
    ap.add_argument("--write", action="store_true", help="sync: regenerate test-register.md")
    ap.add_argument("--final", action="store_true", help="sync: also require every run the accept gate needs")
    a = ap.parse_args()
    try:
        b = Bundle(a.bundle, a.repo)
        if a.command == "retire":
            return cmd_retire(b)
        if a.command == "verify":
            return cmd_verify(b)
        divergences = plan_divergences(b)
        if a.command == "sync":
            divergences += code_divergences(b, a.final)
            if a.write:
                (b.dir / "test-register.md").write_text(render(b, divergences), encoding="utf-8", newline="\n")
    except InputError as e:
        print("ERROR", e)
        return 2
    for d in divergences:
        print("DIVERGENCE", d)
    print("ok" if not divergences else f"{len(divergences)} divergence(s)")
    return 1 if divergences else 0


if __name__ == "__main__":
    sys.exit(main())
