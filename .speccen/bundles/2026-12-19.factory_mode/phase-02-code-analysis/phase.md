---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: Factory touches the start command, the session start, the delegated-execution rules, the phase map and four phase skills; nothing today branches, pushes or opens a PR, and nine locked guardrail sentences refuse factory
---

<a id="phase-top"></a>
# Factory mode — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="code-analysis"></a>
## Code Analysis

The "code" of this repository is the speccen plugin: skills in Markdown (`skills/`), two commands
(`commands/`), one agent (`agents/speccen-worker.md`), Python scripts and their tests. Factory is a
change to skill text, the start command and the tests that check that text. Line numbers are at
`0cd5fbe`.

### Architecture Overview

- **Entry.** `commands/start.md` is a shortcut: it loads `sdd-governing-workflow` and passes
  `$ARGUMENTS` through. Its `argument-hint` lists `--mode interactive|guided|supervised|autonomous`
  and an optional name (`commands/start.md:4`). There is no `--brief` parameter (claim K-1).
- **Orchestrator.** `skills/sdd/sdd-governing-workflow/SKILL.md` (1098 lines) holds every rule:
  the Session Start Protocol (`SKILL.md:269-385`), the Phase Transition Protocol (`:387`), Gate
  Enforcement with materiality, reach and fences (`:425-559`), Configuration (`:561-680`), the
  Dependency policy (`:682`), Delegated Execution as a pointer (`:723`), the Invariants (`:1023`).
- **Delegated rules.** `references/delegated-execution.md` (376 lines) holds the delegate, what stays
  with the Architect (`:26-46`), the decision basis (`:48`), the gate test (`:65`), the stop
  conditions (`:189-231`), proceeding on a proposal (`:233`), binding placeholders (`:250`), the
  decisions record (`:310`) and the end of a run (`:357-376`).
- **Per-phase delegated overlays.** Each core phase has `references/delegated.md`, read only in a
  delegated mode. Phases 07 and 08 have none.
- **The delegated modes are enumerated, not defined once.** 23 lines in 16 files name them as
  exactly `supervised` and `autonomous` (claim K-2) — for example `SKILL.md:15`, `:601`, `:725`,
  every `references/delegated.md` "Applies when" line, and `references/dependency-policy.md`.
- **Phase map.** Phases 07 and 08 are optional passes: "Each is entered only on an explicit
  Architect request — the same in both modes — never automatically" (`SKILL.md:116-119`); the
  order after 05 is 05 → 06, and the core workflow is complete at 06.

### Behavioural Analysis

**Session start today** (`SKILL.md:269-385`), with the points where a factory run would wait marked `⏸`:

```
        ┌───────────────────────────────┐
        │ speccen:start [$ARGUMENTS]    │
        └───────────────┬───────────────┘
                        ▼
        ┌───────────────────────────────┐
        │ Step 0: config version 6?     │── no ──► upgrade project file (config-upgrade.md)
        │         dependency policy?    │── missing ──► write template (dependency-policy.md)
        └───────────────┬───────────────┘
                        ▼
        ┌───────────────────────────────┐
        │ Step 1: AskUserQuestion ⏸     │  prefix · name · work kind · mode
        │  --mode given? answers Mode   │  `factory` or unknown → say so, then ask ⏸
        │  then ask test level ⏸        │  "always … no setting that skips the question"
        └───────────────┬───────────────┘
                        ▼
        ┌───────────────────────────────┐
        │ show composed path ⏸          │  "for confirmation before creating anything"
        └───────────────┬───────────────┘
                        ▼
                ┌───────────────┐
                │ STATE.md ?    │
                └──┬─────────┬──┘
              no   │         │ yes
                   ▼         ▼
   ┌────────────────────┐  ┌─────────────────────────────────────┐
   │ bundle-creation.md │  │ Step 3 resume: summary to Architect │
   │ → Phase 01         │  │  interactive/guided: wait ⏸          │
   └────────────────────┘  │  delegated: continue unless a stop   │
                           │  or a pending graduation awaits ⏸    │
                           │  --mode differs → reported, ignored  │
                           └─────────────────────────────────────┘
```

**A delegated run today** (`delegated-execution.md`, the phase overlays):

