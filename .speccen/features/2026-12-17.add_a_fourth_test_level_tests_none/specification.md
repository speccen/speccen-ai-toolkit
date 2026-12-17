---
type: Specification
phase: "04 — Specification"
status: COMPLETE
description: Intent specification — a bundle can choose test level `none` and run with no new tests; tests stay the default
---

# add a fourth test level tests none — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md) · Full version: [specification.html](./specification.html) · [Reference — what was built](./reference.html)

---

> Reduced projection of `specification.html`. Source of truth: the phase files 01–04.

## What is being built

A fourth test level, `none`. A bundle that chooses it plans and writes no new tests. The Test Plan
says why. The project's existing test suite still runs. Tests stay the default: nothing resolves to
`none` unless the Architect sets it. `none` is not for a refactoring.
Sources: [Phase 01](../phase-01-feature-analysis/phase.md#feature-description), log 10:30, 10:37.

## What already exists

The `tests` key has `light`, `standard` and `full`. At every level, every requirement needs a Proof
test. Seven text sites state this rule and two register checks enforce it. No Phase 05 step runs the
existing suite. The autonomous Phase 05 accept needs a passing planned test per scenario.
Source: [Phase 02](../phase-02-code-analysis/phase.md#outcome).

## Decisions and constraints

| ADR (all PENDING, binding) | Decision (proposed) |
|---|---|
| `2026-12-17.tests_level_none` | `none` is a fourth value of `tests`; defaults unchanged |
| `2026-12-17.none_lifts_not_forbids` | `none` lifts the Proof obligation; planned tests stay allowed |
| `2026-12-17.existing_suite_runs_at_none` | the existing suite still runs (Architect 01/3) |
| `2026-12-17.none_not_for_refactoring` | not for a refactoring (Architect 01/4) |
| `2026-12-17.autonomous_accept_on_evidence_at_none` | the autonomous accept relies on evidence (Architect 01/5) |
| `2026-12-17.config_version_5_value_lines` | template `version: 5`; the upgrade inserts the value's comment line |

Also: only the Architect sets `none` (DD-5); the reason is a `none` row (DD-9); the guardrail lock
is regenerated in full (DD-6). Source: [Phase 03](../phase-03-compliance-review/phase.md#adrs).

## How it will be built

Five phases: (1) the register, (2) the governing skill and configuration, (3) the phase skills and
code review, (4) README, ARCHITECTURE and the guardrail lock, (5) full validation. Source:
[Implementation Plan](./phase.md#implementation-plan).

## Requirements & acceptance scenarios

### Requirement R-1: The `tests` key accepts `none`
The configuration SHALL accept `none` as a value of `tests`, at the top level and per phase, and SHALL keep the defaults (`standard` for a new project file, `full` when absent, `full` for an invalid value).

#### Scenario: `none` is read as `none`
- WHEN the project file sets `tests: none`
- THEN the register states `**Test level:** none (project file, tests).`

#### Scenario: an invalid value is still `full`
- WHEN a file sets `tests: nonsense`
- THEN the effective level is `full`

### Requirement R-2: The session-start Tests question offers `none`
The session start SHALL offer `none` as a fourth option of the Tests question, and SHALL leave it out when the Work kind answer is `refactoring`.

#### Scenario: four options
- WHEN a new bundle starts with Work kind `feature`
- THEN the Tests question offers `none`, `light`, `standard` and `full`

#### Scenario: no `none` for a refactoring
- WHEN the Work kind answer is `refactoring`
- THEN `none` is not offered

### Requirement R-3: A Test Plan at `none` records why
At level `none` the Test Plan SHALL state `level none` in its first line, SHALL hold at least one `none` row with "none, because <reason>", SHALL name a check for each acceptance scenario, and SHALL NOT require a Proof row per requirement. A refactoring at `none` SHALL be a stop (autonomous) or a question to the Architect (gated).

#### Scenario: the plan's form
- WHEN Phase 04 writes a Test Plan at level `none`
- THEN the plan has the first line with `level none` and a `none` row with its reason

#### Scenario: a refactoring is refused
- WHEN the kind is `refactoring` and the level is `none`
- THEN Phase 04 stops (autonomous) or asks the Architect (gated)

### Requirement R-4: The register accepts a plan at `none`
At level `none` the register SHALL NOT report `[R-n | no proof]`, SHALL report `[plan | none for refactoring]` when the first line says `kind refactoring`, SHALL check every planned row by its class without a mutant check, and SHALL keep its behaviour at the other levels.

#### Scenario: a test-free plan passes
- WHEN the plan holds only a `none` row, the level is `none` and the kind is `feature`
- THEN `sync --final` exits 0

#### Scenario: a refactoring fails
- WHEN the same plan says `kind refactoring`
- THEN `sync --final` exits 1 with `[plan | none for refactoring]`

#### Scenario: a planned test is still checked
- WHEN at `none` a planned `proof-1` row has no `red-first | red` run
- THEN the register reports `not seen red first`, and never asks a mutant

#### Scenario: the other levels keep the rule
- WHEN the same test-free plan runs at `light`, `standard` or `full`
- THEN each requirement is reported `no proof`

### Requirement R-5: Phase 05 runs the existing suite at `none`
At level `none` Phase 05 SHALL run the project's existing suite with the command from the Phase 02 test conventions, SHALL require it to pass, and SHALL record it under `## Existing suite` — or record "no suite" with evidence.

#### Scenario: the suite is recorded
- WHEN Phase 05 runs at level `none`
- THEN `phase.md` holds `## Existing suite` with the command, the commit, the result and the evidence

### Requirement R-6: The autonomous accept at `none` rests on evidence
At level `none` the autonomous accept SHALL require, per acceptance scenario, a passing planned test or a cited check of its THEN, a clean build, and the existing-suite result.

#### Scenario: the accept cites evidence
- WHEN the delegate runs the Phase 05 gate test at level `none`
- THEN each scenario's gate row cites a test, or a command and its output, or a `file:line`

### Requirement R-7: Only the Architect sets `none`
The workflow SHALL keep setting or lowering a bundle to `none` with the Architect; the delegate SHALL NOT do it.

#### Scenario: the delegate cannot lower to `none`
- WHEN an autonomous phase meets a failing test
- THEN the delegate does not set the level to `none`; the rules in Invariant 12, "What stays with the Architect" item 5 and the configuration reference say so

### Requirement R-8: The template, the upgrade and the docs show `none`
The project template SHALL be `version: 5` with a `none` comment line; the upgrade to version 5 SHALL insert that line and change nothing else; `README.md` SHALL hold an identical copy of the template; README and ARCHITECTURE SHALL name `none`.

#### Scenario: an upgrade inserts one line
- WHEN a version-4 project file is upgraded
- THEN it gains the `#   none` line above `#   light` and `version: 5`, and nothing else changes

#### Scenario: the README copy is identical
- WHEN the template and the README block are compared
- THEN they are equal

### Requirement R-9: Phase 07 and code review at `none`
At level `none` a requirement without a Proof test SHALL NOT be a finding in Phase 07 or in `testing.missing-proof`; Phase 07 SHALL report a delivered change larger than its recorded reason.

#### Scenario: the reason is audited
- WHEN Phase 07 reviews a bundle at `none`
- THEN it reads the `none` row and reports a change larger than the reason

### Requirement R-10: The guardrail check passes
The guardrail lock SHALL be regenerated so that `scripts/check_guardrails.py` exits 0.

#### Scenario: the check passes
- WHEN `python3 scripts/check_guardrails.py` runs after the change
- THEN it prints `ok` and exits 0
