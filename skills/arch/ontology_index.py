#!/usr/bin/env python3
"""The system ontology's index, shared by every arch-ontology-* skill: one section per layer.

Standard library only. Each skill loads this file by path and calls build_index after it writes its
layer, so a write by one skill keeps the other layers' rows.
"""


def build_index(ontology_root):
    raise NotImplementedError


def store_line(ontology_root):
    raise NotImplementedError
