---
type: Phase
phase: "08 — Reference"
status: COMPLETE
description: Reference for the run-modes machinery — C4 descent, config and migration, decisions and why, testing and guardrails
---

<a id="phase-top"></a>
# run modes — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

## Scope (agreed with the Architect, log.md)

| # | Question | Answer |
|---|---|---|
| 1 | Scope | Mode machinery — governing skill (Configuration, Session Start, gates, Delegated Execution), its references, the phase skills' Mode behaviour, the start command; README/ARCHITECTURE only as restated copies |
| 2 | Content | C4 + runtime; Config & migration; Decisions & why; Testing & guardrails |
| 3 | Source | Read the changed skill text and tests directly (read-only) |

Service contracts: none — speccen is a set of skills; the "interface" is the start command, the config files and the skill text an agent follows. The component API is stated as such in the reference.

<a id="outcome"></a>
## Outcome

Reference written (subagent unit, balanced → sonnet), checked in the main session (7 SVGs parse, tags balance, facts and statuses match the bundle), accepted by the Architect (log.md), copied into the feature folder and cross-linked with the specification.

<a id="open-items"></a>
## Open Items

None.
