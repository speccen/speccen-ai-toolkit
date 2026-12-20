"""Run the four connectors in parallel. Each writes its own JSON data set; none depends on another."""
import concurrent.futures
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONNECTORS = ("jira", "git", "speccen", "azdo")


def run(name, extra):
    script = os.path.join(HERE, "connectors", f"{name}_connector.py")
    result = subprocess.run([sys.executable, script, *extra], capture_output=True, text=True, encoding="utf-8")
    return name, result.returncode, (result.stdout + result.stderr).strip().splitlines()[-1:] or [""]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    extra = sys.argv[1:]  # e.g. --period 28
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda n: run(n, extra), CONNECTORS))
    for name, code, last in results:
        print(f"{'ok  ' if code == 0 else 'FAIL'} {last[0]}")
    return 0 if all(code == 0 for _, code, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
