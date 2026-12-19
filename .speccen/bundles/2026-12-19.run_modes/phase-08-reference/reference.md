---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Reference for the run-modes machinery — C4 descent, config and migration, decisions and why, testing and guardrails
---

<a id="phase-top"></a>
# run modes — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

This file is the reduced view of [reference.html](./reference.html). The HTML is the full, authoritative reference, with the diagrams drawn. This file holds the headings, prose, tables and links.

**Run modes: one word per run**

speccen now takes one mode per run: `interactive`, `guided`, `supervised` or `autonomous`. The mode replaces the old pair `mode` and `stops`. This page shows where the mode lives, how a run uses it, how old config files map to it, and why each choice was made. Read down to go deeper. Stop at any level.

This page shows what was built. The specification shows [what we set out to build](../phase-04-specification/specification.html).

- **13/13** planned tests green (level light)
- **53** tests in tests/sdd-implementation
- **ok** guardrail check
- **247 → 256** locked guardrail sentences
- **8e6a7ca … fa4af5e** implementation commits (close-out 3ad6d9a, review round 60aa616)
- **1** deviation, APPROVED (Deviation 1)
- **0** baselines changed in other suites

## Scope

This reference covers the mode machinery. That is the governing skill, its references, the Mode behaviour of the six phase skills, the interview skill and the start command. README and ARCHITECTURE appear only as restated copies.

speccen has no business service contracts. It is a set of skills. The interface is the start command, the config keys and the skill sections an agent follows.

## L1 Context

The Architect, or a bot, starts a run with the start command. The speccen skills read the config files and write the bundle. The mode in the config files tells the skills how much the Architect is present.

> **Diagram — L1 context.** The Architect and a bot or terminal use the speccen skills. The skills read the config files and write the bundle. The start parameter --mode, the config files and the decision records changed. *(The drawing is in [reference.html](./reference.html).)*

**L1** — The Architect and a bot or terminal use the speccen skills. The accent items changed: the `--mode` parameter, the config files and the bundle records.

The four modes, from most to least presence of the Architect:

| Mode | Who answers interviews | How Phase 01 ends | From Phase 02 on | Open material decision | Before |
|---|---|---|---|---|---|
| `interactive` | the Architect | the Architect gives the go | the Architect gives every go | the Architect decides | `gated` |
| `guided` | the Architect | the Architect says "yes"; the gate test passes; Phase 02 starts | as `interactive` | the Architect decides | new |
| `supervised` | the delegate | the gate test | the gate test at every phase | stop (condition 1) | `autonomous` + `ask` |
| `autonomous` | the delegate | the gate test | the gate test at every phase | the delegate takes its own proposal and records it for review | `autonomous` + `proceed` |

## L2 Containers

The mode machinery touches the parts below. The start command passes `--mode` to the governing skill. The governing skill resolves the mode and drives the phase skills. The guardrail lock and the tests check the skill text.

> **Diagram — L2 containers.** The start command passes --mode to the governing skill. The governing skill resolves the mode from the config files and drives the six phase skills and the interview skill. The guardrail lock and the tests check the skill text. Restated copies and other skills changed in wording only. *(The drawing is in [reference.html](./reference.html).)*

**L2** — Accent boxes changed. Dashed boxes changed in wording only or restate other files.

| Container | Change |
|---|---|
| Governing skill and references | Configuration, Files written before version 6, Session Start Steps 0, 1 and 3, Phase Transition examples, Gate Enforcement, Delegated Execution, Invariants 1, 3, 11, 12 and 15. `autonomous-execution.md` becomes `delegated-execution.md`. `configuration.md` and `config-upgrade.md` hold the version-6 keys, templates and upgrade. |
| Six phase skills | Each Mode behaviour section names `interactive` and `guided` in one branch and the delegated modes in the other. Each `references/autonomous.md` becomes `references/delegated.md`. Feature analysis gains the `guided` exit. |
| Interview skill | The Architect answers in `interactive` and `guided`. The delegate answers in a delegated mode. Stop rounds apply to `supervised`; `autonomous` records a proposal instead. |
| Start command | `argument-hint` and body pass `--mode` through to the governing skill. |
| Config files | Version 6: one top-level `mode`, a `repairs` block, `v5-stops` in the project file. No per-phase `mode`, `stops` or `fixes`. |
| Guardrail script and lock | The script is unchanged. The lock holds 256 sentences, up from 247. |
| Tests | 13 new text tests in `test_run_modes.py`. `test_skill_text.py` pins the new wording. |
| Other skills, README, ARCHITECTURE, plugin keywords | Mode words and the `decisions.md` name only. README and ARCHITECTURE restate the config template and the modes. |

