---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: Factory mode in the skill text — a Factory section and Invariant 16, references/factory.md, a Factory paragraph per phase overlay, 17 text tests
---

# Factory mode — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `skills/sdd/sdd-governing-workflow/references/factory.md` | The factory procedures: Phase 00, Resume, Running the phases, Retrospective repair, The end of a run, The pull request description |
| `tests/sdd-implementation/test_factory_mode.py` | T-1 … T-17, one Proof text test per requirement R-1 … R-17 |

## Files Modified
| File | Changes |
|---|---|
| `commands/start.md` | `--mode … factory`, `--brief <issue-url\|file>` in the hint; `--brief` passed through |
| `skills/sdd/sdd-governing-workflow/SKILL.md` | `## Factory` section (start, settings, stop-outcome table, other waits, allowlist, order and repair loops, end); `factory` as the fifth mode, only from `--mode factory`; Step 1, Step 3, phase map, Fences sentence, Dependency policy, layout and types (`pr-description.md`, `retrospective-<N>.md`); Invariants 1, 12 and new 16 |
| `.../references/delegated-execution.md` | factory in the delegated modes; item 4 exception; factory stop paragraph; Proceeding on a proposal; Decisions record; end-of-run pointer |
| `.../references/subagent-execution.md` | the 07 unit never runs inline in factory (two fallbacks closed) |
| `.../references/configuration.md`, `README.md` | `repairs.retrospective` documented as factory repair iterations (template comment and key table) |
| `.../references/bundle-creation.md` | factory bundle creation and the `Brief` row |
| `.../references/dependency-policy.md` | factory in Recording; a refused dependency is designed around or ends the run |
| six core `SKILL.md` + `references/delegated.md` | `factory` in Mode behaviour and Applies when; a `- **Factory.**` bullet per overlay |
| `sdd-interview/SKILL.md` | factory in the stop rounds; the review round after a factory run |
| `sdd-retrospective/SKILL.md` | finding id `F-<n>` and a **Scope** row (every mode); Mode behaviour for factory |
| `sdd-reference/SKILL.md` | Mode behaviour for factory (scope as a DD; gate test instead of approval) |
| `ARCHITECTURE.md` | five modes; the factory sentence |
| `scripts/guardrails.lock` | 278 → 300 sentences; 11 replaced on purpose |
| `tests/sdd-implementation/test_run_modes.py` | part 1's T-3 and T-4 assert the new Step 1 and hint (DD-25) |

## Files Deleted
| File | Reason |
|---|---|
| — | None. |

## Data Stores Changed
None.

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviations) — the Fences table keeps part 2's columns; one sentence states factory's outcome (DD-28).
- [Deviation 2](../phase-05-implementation/phase.md#deviations) — eight enumeration and pointer lines that R-6, R-10, R-11 require were added (DD-29).

## Learnings & Pitfalls (this feature)
- Before a plan changes a table or sentence, search every earlier bundle's tests for that exact text: part 2's T-5 pinned the Fences table row by row (Deviation 1).
- Compute the guardrail-lock change from the planned text, not from the checklist: three locked sentences changed that the plan's lock list did not name (Phase 05, lock review).
- A markdown line that starts with `**` is not joined by `fold`; keep a bold pointer such as `**Factory**` inside the line (re-confirmed; lesson `2026-12-19.no_line_starts_with_bold_in_checked_text`).

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| `tests/sdd-implementation` | 70 tests | 87 tests | +17 Proof tests |
| Guardrail sentences locked | 278 | 300 | +22 net |
| Two-mode enumerations under `skills/sdd` | 23 lines | 0 | every delegated-mode list names `factory` |
