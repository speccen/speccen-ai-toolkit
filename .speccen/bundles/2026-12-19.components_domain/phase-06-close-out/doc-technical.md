---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: A shared rule model and arch-ontology-components-domain — the state rules of a .NET / EF Core codebase as the domain layer of the system ontology
---

# Components domain — Technical Documentation (seed)

## Files Created

| File | Description |
|---|---|
| `skills/arch/rule_model.py` | The shared rule model: format `speccen.ontology.rules/1`, families and kinds, `rule_id`, `make_rule`, `validate`, `strongest`, `weakest`. |
| `skills/arch/rule-model.md` | The rule record, the families and kinds, the id scheme and the provenance rules, for agents and rule skills. |
| `skills/arch/arch-ontology-components-domain/SKILL.md` | The skill: rules, steps, exit codes, layout, what it records, what it cannot see. |
| `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` | Statement facts from C# text on `scan_csharp.py`'s helpers: writes, guards, conditions, EF rules, save hooks, events, invocations. |
| `skills/arch/arch-ontology-components-domain/scripts/domain_model.py` | Facts + `components.json` + `schema.json` → state properties, six rule kinds, statements, certification, needs attention; pages. |
| `skills/arch/arch-ontology-components-domain/scripts/render_domain_view.py` | A static `view.html`: one SVG state diagram per lifecycle, rule tables. |
| `skills/arch/arch-ontology-components-domain/scripts/inspect_domain.py` | The entry point: preconditions, SHA-256 of `components.json`, leak check, writing, index. |
| `tests/arch-ontology/fixtures/domain/` | A fixture with every state kind (11 C# files, `schema.json`). |
| `tests/arch-ontology/test_domain_ontology.py` | T-1–T-15. |
| `examples/components-domain-ontology/` | The worked example: all three layers for `harbour_events`. |

## Files Modified

| File | Changes |
|---|---|
| `skills/arch/ontology_index.py` | `DOMAIN_FORMAT`, a `## Domain` section, the domain count in the store line, and a Domain bullet in the intro. |
| `skills/sdd/sdd-governing-workflow/references/system-ontology.md` | The domain layer: tree, rules, reading order, can and cannot establish, citing, stale reporting. |
| `skills/sdd/sdd-governing-workflow/SKILL.md` | One paragraph on the domain layer in System Ontology. |
| `skills/sdd/sdd-governing-workflow/references/durable-store.md` | The System ontology line counts `domain.json` folders and names the new skill. |
| `scripts/guardrails.lock` | The matching `REF` line (one line). |
| `skills/code/code-review/references/RECON.md` | Step 3 reads the domain entity pages of the entities a change writes. |
| `skills/arch/arch-data-probe/SKILL.md` | Step 2 reads the domain entity pages; visibility and soft-delete rules are hypothesis bases. |
| `README.md`, `ARCHITECTURE.md`, `examples/README.md` | The skill, the layer, the rule model and the example. |
| `.github/workflows/arch-ontology.yml` | The new example path. |
| `examples/data-store-ontology/ontology/index.md`, `examples/components-ontology/ontology/index.md` | Regenerated: the index intro changed (Deviation 3). |

## Repair 1 (after close-out)

| File | Changes |
|---|---|
| `skills/arch/arch-ontology-components-domain/scripts/render_domain_view.py` | `` `code` `` spans become `<code>`; database defaults that share a name on 2+ entities become one expandable group row (`6bb2f92`) |
| `examples/components-domain-ontology/ontology/domain/harbour_events/view.html` | regenerated: 14 `created_at` defaults in one row |
| `tests/arch-ontology/test_domain_ontology.py` | T-17, T-18 (`fa6d416`) |

## Repair 2 (after close-out)

| File | Changes |
|---|---|
| `skills/arch/arch-ontology-components-domain/scripts/domain_model.py` | `explain()`: an STE `explanation` on every rule, from its facts (`01a1999`) |
| `skills/arch/arch-ontology-components-domain/scripts/render_domain_view.py` | an Explanation column; lifecycle explanations and statements under each diagram |
| `skills/arch/arch-ontology-components-domain/SKILL.md` | Step 3 requires STE statements by `ste-style.md`; `explanation` described |
| `skills/arch/rule-model.md` | the optional `explanation` key |
| `examples/components-domain-ontology/proposals.json`, `make_sample.py`, `ontology/` | STE statements for the sample; regenerated |
| `tests/arch-ontology/test_domain_ontology.py` | T-19, T-20 (`a86b75d`) |

## Files Deleted

| File | Reason |
|---|---|
| — | None. |

## Data Stores Changed

- None. The skill reads `schema.json` and never a database.

## Deviations from Plan

- [Deviation 1](../phase-05-implementation/phase.md#deviations): a seam for the sample script, so T-15 is red for the right reason. Approved (delegated).
- [Deviation 2](../phase-05-implementation/phase.md#deviations): the T-12 section extractor strips the trailing separator. The assertion is unchanged. Approved (delegated).
- [Deviation 3](../phase-05-implementation/phase.md#deviations): the two existing samples were regenerated because the index intro changed. Approved (delegated).

## Learnings & Pitfalls (this feature)

- **A filtered index is no visibility rule.** It does not hide rows; it only shows which rows queries read. The plan put it under `visibility`. The skill records it `inferred`, with that reason.
- **Realistic state is a string code, its value set is data, and its value comes from one component up.** Enum-only detection and code-only lifecycles would miss most real state. The sample proves the one-level trace (`EventManager.Publish` → `published`).
- **Save-hook writes are state writes too.** They become side effects, not transitions. Every check about "is this property written" must count them (found on the fixture: `Order.IsDeleted`).
- **A change to the shared index intro makes every sample stale.** This confirms lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale`.
- **`re.match(pattern, s, pos)` with `^` does not match at `pos`.** A guard-clause pattern failed silently until the anchor went.

- **Read every generated sentence before committing.** The STE templates passed their tests and still said "1 known states" and missed a save-hook write; only reading the output found it.

## Results (if measured)

| Metric | Before | After | Improvement |
|---|---|---|---|
| Ontology layers | 2 | 3 | the domain layer |
| Tests in `tests/arch-ontology` | 98 | 117 | +19 (T-1–T-15; T-17, T-18 in Repair 1; T-19, T-20 in Repair 2) |
| Fixture rules | — | 22 rules on 3 state properties | all six kinds present |
| `harbour_events` sample rules | — | 2 lifecycles, 2 transitions, 2 invariants, 16 side effects, 1 visibility | `published` traced one call level |
| Guardrail lock | 300 sentences | 300 sentences | one line changed |