## Interface: contracts and component API

**Service Contracts: none.** speccen is a set of skills. It has no DI registrations, no controllers and no business service. This reference does not invent one.

**Component API.** The interface that other parts use is the start command, the config keys and the skill sections an agent follows. Skills consume it. External callers do not.

| Part of the interface | Form | What it does |
|---|---|---|
| Start command | `/speccen:start [--mode interactive\|guided\|supervised\|autonomous] ['<feature-name>']` | Both parts are optional. The workflow asks for what is missing. `--mode` answers the Mode question at bundle creation. A different `--mode` on resume is ignored. |
| Config keys | `mode`, `repairs.gate`, `repairs.tests`, `repairs.retrospective`, `v5-stops`, `version` | Described in the Config and migration section. |
| Skill sections an agent follows | Session Start, Configuration, Gate Enforcement, Delegated Execution; each phase skill's Mode behaviour; the interview skill's Stop rounds | The agent reads these sections to learn what the mode lets it decide, when it stops and who answers. |

## L3 Components

These components of the governing skill and its references carry the change. The accent arrows show the path of one run: Step 0, Step 1, Configuration resolution, then the gates.

> **Diagram — L3 components.** Step 0 upgrades an old project file through config-upgrade. Step 1 asks the Mode question. Configuration resolution reads mode and repairs. Gate Enforcement and Delegated Execution use the mode. The Phase 01 guided exit uses the delegated gate test. The Phase Transition Protocol is unchanged. *(The drawing is in [reference.html](./reference.html).)*

**L3** — The accent boxes changed. The Phase Transition Protocol keeps its steps; only its examples name the mode.

| Component | Rule it holds | Where |
|---|---|---|
| Step 0 | If the project file is not at version `6`, read `config-upgrade.md`, upgrade the file and report each rewrite in one line. | governing `SKILL.md` → Session Start |
| Step 1: Mode question | Four options. `--mode <value>` answers the question when a bundle is created. `factory` or an unknown value gets a one-line refusal, then the question. The answer goes to the bundle file, never to a local file. | Session Start, Step 1 |
| Step 3: resume | A `--mode` equal to the bundle mode is accepted. A different one is reported in one line and ignored. Only the Architect changes the mode, in the config file. | Session Start, Step 3 |
| Configuration resolution | `mode` and `repairs` resolve from the top-level key only: bundle local, bundle, project local, project, default. Every doubt resolves to `interactive`. | `SKILL.md` → Configuration, Effective settings |
| Files written before version 6 | A bundle or local file without `version: 6` is mapped when read and never rewritten. One line per session names each mapping. | `SKILL.md` → Configuration |
| Gate Enforcement | The absolute gates apply when the mode is `interactive` or `guided`. The Phase 01 row names the `guided` exit. | `SKILL.md` → Gate Enforcement |
| Delegated Execution | Stop condition 1 applies unless the mode is `autonomous`. The gate test repairs up to `repairs.gate` times. A rejected implementation is retried up to `repairs.tests` times. The Phase 03 loop stays at two iterations. Records go to `decisions.md`. | `delegated-execution.md` |
| Phase 01 guided exit | Keep the closing question. After "yes", run the gate test in place of Steps 5 and 6. Write it under `## Delegate gate check`. Start Phase 02 with no go signal. | `sdd-feature-analysis/SKILL.md` → Mode behaviour |
| config-upgrade v6 | Rewrite the project file once. Keep the old `stops` as `v5-stops`. Remove `stops`, `fixes` and every per-phase `mode`, `stops` and `fixes`. | `config-upgrade.md` → Upgrading to version 6 |

### The two branches

Every phase skill already had two branches before this change. In one branch the Architect decides. In the other the delegate decides. The four modes use these two branches. The mode adds no third branch.

> **Diagram — Argument: four modes on two existing branches.** Every phase skill already had two branches: the Architect decides, or the delegate decides. The four modes map onto them. interactive and guided take the Architect branch. supervised and autonomous take the delegate branch. guided differs only in how Phase 01 is left. supervised and autonomous differ only in stop condition 1. *(The drawing is in [reference.html](./reference.html).)*

