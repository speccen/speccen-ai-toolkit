#!/usr/bin/env python3
"""code-review fixture tool — standard library only.

Commands:

  prepare <fixture> <dest>          build a two-commit git repository (base, head) from a fixture,
                                    without its expected.json
  score   <fixture> <findings.json> count found, missed and falsely confirmed planted defects

A planted defect is found when a record with verdict confirmed or needs_validation has the
fixture's domain, the same path and overlapping lines. Each record finds at most one planted
defect. A false confirmed is a confirmed record that finds no planted defect; decoys are named
when such a record overlaps them.

Exit code 0 when the repository is built (prepare) or the fixture's threshold is met (score),
1 when the threshold is not met, 2 on a usage or input error.
"""

import argparse
import json
import pathlib
import shutil
import subprocess
import sys


class InputError(Exception):
    pass


def git(cwd, *args):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise InputError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def copy_tree(src, dest):
    for item in src.rglob("*"):
        if item.is_file():
            target = dest / item.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(item, target)


def clear_worktree(dest):
    for item in dest.iterdir():
        if item.name == ".git":
            continue
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()


def commit(dest, message):
    git(dest, "add", "-A")
    git(dest, "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "-q", "-m", message)
    return git(dest, "rev-parse", "HEAD")


def prepare(fixture, dest):
    fixture, dest = pathlib.Path(fixture), pathlib.Path(dest)
    for part in ("base", "head"):
        if not (fixture / part).is_dir():
            raise InputError(f"{fixture}: no {part}/ folder")
    if dest.exists() and any(dest.iterdir()):
        raise InputError(f"{dest}: exists and is not empty")
    dest.mkdir(parents=True, exist_ok=True)
    git(dest, "init", "-q")
    git(dest, "config", "core.autocrlf", "false")
    blueprint = fixture / "blueprint"
    copy_tree(fixture / "base", dest)
    if blueprint.is_dir():
        copy_tree(blueprint, dest)
    base = commit(dest, "base")
    clear_worktree(dest)
    copy_tree(fixture / "head", dest)
    if blueprint.is_dir():
        copy_tree(blueprint, dest)
    head = commit(dest, "head")
    print(f"base {base}")
    print(f"head {head}")
    return 0


def overlaps(a_start, a_end, b_start, b_end):
    return a_start <= b_end and b_start <= a_end


def load_json(path, what):
    try:
        return json.loads(pathlib.Path(path).read_bytes().decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        raise InputError(f"{what} {path}: {e}")


def record_spans(r):
    for loc in r.get("location") or []:
        if isinstance(loc, dict) and isinstance(loc.get("line_start"), int):
            yield loc.get("path"), loc["line_start"], loc.get("line_end", loc["line_start"])


def matches(r, item):
    return any(p == item["path"] and overlaps(s, e, item["line_start"], item["line_end"])
               for p, s, e in record_spans(r))


def score(fixture, findings_path):
    expected = load_json(pathlib.Path(fixture) / "expected.json", "expectations")
    findings = load_json(findings_path, "findings")
    domain = expected["domain"]
    records = [r for r in findings.get("records") or [] if isinstance(r, dict) and r.get("domain") == domain]
    counting = [r for r in records if r.get("verdict") in ("confirmed", "needs_validation")]
    planted = expected["planted"]
    # One-to-one: each record finds at most one planted defect; a record that names the planted
    # defect's check class is preferred.
    found, used = {}, set()
    for prefer_class in (True, False):
        for p in planted:
            if p["id"] in found:
                continue
            for i, r in enumerate(counting):
                if i in used or not matches(r, p):
                    continue
                if prefer_class and r.get("check_class") != p.get("check_class"):
                    continue
                found[p["id"]] = r.get("fingerprint")
                used.add(i)
                break
    false_confirmed = []
    for i, r in enumerate(counting):
        if r.get("verdict") == "confirmed" and i not in used:
            decoys = [d["id"] for d in expected.get("decoys", []) if matches(r, d)]
            false_confirmed.append((r.get("fingerprint"), decoys))
    missed = [p["id"] for p in planted if p["id"] not in found]
    threshold = expected.get("threshold", {})
    need, allow = threshold.get("found", len(planted)), threshold.get("false_confirmed", 0)
    print(f"domain {domain}")
    print(f"found {len(found)} of {len(planted)}: " + ", ".join(f"{k} <- {v}" for k, v in sorted(found.items())))
    print(f"missed {len(missed)}: " + ", ".join(missed))
    print(f"false-confirmed {len(false_confirmed)}: "
          + ", ".join(f"{fp}" + (f" (decoy {', '.join(d)})" if d else "") for fp, d in false_confirmed))
    ok = len(found) >= need and len(false_confirmed) <= allow
    print(f"threshold found >= {need}, false-confirmed <= {allow}: {'met' if ok else 'not met'}")
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="fixture_tool.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("fixture")
    p.add_argument("dest")
    s = sub.add_parser("score")
    s.add_argument("fixture")
    s.add_argument("findings")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "prepare":
            return prepare(args.fixture, args.dest)
        return score(args.fixture, args.findings)
    except (InputError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
