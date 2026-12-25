#!/usr/bin/env python3
"""The shared rule model of the system ontology: one record format for every business rule.

Standard library only. Every rule skill (arch-ontology-components-domain and
arch-ontology-components-behaviour) loads this file by path and builds its rules with make_rule, so
both write one format. The format is described in rule-model.md, next to this file.

    rule_id(kind, subject, where=None, text=None)   a stable id from what the rule governs
    make_rule(kind, subject, ...)                   one rule record
    validate(rule)                                  the list of problems (empty when valid)
    strongest(provenances) / weakest(provenances)   certified > declared > inferred
"""

import hashlib
import re

FORMAT = "speccen.ontology.rules/1"
PROVENANCE = ("declared", "inferred", "certified")
FAMILIES = {
    "state": ("lifecycle", "transition", "invariant", "side-effect", "visibility", "state-dependent", "reaction"),
    "integration": ("gate", "route", "reject", "sequence", "derive", "failure", "transaction", "permission"),
    "calculation": ("limit", "correction"),
}
KINDS = {kind: family for family, kinds in FAMILIES.items() for kind in kinds}
RULE_KEYS = ("id", "family", "kind", "statement", "governs", "enforced_at", "provenance")
_RANK = {"inferred": 0, "declared": 1, "certified": 2}


def _normalise(text):
    return " ".join(str(text).split())


def rule_id(kind, subject, where=None, text=None):
    """`<kind>:<subject>[@<where>][#<8 hex of the SHA-1 of the whitespace-normalised text>]`."""
    if kind not in KINDS:
        raise ValueError(f"unknown rule kind {kind!r}")
    if not subject:
        raise ValueError("a rule needs a subject")
    rid = f"{kind}:{_normalise(subject)}"
    if where:
        rid += f"@{where}"
    if text is not None:
        rid += "#" + hashlib.sha1(_normalise(text).encode("utf-8")).hexdigest()[:8]
    return rid


def strongest(provenances):
    values = [p for p in provenances if p in _RANK]
    return max(values, key=_RANK.get) if values else "inferred"


def weakest(provenances):
    values = [p for p in provenances if p in _RANK]
    return min(values, key=_RANK.get) if values else "inferred"


def make_rule(kind, subject, *, where=None, text=None, statement=None, governs=(), enforced_at=()):
    """One rule record. `statement` is a text (recorded `inferred`) or a {text, provenance} dict."""
    if isinstance(statement, str):
        statement = {"text": statement, "provenance": "inferred"}
    points = [dict(p) for p in enforced_at]
    return {
        "id": rule_id(kind, subject, where, text),
        "family": KINDS[kind],
        "kind": kind,
        "statement": statement,
        "governs": [dict(g) for g in governs],
        "enforced_at": points,
        "provenance": strongest([p.get("provenance") for p in points]),
    }


def validate(rule):
    """Every problem of one rule record, as plain sentences; an empty list when it is valid."""
    problems = [f"missing key {k!r}" for k in RULE_KEYS if k not in rule]
    kind, family = rule.get("kind"), rule.get("family")
    if kind not in KINDS:
        problems.append(f"unknown kind {kind!r}")
    elif family != KINDS[kind]:
        problems.append(f"kind {kind!r} belongs to family {KINDS[kind]!r}, not {family!r}")
    if family not in FAMILIES:
        problems.append(f"unknown family {family!r}")
    if rule.get("provenance") not in PROVENANCE:
        problems.append(f"rule provenance {rule.get('provenance')!r} is not one of {', '.join(PROVENANCE)}")
    statement = rule.get("statement")
    if statement is not None and (not isinstance(statement, dict) or statement.get("provenance") not in PROVENANCE):
        problems.append("statement provenance must be one of " + ", ".join(PROVENANCE))
    for g in rule.get("governs") or []:
        if not g.get("type") or not g.get("ref"):
            problems.append("every governed element needs a type and a ref")
    for p in rule.get("enforced_at") or []:
        if p.get("provenance") not in PROVENANCE:
            problems.append(f"enforcement provenance {p.get('provenance')!r} is not one of {', '.join(PROVENANCE)}")
        if p.get("source") not in ("code", "database"):
            problems.append(f"enforcement source {p.get('source')!r} is not code or database")
        if p.get("source") == "code" and p.get("provenance") == "declared" and not (p.get("file") and isinstance(p.get("line"), int)):
            problems.append("a declared code point needs a file and a line")
    if rule.get("id") and kind in KINDS and not re.match(rf"^{re.escape(kind)}:.+", rule["id"]):
        problems.append(f"id {rule['id']!r} does not start with its kind")
    return problems
