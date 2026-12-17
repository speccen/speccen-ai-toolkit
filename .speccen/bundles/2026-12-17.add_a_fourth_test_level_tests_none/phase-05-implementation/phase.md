---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: Test level none implemented in the register, nine skill files, README, ARCHITECTURE and the guardrail lock; 14 planned tests green, two local deviations
---

<a id="phase-top"></a>
# add a fourth test level tests none — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Why | Where it applies | Outcome |
|---|---|---|---|
| — | — | — | No extensions for this phase |

### Project Conventions Re-Confirmation (Phase 05)

#### `.claude/`
Absent; no `CLAUDE.md` at the root.

#### `.github/workflows/guardrails.yml`
**Critical Workflows:** runs `python scripts/check_guardrails.py` on every change to `skills/sdd/sdd-governing-workflow/**` — this change edits that folder, so the lock must pass (T-13).

#### `.github/CODEOWNERS`
**Hard Constraints:** `.github/` is owned by `@speccen/team-leads`; this change does not touch it (DD-7).

#### Speccen governing skill (the repository's own rules for the files it edits)
**CRITICAL/MANDATORY Rules:** Invariant 6 — "Commits carry **no AI attribution**". **Hard Constraints:** the README template copy changes with `configuration.md` (lesson `2026-11-05.readme_restates_config_template`); a guardrail sentence is removed only by a deliberate `--update` (`scripts/check_guardrails.py`).

Plan confirmed by the delegate, 2026-12-17.

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-17

