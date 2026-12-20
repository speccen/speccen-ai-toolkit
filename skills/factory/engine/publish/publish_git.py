"""The ONLY git write in the bot: commit the dashboard output to a new run branch and push it.

Guards (all enforced in code, before anything is pushed):
- the bot works in its own sparse clone, never the shared working copy of the repository;
- the diff contains only paths under .factory/;
- the only refs that may be pushed: a new refs/heads/factory/dashboard-run/<stamp>, and
  refs/heads/factory/dashboard once, created from main when it does not exist yet;
- never --force, -f, --force-with-lease, a '+' refspec, reset or any history rewrite.
The PRs (run branch → factory/dashboard → main), approvals and auto-complete are done afterwards by
the dashboard skill through the Azure DevOps tool, never with branch-policy overrides.
"""
import argparse
import datetime
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from factory import config  # noqa: E402

ALLOWED = {"clone", "fetch", "sparse-checkout", "checkout", "add", "commit", "diff", "push", "rev-parse",
           "ls-remote", "config", "status", "log"}
FORBIDDEN_FLAGS = {"--force", "-f", "--force-with-lease", "--mirror", "--delete", "-d", "--hard", "--prune"}


class GuardError(Exception):
    pass


def check_git_args(args):
    if not args or args[0] not in ALLOWED:
        raise GuardError(f"git command not allowed in publish: {args[:1]}")
    bad = FORBIDDEN_FLAGS.intersection(a.split("=")[0] for a in args)
    if bad:
        raise GuardError(f"forbidden git flag in publish: {sorted(bad)}")


def guard_paths(paths):
    if not paths:
        raise GuardError("nothing to publish: empty diff")
    outside = [p for p in paths if not p.replace("\\", "/").startswith(".factory/")]
    if outside:
        raise GuardError(f"diff touches files outside .factory/: {outside[:5]}")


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


def prepare(clone_dir, remote_url, out_dir, stamp, cfg, identity=None):
    """Commit out_dir into <gitFolder> on a new run branch and push it. Returns {branch, commit, base}."""
    pub = cfg["publish"]
    folder, audit, run_branch = pub["gitFolder"], pub["auditBranch"], pub["runBranchPrefix"] + stamp
    parent = os.path.dirname(os.path.abspath(clone_dir))
    os.makedirs(parent, exist_ok=True)
    if not os.path.isdir(os.path.join(clone_dir, ".git")):
        check_git_args(["clone"])
        subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", remote_url, clone_dir],
                       check=True, capture_output=True)
        git(clone_dir, "sparse-checkout", "set", "--no-cone", "/.factory/")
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
    changed = git(clone_dir, "diff", "--cached", "--name-only").split()
    if not changed:
        return {"branch": None, "commit": None, "base": audit, "reason": "no change since the last publish"}
    guard_paths(changed)
    message = f"factory: dashboard {stamp} [skip ci]"
    git(clone_dir, "commit", "-q", "-m", message)
    diff = git(clone_dir, "diff", "--name-only", f"origin/{audit}", "HEAD").split()
    guard_paths(diff)
    refspec = f"HEAD:refs/heads/{run_branch}"
    guard_refspec(refspec, cfg)
    git(clone_dir, "push", "-q", "origin", refspec)
    return {"branch": run_branch, "commit": git(clone_dir, "rev-parse", "HEAD").strip(), "base": audit,
            "files": len(diff)}


def stage_output(cfg, staging):
    """Copy the publishable files (data sets, snapshot, page, config, README) into one folder."""
    if os.path.isdir(staging):
        shutil.rmtree(staging)
    os.makedirs(os.path.join(staging, "data"))
    for name in ("jira", "git", "speccen", "azdo"):
        src = os.path.join(config.data_dir(), f"{name}.json")
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(staging, "data", f"{name}.json"))
    for name in ("snapshot.json", "index.html"):
        shutil.copy2(os.path.join(config.dashboard_dir(), name), os.path.join(staging, name))
    shutil.copy2(config.config_path(), os.path.join(staging, "config.json"))
    with open(os.path.join(staging, "README.md"), "w", encoding="utf-8") as f:
        f.write("# Software Factory Dashboard — data\n\nWritten by the speccen software-factory skills. Do not edit.\n\n"
                "- `data/<connector>.json`: one JSON data set per connector (jira, git, speccen, azdo), "
                "schemaVersion 1.x\n- `snapshot.json`: the combined model\n- `index.html`: the rendered page\n"
                "- `config.json`: the bot configuration used for this run\n")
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
