#!/usr/bin/env python3
"""Build the code layer of the system ontology from scanned facts and a component taxonomy."""


def load_taxonomy(path):
    raise NotImplementedError


def build(facts, taxonomy, codebase, schema=None, certified=None, classification=None):
    raise NotImplementedError


def pages(model):
    raise NotImplementedError
