"""Jira key extraction for the configured project keys, case-insensitive, stored upper-cased."""
import re


def pattern(project_keys):
    """A compiled regex for keys of the given Jira projects, e.g. ["ACME"] → ACME-123."""
    if not project_keys:
        raise ValueError("jira.projectKeys is empty: no Jira keys can be recognised")
    alternatives = "|".join(re.escape(k) for k in project_keys)
    return re.compile(rf"\b(?:{alternatives})-\d+\b", re.IGNORECASE)


def from_config(cfg):
    return pattern(cfg["jira"]["projectKeys"])


def extract_keys(text, key_pattern):
    """The unique Jira keys in text, upper-cased, in order of first appearance."""
    if not text:
        return []
    seen = []
    for match in key_pattern.findall(text):
        key = match.upper()
        if key not in seen:
            seen.append(key)
    return seen