```
 01 ─gate─► 02 ─gate─► 03 ─gate─► 04 ─gate─► 05 ─accept gate─► 06 ─► end-of-run report
   │          │          │          │          │                   │      + review round ⏸
   │          │          │          │          ├─ test still red after repairs.tests → stop ⏸
   │          │          │          │          ├─ deviation beyond detail → stop ⏸
   │          │          │          │          └─ new dependency not allowed by policy → stop ⏸
   └──────────┴──────────┴──────────┴─ gate fails after repairs.gate / no progress → stop ⏸
   any phase: conflicting basis, fence question, irreversible action, uncheckable check → stop ⏸
   07, 08: named in the report, "never started" (delegated-execution.md:366)
```

- **Stop conditions** (`delegated-execution.md:189-231`): 1 open material decision (not a stop in
  `autonomous`); 2 conflicting basis or a fence question; 3 a dependency the policy does not allow;
  4 a deviation beyond implementation detail; 5 gate test exhausted; 6 a planned test still red after
  `repairs.tests`; 7 an irreversible or external action; 8 a check the host cannot run. A stop sets
  `AWAITING ARCHITECT REVIEW`, writes an open item and a stop round, and **waits**.
- **What stays with the Architect** (`delegated-execution.md:30-44`): 8 items. Item 4: "starts the
  optional passes (Phases 07 and 08)".
- **End of a run** (`delegated-execution.md:357-376`): when Phase 06 completes, `STATE.md` →
  `CLOSE-OUT PHASE` / `COMPLETE`, the graduation proposal is left pending, the optional passes "are
  named, never started", one report in the session, then the review round is offered in the session.
- **Phase 05 accept** (`sdd-implementation/references/delegated.md`): the gate test replaces the
  Architect's accept; after `repairs.gate` failed fixes the delegate rejects (05b); "After
  `repairs.tests` rejected iterations (default `2`), stop."
- **Phase 04 re-entry** (`sdd-specification/SKILL.md:63-74`): an existing Implementation Plan is
  never overwritten — "extend it, replace it, or leave it as-is"; in a delegated mode the delegate
  decides, and "replacing the plan counts as a material choice". This is the hook retrospective
  repair would use to reopen 04.
- **Phase 07** (`sdd-retrospective/SKILL.md`): "Does not run unless the Architect explicitly
  requests a review" (`:320`); Steps 2–5 run as a subagent unit "a fresh context that did not make
  the decisions it reviews" (`:28-29`); findings carry **File**, **Description**, **Evidence**,
  **Recommendation**, **Reference** and a severity CRITICAL · HIGH · MEDIUM · LOW · INFO
  (`:162-236`), but **no id and no in-scope / out-of-scope mark** (claim K-3); Step 6 offers GitHub
  issues behind a confirmation (`:266-298`); Step 7 sets `RETROSPECTIVE PHASE` / `COMPLETE`. It has
  no delegated overlay and no gate test.
- **Phase 08** (`sdd-reference/SKILL.md`): Step 2 asks the Architect the scope and **waits**
  (`:179-187`); Step 8 presents and waits for approval (`:263-270`); Step 10 copies the reference into
  the feature node in the durable store (`:298-311`).
- **Phase 06** (`sdd-close-out/SKILL.md:401-437`): Step 10 commits only this run's paths on the
  current branch. **No skill creates a branch, pushes or opens a pull request** (claim K-4); the only
  external action in a phase skill is the Retrospective's optional `gh issue create`.
- **Subagent fallback** (`references/subagent-execution.md`): "If an output is missing or incomplete,
  run the unit inline once." For 07 an inline run is not a fresh context.

### Data Model

