"""The only way connectors run git: an allow-list of read commands. Never push, never write."""
import subprocess

ALLOWED = {"fetch", "rev-list", "log", "show", "ls-tree", "for-each-ref", "merge-base",
           "rev-parse", "cat-file"}


def run(repo, *args, input_text=None):
    if not args or args[0] not in ALLOWED:
        raise ValueError(f"git command not allowed for connectors: {args[:1]}")
    result = subprocess.run(["git", "-C", repo, *args], input=input_text, capture_output=True,
                            text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:2])} failed: {result.stderr.strip()[:300]}")
    return result.stdout