Argument diagram. `guided` differs from `interactive` only in how Phase 01 is left. `supervised` and `autonomous` differ only in stop condition 1.

> **Why this matters.** The change is small where the behaviour lives. It is large only in vocabulary (49 files), in config and in the migration.

## L4 Runtime

### A guided run leaves Phase 01

The Architect starts a run with `--mode guided`. The Architect answers the interview. The closing question stays. After "yes" the agent runs the gate test. Phase 02 starts with no go signal.

> **Diagram — L4 a guided run leaves Phase 01.** In a guided run the Architect answers the Phase 01 interview and says yes to the closing question. The agent runs the Phase 01 gate test, writes the result to summary.md, and starts Phase 02 with no go signal. A failed gate test is repaired up to repairs.gate times, then the run stops and asks. *(The drawing is in [reference.html](./reference.html).)*

**L4** — Solid arrows are calls. Dashed arrows are returns. Accent arrows are new in this feature.

### An autonomous run meets an open decision and a hard stop

In `autonomous` the delegate does not stop on an open material decision. It records its proposal as `MATERIAL — unconfirmed`. A hard stop still halts the run. The same run in `supervised` stops at the first step marked in accent.

> **Diagram — L4 an autonomous run meets an open decision and a hard stop.** In an autonomous run the delegate finds an open material decision. Stop condition 1 does not halt the run. The delegate records its proposal as MATERIAL unconfirmed and carries on. Later a new dependency is a hard stop. The run stops, puts a stop round to the Architect, and logs the answers as basis. *(The drawing is in [reference.html](./reference.html).)*

**L4** — Accent steps are the only difference between `supervised` and `autonomous`. The hard stop is the same in both.

## Config and migration

### Keys at version 6

| Key | Values | Default | Meaning |
|---|---|---|---|
| `version` | a whole number | `6` now | The template version. The project file always has it. A bundle file has it from version 6. A bundle or local file without it was written earlier. |
| `mode` | `interactive` · `guided` · `supervised` · `autonomous` | `interactive` | One mode per run. Top level only. |
| `repairs.gate` | `1` – `10` | `5` | Repair attempts on a failing gate test. Applies to delegated modes and to the Phase 01 gate test of `guided`. |
| `repairs.tests` | `1` – `5` | `2` | Reverts and retries of a rejected implementation. Applies to delegated modes. |
| `repairs.retrospective` | `0` – `5` | `2` | For `factory` only. No mode reads it yet. |
| `v5-stops` | `ask` · `proceed` | `ask` when missing | Project file only. Written by the version-6 upgrade. Read only to map a bundle or local file written before version 6. |

`mode` and `repairs` exist at top level only. `tests` and `lock` keep their top-level and per-phase forms. A per-phase `mode`, `stops` or `fixes` is ignored and mentioned once.

### Templates

The project file `.speccen/speccen-config.yaml` holds the team defaults. This is its mode and repairs part:

```yaml
version: 6
mode: interactive
repairs:
  gate: 5          # 1–10
  tests: 2         # 1–5
  retrospective: 2 # 0–5 — factory only; no mode reads it yet
tests: standard
lock: false
```

The bundle file is written once, at bundle creation:

```yaml
version: 6      # the template version this file was written under
mode: interactive   # chosen at session start (or --mode) — kept for the whole run
tests: standard
```

### The upgrade from version 5

Version 6 is the one upgrade that changes values. It changes them in the project file only. The upgrade maps the effective value, not the word.

| Version 5 (effective) | Version 6 |
|---|---|
| `mode: gated` (any `stops`) | `mode: interactive` |
| `mode: autonomous` with `stops: ask`, or `stops` missing everywhere | `mode: supervised` |
| `mode: autonomous` with `stops: proceed` | `mode: autonomous` |
| `fixes: n` (or none) | `repairs.gate: n` (or `5`); `repairs.tests: 2`; `repairs.retrospective: 2` |

The upgrade also keeps the old top-level `stops` as `v5-stops` (`ask` when it was missing). It removes `stops`, `fixes` and every per-phase `mode`, `stops` and `fixes`. For each removed per-phase value that differed from `inherit`, one line names the phase and the value. Step 0 reports every rewrite in one line. The upgrade is committed with the next phase-transition commit.

