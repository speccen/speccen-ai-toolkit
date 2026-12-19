---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Six implementation phases — failing text tests first, then governing skill and references, phase skills, the decisions-file rename, docs and the start command, lock and validation; 13 planned tests at level light
---

<a id="phase-top"></a>
# run modes — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions applied

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="interview"></a>
## Interview

Mode: `autonomous` (bundle config); `stops: proceed` (project config). Phases 01–03 settled the design;
four plan-level choices remained, each answered from the basis.

**Round 1**

| # | Question | depends on | proposed | answer |
|---|---|---|---|---|
| 04/1 | Does the renamed decisions file also change its frontmatter `type` to `Decisions`? | — | binding (B-1) — record as ADR: yes | delegate: yes — basis: brief §2.4 (the file covers the Architect's decisions too); [DD-11](../delegated-decisions.md#dd-11) naming logic — [DD-12](../delegated-decisions.md#dd-12) — ADR [decisions_file_type_renamed](../adrs/2026-12-19.decisions_file_type_renamed.md) |
| 04/2 | Do the new text tests go in `tests/sdd-implementation/test_run_modes.py`, next to the existing skill-text tests? | — | yes | delegate: yes — basis: Phase 02 Test conventions — [DD-13](../delegated-decisions.md#dd-13) |
| 04/3 | Are the earlier bundles' Proof tests that pin the old wording updated to the new wording, keeping their strength? | — | yes | delegate: yes — basis: brief §2.1 – §2.4 change that text; Invariant 10 forbids weakening, not following a changed requirement — [DD-14](../delegated-decisions.md#dd-14) |
| 04/4 | Is a CI workflow for `tests/sdd-implementation` added in this bundle? | — | no — reported as not covered | delegate: no — basis: brief §3 scope; Phase 02 (no workflow runs that suite) — [DD-15](../delegated-decisions.md#dd-15) |

<a id="implementation-plan"></a>
## Implementation Plan

### Proposed Changes Summary

**Created**
- `tests/sdd-implementation/test_run_modes.py` — Proof text tests T-1 … T-13.
- `skills/sdd/sdd-governing-workflow/references/delegated-execution.md` (renamed from `autonomous-execution.md`, then edited).
- `skills/sdd/sdd-<phase>/references/delegated.md` for feature-analysis, code-analysis, compliance-review, specification, implementation, close-out (renamed from `references/autonomous.md`, then edited).

**Modified**
- `skills/sdd/sdd-governing-workflow/SKILL.md` — Identity, Reference files table, folder layout, frontmatter types, Phase-to-Skill map wording, Structured questions, Session Start (Step 0 `6`, Step 1 Mode question + `--mode`, Step 3 resume rule), Phase Transition, Gate Enforcement (table, material decisions, binding), Configuration (keys, effective settings, fail-safe, ownership, v5 reading), Extensions, the delegated-mode section, Prompt Log examples, `index.md` template, Tests (level rule), Durable Store, Invariants 1, 3, 11, 12, 15.
- `references/configuration.md` (Keys, modes, templates — project `version: 6`, bundle `version: 6`), `references/config-upgrade.md` (version-6 rewrite section), `references/bundle-creation.md`, `references/subagent-execution.md`, `references/extensions.md`, `references/adr-scribing.md`, `references/durable-store.md`, `references/durable-store-entries.md`.
- Phase skills `sdd-feature-analysis`, `sdd-code-analysis`, `sdd-compliance-review`, `sdd-specification`, `sdd-implementation`, `sdd-close-out` (Mode behaviour; `guided` in 01), `sdd-interview`, `sdd-retrospective`, `sdd-reference`, `sdd-reconcile`, `sdd-remove-bundle`.
- `skills/arch/arch-data-probe/SKILL.md`, `skills/code/code-review/references/domains/resolution/INTENT.md`, `agents/speccen-worker.md` (only where they name the mode or the decisions file).
- `commands/start.md` (argument hint and `--mode` pass-through).
- `README.md` (modes, autonomous section, config block, bundle template, setups), `ARCHITECTURE.md` (modes, layout, Configuration section), `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` (descriptions keep "phase-gated"; keywords).
- `tests/sdd-implementation/test_skill_text.py` — path constants and the pinned wording that changes ([DD-14](../delegated-decisions.md#dd-14)).
- `scripts/guardrails.lock` — regenerated with `--update` after the text is final.

**Deleted** — `references/autonomous-execution.md` and the six `references/autonomous.md` (by `git mv`, history kept).

**Patterns.** Introduced: a mode-keyed stop condition 1; a `guided` exit; a `repairs:` block; a value-rewriting upgrade; read-time mapping of unversioned files. Replaced: `mode` × `stops` × `fixes` per phase.

**Data stores whose structure changes:** None (the config files are text; no database).

### Target-State Execution Flow

Changed against the [current-state flow](../phase-02-code-analysis/phase.md#code-analysis): Step 0 rewrites a v5 project
file; Step 1 takes `--mode` or asks four options; resolution reads one `mode` (no per-phase), maps
unversioned files; `guided` leaves 01 by the gate test; condition 1 keys on the mode; budgets come from `repairs:`.

```
   ┌──────────────────────────────────────┐
   │ /speccen:start [--mode M] [feature]  │
   └──────────────────┬───────────────────┘
                      ▼
   ┌──────────────────────────────┐  version 5   ┌──────────────────────────────────┐
   │ Step 0: project file version?├─────────────▶│ rewrite to v6: map mode, keep    │
   └──────────────┬───────────────┘              │ v5-stops, fixes→repairs.gate,    │
                  │ 6                            │ drop stops + per-phase mode/stops│
                  ▼◀─────────────────────────────┤ /fixes; one line per rewrite     │
                                                 └──────────────────────────────────┘
   ┌──────────────────────────────┐  exists   ┌─────────────────────────────────────┐
   │ Step 2: bundle exists?       ├──────────▶│ resume; --mode ≠ bundle mode →      │
   └──────────────┬───────────────┘           │ one line, ignored                   │
                  │ no                        └──────────────────┬──────────────────┘
                  ▼                                              │
   ┌──────────────────────────────┐                              │
   │ --mode given and valid?      │                              │
   └───┬──────────────────────┬───┘                              │
    no │                  yes │                                  │
       ▼                      ▼                                  │
 ┌───────────────┐  ┌──────────────────────┐                     │
 │ Mode question:│  │ use it (factory or   │                     │
 │ 4 options     │  │ unknown: one line,   │                     │
 └──────┬────────┘  │ then ask)            │                     │
        │           └──────────┬───────────┘                     │
        ▼                      ▼                                 │
   ┌──────────────────────────────────────┐                      │
   │ bundle speccen-config.yaml:          │                      │
   │ version: 6, mode, tests              │                      │
   └──────────────────┬───────────────────┘                      │
                      ▼◀─────────────────────────────────────────┘
   ┌──────────────────────────────────────────────────────┐
   │ resolve mode: top-level only, 4 files, locks;        │
   │ unversioned file → v5 mapping (own stops, else       │
   │ project v5-stops, else ask); invalid → interactive   │
   └──────────────────┬───────────────────────────────────┘
                      ▼
            ┌────────────────────┐
            │ mode?              │
            └─┬──────┬──────┬────┘
 interactive/ │      │      │ supervised / autonomous
   guided     │      │      ▼
              │      │   ┌─────────────────────────────────────────┐
              │      │   │ delegate decides (DD-n in decisions.md) │
              │      │   │ open material decision:                 │
              │      │   │   supervised → stop round, wait         │
              │      │   │   autonomous → proposal, MATERIAL —     │
              │      │   │                unconfirmed              │
              │      │   │ hard stop 2–8 → stop, wait              │
              │      │   │ gate test (repairs.gate) → advance      │
              │      │   │ test retry (repairs.tests)              │
              │      │   └───────────────────┬─────────────────────┘
              ▼      │ guided, leaving 01     │
 ┌──────────────────┐│ ┌────────────────────┐ │
 │ Architect answers││ │ closing "yes" +    │ │
 │ go signal        ││ │ gate test pass →   │ │
 │ advances         ││ │ Phase 02, no go    │ │
 └────────┬─────────┘│ └─────────┬──────────┘ │
          ▼          ▼           ▼            ▼
   ┌──────────────────────────────────────────────┐
   │ Phase Transition → next phase                │
   │ (07 / 08 only on the Architect's request)    │
   └──────────────────────────────────────────────┘
```

### Strategy Evaluation

One viable approach: Phase 02 showed the behaviour already has two branches, so the modes map onto them
(Phase 03 → Deepened understanding). No prototype was run; no alternative strategy was evaluated.

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| [2026-12-19.decisions_file_type_renamed](../adrs/2026-12-19.decisions_file_type_renamed.md#decision) | PENDING | B-1 | Does the renamed decisions file change its type to Decisions? |

### Implementation Phases

#### Phase 1: Failing text tests ⬜

**Why:** The Proof tests must exist and fail before the text changes, so each one fails on its assertion
— source: governing skill → Tests ("Seen to fail"); Phase 02 Test conventions.

##### 1.1 New tests
- [ ] Create `tests/sdd-implementation/test_run_modes.py` with the helpers of `test_skill_text.py` (`text_of`, `section`, `fold`, `table_row`, `fenced`) and path constants for the renamed files.
- [ ] Write T-1 … T-13 as the Test Plan states, each with the marker comment `# 2026-12-19.run_modes/T-<n>`.
- [ ] Run `python3 -I -m unittest discover -s tests/sdd-implementation -p 'test_run_modes.py'`; record each test red, for the right reason (an assertion or a missing file), in the `test-runs` table.

##### 1.2 Build and Validate
- [ ] The other suites still pass: `tests/code-review`, `tests/arch-ontology`, `test_skill_text.py`, `test_test_register.py`, `test_marker_search.py`.

#### Phase 2: Governing skill and its references ⬜

**Why:** The governing skill owns the mode, so every phase skill follows it; it changes first — source:
[Phase 02 → Architecture Overview](../phase-02-code-analysis/phase.md#code-analysis).

##### 2.1 Rename the delegated-mode reference
**Why:** `git mv` keeps the history of the file the guardrail lock tracks — source: [DD-11](../delegated-decisions.md#dd-11).
- [ ] `git mv references/autonomous-execution.md references/delegated-execution.md`; update its `**Applies when:**` line to name the delegated modes.
- [ ] Update every link to it (governing skill, phase skills, tests' constants).

##### 2.2 `SKILL.md` → Configuration
- [ ] Key table: `mode` → `` `interactive` · `guided` · `supervised` · `autonomous` (`interactive`) `` at top level only; remove `stops` and `fixes` rows; add `repairs.gate`, `repairs.tests`, `repairs.retrospective` with ranges and defaults (planned text C-1).
- [ ] Effective settings: `mode` resolves from the top-level key only (bundle local → bundle → project local → project → default); `repairs.*` likewise; `tests`, `model`, `prototypes`, `lock` keep per-phase resolution.
- [ ] Fail-safe: "every doubt resolves to `interactive`"; invalid `mode` → `interactive`; invalid `repairs.gate` → `1`, `repairs.tests` → `1`, `repairs.retrospective` → `0` ([DD-10](../delegated-decisions.md#dd-10)); an unreadable file → the bundle runs `interactive`.
- [ ] Ownership: Step 0 may rewrite the project file for the version-6 upgrade only ([DD-5](../delegated-decisions.md#dd-5)).
- [ ] New paragraph **Files written before version 6**: an unversioned bundle or local file is mapped when read, never rewritten, reported once per session (planned text C-2; [DD-6](../delegated-decisions.md#dd-6)).
- [ ] Remove "Close-out runs under the bundle's effective `mode`" per-phase wording; the run's mode governs every phase.

##### 2.3 `SKILL.md` → Session Start, transitions, gates
- [ ] Step 0: current version `6`.
- [ ] Step 1 Mode question: four options with descriptions (planned text S-1); `--mode <value>` answers it at bundle creation; `factory` or an unknown value: one line, then ask.
- [ ] Step 3 resume: a `--mode` that differs from the bundle's mode is reported in one line and ignored ([DD-3](../delegated-decisions.md#dd-3)); resume summary names the mode and its source.
- [ ] Phase Transition step 4 and Prompt Log examples: `· mode: interactive (bundle config)` / `· mode: autonomous (bundle config)`.
- [ ] Gate Enforcement: "apply whenever the run's mode is `interactive` or `guided`"; FEATURE ANALYSIS → CODE ANALYSIS row: "Architect has signalled readiness (`interactive`); closing "yes" and passed gate test (`guided`)"; Material decisions and Binding decisions name the modes.
- [ ] Identity, Structured questions, Extensions, Tests (level rule), Durable store, Invariants 1, 3, 11, 12, 15: `gated` → `interactive` (or "`interactive` or `guided`" where the Architect decides), `autonomous` → "a delegated mode" where it means any delegated mode.

##### 2.4 `SKILL.md` → layout and records
- [ ] Folder layout and frontmatter table: `decisions.md` (`type: Decisions`) — "optional; written in a delegated mode, and for fence records from #62"; `index.md` template row `[decisions](./decisions.md) | Decisions | …`.
- [ ] Section heading **Autonomous Execution** → **Delegated Execution**, pointing to `delegated-execution.md`.

##### 2.5 `delegated-execution.md`
- [ ] "The delegate" and "Skills write the Architect or its delegate": the delegate acts in `supervised` and `autonomous` (and `factory`, #63).
- [ ] Stop condition 1: "… — unless the mode is `autonomous` (see **Proceeding on a proposal**)"; **Proceeding on a proposal** opens "In `supervised` condition 1 is a stop. In `autonomous` you do not halt …" (planned text D-1).
- [ ] Stop condition 6: "a planned test still fails after `repairs.tests` reverts and retries (default 2)"; the Phase 03 cap as its own sentence: "the Phase 03 loop runs at most two iterations" ([DD-9](../delegated-decisions.md#dd-9)).
- [ ] Gate test: budget `repairs.gate` (default 5) instead of `fixes`; the attempt log line reads `fix attempt <n> of <repairs.gate>`.
- [ ] Record template: file `decisions.md`, `type: Decisions`, description "Decisions taken under delegation — review, adopt or override"; Materiality `MATERIAL — unconfirmed` "(taken under `autonomous`)"; provenance "decided under delegation (<mode>)".
- [ ] Binding decisions: "It does not stop the run in `supervised` or `autonomous`."

##### 2.6 Other references
- [ ] `configuration.md`: Keys (as 2.2), the modes list (four modes, one paragraph each), which phases take which key (no `mode`/`stops`/`fixes` per phase), the level rule wording, templates (project v6 block with the `repairs:` block and `v5-stops` absent in a new file; bundle template `version: 6`, `mode`, `tests`, example without per-phase `mode`).
- [ ] `config-upgrade.md`: new section **Upgrading to version 6 — the one upgrade that rewrites** (planned text U-1) with the mapping table, `v5-stops`, removed keys, the Step 0 line; amend "Never change anything already there" with "— except the version-6 upgrade below"; the absence-value list names `mode: interactive`, `repairs.*` defaults.
- [ ] `bundle-creation.md`: bundle file written with `version: 6`.
- [ ] `subagent-execution.md`, `extensions.md`, `adr-scribing.md`, `durable-store.md`, `durable-store-entries.md`: mode words and the decisions file name.

##### 2.7 Build and Validate
- [ ] T-1, T-2, T-3, T-6, T-7, T-8, T-9 green; `python3 scripts/check_guardrails.py` is expected to fail until Phase 6 (sentences moved) — record the count.

#### Phase 3: Phase skills ⬜

**Why:** Each phase skill branches on the mode through its Mode behaviour section, so each follows the
governing skill — source: [Phase 03 → Deepened understanding](../phase-03-compliance-review/phase.md#domain).

##### 3.1 Rename the per-phase references
- [ ] `git mv` each `references/autonomous.md` → `references/delegated.md` (six skills); first line "**Applies when:** the run's mode is a delegated mode (`supervised` or `autonomous`)".

##### 3.2 Mode behaviour sections
- [ ] In each of the six skills: "**`interactive` and `guided`** — Steps … apply as written" and "**Delegated modes (`supervised`, `autonomous`)** — before the phase starts, read [`references/delegated.md`] …"; the hand-off notes "*In a delegated mode see Mode behaviour*".
- [ ] `sdd-feature-analysis`: a `guided` paragraph (planned text F-1, [DD-1](../delegated-decisions.md#dd-1), [DD-2](../delegated-decisions.md#dd-2)); Quality Criteria: "`interactive` / `guided`: the Architect answered "yes" …", "`guided` and delegated modes: `## Delegate gate check` …"; "What Phase 01 Does NOT Do" names `guided`.
- [ ] `sdd-compliance-review`: prototypes "delegated modes only".

##### 3.3 Other skills
- [ ] `sdd-interview`: answerer per mode; "Outside a bundle … **`interactive` only.**" ([DD-7](../delegated-decisions.md#dd-7)); review round and stop rounds name delegated modes.
- [ ] `sdd-retrospective`: "in a bundle that ran in a delegated mode"; reads `decisions.md` (or `delegated-decisions.md` in an older bundle).
- [ ] `sdd-close-out`, `sdd-reference`, `sdd-reconcile`, `sdd-remove-bundle`, `arch-data-probe`: mode words and the decisions file.

##### 3.4 Build and Validate
- [ ] T-5, T-10 (skills part) green; `test_skill_text.py` updated per [DD-14](../delegated-decisions.md#dd-14) and green.

#### Phase 4: The decisions file ⬜

**Why:** The file name and type appear in the governing skill, the references, the retrospective and the
code-review Resolution domain; one pass keeps them consistent — source: brief §2.4; [DD-12](../delegated-decisions.md#dd-12).

##### 4.1 Rename everywhere
- [ ] Every `delegated-decisions.md` → `decisions.md` and `DelegatedDecisions` → `Decisions` in skills, README, ARCHITECTURE, `INTENT.md` (row: "`decisions.md` (`delegated-decisions.md` in older bundles) | context only …").
- [ ] Fallback sentence in the governing skill and `delegated-execution.md`: "A bundle created before version 6 keeps `delegated-decisions.md`; read it when `decisions.md` is absent."

##### 4.2 Build and Validate
- [ ] T-12 green.

#### Phase 5: Start command and documentation ⬜

**Why:** README, ARCHITECTURE and plugin metadata restate the modes and the config template; a change
that edits only the skills leaves them contradicting it — source: lesson
`2026-11-05.readme_restates_config_template`.

##### 5.1 `commands/start.md`
- [ ] `argument-hint`: `"[--mode interactive|guided|supervised|autonomous] ['<feature-name>']"`; body: pass `--mode` and the feature name through to the Session Start Protocol.

##### 5.2 README and ARCHITECTURE
- [ ] README "Mode" section: four modes, one line each; "Autonomous mode" section → "Delegated modes" naming `supervised` and `autonomous`; config block = the new template; bundle template; "Two setups worth knowing" replaced per [DD-8](../delegated-decisions.md#dd-8) (one `autonomous` + `prototypes: 2` example; one `guided` example).
- [ ] ARCHITECTURE "Configuration — the workflow mode": four modes, one mode per run, `repairs:`; layout row `decisions.md`; "gated phases" wording where it names the mode.

##### 5.3 Plugin metadata and worker
- [ ] `plugin.json`, `marketplace.json`: keywords `interactive`, `guided`, `supervised`, `autonomous` (no `gated`); descriptions keep "phase-gated" ([DD-7](../delegated-decisions.md#dd-7)).
- [ ] `agents/speccen-worker.md`: only if it names the mode value.

##### 5.4 Build and Validate
- [ ] T-4, T-13 green.

#### Phase 6: Guardrail lock and full validation ⬜

**Why:** The lock fails while locked sentences have moved; it is regenerated once, after the text is final,
as a deliberate change — source: [Phase 02 → Coding Patterns](../phase-02-code-analysis/phase.md#code-analysis).

##### 6.1 Lock
- [ ] Review the `--update` diff: every removed locked sentence is replaced by its renamed form or removed on purpose (per-phase `mode`/`stops`/`fixes`); no CORE rule moved to a reference.
- [ ] `python3 scripts/check_guardrails.py --update`, then `python3 scripts/check_guardrails.py` → `ok`.

##### 6.2 Full validation
- [ ] T-11 green; all of T-1 … T-13 green.
- [ ] `python3 -I -m unittest discover -s tests/sdd-implementation`, `-s tests/code-review`, `-s tests/arch-ontology` all OK.
- [ ] Leftover scan: `git grep -n -E 'stops: (ask|proceed)|\bfixes:|phases\.<phase>\.(mode|stops|fixes)' -- skills commands README.md ARCHITECTURE.md` hits only the version-6 upgrade text in `config-upgrade.md`.
- [ ] `test_register.py sync --final` for this bundle exits 0.

### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| A missed restated copy contradicts the new rules (49 files) | High | T-10 exhaustive scan for `gated` as a mode value; T-13 README template equality; 6.2 leftover scan |
| The lock update hides a rule that was dropped by accident | High | 6.1 reviews every removed locked sentence before `--update` |
| A v5 bundle resumed after the upgrade changes behaviour | Medium | `v5-stops` kept ([DD-6](../delegated-decisions.md#dd-6)); T-8, T-9 pin the mapping text |
| Renamed reference files break links | Medium | the guardrail wiring check (links resolve), T-11 |
| This bundle runs on the skills it rewrites | Low | the session keeps the instructions it loaded; phase transitions after Phase 05 follow the loaded text; noted in Phase 05 |

<a id="test-plan"></a>
#### Test Plan

Test Plan — kind feature, profile default, level light.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | `configuration.md` → Keys; `SKILL.md` → Configuration key table and Effective settings | text | proof-1 | R-1 | first | — | the `mode` rows list `` `interactive` · `guided` · `supervised` · `autonomous` ``; the governing row's default is `` (`interactive`) ``; the fail-safe reads "every doubt resolves to `interactive`" and "A `mode` value that is present but invalid is `interactive`" |
| T-2 | `configuration.md` → Keys and Templates; `SKILL.md` → Effective settings | text | proof-1 | R-2 | first | — | no `stops`, `fixes`, `phases.<phase>.mode`, `phases.<phase>.stops` or `phases.<phase>.fixes` row; the project template has no `stops:` or `fixes:` line and no `mode:` under `phases:`; Effective settings resolves `mode` from the top-level key only |
| T-3 | `SKILL.md` → Session Start Step 1 and Step 3 | text | proof-1 | R-3 | first | — | the Mode question lists `interactive`, `guided`, `supervised`, `autonomous` with one description each; `--mode` answers it at bundle creation; `factory` or an unknown value is refused in one line; Step 3 says a different `--mode` on resume is reported in one line and ignored |
| T-4 | `commands/start.md` | text | proof-1 | R-3 | first | — | the `argument-hint` names `--mode interactive\|guided\|supervised\|autonomous`; the body passes `--mode` through to the Session Start Protocol |
| T-5 | `sdd-feature-analysis/SKILL.md` → Mode behaviour; `SKILL.md` → Gate Enforcement table | text | proof-1 | R-4 | first | — | a `guided` paragraph keeps the closing question, starts Phase 02 after its "yes" and a passed gate test with no go signal, writes `## Delegate gate check`, repairs within `repairs.gate`, then stops for the Architect; the FEATURE ANALYSIS → CODE ANALYSIS row names `guided` |
| T-6 | `delegated-execution.md` → Stop conditions, Proceeding on a proposal, record template | text | proof-1 | R-5 | first | — | condition 1 reads "unless the mode is `autonomous`"; Proceeding on a proposal says condition 1 is a stop in `supervised`; the Materiality row reads `` `MATERIAL — unconfirmed` (taken under `autonomous`) ``; no `stops:` remains in the file |
| T-7 | `configuration.md` → Keys; `SKILL.md` → fail-safe; `delegated-execution.md` → condition 6 and Gate test | text | proof-1 | R-6 | first | — | rows `repairs.gate` (`1` – `10`, default `5`), `repairs.tests` (`1` – `5`, default `2`), `repairs.retrospective` (`0` – `5`, default `2`, `factory` only); invalid values count as `1`, `1`, `0`; condition 6 names `repairs.tests`; "at most two iterations" for Phase 03 is its own sentence; the gate budget is `repairs.gate` |
| T-8 | `config-upgrade.md` → Upgrading to version 6; `configuration.md` → project template; `SKILL.md` → Step 0 | text | proof-1 | R-7 | first | — | the section maps `gated` → `interactive`, `autonomous` + `ask` (also with `stops` missing) → `supervised`, `autonomous` + `proceed` → `autonomous`, `fixes` → `repairs.gate`; keeps `v5-stops`; reports one line per removed per-phase key; the add-only rule names this upgrade as its one exception; the template has `version: 6`; Step 0 says (`6`) |
| T-9 | `SKILL.md` → Configuration → Files written before version 6; `configuration.md` → bundle template | text | proof-1 | R-8 | first | — | an unversioned bundle or local file is mapped when read with its own `stops`, else the project's `v5-stops`, else `ask`; it is never rewritten; the mapping is reported once per session; the bundle template holds `version: 6` |
| T-10 | every file under `skills/`, `commands/`, `agents/`, `README.md`, `ARCHITECTURE.md`, `.claude-plugin/` | text | proof-1 | R-9 | first | — | the exhaustive scan for `` `gated` `` finds hits only in `config-upgrade.md` (the mapping); `sdd-interview` says "**`interactive` only.**"; plugin keywords hold `interactive`, `guided`, `supervised` and not `gated`; "a gated workflow" in `audit-maturity` and `code-documentation` is unchanged |
| T-11 | `skills/sdd/**/references/`; `scripts/check_guardrails.py` | integration | proof-1 | R-10 | first | — | `delegated-execution.md` and six `references/delegated.md` exist; no `autonomous-execution.md` and no `references/autonomous.md`; the guardrail check exits 0 with `ok` |
| T-12 | `SKILL.md` → folder layout, frontmatter table, `index.md` template; `delegated-execution.md` → record; `INTENT.md` | text | proof-1 | R-11 | first | — | the layout lists `decisions.md`; the record template has `type: Decisions`; one sentence says an older bundle keeps `delegated-decisions.md`, read when `decisions.md` is absent; the `INTENT.md` row names `decisions.md`; no other `delegated-decisions.md` remains in `skills/` |
| T-13 | `README.md` → The project defaults and Bundle overrides | text | proof-1 | R-12 | first | — | the README block between its fences equals the configuration template block; no `stops:` line and no per-phase `mode:` in the README examples; the "you own the specification and the accept" setup is gone |

- At level `light` no row needs a mutant check; every row is still seen red first.
- Every text check reads only the place its row names (lesson `text_checks_read_their_place`); T-10 is
  the one exhaustive scan and states its scope.
- Planned changes to existing Proof tests ([DD-14](../delegated-decisions.md#dd-14)), not rows of this table:
  `test_skill_text.py` path constants (`AUTONOMOUS_EXECUTION`, `SPECIFICATION_AUTO`, `IMPLEMENTATION_AUTO`),
  `TemplateVersionTest` (`version: 6`, Step 0 `6`), `SpecificationTestPlanTest` (the stop sentence with the
  new mode words), and any `ArchitectOnlyTest` / `ConfigurationKeyTest` assertion whose quoted sentence changes
  wording — each keeps what it asserts, in the new words.

**Behaviours to cover:** the fail-safe direction (T-1, T-7 invalid values); the removed keys (T-2); refusal
of `factory` and unknown `--mode` values, and resume with a different `--mode` (T-3); `guided`'s repair-then-stop
path (T-5); condition 1 per mode (T-6); the migration's edge — `stops` missing anywhere (T-8); read-time
mapping without rewrite (T-9); the leftover vocabulary (T-10); broken links after renames (T-11); the
older-bundle fallback (T-12); the README copy (T-13).

<a id="not-covered"></a>
**Not covered:** that an agent follows the new text at run time — the text checks prove the text, not the
behaviour of a host following it; the migration is performed by the agent from text, so no test runs a
v5 → v6 rewrite on a real file; `tests/sdd-implementation` is not run by CI ([DD-15](../delegated-decisions.md#dd-15)) —
it runs locally in Phase 05; the `guided` exit is not exercised end to end; text outside the scanned folders
(earlier bundles, the durable store) keeps the old words by design.

**Coverage intent:** qualitative — every requirement R-1 … R-12 has its Proof row; the fail-safe, the
migration edge, the refusal paths and the renames are covered.

The Test Plan is approved as part of the Implementation Plan, under delegation (autonomous). In Phase 05 the
planned tests must be written and passing before the accept (only the Architect may waive a planned test,
recorded as a deviation).

#### Deviations Protocol

> "Any deviation from this Implementation Plan during Phase 05 must be:
> 1. Stopped immediately
> 2. Documented in `phase-05-implementation/phase.md` under the `deviations` anchor
> 3. Reviewed by the Architect before implementation continues"

In `autonomous` mode, step 3 is the delegate's decision within the limits of
`sdd-implementation/references/autonomous.md`.

<a id="appendix"></a>
### Appendix — planned text

**C-1** (`SKILL.md` → Configuration key table, new and changed rows):

> | `mode` | `interactive` · `guided` · `supervised` · `autonomous` (`interactive`) — top level only | — (one mode per run) |
> | `repairs.gate` | `1` – `10` (`5`) — delegated modes and `guided`'s Phase 01 | — (top level) |
> | `repairs.tests` | `1` – `5` (`2`) — delegated modes | — (top level) |
> | `repairs.retrospective` | `0` – `5` (`2`) — `factory` only; read by no mode until then | — (top level) |

**C-2** (`SKILL.md` → Configuration, new paragraph **Files written before version 6**):

> A bundle file or a local file without `version: 6` was written before version 6. Map it when you read
> it, and never rewrite it: `mode: gated` is `interactive`; `mode: autonomous` is `supervised` when its
> effective `stops` is `ask` and `autonomous` when it is `proceed` — its effective `stops` is the file's own
> `stops`, else the project file's `v5-stops`, else `ask`; `fixes: n` is `repairs.gate: n`; per-phase
> `mode`, `stops` and `fixes` are ignored. Say once per session, in one line, which file was mapped to what.

**S-1** (`SKILL.md` → Step 1, the Mode question):

> 4. header `Mode` — the project's default mode is offered first, marked `(Recommended)`; `--mode <value>`
>    in `$ARGUMENTS` answers this question at bundle creation (`factory` or an unknown value: say so in one
>    line, then ask)
>    - `interactive` — "You answer every interview and give every go"
>    - `guided` — "You answer the Phase 01 interview; Phase 02 follows without a stop, then you give every go"
>    - `supervised` — "The delegate decides; it stops on every open material decision and every hard stop"
>    - `autonomous` — "The delegate decides and proposes; it stops only on hard stops"

**F-1** (`sdd-feature-analysis/SKILL.md` → Mode behaviour, new paragraph):

> **`guided`** — you run Steps 1–4 with the Architect, as in `interactive`, including the closing question
> "Is this where we stand? — yes / not yet". After the "yes", run the Phase 01 gate test in place of Steps 5
> and 6: the Quality Criteria item by item with evidence, and the self-check, written under
> `## Delegate gate check` in `{{SUMMARY_FILE}}` (no verifier — Phase 01 reads no code). If it fails, repair
> it up to `repairs.gate` times; if it still fails, stop and ask the Architect. When it passes, transition to
> Phase 02 with no go signal. From Phase 02 on, `guided` runs as `interactive`.

**D-1** (`delegated-execution.md` → Proceeding on a proposal, opening):

> The mode decides what condition 1 does. In `supervised` it is a stop. In `autonomous` you do not halt on a
> material decision the basis leaves open:

**U-1** (`config-upgrade.md` → new section **Upgrading to version 6 — the one upgrade that rewrites**):

> Version 6 replaces `mode` + `stops` with one mode per run and `fixes` with `repairs:`. It is the only
> upgrade that changes values, and only in the project file. Map the effective value, never the word:
>
> | Version 5 (effective) | Version 6 |
> |---|---|
> | `mode: gated` (any `stops`) | `mode: interactive` |
> | `mode: autonomous` with `stops: ask`, or with `stops` missing everywhere | `mode: supervised` |
> | `mode: autonomous` with `stops: proceed` | `mode: autonomous` |
> | `fixes: n` (or none) | `repairs.gate: n` (or `5`); `repairs.tests: 2`; `repairs.retrospective: 2` |
>
> Keep the old top-level `stops` as `v5-stops:` (`ask` when it was missing), with the comment
> `# read only for bundle files written before version 6`. Remove `stops`, `fixes` and every per-phase
> `mode`, `stops` and `fixes`; for each per-phase value that differed from `inherit`, say in one line which
> phase lost which value. Set `version: 6`. The Step 0 line names every rewrite.

<a id="outcome"></a>
## Outcome

Selected approach: map the four modes onto the existing two behaviour branches, replace the per-phase keys
with one top-level `mode` and a `repairs:` block, upgrade the project file by rewriting it once, and map older
bundle and local files when read. Six implementation phases, test-first; 13 planned text tests at level `light`.

<a id="open-items"></a>
## Open Items

- **Residual risk — this bundle runs on the skills it rewrites.** The session keeps the loaded instructions; the
  review round and Phase 06 run under the text loaded at session start (Risk Mitigation).
- **Not in CI** — `tests/sdd-implementation` runs locally only ([DD-15](../delegated-decisions.md#dd-15)).
