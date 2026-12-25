---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: The change fits the structure; calls written with this. are missed today and must be corrected first
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---


**Work completed:** the scanner, the model, the view, the DSL writer, the tests and the sample were read; one probe was run.

**Outcome:** the facts are available; P02-1 (calls with `this.` are missed) comes first → [full detail](./phase.md#outcome)

**Open items carried forward:** O-1 to O-4 (Phase 03) → [detail](./phase.md#open-items)

**Evolution-gap doc:** not generated — no structural evolution-blocker found

**Delegated decisions:** none in this phase

## Delegate gate check

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions table complete | pass | no extensions folder | n/a — bundle-internal |
| 2 | Architecture, behaviour, ASCII diagram, known issues | pass | phase.md#code-analysis; K-1, K-2 | confirmed (run 1) |
| 3 | Data model | pass | phase.md → Data Model; K-3, K-4 | confirmed (run 1) |
| 4 | Conventions scanned; test conventions recorded | pass | phase.md#conventions | n/a — bundle-internal |
| 5 | Performance and similar components | pass | phase.md | n/a — bundle-internal |
| 6 | Evolution gap determined | pass | not generated: no indicator fires | n/a — bundle-internal |
| 7 | No blocking open question | pass | O-1 to O-4 are decisions for Phase 03 | n/a — bundle-internal |

**Claims**

- K-1 (row 2) · the domain scanner's `INVOKE` pattern does not accept a receiver after `this.` · read `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` line 600 · the pattern starts with `(?<![\w.])` and has no `this` part → confirmed (run 1)
- K-2 (row 2) · the behaviour scan finds its component calls with that pattern · `grep -n 'INVOKE' skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py` at commit eb8aab5 · one line, in `_sites` → confirmed (run 1)
- K-3 (row 3) · call records hold the return type without `Task` · `grep -n '"unwrapped": unwrapped' skills/arch/arch-ontology-components/scripts/component_model.py` · one line → confirmed (run 1)
- K-4 (row 3) · no scanner reads attributes of a method · `grep -n 'attributes(' skills/arch/arch-ontology-components/scripts/scan_csharp.py` · calls only for properties and record parameters → confirmed (run 1)
