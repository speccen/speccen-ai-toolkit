---
type: Phase
phase: "08 — Reference"
status: COMPLETE
description: Layered technical reference for the five-domain code review (Conventions, Resolution, concurrent units)
---

<a id="phase-top"></a>
# Phase 08 — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | no `.speccen/extensions/reference/` | n/a |

<a id="scope"></a>
## Scope

Agreed with the Architect (log 15:52):

- **In scope:** `skills/code/code-review/` (SKILL.md, references/, domains/, scripts/review_tool.py), `tests/code-review/` and its three fixtures. README and ARCHITECTURE rows as context only.
- **Excluded:** other speccen skills.
- **Content:** C4 descent and runtime; records and validator; decisions and why; testing and evals.
- **Source:** the code is read directly (read-only), together with the whole bundle and the durable store.

<a id="outcome"></a>
## Outcome

The Architect accepted the reference (log 16:05). It holds 7 inline SVG diagrams, each rendered in headless Chrome. Two unsourced reasons in the approach table were corrected before review: one now quotes the Architect, one was removed. It is copied into the feature folder with the node's `reference` edge set; the graduated specification's bundle links were rewritten to resolve from the feature folder.

<a id="open-items"></a>
## Open Items

None.
