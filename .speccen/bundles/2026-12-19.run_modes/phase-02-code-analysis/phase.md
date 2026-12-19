---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: Mode vocabulary spans 49 files; behaviour already splits in two branches (Architect decides / delegate decides), so the four modes map onto it — the change is config, vocabulary, one new 01 → 02 path and a migration that breaks today's upgrade rule
---

<a id="phase-top"></a>
# run modes — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="code-analysis"></a>
## Code Analysis

The "code" of this repository is the skill text (markdown instructions), a few standard-library
Python scripts and their unittest suites. The component under analysis is the **workflow-mode
machinery**: how the mode is configured, resolved, asked for at session start, and branched on in
every phase.

### Architecture Overview

**Position.** The mode is owned by the governing skill
(`skills/sdd/sdd-governing-workflow/SKILL.md`): **Configuration** (keys, effective settings,
locks, fail-safe, ownership — `SKILL.md:503-594`), **Session Start Protocol** Step 1 (the Mode
question — `SKILL.md:297-300`), **Gate Enforcement** and **Autonomous Execution**. Procedures live
in references loaded at a trigger: `references/configuration.md` (key reference and templates),
`references/config-upgrade.md` (Step 0 upgrade), `references/autonomous-execution.md` (the
delegate, stop conditions, `stops: proceed`, the gate test, the DD record).

**Dependents.** Six core phase skills branch on the mode through a fixed **Mode behaviour**
section with a `gated` and an `autonomous` paragraph, the latter pointing to the phase's own
`references/autonomous.md` (6 files carry `**\`autonomous\`** — before the phase starts`). The
interview skill branches the answerer on the mode (`sdd-interview/SKILL.md`). The Retrospective
audits delegation "in a bundle that ran any phase `autonomous`". `sdd-reconcile`,
`sdd-remove-bundle`, `arch-data-probe`, the worker agent and the code-review Resolution domain
mention the mode or the DD file.

**Lifecycle.** The mode is chosen once (Step 1 Mode answer → written to the bundle's
`speccen-config.yaml` at creation) and **resolved per phase** at every resume and before every gate
decision, from four files.

**Entry point.** `commands/start.md` is a thin shortcut: it loads the governing skill and passes
`$ARGUMENTS` through only as a feature name (`commands/start.md:16`). There is no parameter
parsing today.

### Behavioural Analysis

**Effective mode, per phase** (`SKILL.md:536-545`, fail-safe `SKILL.md:557-571`): for each phase
the most specific value wins — `phases.<phase>.mode` in bundle local → bundle → project local →
project, then top-level `mode` in the same order, then the default `gated`. `stops` and `fixes`
resolve the same way and only matter when the effective mode is `autonomous`. Locks in committed
files cut the lower files off. Close-out has no `mode` key; it runs under the bundle's effective
mode (`SKILL.md:535`).

**Execution flow — how a run is steered by the mode today:**

```
   ┌──────────────────────────────┐
   │ /speccen:start [feature name]│
   └──────────────┬───────────────┘
                  ▼
   ┌──────────────────────────────┐   version != 5   ┌──────────────────────────┐
   │ Step 0: project file current?├─────────────────▶│ add missing keys only;   │
   └──────────────┬───────────────┘                  │ never change a value     │
                  │ yes                              └────────────┬─────────────┘
                  ▼◀──────────────────────────────────────────────┘
   ┌──────────────────────────────┐   STATE.md exists ┌──────────────────────────┐
   │ Step 2: bundle exists?       ├──────────────────▶│ resume: report effective │
   └──────────────┬───────────────┘                   │ mode + source            │
                  │ no                                └────────────┬─────────────┘
                  ▼                                                │
   ┌──────────────────────────────┐                                │
   │ Step 1 Mode question:        │                                │
   │ gated | autonomous           │                                │
   │ → bundle speccen-config.yaml │                                │
   └──────────────┬───────────────┘                                │
                  ▼◀───────────────────────────────────────────────┘
   ┌──────────────────────────────────────────────┐
   │ per phase: resolve effective mode, stops,    │
   │ fixes (4 files × phase/top-level, locks,     │
   │ fail-safe → gated)                           │
   └──────────────┬───────────────────────────────┘
                  ▼
          ┌───────────────┐
          │ mode?         │
          └───┬───────┬───┘
       gated  │       │ autonomous
              ▼       ▼
 ┌────────────────┐ ┌─────────────────────────────────────────────┐
 │ Architect      │ │ delegate answers (interview → DD-n)         │
 │ answers; phase │ │ open material decision?                     │
 │ ends with a    │ │   stops: ask     → stop round, wait         │
 │ stop; go signal│ │   stops: proceed → take proposal,           │
 │ advances       │ │                    MATERIAL — unconfirmed   │
 └───────┬────────┘ │ hard stop (conditions 2–8) → stop, wait     │
         │          │ gate test (fixes attempts) → pass: advance  │
         │          └──────────────────────┬──────────────────────┘
         ▼                                 ▼
   ┌──────────────────────────────────────────────┐
   │ Phase Transition Protocol → next phase       │
   │ (07 / 08 only on the Architect's request)    │
   └──────────────────────────────────────────────┘
```

