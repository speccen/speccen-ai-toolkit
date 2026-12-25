"""The ONLY git write in the bot: commit the dashboard output to a new run branch and push it.

Guards (all enforced in code, before anything is pushed):
- the bot works in its own sparse clone, never the shared working copy of the repository;
- the output folder (publish.gitFolder) lies below one of the ROOTS, which are fixed here and not in the config:
  .speccen/factory/, or .factory/ for a config from before the move. The rest of .speccen/ is the team's work;
- the diff contains only paths in that folder and, after a switch to .speccen/factory/, deletions of the files
  the dashboard itself published in .factory/dashboard/ (OLD_FILES);
- the only refs that may be pushed: a new refs/heads/factory/dashboard-run/<stamp>, and
  refs/heads/factory/dashboard once, created from main when it does not exist yet;
- never --force, -f, --force-with-lease, a '+' refspec, reset or any history rewrite.
The PRs (run branch → factory/dashboard → main), approvals and auto-complete are done afterwards by
the dashboard skill through the Azure DevOps tool, never with branch-policy overrides.
"""
import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from factory import config  # noqa: E402

ALLOWED = {"clone", "fetch", "sparse-checkout", "checkout", "add", "commit", "diff", "push", "rev-parse",
           "ls-remote", "ls-tree", "config", "status", "log"}
FORBIDDEN_FLAGS = {"--force", "-f", "--force-with-lease", "--mirror", "--delete", "-d", "--hard", "--prune"}
ROOT = ".speccen/factory/"
OLD_ROOT = ".factory/"  # still allowed: a consumer changes its config when it is ready
ROOTS = (ROOT, OLD_ROOT)
CONNECTORS = ("jira", "git", "speccen", "azdo")
OLD_FOLDER = ".factory/dashboard"
OLD_FILES = frozenset(f"{OLD_FOLDER}/{name}" for name in (
    "README.md", "config.json", "index.html", "snapshot.json", *(f"data/{c}.json" for c in CONNECTORS)))
README_TITLE = "# Software Factory Dashboard — data"
SEGMENT = re.compile(r"[A-Za-z0-9._-]*[A-Za-z0-9_-]")  # no '.', '..', backslash, drive, or a trailing dot or space


class GuardError(Exception):
    pass


def check_git_args(args):
    if not args or args[0] not in ALLOWED:
        raise GuardError(f"git command not allowed in publish: {args[:1]}")
    bad = FORBIDDEN_FLAGS.intersection(a.split("=")[0] for a in args)
    if bad:
        raise GuardError(f"forbidden git flag in publish: {sorted(bad)}")


def _plain(path):
    return all(SEGMENT.fullmatch(part) for part in path.split("/"))


def guard_folder(folder):
    """The output folder without a trailing slash; refused unless it lies below one of the ROOTS."""
    folder = folder[:-1] if folder.endswith("/") else folder
    if not _plain(folder) or not folder.startswith(ROOTS):
        raise GuardError(f"publish.gitFolder must be a folder below {' or '.join(ROOTS)}: {folder!r}")
    return folder


def guard_changes(changes, folder):
    """`changes`: (status, path) pairs. Only files in `folder`, or deletions of what an older config published."""
    folder = guard_folder(folder)
    if not changes:
        raise GuardError("nothing to publish: empty diff")
    moved = folder.startswith(ROOT)
    outside = [path for status, path in changes
               if not (_plain(path) and path.startswith(folder + "/"))
               and not (moved and status == "D" and path in OLD_FILES)]
    if outside:
        raise GuardError(f"diff touches files outside {folder}/: {outside[:5]}")


def guard_refspec(refspec, cfg, audit_missing=False):
    pub = cfg["publish"]
    if refspec.startswith("+"):
        raise GuardError("force refspec refused")
    target = refspec.split(":", 1)[-1]
    if target.startswith("refs/heads/" + pub["runBranchPrefix"]) and len(target) > len("refs/heads/" + pub["runBranchPrefix"]):
        return
    if audit_missing and target == "refs/heads/" + pub["auditBranch"]:
        return
    raise GuardError(f"push to {target} refused")


def git(repo, *args, check=True):
    check_git_args(list(args))
    result = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, encoding="utf-8")
    if check and result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:2])} failed: {result.stderr.strip()[:300]}")
    return result.stdout


def _remote_has(repo_or_url, branch, cwd):
    out = subprocess.run(["git", "-C", cwd, "ls-remote", "--heads", repo_or_url, branch], capture_output=True,
                         text=True, encoding="utf-8")
    return bool(out.stdout.strip())


def _changes(repo, *args):
    """(status, path) of every changed file. A rename counts as a deletion and an addition, so nothing is hidden."""
    fields = git(repo, "diff", "--name-status", "--no-renames", "-z", *args).split("\0")
    return list(zip(fields[::2], fields[1::2]))


