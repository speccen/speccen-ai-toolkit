---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: The per-requirement Proof rule is enforced in 7 text sites and 2 script checks; the existing suite is never run explicitly; the guardrail check already fails on main
---

<a id="phase-top"></a>
# add a fourth test level tests none — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions applied

| Extension | Why | Where it applies | Outcome |
|---|---|---|---|
| — | — | — | No extensions for this phase |

`.speccen/extensions/code-analysis/` does not exist in this repository.

Analysed at commit `ea786dc` (branch `feat/tests-none-level`, code identical to `aa4140f`).

<a id="code-analysis"></a>
## Code Analysis

### Architecture Overview

The test discipline is text in Markdown skills plus one standard-library script. Positions:

| Layer | File | Role in the test discipline |
|---|---|---|
| Governing (always loaded) | `skills/sdd/sdd-governing-workflow/SKILL.md` | Session-start Tests question (`:305-319`), the key table (`:525`), effective settings and fail-safe (`:539-562`), the **Tests** section with the class table and rules (`:781-827`), Invariants 10 and 12 (`:937-957`) |
| Governing references | `references/configuration.md` | the `tests` key rows, "Which phases take which key", the level table, the project and bundle templates |
| | `references/config-upgrade.md` | absence values (`:21`), the version-4 upgrade paragraph (`:77-82`) |
| | `references/autonomous-execution.md` | "What stays with the Architect" item 5 (waive a planned test), stop condition 8 |
| Phase 04 | `skills/sdd/sdd-specification/SKILL.md` | Test Plan: Profile + kind table (`:270-293`), the scope table and class rules (`:295-334`), "None, because …" (`:329-330`), approval rule (`:356-360`), Quality Criteria (`:609`) |
| | `sdd-specification/references/autonomous.md` | the traceability check: "A scenario with no test fails. A requirement with no `proof-*` row fails" (`:14-24`) |
| Phase 05 | `skills/sdd/sdd-implementation/SKILL.md` | Step 3 class order (`:165-217`), Step 4 tests, `none` rows honoured (`:250-254`), mutant table (`:258-282`), runs table and register (`:284-320`), Step 7 accept (`:400-414`), Quality Criteria 05a (`:494-509`) |
| | `sdd-implementation/references/autonomous.md` | "Never lower the test level" (`:23`); the accept gate: "every acceptance scenario of the specification has a passing planned test" (`:28-30`) |
| | `sdd-implementation/scripts/test_register.py` | `LEVELS` (`:50`), `effective_level` (`:154-189`), `mutant_required` (`:276-284`), `plan_divergences` (`:291-331`), `code_divergences` (`:334-362`), `render` (`:365-404`) |
| Phase 06 | `skills/sdd/sdd-close-out/SKILL.md` | graduate the register with `sync --write --final` exit 0 (`:302-312`) |
| Phase 07 | `skills/sdd/sdd-retrospective/SKILL.md` | Test adequacy: "a requirement without a Proof test are findings" (`:118-134`) |
| Code review | `skills/code/code-review/references/domains/testing/CLASSES.md` | `testing.missing-proof`, source "every requirement has a Proof test" (`:7`) |
| Docs | `README.md` (copy of the project template `:286-370`; `:252`, `:796-799`), `ARCHITECTURE.md:216` | restate the levels and the Phase 05 accept |
| Guardrail | `scripts/check_guardrails.py`, `scripts/guardrails.lock` | locks every guardrail sentence; CORE sentences touched: `:58` (Invariant 10 "Planned tests must pass…"), `:63` ("Seen to fail …"), `:90` (Tests question "always"), `:106` (`standard` option), `:115` (the key table) |
| Tests | `tests/sdd-implementation/test_test_register.py` (15 tests), `test_marker_search.py` | the register's levels, config resolution and marker search |

Dependencies: Phase 04 writes the Test Plan; `test_register.py` reads it, the specification's
`Requirement R-<n>` headings, the Phase 05 runs table, the four config files and the markers;
Phases 05, 06 and `sdd-remove-bundle` call it; Phase 07 and the code-review Testing domain read its
output. The kind of request is recorded in Phase 01, confirmed in Phase 03 and stated in the Test
Plan's first line (`sdd-specification/SKILL.md:270-274`); **no script reads it** (P02-2).

### Behavioural Analysis

