"""Git connector: the commit graph of the tracked branches, with Jira keys. Read-only."""
import fnmatch
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from connectors import gitcmd
from factory import envelope, keys

CLAUDE_TRAILER = re.compile(r"co-authored-by:\s*claude", re.IGNORECASE)


def branch_role(name, cfg):
    if name in cfg["integrationBranches"]:
        return "integration"
    if any(fnmatch.fnmatchcase(name, p) for p in cfg["intermediateBranchPatterns"]):
        return "intermediate"
    if keys.from_config(cfg).search(name):
        return "key"
    return None


def list_branches(repo, cfg, namespace="refs/remotes/origin"):
    """[(name, role, head, ref)] for the branches the factory tracks."""
    out = gitcmd.run(repo, "for-each-ref", "--format=%(refname)%09%(objectname)", namespace)
    prefix = namespace.rstrip("/") + "/"
    found = []
    for line in out.splitlines():
        ref, head = line.split("\t")
        name = ref[len(prefix):]
        if name == "HEAD":
            continue
        role = branch_role(name, cfg)
        if role:
            found.append((name, role, head, ref))
    order = {"integration": 0, "intermediate": 1, "key": 2}
    return sorted(found, key=lambda b: (order[b[1]], b[0]))


def collect(repo, cfg, from_, lookback_from, namespace="refs/remotes/origin", fetch=True):
    if fetch:
        gitcmd.run(repo, "fetch", "--prune", "--quiet", "origin")
    branches = list_branches(repo, cfg, namespace)
    commits, by_key = [], {}
    kp = keys.from_config(cfg)
    if branches:
        fmt = "%H%x1f%P%x1f%cI%x1f%an%x1f%s%x1f%b%x1e"
        out = gitcmd.run(repo, "log", f"--since={lookback_from}", f"--format={fmt}",
                         *[b[3] for b in branches])
        for record in out.split("\x1e"):
            record = record.strip("\n")
            if not record:
                continue
            sha, parents, date, author, subject, body = (record.split("\x1f") + [""] * 6)[:6]
            found = keys.extract_keys(subject + "\n" + body, kp)
            commits.append({
                "sha": sha, "parents": parents.split() if parents else [], "date": date,
                "author": author, "subject": subject[:200], "keys": found,
                "claudeCoAuthored": bool(CLAUDE_TRAILER.search(body)),
            })
            for k in found:
                by_key.setdefault(k, {"key": k, "branches": [], "commits": []})["commits"].append(sha)
    for name, role, head, _ in branches:
        for k in keys.extract_keys(name, kp):
            by_key.setdefault(k, {"key": k, "branches": [], "commits": []})["branches"].append(name)
    return envelope.make("git", from_, lookback_from, sorted(by_key.values(), key=lambda i: i["key"]), [],
                         extra={"branches": [{"name": n, "role": r, "head": h} for n, r, h, _ in branches],
                                "commits": commits})


if __name__ == "__main__":
    from connectors import common
    sys.exit(common.main("git", lambda cfg, f, lb: collect(cfg["repoPath"], cfg, f, lb)))
