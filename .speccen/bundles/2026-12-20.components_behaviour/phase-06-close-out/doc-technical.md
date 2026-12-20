---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: New skill arch-ontology-components-behaviour (scanner, model, view, entry script) on the existing scanners; rule model, index and readers extended; fixture, tests and a four-layer sample
---

# arch-ontology-components-behaviour — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `skills/arch/arch-ontology-components-behaviour/SKILL.md` | The skill: rules, steps, exit codes, layout, what it records, what it cannot see. |
| `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py` | Call sites with branch and `try` context, if/switch chains, guard-clause exits, `try`/`catch`/`finally`, argument kinds, validators, events. Loads `scan_domain.py` (and through it `scan_csharp.py`) by path. |
| `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py` | Site matching to call records; gate, route, reject, sequence and derive rules; links to domain rules; operations with steps, rules, rules in play and an STE explanation; certification; needs attention; pages. |
| `skills/arch/arch-ontology-components-behaviour/scripts/render_behaviour_view.py` | `view.html`: one card per operation with its call tree, rule tables; the domain view's design tokens; full width. |
| `skills/arch/arch-ontology-components-behaviour/scripts/inspect_behaviour.py` | Entry script: preconditions (components required, domain optional), leak check (exit 4), write, stale pages, index. |
| `tests/arch-ontology/test_behaviour_ontology.py` | T-1 … T-16 (21 test methods). |
| `tests/arch-ontology/fixtures/behaviour/src/**` (22 files), `tests/arch-ontology/fixtures/behaviour/schema.json` | Fixture with every integration kind, an empty `catch`, an unused validator, an event handler. |
| `examples/components-behaviour-ontology/make_sample.py`, `proposals.json`, `ontology/**` | The four-layer worked example on `harbour_events`, with STE statements. |

## Files Modified
| File | Changes |
|---|---|
| `skills/arch/rule-model.md` | `call` and `model` element types; per-element `provenance`/`reason`; integration keys; one id example per integration kind; "(planned)" dropped. |
| `skills/arch/rule_model.py` | Docstring only: the behaviour skill is present tense. |
| `skills/arch/ontology_index.py` | `BEHAVIOUR_FORMAT`, `_behaviour_section`, intro bullet, format list, store line counts behaviour inventories. |
| `skills/arch/arch-ontology-components-domain/SKILL.md` | The behaviour skill named as existing. |
| `skills/sdd/sdd-governing-workflow/references/system-ontology.md` | Behaviour layer on disk, reading order, what it can establish, citation form, staleness. |
| `skills/sdd/sdd-governing-workflow/references/durable-store.md` | The System ontology line counts and names the behaviour layer. |
| `skills/sdd/sdd-governing-workflow/SKILL.md` | One paragraph on the behaviour layer in System Ontology. |
| `skills/code/code-review/references/RECON.md` | Operation pages of the changed operations as references. |
| `skills/arch/arch-data-probe/SKILL.md` | Gate, reject and route rules as hypothesis bases. |
| `scripts/guardrails.lock` | One changed sentence, three new, four that `main` already missed (Deviation 3). |
| `README.md`, `ARCHITECTURE.md`, `examples/README.md` | The new skill and its example. |
| `examples/components-ontology/src/Managers/BookingManager.cs`, `src/Contracts/BookingContracts.cs` | `Book` gets a throw reject, a compensating `try`/`catch` and a gate; `NoSeatsLeftException`. |
| `examples/data-store-ontology/ontology/index.md`, `examples/components-ontology/ontology/**`, `examples/components-domain-ontology/ontology/**` | Regenerated with their own `make_sample.py` (new index intro, extended source). |

## Files Deleted
| File | Reason |
|---|---|
| — | None. |

## Data Stores Changed
- None. The skill reads `schema.json`; it never connects to a database.
- Ontology staleness: none in this repository (no `.speccen/architecture/ontology/`). In a repository that has one, run `/speccen:arch-ontology-components-behaviour` to add the layer.

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviations) — `rule-model.md` also documents `model` and per-element provenance. APPROVED (delegated): the plan already used them.
- [Deviation 2](../phase-05-implementation/phase.md#deviations) — `README.md`, `ARCHITECTURE.md` and the governing `SKILL.md` name the skill. APPROVED (delegated): the plan's file list missed them.
- [Deviation 3](../phase-05-implementation/phase.md#deviations) — the lock takes four sentences `main` already missed. APPROVED (delegated): tightening only.
- [Deviation 4](../phase-05-implementation/phase.md#deviations) — attribute rejects only on models an operation takes. APPROVED (delegated): follows DD-3.
- [Deviation 5](../phase-05-implementation/phase.md#deviations) — T-13 and T-16 setup corrected; assertions unchanged.

## Learnings & Pitfalls (this feature)
- `components.json` keeps one call record per caller and callee. Find call sites with the scanner, then match them to the record by id.
- The domain layer resolves a receiver's type only for parameters and typed locals (`var x = …` resolves only from a `DbSet`). A fixture that must give domain links uses typed locals or parameters.
- An own method's calls fold into the public method that calls it. An operation's reach for rules in play must include those folded methods; `method_chains` does not list them.
- A validation attribute is a request rule only on a model an operation takes. DTOs passed between internal components have no model binding.
- Two calls on one line need rules keyed by file, line and callee.
- `check_guardrails.py --update` can add sentences that `main` already missed. Compare the lock diff with `main`.
- A fixture's codebase name equal to a layer folder name breaks `ignore_patterns` copies.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| Ontology layers | 3 | 4 | + behaviour layer |
| Integration rules on the fixture | 0 | 13 on 3 operations | new |
| Integration rules on the `harbour_events` sample | 0 | 17 on 9 operations | new |
| `tests/arch-ontology` | 117 tests | 138 tests | + 21 |
