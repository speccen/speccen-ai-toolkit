#!/usr/bin/env python3
"""The rule DSL: from the facts of a rule to its text."""


class Gap(Exception):
    """The facts have no certain text in the DSL."""


def from_csharp(text, **facts):
    raise NotImplementedError


def from_sql(text, **facts):
    raise NotImplementedError


def text(rule, **facts):
    raise NotImplementedError


def explanation(rule):
    raise NotImplementedError