### Files written before version 6

The agent maps a bundle or local file without `version: 6` when it reads the file. It never rewrites the file. It says once per session which file it mapped to what.

- `mode: gated` is `interactive`.
- `mode: autonomous` is `supervised` when the effective `stops` is `ask`, and `autonomous` when it is `proceed`.
- The effective `stops` is the file's own `stops`, else the project file's `v5-stops`, else `ask`.
- `fixes: n` is `repairs.gate: n`.
- Per-phase `mode`, `stops` and `fixes` are ignored.

> **Diagram — Argument: why v5-stops is kept.** A version-5 bundle file usually had no stops key, because its effective stops came from the project file. If the upgrade dropped stops, the effective value of an old bundle becomes unknown. Keeping stops as v5-stops in the project file lets a reader map the old bundle to the mode it ran under. *(The drawing is in [reference.html](./reference.html).)*

Argument diagram. The old bundle file has no `stops`. Its effective value came from the project file. The upgrade keeps that value.

### Fail-safe values

Every doubt resolves to `interactive` or to fewer automatic repairs. The agent says so in one line.

| Value found | Counts as | Reason |
|---|---|---|
| `mode` present but invalid | `interactive` at that level | It is never skipped for a more permissive level below it. |
| `repairs.gate` not a whole number from 1 to 10 | `1` | Same as `fixes` before. |
| `repairs.tests` not a whole number from 1 to 5 | `1` | A doubt means fewer automatic repairs. |
| `repairs.retrospective` not a whole number from 0 to 5 | `0` | The lowest value of its range. |
| A `repairs` key that is missing | its default: `5`, `2`, `2` | A missing key is not a doubt. |
| A file that cannot be read as the YAML subset | the whole bundle runs `interactive` | Until the file is fixed. |
| `factory` in a file or in `--mode` | an invalid value | The word is reserved for a later version. It is never offered. |

## Decisions and why

The review round of 2026-12-19 decided all 10 ADRs as the delegate proposed them. It adopted all 16 delegated decisions. The statuses below are the statuses recorded in the bundle. "Review question" is the number of the question in the review round (log.md, 10:53).

### The 10 ADRs