**How the test level reaches each phase.** The session-start Tests question offers exactly three
options and writes the answer to the bundle's `speccen-config.yaml`
(`sdd-governing-workflow/SKILL.md:305-319`). `effective_level` resolves the value for the
`implementation` phase key only — phase key before top level, bundle local → bundle → project
local → project, with locks — and maps any value outside `LEVELS` to `full`
(`test_register.py:186-189`). The script's `plan` command (Phase 04) uses the same Phase 05 value.

**What the register enforces** (`plan_divergences`, `code_divergences`):

1. No table headed `| ID | Target | Type | Class | …` → one divergence `[plan | no Test Plan
   table]` and nothing else is checked (`:293-294`). A test-free plan with **no rows** therefore
   fails today.
2. Per row: id form, duplicate, known class, timing, retire condition, `R-<n>` trace,
   `none, because` reason (`:296-317`), witness (`:318-323`).
3. Every `Requirement R-<n>` in the specification without a `proof-*` row → `[R-n | no proof]`
   (`:324-328`). This is the check the request must relax.
4. Code: unplanned marker, missing marker, bad run; with `--final`: safety net shown, red first,
   green, mutant when the level requires it (`:334-362`). A `none` row is skipped (`:341`).

The level changes only `mutant_required` (`:276-284`) and the "Mutant not required" listing in
`render`. No path depends on the kind.

**Primary execution flow — `test_register.py sync <bundle> --final`:**

```
          ┌─────────────────────────────┐
          │ main(): sync <bundle> --final│
          └──────────────┬──────────────┘
                         ▼
             ┌───────────────────────┐
             │ Bundle(): STATE.md?    │
             └───┬───────────────┬───┘
               no│               │yes
                 ▼               ▼
        ┌──────────────┐  ┌─────────────────────────┐
        │ InputError→2 │  │ phase-04 phase.md exists?│
        └──────────────┘  └───┬─────────────────┬───┘
                            no│                 │yes
                              ▼                 ▼
                     ┌──────────────┐  ┌────────────────────────────┐
                     │ InputError→2 │  │ effective_level():          │
                     └──────────────┘  │ value in LEVELS? else full  │
                                       └─────────────┬──────────────┘
                                                     ▼
                                       ┌──────────────────────────┐
                                       │ plan_divergences:         │
                                       │ plan table empty?         │
                                       └───┬──────────────────┬───┘
                                        yes│                  │no
                                           ▼                  ▼
                              ┌─────────────────────┐ ┌───────────────────────────┐
                              │ [plan | no Test Plan │ │ row checks; witness;       │
                              │  table] — return     │ │ each R-n has proof-* ?     │
                              └──────────┬──────────┘ │ no → [R-n | no proof]      │
                                         │            └─────────────┬─────────────┘
                                         │                          ▼
                                         │            ┌───────────────────────────┐
                                         │            │ code_divergences(final):   │
                                         │            │ markers, runs; per row:    │
                                         │            │ class none? → skip         │
                                         │            │ red-first, green,          │
                                         │            │ mutant_required(level)?    │
                                         │            └─────────────┬─────────────┘
                                         └──────────────┬───────────┘
                                                        ▼
                                          ┌──────────────────────────┐
                                          │ --write? render register  │
                                          └─────────────┬────────────┘
                                                        ▼
                                          ┌──────────────────────────┐
                                          │ divergences? exit 1 : 0   │
                                          └──────────────────────────┘
```

**What Phase 05 runs.** Step 4.2 runs "every planned test — Safety-net, Proof, Logic and
Regression" (`sdd-implementation/SKILL.md:244`). Each plan phase ends with "build clean, no new
warnings" (`:209`, `:502`). **No step runs the project's existing test suite as such**: it runs
only when the planned tests are the suite, or as a project convention. The Architect's answer
01/3 ("1 yes") therefore needs a new, explicit step.

**The autonomous accept.** `sdd-implementation/references/autonomous.md:28-31` requires "every
acceptance scenario of the specification has a passing planned test (cite the test)" and
`sync --final` exit 0. At a level with no planned tests, both fail by construction; the
Architect's answer 01/5 replaces the first with evidence.

### Data Model

