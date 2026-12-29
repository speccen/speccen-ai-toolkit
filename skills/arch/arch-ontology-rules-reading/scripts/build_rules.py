#!/usr/bin/env python3
"""Check the rules that an agent wrote after it read a codebase, and make their pages.

    python build_rules.py <codebase> [--root <repo-root>] [--update]

Reads <repo-root>/.speccen/architecture/ontology/rules/<codebase>/rules.txt, finds the line of each proof (skills/arch/proof.py),
and writes next to it:
    rules.json    the rules and differences (format speccen.ontology.rules-reading/1)
    rules.md      the same for agents and for the git website
    view.html     the same for people
and rewrites the ontology's index.md with every layer. It never writes rules.txt, and never runs or changes the source.

With --update, a rule or difference whose proof is gone stays, with the mark "check again".

Exit codes: 0 written, 1 errors in rules.txt or a proof that is gone (nothing is written), 2 usage error or no rules.txt,
3 written, with at least one mark "check again" (only with --update), 4 a configuration value would have been written.
"""


def write_layer(onto, name, root, update=False, settings=None):
    raise NotImplementedError


def main(argv=None):
    raise NotImplementedError
