#!/usr/bin/env python3
"""The shared rule model of the system ontology: one record format for every business rule.

Standard library only. Every rule skill loads this file by path. See rule-model.md.
"""

FORMAT = "speccen.ontology.rules/1"
PROVENANCE = ("declared", "inferred", "certified")
FAMILIES = {
    "state": ("lifecycle", "transition", "invariant", "side-effect", "visibility", "state-dependent", "reaction"),
    "integration": ("gate", "route", "reject", "sequence", "derive"),
}


def rule_id(kind, subject, where=None, text=None):
    raise NotImplementedError


def make_rule(kind, subject, *, where=None, text=None, statement=None, governs=(), enforced_at=()):
    raise NotImplementedError


def validate(rule):
    raise NotImplementedError


def strongest(provenances):
    raise NotImplementedError


def weakest(provenances):
    raise NotImplementedError
