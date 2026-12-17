---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: Test level none added to the test register script, nine skill files, the config template (version 5), README, ARCHITECTURE and the guardrail lock
---

# add a fourth test level tests none — Technical Documentation (seed)

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

Intent: [Phase 04 specification](../phase-04-specification/specification.html).

## Files Created

| File | Description |
|---|---|
| `tests/sdd-implementation/test_skill_text.py` | Nine section-scoped text checks (T-2 – T-4, T-8 – T-13) for the planned skill text, plus the guardrail check |

## Files Modified

| File | Changes |
|---|---|
| `skills/sdd/sdd-implementation/scripts/test_register.py` | `LEVELS` gains `none`; the kind is read from the Test Plan's first line; at `none` no `[R-n \| no proof]` and no mutant; new divergence `[plan \| none for refactoring]` |
| `tests/sdd-implementation/test_test_register.py` | New class `NoneLevelTests` (T-1, T-5 – T-7, T-14); at close-out it stopped inheriting `LevelTests` (`37ddb19`) |
| `skills/sdd/sdd-governing-workflow/SKILL.md` | Step 0 current version `5`; Tests question offers `none` (not for a refactoring); key table; **Tests** → Test level; Invariants 10 and 12 |
| `skills/sdd/sdd-governing-workflow/references/configuration.md` | Keys rows, level table row `none`, the Architect-only sentence, `version` row and template `version: 5`, the `none` comment line, legend and bundle template comment |
| `skills/sdd/sdd-governing-workflow/references/config-upgrade.md` | The version-5 upgrade; the rule for a key that gains a value |
| `skills/sdd/sdd-governing-workflow/references/autonomous-execution.md` | Item 5: setting or lowering to `none` stays with the Architect |
| `skills/sdd/sdd-specification/SKILL.md` | **Level `none`** paragraph in the Test Plan; class rule and Quality Criteria exceptions |
| `skills/sdd/sdd-specification/references/autonomous.md` | Traceability check at level `none` |
| `skills/sdd/sdd-implementation/SKILL.md` | Mutant table row `none`; new Step 4.5 — the existing suite; Step 7 and Quality Criteria |
| `skills/sdd/sdd-implementation/references/autonomous.md` | The Step 7 accept at `none` rests on evidence |
| `skills/sdd/sdd-retrospective/SKILL.md` | The `none` reason is audited against the delivered change |
| `skills/code/code-review/references/domains/testing/CLASSES.md` | `testing.missing-proof` does not apply at level `none` |
| `README.md` | Template copy (version 5); accept and test-level sentences |
| `ARCHITECTURE.md` | The `tests` values name `none` |
| `scripts/guardrails.lock` | Regenerated: 247 sentences (Phase 05 → [Guardrail lock](../phase-05-implementation/phase.md#guardrail-lock)) |

## Files Deleted

None.

## Data Stores Changed

None.

## Deviations from Plan

- [Deviation 1](../phase-05-implementation/phase.md#deviations) — all text checks written in one commit before any text changed (order only; DD-18).
- [Deviation 2](../phase-05-implementation/phase.md#deviations) — the `version` key row of `configuration.md` also says `5` (DD-19).

## Learnings & Pitfalls (this feature)

- A test-free Test Plan still needs one `none` row: an empty table is a divergence in the register.
- A plan that lists the template's `version` must list every place that names the current version (Deviation 2).
- `check_guardrails.py` failed on `main` before this change (4 ontology rewordings never locked); the full `--update` locked them too.
- A test class that subclasses another to reuse its fixture also reruns that class's tests; reuse the helpers instead (`37ddb19`).
- No CI job runs `tests/sdd-implementation` (55 tests); they ran only locally.

## Results (if measured)

| Metric | Before | After | Improvement |
|---|---|---|---|
| Tests in `tests/sdd-implementation` | 26 | 40 | +14 (5 register, 9 text) |
| Guardrail check | 4 problems | ok | fixed |
