#!/usr/bin/env python3
"""A proof: a file of the repository and a text that is on one line of it. The line number is found again at each build.

    <path> ~ <text>                  the line with this text
    <path> ~ <anchor> >> <text>      the first line with the text, at or below the line with the anchor
    <path> ~ <anchor> << <text>      the nearest line with the text, at or above the line with the anchor

The path starts at the root of the repository and has `/` between its parts. ` ~ `, ` >> ` and ` << ` have a space on both
sides, so `List<List<int>>` is a text. White space in a text counts as one space.

    Reader(root).find(proof) -> {"path", "line", "gone", "warning"}

`line` is a number, or None when the proof is gone; `gone` then says why. `warning` says that a text or an anchor is on more than
one line, so that the first one counted. A proof with a wrong form raises Wrong: it is a mistake, and not a change of the code.

This module knows nothing about rules. Standard library only.
"""


class Wrong(ValueError):
    pass


class Reader:
    """The files of one repository. Each file is read one time."""

    def __init__(self, root):
        self.root = root

    def find(self, proof):
        raise NotImplementedError
