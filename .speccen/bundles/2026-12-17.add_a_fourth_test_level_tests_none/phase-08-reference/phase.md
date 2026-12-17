---
type: Phase
phase: "08 — Reference"
status: COMPLETE
description: Depth-layered reference written (6 verified SVG diagrams); reduced Markdown extracted; copied into the feature folder and cross-linked with the specification
---

<a id="phase-top"></a>
# add a fourth test level tests none — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase (`.speccen/extensions/reference/` does not exist) |

## Working notes

- Scope (agreed with the Architect, 08/1 – 08/3): every part this feature changed — `test_register.py`, the governing skill with `configuration.md`, `config-upgrade.md` and `autonomous-execution.md`, the Phase 04, 05 and 07 skills, the code-review Testing class, README, ARCHITECTURE and the guardrail lock. Excluded: other skills, CI, the system ontology. Content: C4 descent L1–L4, the config format and upgrade, decisions with their status, deviations, testing, known limits. Source: the code read directly at `ecae44f`.
- Service contracts: none in scope — a Markdown skill set and one standard-library CLI script; the reference states this and lists the component API of `test_register.py`.
- Diagrams: 6 hand-authored SVGs — L1 context, L2 changed files, L3 inside `test_register.py`, L4 one bundle at level `none`, argument 1 (one test-free plan, three outcomes: light / none feature / none refactoring — outputs from real runs on a throwaway repository), argument 2 (which rules at `none` a script, a text test or prose enforces). All six parse as XML; seen to render in headless Chrome in dark and light mode.
- Limits found while writing (confirmed with `plan` on a throwaway plan): a plan at `none` with only a `proof-1` row and no `none` row passes the register; a first line without `kind` skips the refactoring check. Both are on the page under Known limits.
- Register regenerated after `37ddb19` (`sync --write --final` → ok) so its test locations match the code; the feature-folder copy was refreshed.
- Store: `reference.html` / `.md` copied to `features/2026-12-17.add_a_fourth_test_level_tests_none/` (the specification link points to the copy beside it); the node's `reference` edge is set; the specification links forward to the reference; `timeline.md` has the ref link.

<a id="outcome"></a>
## Outcome

Reference approved by the Architect and graduated with the feature node.

<a id="open-items"></a>
## Open Items

none for this pass — the review round of Phase 06 is still pending.
