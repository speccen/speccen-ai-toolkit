---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Five implementation phases add test level `none` to the register, the skills, the templates and the docs; 14 planned tests at level light
---

<a id="phase-top"></a>
# add a fourth test level tests none — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions applied

| Extension | Why | Where it applies | Outcome |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="interview"></a>
## Interview

Mode: `autonomous` (bundle config); `stops: proceed` (project config). Phases 01–03 settled every
design choice; the frontier here is the plan's own choices.

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 04/1 | Are the skill-text requirements proven by `unittest` text checks in a new `tests/sdd-implementation/test_skill_text.py`, class `proof-1`, each reading only the section its row names? | — | yes | delegate: yes — basis: the `code_review_rigor` precedent (`tests/code-review/test_skill_text.py`); lessons `2026-11-11.text_checks_read_their_place`, `2026-11-16.run_error_checks_on_planned_text` — [DD-15](../delegated-decisions.md#dd-15) |
| 04/2 | Does the close-out skill stay unchanged, because it already graduates whatever register exists and the `none` row needs no new handling? | — | yes | delegate: yes — basis: `sdd-close-out/SKILL.md:302-312` copies every row; Phase 01 scope "tests only" (log 10:37) — [DD-16](../delegated-decisions.md#dd-16) |
| 04/3 | Is this repository's own `.speccen/speccen-config.yaml` left at `version: 4`, for the next session start to upgrade? | — | yes | delegate: yes — basis: only the Architect edits the project file, or the Step 0 upgrade does (governing skill → Configuration → Reading and ownership) — [DD-17](../delegated-decisions.md#dd-17) |

No question was material or binding.

<a id="implementation-plan"></a>
## Implementation Plan

### Proposed Changes Summary

| File | Change |
|---|---|
| `skills/sdd/sdd-implementation/scripts/test_register.py` | modified — `none` level; no `no proof` at `none`; refactoring check; docstring |
| `skills/sdd/sdd-governing-workflow/SKILL.md` | modified — Step 0 version, Tests question, key table, Tests section, Invariants 10 and 12 |
| `skills/sdd/sdd-governing-workflow/references/configuration.md` | modified — key rows, level table, templates (`version: 5`) |
| `skills/sdd/sdd-governing-workflow/references/config-upgrade.md` | modified — version-5 paragraph; values in the last paragraph |
| `skills/sdd/sdd-governing-workflow/references/autonomous-execution.md` | modified — "What stays with the Architect" item 5 |
| `skills/sdd/sdd-specification/SKILL.md` | modified — Test Plan at level `none`; class rule; Quality Criteria |
| `skills/sdd/sdd-specification/references/autonomous.md` | modified — traceability check at `none` |
| `skills/sdd/sdd-implementation/SKILL.md` | modified — mutant table, Step 4.5 Existing suite, Step 7, Quality Criteria |
| `skills/sdd/sdd-implementation/references/autonomous.md` | modified — the accept gate at `none` |
| `skills/sdd/sdd-retrospective/SKILL.md` | modified — Test adequacy at `none` |
| `skills/code/code-review/references/domains/testing/CLASSES.md` | modified — `testing.missing-proof` source at `none` |
| `README.md` | modified — template copy; Phase 05 accept; test levels |
| `ARCHITECTURE.md` | modified — test levels |
| `scripts/guardrails.lock` | regenerated (`--update`) |
| `tests/sdd-implementation/test_test_register.py` | modified — tests for level `none` |
| `tests/sdd-implementation/test_skill_text.py` | created — text checks |

No class, pattern or data store is added or removed. Data stores whose structure changes: None.

### Target-State Execution Flow

`test_register.py sync <bundle> --final` after the change ([current-state flow](../phase-02-code-analysis/phase.md#code-analysis)).
Changed: `none` is a valid level; at `none` the `no proof` check is skipped and a refactoring is a
divergence; the mutant check is never required at `none`.

```
          ┌─────────────────────────────┐
          │ main(): sync <bundle> --final│
          └──────────────┬──────────────┘
                         ▼
          ┌──────────────────────────────┐
          │ Bundle(): STATE.md, phase-04  │──missing──▶ InputError → exit 2
          └──────────────┬───────────────┘
                         ▼
          ┌──────────────────────────────┐
          │ effective_level(): value in   │
          │ none·light·standard·full?     │──no──▶ full
          └──────────────┬───────────────┘
                         ▼
          ┌──────────────────────────────┐
          │ plan table empty?             │──yes──▶ [plan | no Test Plan table] → exit 1
          └──────────────┬───────────────┘
                         │no
                         ▼
          ┌──────────────────────────────┐
          │ row checks (class, timing,    │
          │ trace, `none, because`, witness)│
          └──────────────┬───────────────┘
                         ▼
          ┌──────────────────────────────┐
          │ level == none?                │
          └───┬──────────────────────┬───┘
           yes│                      │no
              ▼                      ▼
 ┌─────────────────────────┐  ┌──────────────────────────┐
 │ first line "kind         │  │ each R-n has proof-* ?    │
 │ refactoring"? → [plan |  │  │ no → [R-n | no proof]     │
 │ none for refactoring]    │  └────────────┬─────────────┘
 │ (no `no proof` check)    │               │
 └────────────┬────────────┘               │
              └──────────────┬──────────────┘
                             ▼
          ┌──────────────────────────────┐
          │ code_divergences(final): per  │
          │ planned row — markers, red    │
          │ first, green; mutant only if  │
          │ mutant_required (never at none)│
          └──────────────┬───────────────┘
                         ▼
          ┌──────────────────────────────┐
          │ --write? render (level line)  │
          └──────────────┬───────────────┘
                         ▼
          ┌──────────────────────────────┐
          │ divergences? exit 1 : exit 0  │
          └──────────────────────────────┘
```

### Strategy Evaluation

One approach: the Phase 03 decisions fix it (DD-4 – DD-14). No alternative is evaluated.

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

### Implementation Phases

#### Phase 1: The register at level `none` ✅

**Why:** the register is the one machine check of the test rules, so its tests come first and fail
before the change; it makes every later text change checkable. — source: Phase 02
[Executive Summary](../phase-02-code-analysis/phase.md#outcome) (two script checks), DD-9, DD-11.

##### 1.1 Failing Proof tests (register)
- [x] Add T-1, T-5, T-6, T-7 to `tests/sdd-implementation/test_test_register.py` (a new class `NoneLevelTests` that reuses `LevelTests.make`), each with its marker in a comment
- [x] Run them; each is red on an assertion (`red-first | red`)

##### 1.2 Change `test_register.py`
- [x] `LEVELS = ["none", "light", "standard", "full"]`
- [x] Module docstring line "the effective `tests` key for Phase 05: light, standard or full" → "none, light, standard or full"; add to its next line "At `none` no requirement needs a Proof test."
- [x] `Bundle.__init__`: read the kind from the Test Plan's first line with `re.search(r"Test Plan\s*—\s*kind\s+([\w-]+)", plan_text, re.I)` into `self.kind` (`None` when absent)
- [x] `mutant_required`: return `False` when `self.level == "none"`
- [x] `plan_divergences`: when `b.level == "none"`, skip the `[R-n | no proof]` loop; when `b.level == "none"` and `b.kind == "refactoring"`, add `[plan | none for refactoring] test level none is not allowed for a refactoring — raise the level or change the kind`
- [x] `render`: the "Mutant not required" listing is unchanged; the `**Test level:**` line is unchanged (it already prints the level)

##### 1.3 Build and Validate
- [x] `python3 -I -m unittest discover -s tests/sdd-implementation` — all pass, T-1, T-5 – T-7 green (`green | pass`)
- [x] T-14 written after the change and green

#### Phase 2: Governing skill, configuration and upgrade ✅

**Why:** the governing skill and its references define the key, the session-start question and
who may set the level; every phase skill points at them. — source: ADR placeholders
`2026-12-17.tests_level_none`, `2026-12-17.config_version_5_value_lines`; DD-5, DD-11.

##### 2.1 Failing Proof tests (text)
- [x] Create `tests/sdd-implementation/test_skill_text.py` with T-2, T-3, T-10, T-11 (section-scoped, per 04/1); run them red

##### 2.2 `SKILL.md`
- [x] Step 0: "If its `version` is the current one (`4`), do nothing." → "(`5`)"
- [x] Tests question: text **G-1** (Appendix) replaces the paragraph from "Then ask the test level" to the `full` option line
- [x] Key table row `tests`: `` `none` · `light` · `standard` · `full` (`full`) ``
- [x] **Tests** section, "Test level" bullet: text **G-2** replaces it
- [x] Invariant 10: "every requirement has a Proof test" → "every requirement has a Proof test, except at test level `none` (see **Tests**)"
- [x] Invariant 12: "waives a test," → "waives a test, sets the test level to `none`,"

##### 2.3 `references/configuration.md`
- [x] Keys rows: `tests` values `` `none` · `light` · `standard` · `full` ``, meaning adds "`none`: no new tests are required; the Test Plan records why (`none, because …`), and the project's existing suite still runs. Not for a refactoring."; `phases.<phase>.tests` values `` `inherit` · `none` · `light` · `standard` · `full` ``
- [x] Level table: add the first row `| none | only the rows the plan holds (none required) | none | no mutant |`
- [x] Lowering rule under the level table: append "Setting or lowering a bundle to `none` is the Architect's decision only, never a delegated one."
- [x] Project template: `version: 5`; in the `tests` comment block insert as its second line `#   none      no new tests are required; the Test Plan says why; the existing suite still runs` (above `#   light`); legend line `#   tests       inherit · none · light · standard · full — see the top-level tests`
- [x] Bundle template: `tests: standard              # chosen at session start — none · light · standard · full`

##### 2.4 `references/config-upgrade.md`
- [x] Insert after the version-4 paragraph text **U-1** (Appendix)
- [x] Last paragraph: text **U-2** replaces it

##### 2.5 `references/autonomous-execution.md`
- [x] Item 5: "waives a planned test (Invariant 10);" → "waives a planned test, or sets or lowers the test level to `none` (Invariant 10);"

##### 2.6 Build and Validate
- [x] T-2, T-3, T-10, T-11 green; `tests/sdd-implementation` all pass

#### Phase 3: Phase skills 04, 05, 07 and code review ✅

**Why:** the phase skills apply the level — the plan, the runs, the accept and the audit. — source:
ADR placeholders `2026-12-17.none_lifts_not_forbids`, `2026-12-17.existing_suite_runs_at_none`,
`2026-12-17.autonomous_accept_on_evidence_at_none`, `2026-12-17.none_not_for_refactoring`; DD-9,
DD-12 – DD-14.

##### 3.1 Failing Proof tests (text)
- [x] Add T-4, T-8, T-9, T-12 to `test_skill_text.py`; run them red

##### 3.2 `sdd-specification/SKILL.md`
- [x] After the **Test level** paragraph of the Test Plan, insert text **S-1**
- [x] Class rules: "Every requirement `R-<n>` of the specification has at least one `proof-*` row." → "Every requirement `R-<n>` of the specification has at least one `proof-*` row — except at level `none`."
- [x] Quality Criteria: "every requirement `R-<n>` has a `proof-*` row" → "every requirement `R-<n>` has a `proof-*` row (at level `none`: at least one `none` row says why)"

##### 3.3 `sdd-specification/references/autonomous.md`
- [x] Traceability check: after "A requirement with no `proof-*` row fails;" logic, insert text **S-2**

##### 3.4 `sdd-implementation/SKILL.md`
- [x] Mutant table: add the first row `| \`none\` | no test |`
- [x] Insert a new step **4.5** after 4.4: text **I-1**
- [x] Step 7: "**and the Phase 04 Test Plan's tests are written and passing** (or explicitly waived)" → "**and the Phase 04 Test Plan's tests are written and passing** (or explicitly waived; at level `none`, also the existing suite of Step 4.5)"
- [x] Quality Criteria 05a: add after the register line `- [x] At level \`none\`: the existing suite ran and passed, or its absence is recorded (\`## Existing suite\`)`

##### 3.5 `sdd-implementation/references/autonomous.md`
- [x] Step 7 (accept): after "every acceptance scenario of the specification has a passing planned test (cite the test);" insert text **I-2**

##### 3.6 `sdd-retrospective/SKILL.md`
- [x] Test adequacy, after the bullet that ends "Profile) without a stated reason.": insert text **R-1**

##### 3.7 `code-review/.../testing/CLASSES.md`
- [x] `testing.missing-proof` "what to check": append " Not at test level `none`: there a bundle requirement needs no test, unless the Test Plan plans one."

##### 3.8 Build and Validate
- [x] T-4, T-8, T-9, T-12 green; `tests/sdd-implementation` and `tests/code-review` all pass

#### Phase 4: README, ARCHITECTURE and the guardrail lock ✅

**Why:** the README holds a copy of the template that must change with it, and the lock must
accept the changed guardrail sentences. — source: lesson
`2026-11-05.readme_restates_config_template`; DD-6.

##### 4.1 Failing Proof test
- [x] T-13 is red at the start of this phase (the check fails); T-11's README part is red until 4.2

##### 4.2 Docs
- [x] `README.md`: replace the template block with a copy of the `configuration.md` project template (byte for byte between the fences); `:253-254` "Phase 05 accepts only if every scenario has a passing test" → "Phase 05 accepts only if every scenario has a passing test (at test level `none`: cited evidence)"; `:796` "(`tests`: `light`, `standard` or `full`," → "(`tests`: `none`, `light`, `standard` or `full`,"; add after that sentence "At `none` no new test is required: the Test Plan says why, and the existing suite still runs."
- [x] `ARCHITECTURE.md:216`: "(`tests`: `light`, `standard`, `full`)" → "(`tests`: `none`, `light`, `standard`, `full`; at `none` no requirement needs a Proof test)"

##### 4.3 Guardrail lock
- [x] `python3 scripts/check_guardrails.py --update`; then `python3 scripts/check_guardrails.py` exits 0

##### 4.4 Build and Validate
- [x] T-11, T-13 green

#### Phase 5: Full validation ✅

**Why:** the changes touch skills that three test areas read. — source: Phase 02 test conventions.

##### 5.1 Build and Validate
- [x] `python3 -I -m unittest discover -s tests/sdd-implementation`, `… tests/code-review`, `… tests/arch-ontology` — all pass
- [x] `python3 skills/sdd/sdd-implementation/scripts/test_register.py sync <bundle> --write --final` exits 0

### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| A refactoring runs at `none` because the kind is provisional at session start | Medium | Phase 04 text S-1 makes it a stop; the register divergence blocks the accept (T-6) |
| The delegate lowers a bundle to `none` to pass a gate | High | Invariant 12, item 5 and the configuration rule forbid it (T-10) |
| README template drifts from `configuration.md` | Low | T-11 compares the two blocks byte for byte |
| `--update` accepts an unintended guardrail removal | Medium | Phase 03 compared the four pre-existing changes; T-13 plus a diff review of `guardrails.lock` in Phase 05 |
| A text check passes when its text moves | Medium | each check reads only its named section (04/1) |

<a id="test-plan"></a>
#### Test Plan

Test Plan — kind feature, profile default, level light.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | `effective_level` via `sync --write` | unit | proof-1 | R-1 | first | — | with `tests: none` in the project file, the register's line is `**Test level:** none (project file, tests).` — not "invalid, counted as full"; with `tests: nonsense` it is still `full` |
| T-2 | `configuration.md` → Keys; `SKILL.md` → Configuration key table and Effective settings | text | proof-1 | R-1 | first | — | the `tests` row lists `` `none` · `light` · `standard` · `full` ``; the `phases.<phase>.tests` row lists `` `inherit` · `none` · `light` · `standard` · `full` ``; the governing key table row lists `none` and keeps default `(`full`)`; the fail-safe line "counts as `full`" is unchanged |
| T-3 | `SKILL.md` → Session Start Step 1, the Tests question | text | proof-1 | R-2 | first | — | the paragraph names four options `none`, `light`, `standard`, `full`; the `none` option line reads `` - `none` — "No new tests; the Test Plan says why; the existing suite still runs" ``; one sentence leaves `none` out when the Work kind answer is `refactoring` |
| T-4 | `sdd-specification/SKILL.md` → Test Plan | text | proof-1 | R-3 | first | — | the section holds S-1: the first line example `level none`, "at least one `none` row", "none, because", the refactoring stop, and that planned rows are still written and checked; the class rule says "except at level `none`" |
| T-5 | `plan_divergences` via `sync --final` | unit | proof-1 | R-4 | first | — | a plan with one `none` row "none, because the change is one line" and requirements R-1, R-2, project `tests: none`, first line `kind feature`: exit 0, output `ok`, no `no proof` |
| T-6 | `plan_divergences` via `sync --final` | unit | proof-1 | R-4 | first | — | the same plan with first line `kind refactoring` at `none`: exit 1 and `[plan \| none for refactoring]`; at `light` the refactoring check does not fire |
| T-7 | `code_divergences` via `sync --final` | unit | proof-1 | R-4 | first | — | at `none` a planned `proof-1` row with a marker and a `green \| pass` run but no `red-first` run: `[T-1 \| not seen red first]`; with `red-first \| red` added: exit 0 and the register's Mutant cell reads `mutant not required at level none` |
| T-8 | `sdd-implementation/SKILL.md` → Step 4.5 and Quality Criteria 05a | text | proof-1 | R-5 | first | — | a heading `4.5 — The existing suite (level \`none\`)` exists after 4.4; it names `## Existing suite`, the command from the Phase 02 test conventions, "must pass", and "no suite" with evidence; the mutant table has a `` `none` `` row; Quality Criteria 05a holds the `## Existing suite` line |
| T-9 | `sdd-implementation/references/autonomous.md` → Step 7 (accept) | text | proof-1 | R-6 | first | — | the accept bullet holds I-2: at level `none`, per acceptance scenario a passing planned test or a cited check (a command and its output, or a `file:line`), a clean build, and the Step 4.5 result |
| T-10 | `autonomous-execution.md` → What stays with the Architect; `SKILL.md` → Invariants 12; `configuration.md` lowering rule | text | proof-1 | R-7 | first | — | item 5 reads "waives a planned test, or sets or lowers the test level to `none` (Invariant 10);"; Invariant 12 holds "sets the test level to `none`"; the configuration level rule holds "never a delegated one" |
| T-11 | `configuration.md` → Templates; `config-upgrade.md`; `README.md` template; `SKILL.md` Step 0 | text | proof-1 | R-8 | first | — | the project template has `version: 5`, the `#   none` line directly above `#   light`, and the legend with `inherit · none · light`; the README block between its fences equals the template block; `config-upgrade.md` holds U-1 (version 5) and U-2 (values); Step 0 says (`5`) |
| T-12 | `sdd-retrospective/SKILL.md` → Test adequacy; `testing/CLASSES.md` | text | proof-1 | R-9 | first | — | Test adequacy holds R-1: no "requirement without a Proof test" finding at `none`, and a change larger than the recorded reason is a finding; the `testing.missing-proof` row says "Not at test level `none`" |
| T-13 | `scripts/check_guardrails.py` | integration | proof-1 | R-10 | first | — | the check exits 0 and prints `ok` (it fails at base with 4 problems) |
| T-14 | `plan_divergences` via `sync --final` | unit | logic | R-4 | after | — | the T-5 plan at `light`, `standard` and `full`: exit 1 with `[R-1 \| no proof]` and `[R-2 \| no proof]` — the other levels keep the rule |

- **T-13** runs the repository's own check, so its type is `integration`; at level `light` no row
  needs a mutant check.
- Every text check (T-2 – T-4, T-8 – T-12) reads only the section its row names, from its heading
  to the next heading of the same or a higher level (04/1).

**Behaviours to cover:** the default and the fail-safe stay as they are (T-1, T-2); the error case
— a refactoring at `none` (T-6); lifting is not forbidding — a planned row at `none` still needs
red first (T-7); the other levels keep the Proof rule (T-14); the template copy and the version
(T-11); who may set the level (T-10).

<a id="not-covered"></a>
**Not covered:** that an agent honours the new text at run time — the text checks prove the text,
not the behaviour of a host following it; the kind is read only from the Test Plan's first line,
so a plan that leaves the kind out escapes the refactoring check (the specification rule S-1 still
applies); the session-start rule that leaves `none` out for a refactoring is text only; whether
the existing suite of a project actually ran is recorded, not checked by the register.

**Coverage intent:** qualitative — every requirement R-1 – R-10 has its Proof row; the error case
(refactoring), the lift-not-forbid rule and the unchanged levels are covered.

The Test Plan is approved as part of the Implementation Plan, under delegation (autonomous). In
Phase 05 the planned tests must be written and passing before the accept (only the Architect may
waive a planned test, recorded as a deviation).

#### Deviations Protocol

> "Any deviation from this Implementation Plan during Phase 05 must be:
> 1. Stopped immediately
> 2. Documented in `phase-05-implementation/phase.md` under the `deviations` anchor
> 3. Reviewed by the Architect before implementation continues"

In `autonomous` mode, step 3 is the delegate's decision within the limits of
`sdd-implementation/references/autonomous.md`.

<a id="appendix"></a>
### Appendix — planned text

**G-1** (`SKILL.md`, Session Start Step 1):

> **Then ask the test level — always, for every new bundle.** There is no setting that skips the
> question. The four questions above fill one `AskUserQuestion` call, so ask it in a second call
> (or as a follow-up question in the same turn): header `Tests`, options `none`, `light`,
> `standard`, `full`, with the configured level first and marked `(Recommended)`. The configured
> level is the bundle's `tests` value when the bundle already has one, otherwise the project's
> `tests` value (`full` if the project has none), read from the config files as the **Effective
> settings** say. Leave `none` out when the Work kind answer is `refactoring`.
> - `none` — "No new tests; the Test Plan says why; the existing suite still runs"
> - `light` — "Red-first and green for every test; no mutant checks"
> - `standard` — "Mutant checks only for Proof tests of a fast type (unit)"
> - `full` — "A mutant check for every Proof test"

The prose fallback line becomes "Test level: none / light / standard / full — configured: standard".

**G-2** (`SKILL.md`, **Tests**, "Test level" bullet):

> - **Test level.** The effective `tests` value (`none`, `light`, `standard` or `full`; see
>   **Configuration**) decides which Proof tests need a mutant check: none at `none` and `light`,
>   those of a fast type at `standard`, all at `full`. At `none` no requirement needs a Proof
>   test: the Test Plan says why in a `none` row, any test it still plans is written and checked
>   by its class, and Phase 05 runs the project's existing suite. `none` is not allowed for a
>   refactoring. A mutant check the level does not require is not a waiver and needs no
>   deviation. A bundle raises or lowers its level only by a recorded decision (`log.md` in
>   `gated` mode, a delegated decision in `autonomous` mode); lowering it after Phase 04 is a
>   deviation. Setting or lowering a bundle to `none` is the Architect's decision only, never a
>   delegated one.

**U-1** (`config-upgrade.md`, after the version-4 paragraph):

> An upgrade to version 5 inserts one comment line into the top-level `tests` block, directly
> above `#   light`: `#   none      no new tests are required; the Test Plan says why; the existing
> suite still runs`, and sets `version: 5`. It adds no key and changes no value or other line;
> the per-phase legend keeps its text. `none` is never set by an upgrade. The Step 0 line reads:
> "project config upgraded to version 5: added the `none` comment line".

**U-2** (`config-upgrade.md`, last paragraph):

> When the template gains a key, its `version` goes up by one, and the key, its comment and the
> value that means its absence are added above. When an existing key gains a value, its `version`
> goes up by one too, and the comment line for the value is inserted; no value changes.

**S-1** (`sdd-specification/SKILL.md`, Test Plan, after **Test level**):

> **Level `none`.** At level `none` no requirement needs a Proof row. The first line states it —
> `Test Plan — kind fix, profile none, level none.` — and the table holds at least one `none` row
> whose **What must be true** reads `none, because <the reason>`, for example `| T-1 | the whole
> change | — | none | — | — | — | none, because the change is one line in a template |`. Any other
> row the plan holds is written and checked in Phase 05 by its class, with no mutant check. The
> acceptance scenarios stay; for each one, the plan names the check that will show its THEN in
> Phase 05 (a planned test, a command and its expected output, or a file to read). `none` is not
> allowed for a refactoring: if the kind is `refactoring` at level `none`, that is a stop in
> `autonomous` mode and a question to the Architect in `gated` mode — only the Architect changes
> the level or the kind.

**S-2** (`sdd-specification/references/autonomous.md`, traceability check):

> At level `none`, a requirement needs no `proof-*` row and a scenario needs no test: it needs the
> check the plan names for it. The Test Plan must hold a `none` row with its reason, and the kind
> must not be `refactoring`.

**I-1** (`sdd-implementation/SKILL.md`, new Step 4.5):

> #### 4.5 — The existing suite (level `none`)
>
> At level `none`, after the last plan phase, run the project's existing test suite with the
> command from the Phase 02 test conventions. It must pass; a failure is fixed in the code like any
> failing test. Record it in `{{PHASE_FILE}}` under `<a id="existing-suite"></a> ## Existing suite`:
> the command, the commit, the result and its evidence. If the project has no test suite, write
> "no suite" with the Phase 02 evidence. At the other levels this step does not apply.

**I-2** (`sdd-implementation/references/autonomous.md`, Step 7 accept):

> at level `none`, every acceptance scenario has instead either a passing planned test or a cited
> check that shows its THEN (a command and its output, or a `file:line`), the build is clean, and
> the existing suite of Step 4.5 passed or is recorded as "no suite";

**R-1** (`sdd-retrospective/SKILL.md`, Test adequacy):

> - At test level `none`, a requirement without a Proof test is not a finding, and neither is a
>   missing mutant. Read the Test Plan's `none` row instead: a delivered change that is larger
>   than its reason claims — more files, a new behaviour, a refactoring — is a finding. A test the
>   plan still holds is checked as above.

<a id="outcome"></a>
## Outcome

Selected approach: one, fixed by the Phase 03 decisions — a fourth value `none` of `tests`. Five
implementation phases: the register first (its tests fail first), then the governing skill and
configuration, then the phase skills and code review, then the docs and the guardrail lock, then
full validation. Fourteen planned tests (thirteen `proof-1`, one `logic`) at level `light`.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-1 | Six binding placeholder ADRs and DD-6, DD-8, DD-10 (`MATERIAL — unconfirmed`) wait for the review round. | review round |
| O-2 | A CI job for `tests/sdd-implementation` is recommended, not planned (DD-7). | close-out (recommendation) |