| ADR | Question | Decision as recorded | Reach | Delegated decision | Review question | Status |
|---|---|---|---|---|---|---|
| [guided_exit_from_phase_01](../adrs/2026-12-19.guided_exit_from_phase_01.md) | In `guided`, how is Phase 01 left? | Keep the closing question. Its "yes" and the passed gate test start Phase 02, with no separate go signal. | B-1 | [DD-1](../delegated-decisions.md#dd-1) | 06/1 | DECIDED |
| [guided_phase_01_gate_test](../adrs/2026-12-19.guided_phase_01_gate_test.md) | What checks Phase 01 in `guided`? | The Phase 01 gate test as in a delegated mode, under `## Delegate gate check`. Repair within `repairs.gate`, then stop for the Architect. | B-1 | [DD-2](../delegated-decisions.md#dd-2) | 06/2 | DECIDED |
| [mode_parameter_at_bundle_creation](../adrs/2026-12-19.mode_parameter_at_bundle_creation.md) | When does `--mode` apply? | Only at bundle creation. On resume a different `--mode` is reported in one line and ignored. | B-1 | [DD-3](../delegated-decisions.md#dd-3) | 06/3 | DECIDED |
| [repairs_retrospective_key_added_now](../adrs/2026-12-19.repairs_retrospective_key_added_now.md) | When does `repairs.retrospective` appear? | Now, in the `repairs:` block, documented as `factory`-only and unused until #63. | B-1 | [DD-4](../delegated-decisions.md#dd-4) | 06/4 | DECIDED |
| [v6_upgrade_rewrites_project_file_only](../adrs/2026-12-19.v6_upgrade_rewrites_project_file_only.md) | Which config files does the version-6 upgrade rewrite? | Step 0 rewrites the project file. Bundle and local files are mapped when read and never rewritten. Each mapping is reported once per session. | B-1 | [DD-5](../delegated-decisions.md#dd-5) | 06/5 | DECIDED |
| [v5_bundle_files_mapped_with_kept_stops](../adrs/2026-12-19.v5_bundle_files_mapped_with_kept_stops.md) | How is a v5 bundle config file told apart and mapped? | New bundle files carry `version: 6`. An unversioned file is mapped with the table, using the project's old `stops` kept as `v5-stops`. | B-1 | [DD-6](../delegated-decisions.md#dd-6) | 06/6 | DECIDED |
| [per_phase_setup_dropped](../adrs/2026-12-19.per_phase_setup_dropped.md) | Is the setup "you own the specification and the accept" dropped? | Yes. The README drops it. No replacement mechanism. | B-5 | [DD-8](../delegated-decisions.md#dd-8) | 06/7 | DECIDED |
| [invalid_repairs_values_count_lowest](../adrs/2026-12-19.invalid_repairs_values_count_lowest.md) | How does an invalid `repairs` value count? | As the lowest of its range: `gate` 1, `tests` 1, `retrospective` 0. Defaults 5, 2, 2. | B-1 | [DD-10](../delegated-decisions.md#dd-10) | 06/8 | DECIDED |
| [delegated_reference_files_renamed](../adrs/2026-12-19.delegated_reference_files_renamed.md) | Are the delegated-mode references renamed? | Yes. `delegated-execution.md` and `references/delegated.md`. Links, the lock and the test constants follow. | B-1 | [DD-11](../delegated-decisions.md#dd-11) | 06/9 | DECIDED |
| [decisions_file_type_renamed](../adrs/2026-12-19.decisions_file_type_renamed.md) | What is the type of the decision record? | `type: Decisions`. An older bundle's `DelegatedDecisions` file is read as is. | B-1 | [DD-12](../delegated-decisions.md#dd-12) | 06/10 | DECIDED |

### The 16 delegated decisions

DD-1 and DD-6 were taken as `MATERIAL — unconfirmed`. The review round adopted both.

| DD | Decision | Materiality as recorded | Reach | Review question | Status |
|---|---|---|---|---|---|
| [DD-1](../delegated-decisions.md#dd-1) | In `guided`, the closing "yes" and the passed gate test start Phase 02 | MATERIAL — unconfirmed (taken under `stops: proceed`) | binding (B-1) | 06/1 | ADOPTED |
| [DD-2](../delegated-decisions.md#dd-2) | In `guided`, the AI runs the Phase 01 gate test | not material | binding (B-1) | 06/2 | ADOPTED |
| [DD-3](../delegated-decisions.md#dd-3) | `--mode` applies only at bundle creation | material, determined by the basis | binding (B-1) | 06/3 | ADOPTED |
| [DD-4](../delegated-decisions.md#dd-4) | `repairs.retrospective` is added now, `factory`-only | not material | binding (B-1) | 06/4 | ADOPTED |
| [DD-5](../delegated-decisions.md#dd-5) | The v6 upgrade rewrites the project file; bundle and local files are mapped when read | material, determined by the basis | binding (B-1) | 06/5 | ADOPTED |
| [DD-6](../delegated-decisions.md#dd-6) | Bundle files carry `version: 6`; v5 bundle files are mapped with the project's kept `v5-stops` | MATERIAL — unconfirmed (taken under `stops: proceed`) | binding (B-1) | 06/6 | ADOPTED |
| [DD-7](../delegated-decisions.md#dd-7) | The rename covers mode values only; descriptive "gated workflow" text stays | not material | local | 06/11 | ADOPTED |
| [DD-8](../delegated-decisions.md#dd-8) | The per-phase setup "you own the specification and the accept" is dropped | material, determined by the basis | binding (B-5) | 06/7 | ADOPTED |
| [DD-9](../delegated-decisions.md#dd-9) | `repairs.tests` replaces the retry count only; the Phase 03 cap stays two | not material | local | 06/12 | ADOPTED |
| [DD-10](../delegated-decisions.md#dd-10) | Invalid `repairs` values count as the lowest: gate 1, tests 1, retrospective 0 | not material | binding (B-1) | 06/8 | ADOPTED |
| [DD-11](../delegated-decisions.md#dd-11) | Delegated-mode references are renamed: `delegated-execution.md`, `references/delegated.md` | not material | binding (B-1) | 06/9 | ADOPTED |
| [DD-12](../delegated-decisions.md#dd-12) | The decisions file's type becomes `Decisions` | not material | binding (B-1) | 06/10 | ADOPTED |
| [DD-13](../delegated-decisions.md#dd-13) | New text tests go in `tests/sdd-implementation/test_run_modes.py` | not material | local | 06/13 | ADOPTED |
| [DD-14](../delegated-decisions.md#dd-14) | Earlier Proof tests that pin the old wording follow the new wording | not material | local | 06/14 | ADOPTED |
| [DD-15](../delegated-decisions.md#dd-15) | No CI workflow for `tests/sdd-implementation` in this bundle | not material | local | 06/15 | ADOPTED |
| [DD-16](../delegated-decisions.md#dd-16) | Deviation 1: Step 0's upgrade example keeps the old keys | not material | local | 06/16 | ADOPTED |

### Rejected alternatives

**Per-phase overrides dropped** ([DD-8](../delegated-decisions.md#dd-8), ADR per_phase_setup_dropped).

| Alternative | Verdict | Why it was not taken |
|---|---|---|
| Keep a per-phase `mode` next to the top-level mode | rejected | The Architect wrote: "we do no longer need per phase mode overrides, I think" (log.md, design conversation). The brief asks for one mode per run. |
| Keep a per-phase `gate:` key for Phases 04 and 05 only | rejected | Per-phase `mode` is removed, so the setup has no equivalent. No narrower mechanism is added (DD-8). |
| Add a mode for "own the specification and the accept" | rejected | The same reason (DD-8). |
| **Drop per-phase mode, accept the loss** | DECIDED | The README drops the setup. The "Fully autonomous" example becomes `mode: autonomous` with `prototypes: 2`. A user can no longer own only Phases 04 and 05 in a delegated run (reach B-5). |

**The version-6 upgrade rewrites the project file only** ([DD-5](../delegated-decisions.md#dd-5)).

| Alternative | Verdict | Why it was not taken |
|---|---|---|
| Rewrite bundle and local files at resume | rejected | It breaks the ownership rule. After creation the bundle file changes only by the Architect's hand, and a local file only when the Architect asks. |
| **Rewrite the project file only; map the others when read** | DECIDED | The project file already has a writer at Step 0. The add-only upgrade rule gets one named exception. |

**Why `v5-stops` is kept** ([DD-6](../delegated-decisions.md#dd-6)). The argument diagram in the config section shows the point.

| Alternative | Verdict | Why it was not taken |
|---|---|---|
| Treat every unversioned `mode: autonomous` as `supervised` | rejected | It changes the behaviour of bundles that ran with `proceed`. The brief records that 12 of the 13 bundles in this repository ran `autonomous` with `proceed`. |
| Ask at resume | rejected | The choice is not possible for bots in #63 (DD-6). |
| **Keep the old project `stops` as `v5-stops`** | DECIDED | It gives the mapping the value that the old file took from the project. It adds one key to the project file. |

**The guided closing question** ([DD-1](../delegated-decisions.md#dd-1), [DD-2](../delegated-decisions.md#dd-2)).

| Alternative | Verdict | Why it was not taken |
|---|---|---|
| Drop the closing question in `guided` | rejected | The Architect is present in `guided`, and the Architect asked that Phase 01 hold an interview round to clarify the task (log.md). The recorded basis supports both readings, so the choice went to the review round. |
| A lighter check than the delegated gate test | rejected | The brief decides that the gate test replaces the go signal. The heading and the repair budget follow existing rules (DD-2). |
| No check: the closing "yes" alone | rejected | The brief decides that the gate test replaces the go signal (DD-2). |
| **Keep the question; "yes" plus the gate test start Phase 02** | DECIDED | No separate go signal. A failed test is repaired, then the run stops and asks the Architect, who is present. |

**Invalid `repairs` values** ([DD-10](../delegated-decisions.md#dd-10), [DD-4](../delegated-decisions.md#dd-4)).

| Alternative | Verdict | Why it was not taken |
|---|---|---|
| An invalid `repairs` value counts as the default | rejected | A doubt would give more automatic repairs than the lowest value gives. The fail-safe direction is fewer. |
| **An invalid value counts as the lowest of its range** | DECIDED | A doubt means fewer automatic repairs, never more (DD-10). It follows the standing fix-budget decision, where an invalid value counts as 1. |
| Add `repairs.retrospective` only in #63 | rejected | It would need a version-7 config upgrade (DD-4). |

### Verdict on each notable change

A change is *required* when the Architect's words or the brief ask for it. It is *required for correctness* when the design breaks without it. It is a *placement choice* when it could have lived elsewhere.

| Change | Verdict | Honest reason |
|---|---|---|
| One top-level `mode`; per-phase `mode`, `stops`, `fixes` removed | required | The Architect asked for it. It has a cost: the per-phase setup is gone (DD-8). |
| `guided` leaves Phase 01 by its gate test | required | The Architect asked for it. The mechanism (keep the closing question) is a choice. DD-1 was taken as MATERIAL — unconfirmed and is now adopted. |
| `--mode` only at bundle creation | required for correctness | One mode per run. A switch on resume would break that. |
| Version-6 upgrade rewrites the project file only | required for correctness | Bundle and local files are not the AI's to rewrite. |
| Map old files when read, with `v5-stops` | required for correctness | Without it a v5 bundle changes behaviour. The mechanism is a choice; DD-6 was MATERIAL — unconfirmed and is now adopted. |
| `repairs.retrospective` now | placement choice | It could wait for #63. The price would be a version-7 upgrade. |
| `delegated-execution.md` and `references/delegated.md` | placement choice | A file named for one mode governs three. The behaviour does not change. |
| `decisions.md`, `type: Decisions` | placement choice | A record type. The old name is still read in an older bundle. |
| Rename of mode values only; "gated workflow" text stays | placement choice | It limits the diff to the mode meaning. |
| `repairs.tests` replaces the retry count; Phase 03 cap stays two | required | The cap keeps its value as its own sentence (DD-9). |
| Update `test_skill_text.py` wording | required for correctness | The old pinned sentences would fail. Each assertion keeps what it asserts (DD-14). |

## Testing and guardrails

The test level is `light`. Every test was seen red first. No mutant check is required at this level. The test register lists no open divergence.

### The 13 planned tests

The Test Plan is in [Phase 04](../phase-04-specification/phase.md#test-plan). The register is [test-register.md](../test-register.md). Each test carries the marker `2026-12-19.run_modes/T-<n>`. All are Proof tests of class proof-1 in `tests/sdd-implementation/test_run_modes.py`.

| Test | What it proves | Traces to | Type | Red first | Green | Line |
|---|---|---|---|---|---|---|
| T-1 | The `mode` rows list the four values; the default is `interactive`; the fail-safe reads "every doubt resolves to `interactive`" | R-1 | text | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:57` |
| T-2 | No `stops`, `fixes` or per-phase `mode` row or template line; `mode` resolves from the top level only | R-2 | text | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:69` |
| T-3 | The Mode question has four options; `--mode` answers it; `factory` and unknown values are refused; a different `--mode` on resume is ignored | R-3 | text | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:86` |
| T-4 | The start command's `argument-hint` and body pass `--mode` | R-3 | text | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:100` |
| T-5 | The `guided` paragraph and the Gate Enforcement row | R-4 | text | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:111` |
| T-6 | Stop condition 1 follows the mode; the Materiality row reads `MATERIAL — unconfirmed` (taken under `autonomous`) | R-5 | text | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:124` |
| T-7 | The `repairs` rows, ranges, defaults and invalid-value counts; condition 6; the Phase 03 cap | R-6 | text | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:137` |
| T-8 | The version-6 upgrade: mapping, `v5-stops`, the add-only exception, the Step 0 version | R-7 | text | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:160` |
| T-9 | Unversioned files are mapped when read, never rewritten; the bundle template holds `version: 6` | R-8 | text | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:179` |
| T-10 | Exhaustive scan: no `gated` mode value left outside the migration text | R-9 | text | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:199` |
| T-11 | Integration: the renamed references exist, the old ones are gone, the guardrail check prints `ok` | R-10 | integration | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:219` |
| T-12 | `decisions.md`, `type: Decisions`, the older-bundle fallback, the `INTENT.md` row | R-11 | text | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:232` |
| T-13 | The README config block equals the configuration template; the per-phase setup is gone | R-12 | text | red (8e6a7ca) | pass (fa4af5e) | `test_run_modes.py:252` |

The red run (8e6a7ca) failed each test on an assertion. T-6, T-7 and T-12 first failed for a wrong reason. A missing file raised an error, and one test had a bug in its fenced-block lookup. The tests were rewritten before the red commit.

### Pinned wording in test_skill_text.py

[DD-14](../delegated-decisions.md#dd-14) (ADOPTED): the path constants and the pinned sentences in `test_skill_text.py` follow the new names and words. Each assertion keeps what it asserts. No assertion was removed or loosened.

### The guardrail lock

The guardrail script locks every rule sentence of the governing skill and its references. The lock changed only by `--update`, after a review of every removed sentence. The count went from 247 to 256. No CORE rule moved to a reference.

| Of the 34 removed sentences | Count | What happened |
|---|---|---|
| Reworded to the new mode words or `repairs` | 29 | Same rule, new words. |
| Removed with the per-phase, `stops` and `fixes` rows | 4 | The rows no longer exist. |
| Deliberate rule change | 1 | "The upgrade never changes an effective setting." became "Only the version-6 upgrade rewrites values, and it keeps the run's behaviour; every other upgrade only adds keys." |

### What the tests do not cover

- That an agent follows the new text at run time. The tests prove the text, not a host that follows it.
- A real version-5 to version-6 rewrite. An agent performs it from text, so no test runs it on a real file.
- The `guided` exit end to end.
- **CI gap** ([DD-15](../delegated-decisions.md#dd-15), ADOPTED). `tests/sdd-implementation` is not in CI. The guardrail check is. The suite runs locally.

### Lessons from the build

- A bulk path rename with `sed` also rewrites a test's negative assertion. Exclude the tests of the rename from the bulk edit, or review their diff.
- A gate-check claim must not depend on a shell glob that can match nothing. Use `find` or list each path.

## Deviation

| Item | Record |
|---|---|
| Planned | The leftover scan finds `stops: …` and `fixes:` only in the version-6 upgrade text of `config-upgrade.md`. |
| Actual | Step 0 of the governing skill also names `stops: proceed` and `fixes: 5` in its example of the upgrade line. |
| Reason | Step 0 is where the upgrade is announced. The example is migration text. |
| Impact | None on the plan. The purpose of the scan holds: no live old setting. |
| Decision | APPROVED under delegation. Reach: local. [DD-16](../delegated-decisions.md#dd-16) (ADOPTED). |

## Known limits and next steps

- A user can no longer own only the specification and the accept in a delegated run (ADR per_phase_setup_dropped, reach B-5).
- `factory` is reserved. It is never offered. A file or `--mode` that names it counts as an invalid value.
- `repairs.retrospective` exists, and no mode reads it until #63.
- The brief is part 1 of 3. Issues #62 and #63 follow.
- The test gaps are in the Testing section.

## Sources

| Topic | Source |
|---|---|
| Modes, Configuration, Session Start, gates | `skills/sdd/sdd-governing-workflow/SKILL.md` |
| Keys, modes, templates | `skills/sdd/sdd-governing-workflow/references/configuration.md` |
| Version-6 upgrade | `skills/sdd/sdd-governing-workflow/references/config-upgrade.md` |
| Delegate, gate test, stop conditions, record | `skills/sdd/sdd-governing-workflow/references/delegated-execution.md` |
| Phase 01 guided exit | `skills/sdd/sdd-feature-analysis/SKILL.md` → Mode behaviour |
| Who answers, stop rounds | `skills/sdd/sdd-interview/SKILL.md` |
| Start parameter | `commands/start.md` |
| Tests | `tests/sdd-implementation/test_run_modes.py`, `tests/sdd-implementation/test_skill_text.py` |
| Guardrails | `scripts/check_guardrails.py`, `scripts/guardrails.lock` |
| Bundle | [Phase 01](../phase-01-feature-analysis/phase.md) · [Phase 02](../phase-02-code-analysis/phase.md) · [Phase 03](../phase-03-compliance-review/phase.md) · [Phase 04](../phase-04-specification/phase.md) · [Phase 05](../phase-05-implementation/phase.md) · [Phase 06](../phase-06-close-out/phase.md) · [delegated-decisions.md](../delegated-decisions.md) · [test-register.md](../test-register.md) |
| Durable store | `.speccen/features/2026-12-19.run_modes/node.md`; decisions `repairs_gate_budget` and the ten ADRs above; lessons `bulk_rename_rewrites_negative_assertions` and `verifier_claim_without_glob` |
