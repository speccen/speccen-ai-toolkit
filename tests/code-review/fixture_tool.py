#!/usr/bin/env python3
"""code-review fixture tool — standard library only.

Commands:

  prepare <fixture> <dest>         build a two-commit git repository (base, head) from a fixture,
                                   without its expected.json
  score   <fixture> <findings.json> count found, missed and falsely confirmed planted defects

Exit code 0 when the fixture's threshold is met (score) or the repository is built (prepare),
1 when the threshold is not met, 2 on a usage or input error.
"""

import argparse
import sys


def main(argv=None):
    ap = argparse.ArgumentParser(prog="fixture_tool.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("fixture")
    p.add_argument("dest")
    s = sub.add_parser("score")
    s.add_argument("fixture")
    s.add_argument("findings")
    ap.parse_args(argv)
    print("not implemented")
    return 3


if __name__ == "__main__":
    sys.exit(main())
