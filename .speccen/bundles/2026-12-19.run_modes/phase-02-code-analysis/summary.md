---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: The four modes map onto today's two behaviour branches; the cost is width (49 files) and a migration that must break today's add-only upgrade rule
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** All dimensions analysed for the workflow-mode machinery (configuration, Session Start, Mode behaviour in six phase skills, autonomous execution, config upgrade, tests, restated copies); conventions confirmed (`.claude/` empty, `.github/SECURITY.md`); durable store read (4 standing decisions and 3 lessons bind the change); baseline checks run (3 suites OK, guardrails ok).

**Outcome:** Behaviour already has two branches (Architect decides / delegate decides), and `ask`/`proceed` differ only in stop condition 1 — the four modes map onto that; only `guided`'s 01 → 02 exit is new; the migration must change the add-only upgrade rule and can only map bundle and local files when read → [full detail](./phase.md#outcome)

**Open items carried forward:** [O-1 \| Which checks does this repository run?](./phase.md#o-1) (settled — to Phase 04); [O-2 \| Bundle and local config files in the migration](./phase.md#o-2), [O-3 \| Telling a v5 bundle file from a v6 one](./phase.md#o-3), [O-4 \| Reach of the `gated` rename](./phase.md#o-4), [O-6 \| The README setup "you own the specification and the accept" is lost](./phase.md#o-6), [O-7 \| The Phase 03 iteration cap shares the retry sentence](./phase.md#o-7) (Phase 03); [O-5 \| Acceptance](./phase.md#o-5) (Phase 04) → [detail](./phase.md#open-items)

**Hypotheses:** [H-2 \| The migration rewrites the project file only](../phase-01-feature-analysis/phase.md#h-2) — confirmed; [H-3 \| A bundle file carries a version from v6 on](../phase-01-feature-analysis/phase.md#h-3) — premise confirmed; [H-4 \| The rename reaches every place the workflow mode is named](../phase-01-feature-analysis/phase.md#h-4) — partly confirmed.

**Delegated decisions:** none in this phase.

**Evolution-gap doc:** not generated — no structural evolution-blocker found; the feature slots into the current two-branch structure. The add-only upgrade rule is a convention the brief changes on purpose, not a structural blockage; size (49 files) is not an indicator.

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 0 corrections.

| item | result | evidence | verified |
|---|---|---|---|
| 1 Extensions table complete | pass | no `.speccen/extensions/`; [phase.md#extensions](./phase.md#extensions) | n/a — bundle-internal |
| 2 Architecture overview with position | pass | [phase.md → Architecture Overview](./phase.md#code-analysis) | confirmed (run 1) |
| 3 Full behavioural analysis, all paths | pass | Behavioural Analysis: resolution, two branches, repair budgets, migration, ownership | confirmed (run 1) |
| 4 ASCII flow diagram matching real branches | pass | Behavioural Analysis → execution flow (Step 0 add-only, Step 2 resume/new, Mode question, per-phase resolution, gated/autonomous branches, ask/proceed, hard stops, gate test) | confirmed (run 1) |
| 5 Data model with types and cardinalities | pass | Data Model table (4 structures) | confirmed (run 1) |
| 6 `.claude/` and `.github/` scanned | pass | Project Conventions Confirmation | confirmed (run 1) |
| 7 Conventions confirmation table | pass | [phase.md#conventions](./phase.md#conventions) | n/a — bundle-internal |
| 8 Coding patterns identified | pass | Coding Patterns & Style (single source, two-branch Mode behaviour, guardrail lock, restated copies) | confirmed (run 1) |
| 9 Performance analysed | pass | Performance Characteristics (not a runtime concern; resolution shrinks) | n/a — bundle-internal |
| 10 Comparison with similar components | pass | Relationship to Similar Components (audit/code skills, other uses of *gate*, README setups) | confirmed (run 1) |
| 11 Known issues / commentary verbatim | pass | Known Issues & Code Commentary | confirmed (run 1) |
| 12 Executive Summary under `outcome` | pass | [phase.md#outcome](./phase.md#outcome) | n/a — bundle-internal |
| 13 Evolution-gap determination | pass | this summary → not generated, with reason | n/a — bundle-internal |
| 14 Summary written, links back | pass | this file | n/a — bundle-internal |
| 15 index.md lists every file | pass | index.md regenerated after this summary | n/a — bundle-internal |
| 16 No blocking open question | pass | Open Items → "No open question blocks Phase 03"; O-2 … O-7 are Phase 03 / 04 decisions, none needed here | n/a — bundle-internal |
| 17 Test conventions captured | pass | Coding Patterns → Test conventions; baseline run | confirmed (run 1) |
| noticed-1 | README lines 424–433: both phase overrides also carry `lock: true` | not relevant — phase.md already says "gated and locked" (Relationship to Similar Components) | phase.md → README "Two setups worth knowing" | — |

Claims
- K-1 (row 2) · commands/start.md passes $ARGUMENTS only as a feature name · `grep -n 'contains a feature name' commands/start.md` · line 16, no other parameter → confirmed
- K-2 (row 2) · six core phase skills carry the autonomous Mode-behaviour pointer · `git grep -l -F '**\`autonomous\`** — before the phase starts' -- skills/sdd \| wc -l` · 6 → confirmed (6)
- K-3 (row 3) · the upgrade rule forbids changing existing values · `grep -n 'Never change anything already there' skills/sdd/sdd-governing-workflow/references/config-upgrade.md` · line 26 → confirmed (line 26)
- K-4 (row 3) · the bundle config file is written once, then only by the Architect · `sed -n 579,584p skills/sdd/sdd-governing-workflow/SKILL.md` · "The bundle file — once, at bundle creation … then only the Architect" (or equivalent wording) → confirmed (lines 581–583)
- K-5 (row 3) · the test-retry budget is hard-coded at two · `grep -n 'at most twice' skills/sdd/sdd-governing-workflow/references/autonomous-execution.md` · line 196, with the Phase 03 "at most two iterations" in the same sentence → confirmed (line 196)
- K-6 (row 4) · `ask`/`proceed` differ only in stop condition 1 · `grep -n "Condition 1 is the \*\*only\*\* stop" skills/sdd/sdd-governing-workflow/references/autonomous-execution.md` · one hit in Proceeding on a proposal → confirmed (line 235)
- K-7 (row 5) · the bundle config template has no `version` key · the fenced block after "`<bundle>/speccen-config.yaml` — written at bundle creation" in configuration.md · keys `mode`, `tests` only, no `version` → confirmed
- K-8 (row 6) · `.claude/` is empty and `.github/` holds one `.md` file · `ls -A .claude; find .github -name '*.md'` · empty; `.github/SECURITY.md` → confirmed
- K-9 (row 8) · the guardrail check passes and the lock has 247 lines · `python3 scripts/check_guardrails.py; wc -l < scripts/guardrails.lock` · `ok`; 247 → confirmed (ok; 247)
- K-10 (row 8) · 49 files outside `.speccen/` name the vocabulary, 27 of them in skills/sdd · `git grep -l -wE 'gated\|autonomous\|stops\|fixes\|delegated-decisions' -- . ':!.speccen' \| wc -l` and the same for `skills/sdd` · 49; 27 → confirmed (49; 27)
- K-11 (row 10) · the interview skill names `gated` as the mode value for audit/code skills · `grep -n 'gated\` only' skills/sdd/sdd-interview/SKILL.md` · line 43 → confirmed (line 43)
- K-12 (row 10) · the README documents a per-phase setup "you own the specification and the accept" · `grep -n 'you own the specification and the accept' README.md` · line 424, followed by `phases:` with `specification` and `implementation` `mode: gated` → confirmed
- K-13 (row 11) · no TODO/FIXME/HACK in the governing and phase skills except checklist text · `git grep -n -E 'TODO\|FIXME\|HACK' -- skills/sdd` · only sdd-code-analysis:252, sdd-implementation:54, sdd-retrospective:101 (checklist text) → confirmed
- K-14 (row 17) · test_skill_text pins `version: 5` and the gated/autonomous stop sentence · `grep -n 'version: 5 \|question to the Architect in \`gated\` mode' tests/sdd-implementation/test_skill_text.py` · lines 140 and 197 → confirmed (lines 140, 197)
- K-15 (row 17) · the test register reads only the `tests` key · `grep -n '.get("tests")' skills/sdd/sdd-implementation/scripts/test_register.py` · line 186; no read of `mode` → confirmed (line 186; no mode read)