| Structure | Where | Fields / values | Cardinality |
|---|---|---|---|
| `tests` key | four config files | `light` · `standard` · `full`; per phase `inherit` + the three; phases `specification`, `implementation`, `retrospective` | 1 top + 3 phase keys per file |
| Test Plan first line | Phase 04 `phase.md` | `Test Plan — kind <kind>, profile <profile>, level <level>.` — free text, not parsed | 1 per bundle |
| Test Plan table | Phase 04 `phase.md` | `ID · Target · Type · Class · Traces to · When · Retire when · What must be true`; class ∈ 7 values incl. `none` | 5–30 rows in the six graduated registers under `.speccen/features/` |
| Requirements | `specification.md` | `Requirement R-<n>` headings | 5–20 in the seven graduated specifications that state requirements |
| Test runs table | Phase 05 `phase.md` | `ID · Check · Result · Commit · Evidence` | 2–4 rows per test |
| `test-register.md` | bundle root → `features/<id>/` | frontmatter `type: TestRegister`, `**Test level:**` line, rows, "Mutant not required", "Divergences" | 1 per bundle |
| Project template | `configuration.md` → Templates; copied in `README.md` | `version: 4`; the `tests` comment block (3 lines) and legend line | 1 |

### Coding Patterns & Style

- **Single source of truth per rule, restated in summaries.** Each reference says "This file is
  the single source of truth for its content"; the governing skill keeps short key tables and the
  full ones live in `configuration.md`. Restatements exist in `README.md`, `ARCHITECTURE.md`,
  the code-review classes and the retrospective; lesson `2026-11-05.readme_restates_config_template`
  records that the README copy of the template must change with it.
- **Fail-safe to the stricter value.** An invalid `tests` value counts as `full`
  (`SKILL.md:562`, `test_register.py:188`); "every doubt resolves to `gated`".
- **Additive config evolution.** A new key raises the template `version` by one; the upgrade only
  adds missing keys and their comment lines, "never change anything already there … not a comment"
  (`config-upgrade.md:15-31`). A new **value** of an existing key is not a missing key: under the
  current rule an upgrade could insert a new comment line, but could not edit the legend line
  `#   tests       inherit · light · standard · full` (P02-3).
- **Recorded reasons.** "None, because …" is "a valid, approved outcome … But it must be recorded
  with its reason, never silently omitted" (`sdd-specification/SKILL.md:329-330`); the register
  enforces the prefix (`test_register.py:316-317`).
- **Delegation limits.** The delegate never waives a test and never lowers the test level
  (`autonomous-execution.md` item 5; `sdd-implementation/references/autonomous.md:23`).
- **Writing register.** Skill text is plain, short sentences; rules carry guardrail words that
  the lock tracks.

**Test conventions**

- Framework: Python `unittest`, standard library only; run as `python -I -m unittest discover -s
  tests/<area>` (`.github/workflows/code-review.yml:19`, `arch-ontology.yml:22`).
- Layout: `tests/<area>/test_*.py`; `tests/sdd-implementation/` holds `test_test_register.py`
  (15 tests) and `test_marker_search.py` (11 tests); all 26 pass at `ea786dc`.
- Style: each test builds a throwaway git repository with one bundle (`LevelTests.make`) and calls
  the CLI at its boundary (`sync <bundle> --final [--write]`), asserting on exit code and output.
  No mocks.
- Bundle-local text checks: earlier bundles kept their phase-specific checks as scripts in
  `files/` (e.g. `files/phase-05-text-checks.py`).
- **CI gap:** no workflow runs `tests/sdd-implementation` (the three workflows run
  `tests/code-review`, `tests/arch-ontology` and the guardrail check).

<a id="conventions"></a>
## Project Conventions Confirmation

`.claude/` does not exist. `.github/` holds `CODEOWNERS`, `SECURITY.md` and `workflows/`; no
`CLAUDE.md` exists at the root.

#### `.github/SECURITY.md`

**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."  
**Architecture Boundaries:** N/A  
**Technology Constraints:** N/A  
**Naming Conventions:** calendar versions `YY.MDD.N`  
**Critical Workflows:** security fixes go to the latest release only  
**Hard Constraints:** in scope: "Instructions or commands that could cause an assistant to run unintended or destructive actions"; "Prompt-injection weaknesses in the skills and workflows" — a relaxed test rule is not such a weakness, but a rule the delegate could use to skip tests on its own would weaken a control (H-4).

#### `.github/CODEOWNERS`

**Read:** ✓  
**CRITICAL/MANDATORY Rules:** N/A  
**Architecture Boundaries:** `/.github/` and `/.claude-plugin/` owned by `@speccen/team-leads`  
**Technology Constraints:** N/A  
**Naming Conventions:** N/A  
**Critical Workflows:** a change to `.github/workflows/` (for example adding a CI job for `tests/sdd-implementation`) needs team-lead review  
**Hard Constraints:** N/A

#### `.github/workflows/*.yml` (not `.md`; read for the test convention)

