---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: One top-level mode (interactive, guided, supervised, autonomous), config version 6 with repairs, a value-rewriting upgrade, delegated-mode references and decisions.md
---

# run modes — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `tests/sdd-implementation/test_run_modes.py` | Proof text tests T-1 … T-13 for the run modes (marker `2026-12-19.run_modes/T-<n>`) |
| `skills/sdd/sdd-governing-workflow/references/delegated-execution.md` | Renamed from `autonomous-execution.md` (`git mv`); stop condition 1 follows the mode; `repairs.gate` and `repairs.tests`; record template `decisions.md`, `type: Decisions` |
| `skills/sdd/sdd-{feature-analysis,code-analysis,compliance-review,specification,implementation,close-out}/references/delegated.md` | Renamed from `references/autonomous.md` (`git mv`); apply to the delegated modes |

## Files Modified
| File | Changes |
|---|---|
| `skills/sdd/sdd-governing-workflow/SKILL.md` | Four modes, one per run; `--mode`; Mode question with four options; Step 0 version `6`; resume ignores a different `--mode`; Gate Enforcement names `guided`; Configuration (top-level `mode` and `repairs`, fail-safe to `interactive`, Files written before version 6); Delegated Execution; Invariants 1, 3, 11, 12, 15 |
| `skills/sdd/sdd-governing-workflow/references/configuration.md` | Keys (`mode`, `repairs.*`, `v5-stops`, `version`); modes; templates at version 6 (project and bundle) |
| `skills/sdd/sdd-governing-workflow/references/config-upgrade.md` | New section "Upgrading to version 6 — the one upgrade that rewrites"; the add-only rule names its one exception |
| `skills/sdd/sdd-governing-workflow/references/{bundle-creation,extensions,subagent-execution,adr-scribing}.md` | Mode words; bundle file with `version: 6` |
| `skills/sdd/sdd-*/SKILL.md` (6 phase skills) | Mode behaviour: `interactive` and `guided` / delegated modes; Phase 01 `guided` exit |
| `skills/sdd/sdd-{interview,retrospective,reference,reconcile,remove-bundle}/SKILL.md`, `skills/arch/arch-data-probe/SKILL.md` | Mode words; `decisions.md` with the older-bundle fallback |
| `skills/code/code-review/references/domains/resolution/INTENT.md` | Intent source row names `decisions.md` |
| `commands/start.md` | `argument-hint` and body pass `--mode` |
| `README.md`, `ARCHITECTURE.md` | Modes, delegated modes, config template copy, setups, resolution, safety, layout |
| `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` | Keywords `interactive`, `guided`, `supervised`, `autonomous` (no `gated`) |
| `tests/sdd-implementation/test_skill_text.py` | Path constants and pinned wording follow the new names (DD-14) |
| `scripts/guardrails.lock` | Regenerated: 247 → 256 locked sentences |

## Files Deleted
| File | Reason |
|---|---|
| `skills/sdd/sdd-governing-workflow/references/autonomous-execution.md` | Renamed to `delegated-execution.md` |
| `skills/sdd/sdd-*/references/autonomous.md` (6 files) | Renamed to `references/delegated.md` |

## Data Stores Changed
- None.

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviations) — Step 0's example of the upgrade line keeps the old keys; it is migration text. APPROVED (delegated), local.

## Learnings & Pitfalls (this feature)
- A bulk path rename with `sed` also rewrites a test's negative assertion. The rename turned `assertFalse(… "autonomous-execution.md" …)` into a check that the new file does not exist. Exclude the tests of the rename from the bulk edit, or review their diff.
- A gate-check claim that uses a shell glob can fail to run in zsh when the glob matches nothing. Use `find` or list each path.
- A scan test that looks for a qualifier on the same line fails when the qualifier wraps to the next line. Keep the qualifier on the line of the term.
- The version-6 upgrade is the first upgrade that rewrites values; the add-only rule now names it as its one exception.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| Config keys that set the mode, per file | 3 keys × (top level + 5 phases) | 1 top-level key | one mode per run |
| Locked guardrail sentences | 247 | 256 | rules for the new modes locked |
| Tests in `tests/sdd-implementation` | 40 | 53 | 13 new Proof tests |
