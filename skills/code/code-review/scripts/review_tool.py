#!/usr/bin/env python3
"""code-review record tool — standard library only.

Commands:

  validate <run-dir> [--repo <root>]   check run.json, coverage-ledger.json and findings.json
  render   <run-dir>                   write <run-dir>/review.md from the three files
  issues   <run-dir> --fingerprint <fp> [...] --out <dir>
                                       write one issue body file per confirmed record

Exit code 0 when there is no breach, 1 when there is one, 2 on a usage or input error.
"""

import argparse
import sys


def main(argv=None):
    ap = argparse.ArgumentParser(prog="review_tool.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate")
    v.add_argument("run_dir")
    v.add_argument("--repo")
    r = sub.add_parser("render")
    r.add_argument("run_dir")
    i = sub.add_parser("issues")
    i.add_argument("run_dir")
    i.add_argument("--fingerprint", action="append", required=True)
    i.add_argument("--out", required=True)
    ap.parse_args(argv)
    print("not implemented")
    return 3


if __name__ == "__main__":
    sys.exit(main())