**Read:** ✓  
**Critical Workflows:** `guardrails.yml` runs `python scripts/check_guardrails.py` on changes to `skills/sdd/sdd-governing-workflow/**`; `bump-version.yml` bumps the version on merge to main.

#### Project rules in the durable store (`.speccen/`)

**Read:** ✓ — `index.md`, the 11 lessons' descriptions, the decisions that mention tests.  
**Hard Constraints:** lesson `2026-11-05.readme_restates_config_template` — "change both together"; lesson `2026-12-01.class_row_mutant_does_not_isolate_a_class` (mutant checks); `2026-12-14.format_changes_stay_additive` (format changes additive). No standing decision governs the `tests` key.

### Performance Characteristics

Not a runtime concern. `test_register.py` is O(rows × runs) over small tables plus one `git grep`;
a `none` level removes work (no red-first or mutant runs). The cost the request addresses is
**workflow cost**: at `light`, a bundle with *n* requirements still needs ≥ *n* Proof tests, each
written, seen red and seen green — three recorded runs per test.

### Relationship to Similar Components

- The per-row class `none` is the nearest mechanism: one row, a reason, no marker, skipped by
  `code_divergences`. A bundle-wide level reuses its reason form.
- `light` was added the same way the new level would be (bundle
  `2026-12-01.code_review_rigor` → template `version: 4`): a value list, the fail-safe, the
  upgrade paragraph, the README copy, the register's `LEVELS` and tests.
- `fixes` (template `version: 3`) and `stops` (`version: 1`) show the per-key upgrade paragraph
  pattern in `config-upgrade.md`.

### Known Issues & Code Commentary

- **The guardrail check fails on the base commit.** `python3 scripts/check_guardrails.py` at
  `ea786dc` prints four `FAIL removed … guardrail` lines (one CORE: "When
  `.speccen/architecture/ontology/index.md` exists, a phase reads the ontology only through …";
  three REF, all about the system ontology) and "4 problem(s)". The ontology features reworded
  those sentences without `--update`. Running `--update` for this feature would also accept those
  four rewordings (O-1).
- No TODO, FIXME or HACK comment in `test_register.py`, its tests or the sdd skills:
  `git grep -nE "TODO|FIXME|HACK" -- skills/sdd tests/sdd-implementation` finds 3 lines, all
  rules that forbid them (`sdd-code-analysis/SKILL.md:252`, `sdd-implementation/SKILL.md:54`,
  `sdd-retrospective/SKILL.md:101`).
- `test_register.py:161`: "Nothing set anywhere is full — what a project without the key always did."

<a id="outcome"></a>
## Executive Summary

- **Dominant finding:** the rule "every requirement has a Proof test" is stated in seven text
  sites (Invariant 10, the governing Tests section, the specification Test Plan, the Phase 04
  traceability check, the autonomous Phase 05 accept, the retrospective, the code-review
  `testing.missing-proof` class) and enforced by two script checks (`[R-n | no proof]` and, for an
  empty plan, `[plan | no Test Plan table]`). The new level must relax each of them **at that level
  only**.
- **Root cause:** the level only ever modulated the mutant check; the Proof obligation sits above
  the level, so no level can lift it.
- **Key insight:** the change is additive — a fourth value plus "at this level" clauses — and the
  per-row `none, because …` form already gives the recording shape. Two things are new, not
  relaxed: an explicit **existing-suite run** (no step runs it today) and an **evidence-based
  autonomous accept** (01/5). The kind restriction (01/4) has no machine-readable kind to check.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-1 | The guardrail lock: `--update` for this feature also accepts the four pre-existing ontology rewordings. Accept them, or update only this feature's sentences? | Phase 03 |
| O-2 | The kind restriction (01/4): enforce it in text only, or also in `test_register.py` (the kind is free text in the Test Plan's first line)? | Phase 03 |
| O-3 | The shape of a test-free Test Plan: an empty table, or a table with `none` rows — the register rejects an empty table today. | Phase 03 |
| O-4 | The config upgrade to `version: 5`: which comment lines are inserted (the legend line cannot be edited under the current rule). | Phase 03 |
| O-5 | Add a CI job for `tests/sdd-implementation`? (outside the request; `.github/` is owned by `@speccen/team-leads`) | Phase 03 |
| — | H-1 – H-5 from Phase 01, now with the facts above. | Phase 03 |

<a id="binding-for-phase-03"></a>
## Binding decisions for Phase 03

None taken in this phase: no delegated decision was recorded.
