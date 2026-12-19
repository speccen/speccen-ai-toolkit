---
type: Specification
phase: "04 — Specification"
status: COMPLETE
description: Intent specification — one word per run (interactive, guided, supervised, autonomous), --mode, config version 6 with repairs, a migration that maps old values
---

# run modes — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md) · Full version: [specification.html](./specification.html) · Outcome: [reference.html](./reference.html)

---

> Reduced projection of `specification.html`. Source of truth: the phase files 01–04.

## What is being built

One word per run tells speccen how much the Architect is present. There are four modes:
`interactive` (the Architect answers and gives every go), `guided` (the Architect answers the Phase 01
interview, then Phase 02 starts with no stop), `supervised` (the delegate decides and stops on every open
material decision) and `autonomous` (the delegate decides and proposes, and stops only on hard stops). The
mode is chosen once per run, at session start or with `--mode`. Config version 6 removes `stops` and the
per-phase `mode`, and replaces `fixes` with a `repairs:` block. `factory` is reserved for issue #63.
Sources: [Phase 01](../phase-01-feature-analysis/phase.md#feature-description), [brief](../files/gh-61-run-modes.md).

## What already exists

Two keys, `mode` and `stops`, set the behaviour, at top level and per phase, with a `fixes` budget. Every phase
skill already has two branches: the Architect decides, or the delegate decides. `ask` and `proceed` differ only in
stop condition 1. Every upgrade so far only added keys, and the AI may not write bundle or local config files.
Bundle files carry no version. 49 files name the old words.
Source: [Phase 02](../phase-02-code-analysis/phase.md#outcome).

## Decisions and constraints

| ADR (all PENDING, binding) | Decision (proposed) |
|---|---|
| `2026-12-19.guided_exit_from_phase_01` | `guided` keeps the closing question; its "yes" and the gate test start Phase 02 |
| `2026-12-19.guided_phase_01_gate_test` | the delegated-mode gate test checks Phase 01 in `guided`; then a stop if it still fails |
| `2026-12-19.mode_parameter_at_bundle_creation` | `--mode` applies only when a bundle is created |
| `2026-12-19.repairs_retrospective_key_added_now` | `repairs.retrospective` is added now, for `factory` only |
| `2026-12-19.v6_upgrade_rewrites_project_file_only` | the upgrade rewrites the project file; other files are mapped when read |
| `2026-12-19.v5_bundle_files_mapped_with_kept_stops` | new bundle files carry `version: 6`; the project keeps `v5-stops` |
| `2026-12-19.per_phase_setup_dropped` | the per-phase setup "you own the specification and the accept" is dropped |
| `2026-12-19.invalid_repairs_values_count_lowest` | invalid `repairs` values count as 1, 1, 0 |
| `2026-12-19.delegated_reference_files_renamed` | `delegated-execution.md` and `references/delegated.md` |
| `2026-12-19.decisions_file_type_renamed` | `decisions.md` has `type: Decisions` |

Standing decisions kept: the gate budget's range 1–10, default 5, invalid 1 (now `repairs.gate`).
Source: [Phase 03](../phase-03-compliance-review/phase.md#adrs), [ADRs raised in Phase 04](./phase.md#adrs-raised).

## How it will be built

Six phases: (1) failing text tests, (2) the governing skill and its references, (3) the phase skills, (4) the
decisions file, (5) the start command and the documentation, (6) the guardrail lock and full validation.
Source: [Implementation Plan](./phase.md#implementation-plan).

## Requirements & acceptance scenarios

### Requirement R-1: The `mode` key takes four values
The configuration SHALL accept `interactive`, `guided`, `supervised` and `autonomous` as values of the top-level `mode`, with `interactive` as the default, and SHALL resolve every doubt to `interactive`.

#### Scenario: the four values are listed
- WHEN a reader opens the key reference and the governing key table
- THEN the `mode` rows list the four values, and the default is `interactive`

#### Scenario: an invalid value is `interactive`
- WHEN a file sets `mode: nonsense` (or `mode: factory`)
- THEN that level counts as `interactive`, and the fail-safe says so

### Requirement R-2: One mode per run
The configuration SHALL NOT have `stops`, `fixes`, or a per-phase `mode`, `stops` or `fixes`; the mode SHALL resolve from the top-level key only.

#### Scenario: the removed keys are gone
- WHEN a reader opens the key reference and the project template
- THEN no row and no template line names `stops`, `fixes` or a per-phase `mode`

### Requirement R-3: The mode is chosen at session start or with `--mode`
The Session Start Protocol SHALL offer the four modes, SHALL take `--mode <value>` from the start command at bundle creation, SHALL refuse `factory` and unknown values in one line, and SHALL ignore a different `--mode` on resume with one line.

#### Scenario: the Mode question
- WHEN a new bundle has no `--mode`
- THEN the Mode question lists the four modes, the project default first

#### Scenario: a refused value
- WHEN `--mode factory` is given
- THEN one line says so, and the Mode question is asked

#### Scenario: resume with another mode
- WHEN a bundle in `autonomous` resumes with `--mode guided`
- THEN one line says so, and the run stays `autonomous`

### Requirement R-4: `guided` leaves Phase 01 without a go signal
In `guided` the Phase 01 skill SHALL keep the closing question, SHALL run the gate test after its "yes", SHALL start Phase 02 when the gate test passes, and SHALL stop for the Architect when the gate test still fails after `repairs.gate`.

#### Scenario: the gate test passes
- WHEN the Architect answers "yes" and the gate test passes
- THEN Phase 02 starts with no go signal

#### Scenario: the gate test keeps failing
- WHEN the gate test still fails after `repairs.gate` repairs
- THEN the run stops and asks the Architect

### Requirement R-5: Stop condition 1 follows the mode
Stop condition 1 SHALL be a stop in `supervised` and SHALL be a recorded proposal in `autonomous`; hard stops SHALL stay stops in both.

#### Scenario: an open material decision
- WHEN the basis leaves a material decision open
- THEN `supervised` stops, and `autonomous` records its proposal as `MATERIAL — unconfirmed (taken under autonomous)`

### Requirement R-6: The `repairs:` block
The configuration SHALL have a top-level `repairs:` block with `gate` (1–10, default 5), `tests` (1–5, default 2) and `retrospective` (0–5, default 2, `factory` only); an invalid value SHALL count as 1, 1 and 0; the Phase 03 iteration cap SHALL stay two.

#### Scenario: the budgets are read
- WHEN a gate test fails, or a planned test stays red
- THEN the budget comes from `repairs.gate` or `repairs.tests`

#### Scenario: an invalid budget
- WHEN `repairs.tests: many` is set
- THEN it counts as 1

### Requirement R-7: The version-6 upgrade rewrites the project file
Step 0 SHALL upgrade a version-5 project file to version 6 by mapping effective values, SHALL keep the old top-level `stops` as `v5-stops`, SHALL report each removed per-phase value in one line, and SHALL set `version: 6`.

#### Scenario: `stops` missing everywhere
- WHEN a version-5 project file has `mode: autonomous` and no `stops`
- THEN version 6 has `mode: supervised` and `v5-stops: ask`

#### Scenario: `proceed`
- WHEN a version-5 project file has `mode: autonomous` and `stops: proceed`
- THEN version 6 has `mode: autonomous` and `v5-stops: proceed`

### Requirement R-8: Older bundle and local files are mapped when read
A bundle or local file without `version: 6` SHALL be mapped when read, with its own `stops`, else the project's `v5-stops`, else `ask`; it SHALL NOT be rewritten; new bundle files SHALL carry `version: 6`.

#### Scenario: an older bundle resumes
- WHEN a bundle file without `version` says `mode: autonomous`, and the project has `v5-stops: proceed`
- THEN the run is `autonomous`, one line names the mapping, and the file is unchanged

### Requirement R-9: The new words replace `gated`
Every place that names the mode value `gated` SHALL name `interactive`; text that describes a skill's own fixed gates SHALL keep its words; the plugin keywords SHALL name the new modes.

#### Scenario: no mode value `gated` is left
- WHEN the skills, commands, agents, README, ARCHITECTURE and plugin files are scanned for `` `gated` ``
- THEN the only hits are in the version-6 mapping text

### Requirement R-10: Delegated-mode references are renamed
The delegated-mode references SHALL be `delegated-execution.md` and `references/delegated.md`, every link SHALL resolve, and the guardrail check SHALL pass.

#### Scenario: the renamed files
- WHEN the guardrail check runs
- THEN it prints `ok`, and no `autonomous-execution.md` or `references/autonomous.md` exists

### Requirement R-11: The decisions file is `decisions.md`
The bundle decision record SHALL be `decisions.md` with `type: Decisions`; a bundle created before version 6 SHALL keep `delegated-decisions.md`, read when `decisions.md` is absent.

#### Scenario: an older bundle
- WHEN a bundle has `delegated-decisions.md` and no `decisions.md`
- THEN the skills read `delegated-decisions.md`

### Requirement R-12: The README stays a true copy
The README config block SHALL equal the configuration template, and the README examples SHALL use no `stops` and no per-phase `mode`.

#### Scenario: the copy
- WHEN the README block and the template block are compared
- THEN they are equal
