#!/usr/bin/env python3
"""Write a data store's schema.json as an Apache Ossie semantic model (ossie.json).

    python ossie_export.py <data-store-folder>   reads <folder>/schema.json, writes <folder>/ossie.json

The model is a projection of schema.json, like the markdown pages and view.html: one dataset per
table and view, one field per column, the declared primary and unique keys, and one relationship
per declared foreign key. Declared facts only: no metrics, no inferred relationships. Physical
facts Ossie's core has no place for (checks, indexes, foreign-key actions, row estimates) stay in
schema.json. Deterministic and without timestamps. Standard library only.
"""

import json
import pathlib
import sys

OSSIE_VERSION = "0.3.0.dev0"
OSSIE_FILE = "ossie.json"


def datatype(engine, type_text):
    raise NotImplementedError


def build(doc):
    raise NotImplementedError


def render(doc):
    raise NotImplementedError


def write_ossie(folder):
    raise NotImplementedError


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    path = write_ossie(argv[0])
    print(f"wrote {path}" if path else "no table or view: no ossie.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