def _remove_old_output(repo):
    """Stage the deletion of what the dashboard published in OLD_FOLDER. Anything else there stays.

    The folder is only taken for the dashboard's when its README is.
    """
    # undo what an earlier run that stopped halfway left there; fails when there is nothing, which is fine
    git(repo, "checkout", "-q", "--no-overlay", "HEAD", "--", OLD_FOLDER, check=False)
    tracked = git(repo, "ls-tree", "-r", "-z", "--name-only", "HEAD", "--", OLD_FOLDER + "/").split("\0")
    readme = f"{OLD_FOLDER}/README.md"
    if readme not in tracked:
        return
    with open(os.path.join(repo, *readme.split("/")), encoding="utf-8", errors="replace") as f:
        if f.readline().strip() != README_TITLE:
            return
    old = sorted(OLD_FILES.intersection(tracked))
    for path in old:
        os.remove(os.path.join(repo, *path.split("/")))
    git(repo, "add", "--", *old)


def prepare(clone_dir, remote_url, out_dir, stamp, cfg, identity=None):
    """Commit out_dir into <gitFolder> on a new run branch and push it. Returns {branch, commit, base}."""
    pub = cfg["publish"]
    folder, audit, run_branch = guard_folder(pub["gitFolder"]), pub["auditBranch"], pub["runBranchPrefix"] + stamp
    parent = os.path.dirname(os.path.abspath(clone_dir))
    os.makedirs(parent, exist_ok=True)
    if not os.path.isdir(os.path.join(clone_dir, ".git")):
        check_git_args(["clone"])
        subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", remote_url, clone_dir],
                       check=True, capture_output=True)
    # every run, because a clone from before the move only has the old root
    git(clone_dir, "sparse-checkout", "set", "--no-cone", *(f"/{root}" for root in ROOTS))
    if identity:
        git(clone_dir, "config", "user.name", identity[0])
        git(clone_dir, "config", "user.email", identity[1])
    git(clone_dir, "fetch", "-q", "origin", "main")
    audit_missing = not _remote_has(remote_url, audit, clone_dir)
    if audit_missing:  # first run: create factory/dashboard from main (a new branch, never forced)
        refspec = f"origin/main:refs/heads/{audit}"
        guard_refspec(refspec, cfg, audit_missing=True)
        git(clone_dir, "push", "-q", "origin", f"refs/remotes/{refspec}")
    git(clone_dir, "fetch", "-q", "origin", f"{audit}:refs/remotes/origin/{audit}")
    git(clone_dir, "checkout", "-q", "-B", run_branch, f"origin/{audit}")
    target = os.path.join(clone_dir, *folder.split("/"))
    if os.path.isdir(target):
        shutil.rmtree(target)
    shutil.copytree(out_dir, target)
    git(clone_dir, "add", "--", folder)
    if folder.startswith(ROOT):
        _remove_old_output(clone_dir)
    changed = _changes(clone_dir, "--cached")
    if not changed:
        return {"branch": None, "commit": None, "base": audit, "reason": "no change since the last publish"}
    guard_changes(changed, folder)
    message = f"factory: dashboard {stamp} [skip ci]"
    git(clone_dir, "commit", "-q", "-m", message)
    diff = _changes(clone_dir, f"origin/{audit}", "HEAD")
    guard_changes(diff, folder)
    refspec = f"HEAD:refs/heads/{run_branch}"
    guard_refspec(refspec, cfg)
    git(clone_dir, "push", "-q", "origin", refspec)
    return {"branch": run_branch, "commit": git(clone_dir, "rev-parse", "HEAD").strip(), "base": audit,
            "files": len(diff), "removedOldFiles": sum(path in OLD_FILES and status == "D" for status, path in diff)}


def stage_output(cfg, staging):
    """Copy the publishable files (data sets, snapshot, page, config, README) into one folder."""
    if os.path.isdir(staging):
        shutil.rmtree(staging)
    os.makedirs(os.path.join(staging, "data"))
    for name in CONNECTORS:
        src = os.path.join(config.data_dir(), f"{name}.json")
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(staging, "data", f"{name}.json"))
    for name in ("snapshot.json", "index.html"):
        shutil.copy2(os.path.join(config.dashboard_dir(), name), os.path.join(staging, name))
    shutil.copy2(config.config_path(), os.path.join(staging, "config.json"))
    with open(os.path.join(staging, "README.md"), "w", encoding="utf-8") as f:
        f.write(f"{README_TITLE}\n\nWritten by the speccen software-factory skills. Do not edit.\n\n"
                "- `data/<connector>.json`: one JSON data set per connector (jira, git, speccen, azdo), "
                "schemaVersion 1.x\n- `snapshot.json`: the combined model\n- `index.html`: the rendered page\n"
                "- `config.json`: the bot configuration used for this run\n")
        if cfg["publish"]["gitFolder"].startswith(ROOT):
            f.write("\n## Why this folder\n\n"
                    "speccen keeps what it writes in a repository together in `.speccen/`. The dashboard has its own "
                    "folder there,\n`.speccen/factory/`. Its publish step never changes the rest of `.speccen/`, which is "
                    "the team's work.\n")
    return staging


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Push the dashboard to a new factory/dashboard-run branch")
    parser.add_argument("--stamp", default=datetime.datetime.now().strftime("%Y%m%d-%H%M"))
    parser.add_argument("--config", default=None)
    args = parser.parse_args(argv)
    cfg = config.load(args.config)
    home = config.home()
    staging = stage_output(cfg, os.path.join(home, "staging"))
    result = prepare(os.path.join(home, "repo"), cfg["remoteUrl"], staging, args.stamp, cfg)
    print(result)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except GuardError as exc:
        print(f"GUARD STOP: {exc}")
        sys.exit(3)