**Key observation — the behaviour already has exactly two branches.** Every phase skill branches
on "the Architect decides" (`gated`) versus "the delegate decides" (`autonomous`). The `ask` /
`proceed` difference is **not** in the phase skills: it lives in one place, stop condition 1 and
**Proceeding on a proposal** (`autonomous-execution.md:183-240`). So:

| New mode | Phase-skill branch it takes | Difference handled in |
|---|---|---|
| `interactive` | the `gated` paragraph | — (rename) |
| `guided` | the `gated` paragraph, except leaving Phase 01 | Phase 01's Mode behaviour + the gate test (new) |
| `supervised` | the `autonomous` paragraph | `autonomous-execution.md` stop condition 1 (today's `ask`) |
| `autonomous` | the `autonomous` paragraph | `autonomous-execution.md` stop condition 1 (today's `proceed`) |

**Repair budgets today.** The gate-test budget is `fixes` (`1`–`10`, default `5`, invalid → `1`;
`SKILL.md:563`, ADRs [fix_budget_ceiling_10](../../../decisions/2026-11-11.fix_budget_ceiling_10.md),
[fix_budget_default_5](../../../decisions/2026-11-12.fix_budget_default_5.md)). The test-retry
budget is hard-coded: "retried **at most twice**" (`autonomous-execution.md:195-196`), and the
Phase 03 loop is capped at two iterations in the same sentence.

**Migration today.** `config-upgrade.md` adds missing keys only: "**Never change anything already
there**" (`config-upgrade.md:26`), an added key "keeps the effective setting unchanged", and "**Only
the project file.** The bundle file holds only what differs … neither is ever filled in". Every
upgrade v1 – v5 followed this. **A v6 that rewrites `mode`, removes `stops` and per-phase `mode`,
and renames `fixes` contradicts that rule** — the rule itself has to change (brief §2.3 says so).

**Who may write config files** (`SKILL.md:580-584`): the project file once at creation and at
Step 0 to add keys; the bundle file once at creation, "then only the Architect"; a local file
never on the AI's initiative. → [H-2](../phase-01-feature-analysis/phase.md#h-2) **confirmed**: the
migration may rewrite the project file (Step 0 is the AI's existing write), but writing bundle or
local files would break the ownership rule; mapping them when read does not.

### Data Model

| Structure | Where | Keys relevant here | Cardinality |
|---|---|---|---|
| Project config | `.speccen/speccen-config.yaml` (template `configuration.md` → Templates; copy in README) | `version` (5), `mode`, `stops`, `fixes`, `tests`, `lock`; `phases.<8 phases>.{mode, stops, fixes, tests, model, prototypes, lock}`; `models.<tier>` | 1 per repo; 5 phases take `mode`/`stops`/`fixes` |
| Bundle config | `<bundle>/speccen-config.yaml` | `mode`, `tests` (from the session-start answers), optional `phases:` overrides; **no `version`** | 1 per bundle; 13 bundles in this repo |
| Local configs | `speccen-config.local.yaml` at both levels | anything; git-ignored | 0 – 1 per level |
| Delegated decisions | `<bundle>/delegated-decisions.md`, `type: DelegatedDecisions` | `DD-<n>` entries; Materiality `not material` · `MATERIAL — unconfirmed` (taken under `stops: proceed`) | 0 – ~30 per bundle |

[H-3](../phase-01-feature-analysis/phase.md#h-3) **premise confirmed**: the bundle template carries
no `version` (`configuration.md` → Templates), so a bundle file written under v5 cannot be told from
a v6 one by its content. In this repository every bundle file says `mode: autonomous`; their
effective `stops` came from the project file (`stops: proceed`) except one (`2026-11-05`, `stops: ask`).

### Coding Patterns & Style

- **Single source of truth per rule.** Each rule lives in one section; others point to it
  ("This file is the single source of truth for its content"). Rules always loaded stay in
  `SKILL.md`; procedures move to `references/` with an `**Applies when:**` line.
- **Two-branch Mode behaviour** in every core phase skill, with phase-specific delegated changes in
  `references/autonomous.md` (6 files).
- **Guardrail lock.** `scripts/check_guardrails.py` records every sentence with a guardrail word
  (never, only, must, always, CRITICAL, cannot, absolute) in `scripts/guardrails.lock` (247 lines)
  with its tier; it fails when a locked sentence disappears or a CORE sentence moves to a
  reference. Any rewording of such a sentence needs `--update` as a deliberate lock change.
- **Restated copies.** The README holds a character-for-character copy of the project config
  template, guarded by a string-equality test (lesson
  [readme_restates_config_template](../../../lessons/2026-11-05.readme_restates_config_template.md));
  `ARCHITECTURE.md` restates the modes and resolution (`ARCHITECTURE.md:149-166`); plugin metadata
  carries `"gated"`, `"autonomous"` as keywords.
- **Provenance in records**: "decided under delegation (autonomous)", mode and source in every
  transition entry.
- **Wording**: subjects `[number | text]`; tables, not lists, for anything put to the Architect.

**Test conventions.**
- Python standard library `unittest`, run per area: `python -I -m unittest discover -s tests/<area>`
  (CI: `.github/workflows/code-review.yml`, `arch-ontology.yml`); `python scripts/check_guardrails.py`
  (`guardrails.yml`). Baseline on this branch: `tests/sdd-implementation` OK (40 tests),
  `tests/code-review` OK, `tests/arch-ontology` OK, guardrails `ok`.
- **Skill-text proof tests** (`tests/sdd-implementation/test_skill_text.py`): each test names its
  bundle and `T-<n>`, reads only the section, table row or fenced block its plan row names
  (`section`, `table_row`, `fenced`, `fold`), and asserts exact sentences. Lesson
  [text_checks_read_their_place](../../../lessons/2026-11-11.text_checks_read_their_place.md).
- **Tests pinning text this change alters** (durable Proof tests of earlier bundles):
  `TemplateVersionTest` asserts `version: 5` and Step 0's "(`5`)" (`test_skill_text.py:197`, `:212`);
  `SpecificationTestPlanTest` asserts "that is a stop in `autonomous` mode and a question to the
  Architect in `gated` mode" (`:140`); `ArchitectOnlyTest` reads `configuration.md` → Keys, which this
  change rewrites. `test_test_register.py:108` uses `mode: gated` only as a filler key (the register
  reads only `tests` — `test_register.py:186`), so it is unaffected.
- No mocking; fixtures are temporary directories.

<a id="conventions"></a>
## Project Conventions Confirmation

#### `.claude/`
**Read:** ✓ — the folder exists and is empty. No `CLAUDE.md` or `AGENTS.md` at the repository root.

#### `.github/SECURITY.md`
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."  
**Architecture Boundaries:** N/A  
**Technology Constraints:** calendar-based versions `YY.MDD.N`; security fixes only on the latest release  
**Naming Conventions:** N/A  
**Critical Workflows:** private vulnerability reporting via the Security tab  
**Hard Constraints:** in scope — "Instructions or commands that could cause an assistant to run unintended or destructive actions"; "Prompt-injection weaknesses in the skills and workflows". Relevant here: a new `--mode` parameter is input to the start command and must not widen what an assistant does on its own.

#### `.github/workflows/*.yml` and `CODEOWNERS` (not `.md`; read for workflows)
**Critical Workflows:** CI runs the three unittest suites, the guardrail check and a version bump on merge (`bump-version.yml` rewrites `.claude-plugin/plugin.json` and `marketplace.json`).

**Durable store (prior art and fences).** Standing decisions that bind this change:
[fix_budget_ceiling_10](../../../decisions/2026-11-11.fix_budget_ceiling_10.md) and
[fix_budget_default_5](../../../decisions/2026-11-12.fix_budget_default_5.md) (the gate budget's range,
default and invalid value — carry over to `repairs.gate`);
[fix_progress_by_breaches](../../../decisions/2026-11-11.fix_progress_by_breaches.md) and
[record_repair_is_not_a_stop](../../../decisions/2026-11-15.record_repair_is_not_a_stop.md) (unchanged,
renamed budget only); [labels_travel_inside_subjects](../../../decisions/2026-11-15.labels_travel_inside_subjects.md).
Lessons: README restates the config template; text checks read their place; run error-case text
checks on the planned text before Phase 04 closes.

### Performance Characteristics

Not applicable in the runtime sense: the mode is resolved by reading at most four small YAML files
per phase, as text. One cost that matters for skill text: the always-loaded `SKILL.md` grows with
every rule kept CORE; the guardrail lock forbids moving a CORE rule out. A change that **removes**
per-phase `mode`/`stops`/`fixes` shrinks resolution from 3 keys × (phase + top) × 4 files to 1 key ×
4 files.

### Relationship to Similar Components

- **Audit and code skills** (`audit-maturity`, `code-documentation`) describe themselves as a
  "gated workflow": they have **no mode key**; "gated" describes their own fixed review gates.
  The interview skill's "Outside a bundle" section says "**`gated` only.** The Architect answers"
  (`sdd-interview/SKILL.md:43`) — there `gated` names the mode value.
- **Other uses of the word gate** that are a different concept: the gate test, Gate Enforcement,
  "evidence-gated" (`ARCHITECTURE.md:137`), "properly gated" debug mode (code-review security
  checklist), "stops" as a verb in code-review references.
- → [H-4](../phase-01-feature-analysis/phase.md#h-4) **partly confirmed**: the uses separate cleanly
  by meaning, but "gated workflow" in the audit and code skills is descriptive, not the mode value —
  whether to rename it is a Phase 03 decision, not a mechanical one.
- **README "Two setups worth knowing"** (`README.md:420-440`) documents per-phase overrides,
  including "The delegate analyses; you own the specification and the accept" (`mode: autonomous`
  with `specification` and `implementation` gated and locked). With per-phase `mode` removed
  ([log.md 10:05](../log.md): "we do no longer need per phase mode overrides, I think"), this setup has
  no equivalent among the four modes.

### Template Structure

The project config template (`configuration.md` → Templates) and its README copy are the only
templates touched: top-level block with comment legend, a per-phase legend above `phases:`, eight
phase entries, `models:`. The bundle template has two keys and a commented example that uses
`phases.specification.mode` / `stops`.

### Known Issues & Code Commentary

No `TODO`, `FIXME` or `HACK` in the files under analysis (the only hits are checklist text about
such markers). Relevant inline commentary, verbatim:
- "`stops` … It has no effect in a `gated` phase." (`configuration.md`, Keys → which phases) — the
  silent `gated + proceed` the brief names.
- "Close-out has no exit gate and no `mode` key: it runs under the bundle's effective `mode`."

<a id="outcome"></a>
## Executive Summary

**Dominant finding:** the behaviour already splits into exactly two branches — the Architect
decides, or the delegate decides — and the only place `ask`/`proceed` differ is stop condition 1 in
`autonomous-execution.md`. The four modes therefore map onto the existing structure: `interactive` and
`guided` take the Architect branch, `supervised` and `autonomous` the delegate branch with condition 1
fixed per mode. Only `guided`'s 01 → 02 exit is new behaviour.

**Root of the risk:** the migration. Every upgrade so far only added keys ("Never change anything
already there"), and the AI may not write bundle or local config files. A v6 that rewrites values
must change that rule for the project file, and can reach bundle and local files only by **mapping
them when read** — which needs a way to tell a v5 bundle file from a v6 one, as bundle files carry no
version.

**Key insight:** the work is wide but shallow — 49 files name the vocabulary (27 of them in
`skills/sdd`), with restated copies in README, ARCHITECTURE, plugin metadata and the guardrail lock,
and three durable text tests that pin the old wording. Width, not structure, is the cost.

<a id="open-items"></a>
## Open Items

<a id="o-1"></a>
- **O-1 — Which checks does this repository run?** — **settled**: three unittest suites and the guardrail check (Test conventions). Carried to Phase 04 for the Test Plan.
<a id="o-2"></a>
- **O-2 — Bundle and local config files in the migration** — facts settled: [H-2](../phase-01-feature-analysis/phase.md#h-2) confirmed by the ownership rule (`SKILL.md:580-584`). Decision in Phase 03.
<a id="o-3"></a>
- **O-3 — Telling a v5 bundle file from a v6 one** — premise confirmed (no `version` in bundle files). Decision in Phase 03.
<a id="o-4"></a>
- **O-4 — Reach of the `gated` rename** — inventory done (Relationship to Similar Components). Decision in Phase 03: the interview skill's "`gated` only" (mode value) vs. "gated workflow" in audit and code skills (descriptive).
<a id="o-5"></a>
- **O-5 — Acceptance** — Phase 04.
<a id="o-6"></a>
- **O-6 — The README setup "the delegate analyses; you own the specification and the accept" is lost** with per-phase `mode`. Phase 03: record it as an accepted consequence of the Architect's decision, or keep a narrower mechanism. New in Phase 02.
<a id="o-7"></a>
- **O-7 — The test-retry budget and the Phase 03 iteration cap share one sentence** (`autonomous-execution.md:195-196`). `repairs.tests` replaces the retry count only; whether the Phase 03 cap stays hard-coded is a Phase 03 decision. New in Phase 02.

No open question blocks Phase 03, and none needs a decision in this phase.

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

None recorded in this phase (no decision was taken; the open items go to Phase 03).