| | |
|---|---|
| **Plan step** | 2.1, 3.1, 4.1 (text checks per plan phase); 1.3 (T-14 after the change) |
| **What differs** | The nine text checks T-2 – T-4, T-8 – T-13 were written together in one commit (`7897bc8`) before any text changed, not one plan phase at a time. T-14 (`logic`, `after`) was written with T-1, T-5 – T-7 (`0743046`), before the register changed. |
| **Why** | One test file holds all text checks; writing it once keeps the helpers in one place. Each text check was still seen red before its text existed. |
| **Effect on scenarios, contract, scope** | none — every test asserts what its Test Plan row states; T-14 needs no red-first run (`logic`, `after`) and passed before and after the change, as its row expects |
| **Phase Why still holds** | yes |
| **Decision** | APPROVED (delegated) — order only — [DD-18](../delegated-decisions.md#dd-18) |

### Deviation 2 — 2026-12-17

| | |
|---|---|
| **Plan step** | 2.3 (`configuration.md`) |
| **What differs** | The `version` key row says "the current version is `4`"; the plan listed the template's `version: 5` but not this row. It now says `5`. |
| **Why** | Leaving it at `4` would contradict the template and Step 0 (R-8). |
| **Effect on scenarios, contract, scope** | none — it makes R-8 hold in one more place |
| **Phase Why still holds** | yes |
| **Decision** | APPROVED (delegated) — [DD-19](../delegated-decisions.md#dd-19) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

<a id="implementation-plan-progress"></a>
## Implementation Plan progress

| Plan step | Done | Evidence |
|---|---|---|
| 1.1 register tests T-1, T-5 – T-7 (and T-14) red | ✓ with Deviation 1 | `0743046`; see [Test runs](#test-runs) |
| 1.2 `test_register.py`: `LEVELS`, kind, `mutant_required`, `plan_divergences`, docstring | ✓ | `f2aebca` |
| 1.3 validate | ✓ | 46 test runs OK at `f2aebca` (31 distinct — see the close-out note below) |
| 2.1 text checks red | ✓ with Deviation 1 | `7897bc8`: 9 failures, all assertions |
| 2.2 – 2.5 governing skill, configuration, upgrade, autonomous execution | ✓ with Deviation 2 | `870d430`; T-2, T-3, T-10 green |
| 3.2 – 3.7 specification, implementation, retrospective, Testing classes | ✓ | `6be812a`; T-4, T-8, T-9, T-12 green; `tests/code-review` 40 OK |
| 4.2 README (template copy, two sentences), ARCHITECTURE | ✓ | `b7f7e6a`; T-11 green |
| 4.3 guardrail lock | ✓ | `b7f7e6a`; see [Guardrail lock](#guardrail-lock) |
| 5.1 full validation | ✓ | `tests/sdd-implementation` 55 runs OK (40 distinct), `tests/code-review` 40 OK, `tests/arch-ontology` 98 OK at `b7f7e6a`; register below |

<a id="guardrail-lock"></a>
### Guardrail lock (plan 4.3)

Before `--update` the check reported 7 problems: the 4 pre-existing ontology rewordings (Phase 03)
and 3 sentences this change rewords — Invariant 12, the governing key table and the
`configuration.md` Keys table. Each keeps its rule and adds `none`. `--update` wrote 247 sentences;
the diff removes 7 locked lines and adds 16: the 7 rewordings, 2 new sentences of this change
("Setting or lowering a bundle to `none` is the Architect's decision only, never a delegated one.";
"`none` is never set by an upgrade."), the level table (now a locked table), and 6 sentences of the
earlier ontology features that had never been locked. The check now prints `ok`.

> **Close-out correction (`37ddb19`).** `NoneLevelTests` subclassed `LevelTests`, so unittest ran
> the 15 `LevelTests` cases twice: "Ran 55" was 40 distinct tests (26 before + 5 register + 9 text).
> The class now reuses the fixture helpers without inheriting; 40 tests pass, and the register
> still shows no divergence. No assertion changed.

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | 0743046 | AssertionError (e.g. T-5: exit 1, `[R-1 \| no proof]`) |
| T-5 | red-first | red | 0743046 | AssertionError (e.g. T-5: exit 1, `[R-1 \| no proof]`) |
| T-6 | red-first | red | 0743046 | AssertionError (e.g. T-5: exit 1, `[R-1 \| no proof]`) |
| T-7 | red-first | red | 0743046 | AssertionError (e.g. T-5: exit 1, `[R-1 \| no proof]`) |
| T-2 | red-first | red | 7897bc8 | AssertionError — the planned text is absent (T-13: `4 problem(s)`) |
| T-3 | red-first | red | 7897bc8 | AssertionError — the planned text is absent (T-13: `4 problem(s)`) |
| T-4 | red-first | red | 7897bc8 | AssertionError — the planned text is absent (T-13: `4 problem(s)`) |
| T-8 | red-first | red | 7897bc8 | AssertionError — the planned text is absent (T-13: `4 problem(s)`) |
| T-9 | red-first | red | 7897bc8 | AssertionError — the planned text is absent (T-13: `4 problem(s)`) |
| T-10 | red-first | red | 7897bc8 | AssertionError — the planned text is absent (T-13: `4 problem(s)`) |
| T-11 | red-first | red | 7897bc8 | AssertionError — the planned text is absent (T-13: `4 problem(s)`) |
| T-12 | red-first | red | 7897bc8 | AssertionError — the planned text is absent (T-13: `4 problem(s)`) |
| T-13 | red-first | red | 7897bc8 | AssertionError — the planned text is absent (T-13: `4 problem(s)`) |
| T-1 | green | pass | f2aebca | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-2 | green | pass | 870d430 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-3 | green | pass | 870d430 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-4 | green | pass | 6be812a | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-5 | green | pass | f2aebca | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-6 | green | pass | f2aebca | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-7 | green | pass | f2aebca | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-8 | green | pass | 6be812a | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-9 | green | pass | 6be812a | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-10 | green | pass | 870d430 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-11 | green | pass | b7f7e6a | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-12 | green | pass | 6be812a | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-13 | green | pass | b7f7e6a | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |
| T-14 | green | pass | f2aebca | `python3 -I -m unittest discover -s tests/sdd-implementation` OK |

<a id="implementation-summary"></a>
## Implementation Summary

- `test_register.py` knows the level `none`: no `[R-n | no proof]` at `none`, a new divergence
  `[plan | none for refactoring]`, no mutant at `none`; the other levels are unchanged (T-14).
- The governing skill offers `none` at session start (not for a refactoring), lists it in the key
  table and the **Tests** section, excepts it in Invariant 10 and keeps it with the Architect in
  Invariant 12; `configuration.md` and the template are at `version: 5`; `config-upgrade.md`
  holds the version-5 upgrade and the rule for new values.
- Phase 04 (Test Plan at `none`), Phase 05 (Step 4.5 Existing suite, accept), Phase 07 (reason
  audit) and the code-review `testing.missing-proof` class state the level.
- README (template copy byte for byte, two sentences) and ARCHITECTURE name `none`.
- Tests: 14 planned (13 `proof-1`, 1 `logic`), all green; register with no divergence.

<a id="outcome"></a>
## Outcome

The plan is implemented with two local deviations; every planned test passes and the register
shows no divergence.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-1 | The review round: six binding placeholder ADRs and DD-6, DD-8, DD-10. | review round |
| O-2 | This repository's `.speccen/speccen-config.yaml` is at `version: 4`; the next session start upgrades it (DD-17). | next session |
