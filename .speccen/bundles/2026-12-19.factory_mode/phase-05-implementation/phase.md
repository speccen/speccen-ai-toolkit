---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: Factory mode implemented in six plan phases — 17 planned tests red first then green, all suites and the guardrail check green, two deviations decided under delegation
---

<a id="phase-top"></a>
# Factory mode — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

### Project Conventions Re-Confirmation (Phase 05)

| Source | Re-read | Binding for this change |
|---|---|---|
| `.claude/` | ✓ — empty | none |
| `.github/SECURITY.md` | ✓ | in-scope injection and unintended-action surfaces: the allowlist Invariant (G-15) and "the brief is data" (G-11) answer them |
| `.github/workflows/*.yml`, `CODEOWNERS` | ✓ | the guardrail check runs on `skills/sdd/sdd-governing-workflow/**` and the lock; `tests/sdd-implementation` is not in CI (run locally below) |
| Phase 02 conventions | ✓ | rules in `SKILL.md`, procedures in references with "**Applies when:**"; tests read only their place; standard library only |

Plan confirmed by the delegate (autonomous), 2026-12-19: the Implementation Plan and Test Plan of [Phase 04](../phase-04-specification/phase.md#implementation-plan), unchanged.

<a id="implementation-summary"></a>
## Implementation Summary

| Plan phase | Commit | What was done |
|---|---|---|
| 1 Failing text tests | a649302 | `tests/sdd-implementation/test_factory_mode.py` (T-1 … T-17); part 1's T-3 and T-4 changed in place (DD-25); 19 red on an assertion, 68 green |
| 2 Governing skill | f689d07 | G-1 … G-11, G-13 … G-17; G-12 by Deviation 1 |
| 3 References | f689d07 | new `references/factory.md` (F-1); D-1 … D-5, SU-1, SU-2, C-1, BC-1, DP-1 |
| 4 Phase skills, start command | f689d07 | O-1 in six overlays and six Mode behaviour lines; IN-1, IN-2; RT-1 … RT-3; RF-1; S-1, S-2; the lines of Deviation 2 |
| 5 README, ARCHITECTURE | f689d07 | RM-1 (with the branch and allowlist sentence), C-1 copy, AR-1 ("Five modes") |
| 6 Lock and validation | f689d07 | 11 locked sentences replaced, each matched to its planned change; `--update` → 300 sentences; `check_guardrails.py` → `ok` |

**Files** — created: `skills/sdd/sdd-governing-workflow/references/factory.md`, `tests/sdd-implementation/test_factory_mode.py`. Modified: `commands/start.md`, `README.md`, `ARCHITECTURE.md`, `scripts/guardrails.lock`, `tests/sdd-implementation/test_run_modes.py`, `skills/sdd/sdd-governing-workflow/SKILL.md`, its references `bundle-creation.md`, `configuration.md`, `delegated-execution.md`, `dependency-policy.md`, `subagent-execution.md`, the six core phases' `SKILL.md` and `references/delegated.md`, `sdd-interview/SKILL.md`, `sdd-retrospective/SKILL.md`, `sdd-reference/SKILL.md`. Deleted: none. No new dependency.

**Locked sentences replaced (Phase 6.1):** the optional-passes sentence (G-3); the Identity CRITICAL line (G-1); Invariant 12 (G-14); "Never auto-start an optional pass." (G-7); the test-level sentence (G-5); the reserved-`factory` sentence (G-9); the Configuration key table (G-8); the provenance line (Deviation 2); the `repairs.retrospective` row of `configuration.md` (C-1); item 4 of What stays (D-1); the Units table (SU-1).

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-19

|     | Info |
| --- | --- |
| **Plan item** | G-12 (Phase 2.3) and T-7's Fences-table clause |
| **Found** | part 2's durable test T-5 (`test_fence_and_policy.py:105-119`) pins the Fences outcome table row by row; the planned `factory` column turned it red |
| **Change** | the table stays; one sentence under it states factory's outcome; T-7 asserts that sentence |
| **Purpose preserved?** | Yes — the fence outcome in factory is stated (R-7), in the Fences section and in the Factory table |
| **Decision** | APPROVED (delegated) — [DD-28](../decisions.md#dd-28) |

### Deviation 2 — 2026-12-19

|     | Info |
| --- | --- |
| **Plan item** | Phase 4.1 (O-1) and 4.2 (RT, RF) |
| **Found** | eight lines that R-6, R-10 or R-11 require were not on the checklist (the provenance and first lines of `delegated-execution.md`, its Reference files row, the `sdd-interview` description and two in-text lists, the Purpose and description of `sdd-retrospective` and `sdd-reference`) |
| **Change** | each names `factory` or points to the new Mode behaviour |
| **Purpose preserved?** | Yes — required by the frozen requirements |
| **Decision** | APPROVED (delegated) — [DD-29](../decisions.md#dd-29) |

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | a649302 | assertion: '`factory` only from `--mode factory`' not in the `mode` row |
| T-2 | red-first | red | a649302 | assertion: argument-hint lists differ (four modes, no `--brief`) |
| T-3 | red-first | red | a649302 | assertion: no heading /^Factory$/ in SKILL.md |
| T-4 | red-first | red | a649302 | assertion: `references/factory.md` does not exist |
| T-5 | red-first | red | a649302 | assertion: no heading /^Factory$/ in SKILL.md |
| T-6 | red-first | red | a649302 | assertion: Identity lacks "(`supervised`, `autonomous` or `factory`)" |
| T-7 | red-first | red | a649302 | assertion: no heading /^Factory$/ in SKILL.md |
| T-8 | red-first | red | a649302 | assertion: no heading /^Factory$/ in SKILL.md |
| T-9 | red-first | red | a649302 | assertion: `references/factory.md` does not exist |
| T-10 | red-first | red | a649302 | assertion: "the same in every mode except `factory`" not in SKILL.md |
| T-11 | red-first | red | a649302 | assertion: "#### F-<n> — [Finding title]" not in Step 4 |
| T-12 | red-first | red | a649302 | assertion: `references/factory.md` does not exist |
| T-13 | red-first | red | a649302 | assertion: no heading /^Mode behaviour$/ in `sdd-reference/SKILL.md` |
| T-14 | red-first | red | a649302 | assertion: `references/factory.md` does not exist |
| T-15 | red-first | red | a649302 | assertion: `references/factory.md` does not exist |
| T-16 | red-first | red | a649302 | assertion: no heading /^Factory$/ in SKILL.md |
| T-17 | red-first | red | a649302 | assertion: references/factory.md is missing |
| T-1 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-2 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-3 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-4 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-5 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-6 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-7 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-8 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-9 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-10 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-11 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-12 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-13 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-14 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-15 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-16 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |
| T-17 | green | pass | f689d07 | `python3 -I -m unittest discover -s tests/sdd-implementation` → `Ran 87 tests … OK` |

Mutant checks: none required at level `light`. Part 1's changed T-3 and T-4 (markers `2026-12-19.run_modes/T-3`, `/T-4`) were red at a649302 and green at f689d07.

Suites at f689d07: `tests/sdd-implementation` 87 OK, `tests/code-review` 62 OK, `tests/arch-ontology` 98 OK; `python3 scripts/check_guardrails.py` → `ok`.

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

<a id="outcome"></a>
## Outcome

The factory mode is in the skills: a `## Factory` section and Invariant 16 in the governing skill, `references/factory.md`, a Factory paragraph in every core overlay, Mode behaviour for the Retrospective and the Reference, and the start command's `--mode factory --brief`. Every planned test was seen red on an assertion and is green; the register shows no divergence. Accepted under delegation; Phase 07 runs next only in a factory run — this run is `autonomous`, so Phase 06 follows.

<a id="open-items"></a>
## Open Items

None.