| Structure | Where | Fields relevant here | Cardinality |
|---|---|---|---|
| Project config | `.speccen/speccen-config.yaml` | `version: 6`, `mode`, `repairs.{gate,tests,retrospective}`, `tests`, `lock`, `phases`, `models` | 1 |
| Bundle config | `<bundle>/speccen-config.yaml` | `version: 6`, `mode` (the Mode answer), `tests` | 1 per bundle |
| `STATE.md` | `<bundle>/STATE.md` | Current Phase, Current Phase Folder, Phase Status (`IN PROGRESS` · `AWAITING ARCHITECT REVIEW` · `COMPLETE` · `BLOCKED`), Last Updated, Pending Architect Action | 1 per bundle |
| Delegated decision | `decisions.md` → `DD-<n>` | Phase, When, Question, Interview question, Decision, Basis, Alternatives, Materiality, Reach, ADR, Status | 4 – 30 per delegated bundle |
| Fence record | `decisions.md` → `FR-<n>` | Phase, When, Decision, Fence, Why it stands, Crosses, Outcome, Chosen by | 0 – 10 |
| Retrospective finding | `phase-07-retrospective/retrospective.md` | severity heading, title, File, Description, Evidence, Recommendation, Reference | 0 – 30 per report; one report per bundle |
| Dependency policy | `.speccen/dependency-policy.yaml` | `version: 1`; every rule commented as generated | 1 (generated at this session's start, log.md 14:38) |

`STATE.md` has no field for "finished / unfinished" or for the end reason; `BLOCKED` exists as a
Phase Status value but no skill sets it.

### Coding Patterns & Style

- **Single source of truth; rule residency.** Rules stay in `SKILL.md`; procedures move to
  `references/` and are read at a named trigger (`SKILL.md:23-46`). `scripts/check_guardrails.py`
  locks every sentence with a guardrail word in `scripts/guardrails.lock` (278 lines) with its tier;
  it fails when a locked sentence disappears or a CORE sentence moves to a reference. A change to a
  locked sentence needs a deliberate `--update` of the lock.
- **Locked sentences factory must change** (claim K-5): CORE — "Each is entered only on an explicit
  Architect request — the same in both modes — never automatically, …" (lock line 33); Invariant 12
  "… starts an optional pass, `sdd-reconcile` or `sdd-remove-bundle` …" (48); "Never auto-start an
  optional pass." (52); "Then ask the test level — always, for every new bundle. There is no setting
  that skips the question." (104); "`factory` is reserved for a later version: …" (118); the
  Configuration key table (131). REF — the `repairs.retrospective` row of `configuration.md` (171);
  the end-of-run sentence "… the optional passes are named, never started." (258); "starts the
  optional passes (Phases 07 and 08) …" (275).
- **Delegated changes live per phase** in `references/delegated.md`; a mode-specific overlay for
  every phase is the existing pattern.
- **Records.** Two-column `|  | Info |` tables; explicit anchors; `[number | text]` subjects.
- **Writing register.** STE only in audience documents.

**Test conventions.**
- Python `unittest`, standard library only; `python -I -m unittest discover -s tests/<suite>`.
- Suites at `0cd5fbe`: `tests/sdd-implementation/` 70 tests, `tests/code-review/` 62,
  `tests/arch-ontology/` 98 — all pass; `python scripts/check_guardrails.py` prints `ok` (claim K-6).
- CI (`.github/workflows/`) runs `tests/code-review`, `tests/arch-ontology` and the guardrail check;
  **`tests/sdd-implementation/` runs in no workflow** (claim K-7).
- Each skill-text test names its plan row (`# 2026-12-19.run_modes/T-3`) and reads only the section
  it names (`section`, `table_row`, `fold`). Lessons:
  [text checks read their place](../../../lessons/2026-11-11.text_checks_read_their_place.md),
  [run error checks on planned text](../../../lessons/2026-11-16.run_error_checks_on_planned_text.md),
  [bulk rename rewrites negative assertions](../../../lessons/2026-12-19.bulk_rename_rewrites_negative_assertions.md).
- **Two existing durable tests assert today's refusal of factory** (claim K-8):
  `test_run_modes.py:95` (T-3: "`factory` or an unknown value: say so in one line, then ask") and
  `:104` (T-4: the hint lists exactly four modes); `:144` (T-7) checks "`factory` only" on the
  `repairs.retrospective` row, which survives. Factory must change T-3 and T-4 — a change to another
  feature's durable tests.

### Performance Characteristics

No runtime. The cost is **context**: `SKILL.md` is loaded at every session start (1098 lines) and
`delegated-execution.md` (376 lines) before every delegated phase. A factory run loads every phase
skill, 07 and 08 included, and runs 07 one to `1 + repairs.retrospective` times (default up to 3),
each time a full review in a subagent; with retrospective repair each extra iteration re-runs 04 (or
03), 05 and 07. A rule written once in a factory reference costs only factory runs; a rule added to
`SKILL.md` costs every session.

### Relationship to Similar Components

- **`guided`** (part 1) is the nearest peer for a mode that changes one point of the flow: one
  paragraph in each affected skill's **Mode behaviour**, a gate-table row, and the configuration line.
- **`autonomous` vs `supervised`** differ by one stop condition, written once in **Proceeding on a
  proposal** (`delegated-execution.md:233-248`). Factory changes all eight; a per-condition table is
  the pattern the brief itself uses (§2.2).
- **The per-phase `references/delegated.md` overlays** are the pattern for phase-specific factory
  rules; 07 and 08 have none yet.
- **Durable store.** No feature node, decision or lesson about factory, a software factory, PRs or
  branches. Standing decisions that bind this change:
  [2026-12-19.mode_parameter_at_bundle_creation](../../../decisions/2026-12-19.mode_parameter_at_bundle_creation.md) ("only at bundle creation; on resume a different `--mode` is reported in one line and ignored");
  [2026-12-19.repairs_retrospective_key_added_now](../../../decisions/2026-12-19.repairs_retrospective_key_added_now.md) ("documented as `factory`-only and unused until #63");
  [2026-12-19.invalid_repairs_values_count_lowest](../../../decisions/2026-12-19.invalid_repairs_values_count_lowest.md);
  [2026-12-19.newer_adr_wins_only_with_recorded_relation](../../../decisions/2026-12-19.newer_adr_wins_only_with_recorded_relation.md) ([DD-3](../decisions.md#dd-3));
  [2026-12-19.unchecked_policy_rule_is_not_met](../../../decisions/2026-12-19.unchecked_policy_rule_is_not_met.md);
  [2026-12-19.fence_question_is_a_fence_record](../../../decisions/2026-12-19.fence_question_is_a_fence_record.md);
  [2026-11-15.record_repair_is_not_a_stop](../../../decisions/2026-11-15.record_repair_is_not_a_stop.md) and
  [2026-11-11.fix_progress_by_breaches](../../../decisions/2026-11-11.fix_progress_by_breaches.md) (the gate-repair guards);
  [2026-12-19.v6_upgrade_rewrites_project_file_only](../../../decisions/2026-12-19.v6_upgrade_rewrites_project_file_only.md).
  Lesson: [the README restates the config template](../../../lessons/2026-11-05.readme_restates_config_template.md)
  (`README.md:335` repeats "factory only; no mode reads it yet").

### Template Structure

Not applicable — no document template. The templates touched: the start command's front matter, the
project config template (`configuration.md:79-148`, `README.md` copy), the `STATE.md` template
(`bundle-creation.md`), the Retrospective finding format (`sdd-retrospective/SKILL.md:162-236`).

### Known Issues & Code Commentary

No TODO, FIXME, HACK or XXX in `skills/sdd/` other than rules about them. Stale wording found:
`README.md:44` says the delegate records its own answers "in `autonomous` mode" (also `supervised`
since part 1) — outside this change's scope, noted for the README pass.
The brief's paths (O-11): `references/autonomous-execution.md` is now
`references/delegated-execution.md`, and the governing skill's "Autonomous Execution" section is now
**Delegated Execution** (`SKILL.md:723`); `commands/start.md` and the five phase skills are where the
brief says (closes [O-11](../phase-01-feature-analysis/phase.md#o-11)).

<a id="conventions"></a>
## Project Conventions Confirmation

#### `.claude/`
**Read:** ✓ — the folder exists and is empty. No `CLAUDE.md` or `AGENTS.md` at the repository root.

#### `.github/SECURITY.md`
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."  
**Architecture Boundaries:** N/A  
**Technology Constraints:** calendar-based versions (`YY.MDD.N`); "Security fixes are applied to the latest release only."  
**Naming Conventions:** N/A  
**Critical Workflows:** private vulnerability reporting through the Security tab, or email  
**Hard Constraints:** in scope — "Instructions or commands that could cause an assistant to run unintended or destructive actions"; "Prompt-injection weaknesses in the skills and workflows". Relevant here: factory is the first mode that pushes and opens a PR with no person present, and its `--brief` is external text (an issue body) that becomes the run's basis — an injection surface ([P02-6](#p02-6)).

#### `.github/workflows/*.yml` and `.github/CODEOWNERS` (not `.md`; read for workflows)
**Critical Workflows:** CI runs `tests/arch-ontology`, `tests/code-review`, the guardrail check (`guardrails.yml`, on changes under `skills/sdd/sdd-governing-workflow/**`, `scripts/check_guardrails.py`, `scripts/guardrails.lock`) and a version bump on merge to `main` (`bump-version.yml`). `tests/sdd-implementation` is not run in CI.  
**Hard Constraints:** CODEOWNERS — `* @speccen/team-leads`; `/.github/` and `/.claude-plugin/` also owned by team leads.

<a id="outcome"></a>
## Executive Summary

- **Dominant finding.** Factory is not one switch: every waiting point is written into a different
  place — the session start (two questions and a path confirmation), the eight stop conditions, the
  end of a run (a report and an in-session review round), Phase 07 and 08 (entered only on request;
  08 asks its scope and waits for approval) — and the delegated modes are enumerated in 23 lines in
  16 files rather than defined once.
- **Root cause.** The skills assume a person reads the session. No skill branches, pushes or opens a
  PR; no record holds "finished / unfinished"; Retrospective findings have no id and no scope mark.
- **Key insight.** Factory fits as a **third delegated mode with one overlay**: it inherits
  everything `autonomous` does, and a single factory reference states the differences — the start,
  the per-condition outcomes, the allowlist, the order 05 → 07 → 06 → 08, retrospective repair and
  the draft PR — with a short pointer in each phase's **Mode behaviour**. Nine locked guardrail
  sentences and two durable tests of part 1 state today's refusal and change with it.

<a id="open-items"></a>
## Open Items

<a id="p02-1"></a>
- **P02-1 — Where the factory rules live.** One reference (for example `references/factory.md`) or
  spread over `delegated-execution.md` and the phase overlays. *Settles in:* Phase 03.
<a id="p02-2"></a>
- **P02-2 — Is factory a delegated mode?** If yes, the 23 enumerating lines change from
  "`supervised` or `autonomous`" to include `factory`, or to "a delegated mode". *Settles in:* Phase 03.
<a id="p02-3"></a>
- **P02-3 — The finished / unfinished record.** `STATE.md` has no field for it; `BLOCKED` exists unused. *Settles in:* Phase 03 (with [H-5](../phase-01-feature-analysis/phase.md#h-5)).
<a id="p02-4"></a>
- **P02-4 — Retrospective findings need an id and a scope mark** for retrospective repair (in-scope
  HIGH/CRITICAL trigger it; out-of-scope ones are only reported) and for recognising a returning
  finding ([H-7](../phase-01-feature-analysis/phase.md#h-7)). *Settles in:* Phase 03.
<a id="p02-5"></a>
- **P02-5 — Phase 08's two waits** (scope, approval) need a factory answer. *Settles in:* Phase 03.
<a id="p02-6"></a>
- **P02-6 — The brief is untrusted text.** An issue body becomes basis (source 2 is "the Architect's
  own words"); in factory nobody confirms it. *Settles in:* Phase 03.
<a id="p02-7"></a>
- **P02-7 — Branch, push and draft PR are new actions** with no precedent in the skills; the
  allowlist and its failure path ([H-9](../phase-01-feature-analysis/phase.md#h-9)). *Settles in:* Phase 03.
<a id="p02-8"></a>
- **P02-8 — The Retrospective's subagent fallback runs inline**, which is not a fresh context ([H-4](../phase-01-feature-analysis/phase.md#h-4)). *Settles in:* Phase 03.
<a id="p02-9"></a>
- **P02-9 — Two durable tests of part 1 (T-3, T-4) assert the refusal** and must change; nine locked
  guardrail sentences need a deliberate lock update. *Settles in:* Phase 04 (Test Plan), Phase 05.

Carried from Phase 01 and now settled by facts: [O-1](../phase-01-feature-analysis/phase.md#o-1)
(checks — three suites and the guardrail check; `tests/sdd-implementation` not in CI);
[O-11](../phase-01-feature-analysis/phase.md#o-11) (paths mapped above). Facts for
[H-2](../phase-01-feature-analysis/phase.md#h-2): the mode is kept only in the config files and the
log's transition entries; a project-file lock skips the bundle file, so with `lock: true` a bundle's
recorded `mode` is not read (`SKILL.md:620-624`). [H-4](../phase-01-feature-analysis/phase.md#h-4):
confirmed — 07's review is a subagent unit (P02-8 open). [H-6](../phase-01-feature-analysis/phase.md#h-6):
confirmed — the version counts keys (`config-upgrade.md`), factory adds none.
[H-7](../phase-01-feature-analysis/phase.md#h-7): findings have File and Reference, no id (P02-4).

No open item blocks Phase 03, and none needs a delegated decision in this phase.

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

None recorded in this phase. Phase 01's binding decisions DD-2, DD-3 and DD-4 carry forward
([list](../phase-01-feature-analysis/phase.md#binding-decisions)).
