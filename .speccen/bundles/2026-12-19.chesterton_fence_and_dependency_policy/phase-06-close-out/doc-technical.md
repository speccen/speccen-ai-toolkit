---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: Fence check, ADR precedence and dependency policy added to the governing skill, two new references and seven phase and interview skills (ten files)
---

# Chesterton fence and dependency policy — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `skills/sdd/sdd-governing-workflow/references/fence-check.md` | The fence check procedure: touch test, fence record template (`FR-<n>`), outcomes, fence question, bypass and override records, where it runs, gate re-check, Phase 07 audit. |
| `skills/sdd/sdd-governing-workflow/references/dependency-policy.md` | The policy template (the brief's draft, byte for byte), the evaluation order, what a new dependency is, recording, generation. |
| `tests/sdd-implementation/test_fence_and_policy.py` | The 17 planned text tests, T-1 … T-17. |

## Files Modified
| File | Changes |
|---|---|
| `skills/sdd/sdd-governing-workflow/SKILL.md` | Reference files rows; Step 0 generates the policy file; `### Fences` under Gate Enforcement; `## Dependency policy`; ADR Protocol **Supersedes** row and `## Superseded` block; layout, types and index rows for `decisions.md`; Durable Store bullets; Invariants 1 and 12. |
| `skills/sdd/sdd-governing-workflow/references/delegated-execution.md` | Architect-only item 8; precedence sentence in Decision basis; self-check item 8 **Fences**; stop conditions 2 and 3; allowed-dependency bullet; `decisions.md` in any mode for fence records. |
| `skills/sdd/sdd-governing-workflow/references/configuration.md` | Hard-stop comment in the project template. |
| `skills/sdd/sdd-code-analysis/SKILL.md` | Step 2 points to the fence record. |
| `skills/sdd/sdd-compliance-review/SKILL.md`, `references/delegated.md` | Section "Enforce decided ADRs — the fence check"; precedence; Quality Criteria and Definition of Ready line; Conflicts bullet with the fence question. |
| `skills/sdd/sdd-specification/SKILL.md`, `references/delegated.md` | Fences paragraph and Quality Criteria line; a new dependency goes to the stop round unless the policy allows it. |
| `skills/sdd/sdd-implementation/SKILL.md`, `references/delegated.md` | Fence check on a deviation; Implementation Constraints name the policy (Deviation 1); Step 3 stop names the policy. |
| `skills/sdd/sdd-close-out/SKILL.md` | Fence check on every graduation candidate. |
| `skills/sdd/sdd-retrospective/SKILL.md` | Delegation audit checks the fence records against the code. |
| `skills/sdd/sdd-interview/SKILL.md` | Hard-stop list names the fence question and the policy. |
| `README.md` | Hard-stop bullet, "Some things stay yours" bullet, template comment copy, new section "Fences and the dependency policy". |
| `ARCHITECTURE.md` | Governing references list names the fence check and the dependency policy. |
| `scripts/guardrails.lock` | Regenerated: 256 → 278 sentences, after review of the two changed sentences. |

## Files Deleted
| File | Reason |
|---|---|
| — | None. |

## Data Stores Changed
- None.

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviation-1) — the Implementation Constraints line also restated the dependency rule; it now names the policy. Approved under delegation (DD-23).
- [Deviation 2](../phase-05-implementation/phase.md#deviation-2) — T-12's exhaustive scan reads folded paragraphs, not wrapped lines, and skips the text that defines the policy. Approved under delegation (DD-24), for the review round.

## Learnings & Pitfalls (this feature)
- Search for restated rules in every word form: the plural "No new dependencies" escaped a search for "new dependency".
- An exhaustive text scan must read folded paragraphs. A line scan fails on wrapped sentences and on the text that defines the term.
- The shared `fold` helper treats a line that starts with `*` as a list line. Do not wrap a sentence so that a line starts with `**bold**`.
- The brief's "bypass" is the store's "override", and the brief's "override" is the store's "supersession". The skills keep the store's edges and state the mapping once.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| `tests/sdd-implementation` | 53 tests | 70 tests | +17 planned tests, all green |
| Guardrail lock | 256 sentences | 278 sentences | +22 rules locked |
| Places that restate the dependency stop and name the policy | 0 of 8 | 8 of 8 | all |
