#!/usr/bin/env python3
"""Map the state rules of a .NET / EF Core codebase into the domain layer of the system ontology.

    python inspect_domain.py <source-folder> --name <codebase> [--data-store <name>] [--root <repo-root>]

Exit codes: 0 written, 2 usage or input error, 4 a configuration value would have been written.
"""

import sys

USAGE = __doc__.strip().split("\n\n")[1].strip()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    args, opts = [], {}
    it = iter(argv)
    for a in it:
        if a in ("-h", "--help"):
            print(USAGE, file=sys.stderr)
            return 2
        if a in ("--name", "--data-store", "--root"):
            opts[a] = next(it, None)
            if opts[a] is None:
                print(f"{a} needs a value", file=sys.stderr)
                return 2
        else:
            args.append(a)
    if len(args) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    raise NotImplementedError


if __name__ == "__main__":
    sys.exit(main())
