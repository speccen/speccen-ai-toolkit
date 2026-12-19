#!/usr/bin/env python3
"""The domain layer of the system ontology: state rules built from scan facts and components.json."""

FORMAT = "speccen.ontology.domain/1"


def build(facts, components, schema=None, certified=None, proposals=None, components_sha256=None):
    raise NotImplementedError


def render(model):
    raise NotImplementedError


def pages(model):
    raise NotImplementedError
