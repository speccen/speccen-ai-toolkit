---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Plan approved under delegation — six phases, test-first; 12 requirements, 13 text tests at level light; one binding ADR raised
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** Interview round 1 (4 questions, DD-12 … DD-15); Implementation Plan in six phases with a target-state flow, risk table, Test Plan (13 rows, level `light`) and planned text; specification assembled; two intent seeds.

**Outcome:** Map the four modes onto the two existing branches; one top-level `mode`, a `repairs:` block, a project-file rewrite at Step 0 and read-time mapping of older files → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** 1, pending → [table](./phase.md#adrs-raised)

**Delegated decisions:** 4 in this phase (15 in the bundle) → [delegated-decisions.md](../delegated-decisions.md)

**Open items carried forward:** the bundle runs on the skills it rewrites; `tests/sdd-implementation` is not in CI → [detail](./phase.md#open-items)

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 3 corrections (Phase 1.1 run command rewritten to the exact `unittest discover` call; two Traceability quotes restored to the log's exact words).

### Traceability

| Source (Architect's words or ADR) | Requirement | Scenarios | Tests |
|---|---|---|---|
| log.md 10:05 "i want to consolidate these into single-word-expressed-modes"; "yes, interactive and guided"; "yes, keep autonomous + ask"; brief §2.1 – §2.2 | R-1 | the four values; invalid is `interactive` | T-1 |
| log.md 10:05 "4: one per flow/run"; "we do no longer need per phase mode overrides, I think" | R-2 | the removed keys are gone | T-2 |
| log.md 10:05 "Should --mode work for every mode --> yes"; ADR `mode_parameter_at_bundle_creation` | R-3 | the Mode question; a refused value; resume with another mode | T-3, T-4 |
| log.md 10:05 "in gated, runninh phase 01 and 02 without stopping"; ADRs `guided_exit_from_phase_01`, `guided_phase_01_gate_test` | R-4 | the gate test passes; the gate test keeps failing | T-5 |
| log.md 10:05 "introduce a mode (name) for autonomous + proceed from phase 01 up and including phase 06"; "keep autonomous for that?" | R-5 | an open material decision | T-6 |
| log.md 10:05 "yes repairs"; "Should fixes move to top level only, or stay per phase? --> yes"; ADRs `repairs_retrospective_key_added_now`, `invalid_repairs_values_count_lowest`; standing `fix_budget_ceiling_10`, `fix_budget_default_5` | R-6 | the budgets are read; an invalid budget | T-7 |
| brief §2.3; ADR `v6_upgrade_rewrites_project_file_only` | R-7 | `stops` missing everywhere; `proceed` | T-8 |
| brief §2.3; ADR `v5_bundle_files_mapped_with_kept_stops` | R-8 | an older bundle resumes | T-9 |
| log.md 10:05 "and 'gated' renamed to 'interactive'?" / "yes, interactive and guided" | R-9 | no mode value `gated` is left | T-10 |
| ADR `delegated_reference_files_renamed` | R-10 | the renamed files | T-11 |
| log.md 10:05 "3: yes" (answer to renaming the decisions file); ADR `decisions_file_type_renamed` | R-11 | an older bundle | T-12 |
| ADR `per_phase_setup_dropped`; lesson `readme_restates_config_template` | R-12 | the copy | T-13 |

Every requirement has a scenario and a `proof-1` row; no `proof-2`/`proof-3` or `safety-net` row; every
implementation phase's **Why** cites a source; no specification item lacks a source in Phase 01, Phase 03 or
an ADR.

| item | result | evidence | verified |
|---|---|---|---|
| 1 Extensions table complete | pass | [phase.md#extensions](./phase.md#extensions) | n/a — bundle-internal |
| 2 Proposed changes list every affected file with its change type | pass | Proposed Changes Summary (created / modified / deleted) | confirmed (run 1) |
| 3 Target-state ASCII diagram, linked to Phase 02 | pass | Target-State Execution Flow | n/a — bundle-internal |
| 4 Strategy evaluation | pass | one approach, reason stated | n/a — bundle-internal |
| 5 Phases numbered and sequenced | pass | Phases 1 – 6 | n/a — bundle-internal |
| 6 Checklist items specific and traceable | pass | each item names a file and section | confirmed (run 1) |
| 7 Each phase ends with Build and Validate | pass | 1.2, 2.7, 3.4, 4.2, 5.4, 6.2 | n/a — bundle-internal |
| 8 Every phase has a Why with a source | pass | Phases 1 – 6 | n/a — bundle-internal |
| 9 Risk table | pass | Risk Mitigation, 5 rows | n/a — bundle-internal |
| 10 Test Plan table, behaviours, Not covered, coverage intent | pass | [phase.md#test-plan](./phase.md#test-plan), [#not-covered](./phase.md#not-covered) | n/a — bundle-internal |
| 11 One class per row; R-1 … R-12 each have `proof-*` | pass | Traceability above | n/a — bundle-internal |
| 12 Seams for `first` tests | n/a | text tests need no seam: a missing sentence or file fails the assertion | n/a — bundle-internal |
| 13 `test_register.py plan` exits 0 | pass | run 10:21, output `ok` | n/a — bundle-internal |
| 14 Intent seeds written, `expandable: true`, STE, no TCO figures | pass | [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md) | n/a — bundle-internal |
| 15 Deviations protocol stated | pass | Deviations Protocol | n/a — bundle-internal |
| 16 Specification assembled with requirements; diagrams render | pass | [specification.html](./specification.html): HTML tags balanced, SVG parsed; [specification.md](./specification.md) | n/a — bundle-internal |
| 17 Binding decisions of this phase have ADRs, listed | pass | DD-12 ↔ `decisions_file_type_renamed` in [adrs-raised](./phase.md#adrs-raised) | n/a — bundle-internal |
| 18 Summary links plan, spec, seeds | pass | this file | n/a — bundle-internal |
| 19 index.md lists every file | pass | regenerated after this summary | n/a — bundle-internal |
| 20 Quotes match log.md | pass | every quote in the Traceability table found in log.md | n/a — bundle-internal |
| noticed-1 | K-15's hit (line 187) lies inside "## Stop conditions" (lines 182–224) | not relevant — confirms the claim's place | autonomous-execution.md:187 | — |

Claims
- K-1 (row 2) · the governing reference to rename exists · `ls skills/sdd/sdd-governing-workflow/references/autonomous-execution.md` · exists → confirmed
- K-2 (row 2) · six phase references to rename exist · `ls skills/sdd/*/references/autonomous.md \| wc -l` · 6 (feature-analysis, code-analysis, compliance-review, specification, implementation, close-out) → confirmed
- K-3 (row 6) · the governing skill has a section "## Autonomous Execution" · `grep -n '^## Autonomous Execution' skills/sdd/sdd-governing-workflow/SKILL.md` · one hit → confirmed
- K-4 (row 2) · the key reference has `stops` and `phases.<phase>.mode` rows · `grep -n '^| \`stops\` \|^| \`phases.<phase>.mode\` ' skills/sdd/sdd-governing-workflow/references/configuration.md` · two hits → confirmed
- K-5 (row 6) · the add-only upgrade rule to amend exists · `grep -n 'Never change anything already there' skills/sdd/sdd-governing-workflow/references/config-upgrade.md` · one hit → confirmed
- K-6 (row 2) · bundle creation writes the bundle `speccen-config.yaml` · `grep -n 'speccen-config.yaml' skills/sdd/sdd-governing-workflow/references/bundle-creation.md` · at least one hit → confirmed
- K-7 (row 2) · the start command has an `argument-hint` line · `grep -n '^argument-hint:' commands/start.md` · one hit → confirmed
- K-8 (row 2) · the code-review Resolution INTENT names `delegated-decisions.md` · `grep -n 'delegated-decisions.md' skills/code/code-review/references/domains/resolution/INTENT.md` · one hit → confirmed
- K-9 (row 2) · both plugin files carry the keyword `gated` · `grep -n '"gated"' .claude-plugin/plugin.json .claude-plugin/marketplace.json` · one hit in each → confirmed
- K-10 (row 6) · the text tests define the three path constants · `grep -n '^AUTONOMOUS_EXECUTION\|^SPECIFICATION_AUTO\|^IMPLEMENTATION_AUTO' tests/sdd-implementation/test_skill_text.py` · three hits → confirmed
- K-11 (row 6) · Phase 03 prototypes are "`autonomous` only" in the key reference · `grep -n 'phases.compliance-review.prototypes' skills/sdd/sdd-governing-workflow/references/configuration.md` · a row saying `autonomous` only → confirmed
- K-12 (row 2) · README has the project-defaults block and the two setups · `grep -n '### The project defaults\|Two setups worth knowing' README.md` · two hits → confirmed
- K-13 (row 2) · ARCHITECTURE has the Configuration section · `grep -n '^## Configuration — the workflow mode' ARCHITECTURE.md` · one hit → confirmed
- K-14 (row 6) · the Retrospective keys on "ran any phase `autonomous`" · `grep -n 'ran any phase .autonomous.' skills/sdd/sdd-retrospective/SKILL.md` · at least one hit → confirmed
- K-15 (row 6) · stop condition 1 keys on the phase's effective `stops` · `grep -n "effective \`stops\` is \`proceed\`" skills/sdd/sdd-governing-workflow/references/autonomous-execution.md` · one hit in Stop conditions → confirmed
