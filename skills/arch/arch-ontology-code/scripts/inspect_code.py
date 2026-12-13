#!/usr/bin/env python3
"""Map a .NET / EF Core codebase into the code layer of the system ontology."""

import sys


class Fail(Exception):
    def __init__(self, message, code=1):
        super().__init__(message)
        self.code = code


def write_outputs(root, model, secrets):
    raise NotImplementedError


def main(argv=None):
    raise NotImplementedError


if __name__ == "__main__":
    sys.exit(main())
