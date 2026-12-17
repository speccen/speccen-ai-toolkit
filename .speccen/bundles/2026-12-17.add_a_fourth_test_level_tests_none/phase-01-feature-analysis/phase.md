---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: A feature — an opt-in test level `none` that lets a bundle run with no new tests; tests stay the default; four rules already decided by the Architect
---

<a id="phase-top"></a>
# add a fourth test level tests none — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions applied

| Extension | Why | Where it applies | Outcome |
|---|---|---|---|
| — | — | — | No extensions for this phase |

`.speccen/extensions/feature-analysis/` does not exist in this repository.

<a id="feature-description"></a>
## Request Description

Source: the Architect's request and answers, logged verbatim in [log.md](../log.md) (2026-12-17,
10:30, 10:37, 10:39), and the pre-bundle analysis they answer, stored with them as
[files/brief-tests-none.md](../files/brief-tests-none.md).

### Request Summary

**Kind:** feature (01/1).

speccen requires tests for every bundle: the `tests` key offers `light`, `standard` and `full`,
and at every level each requirement needs a Proof test that is written first and seen red. For
some work — "some very small improvement" (log 10:30) — the developers want to run the change
through speccen without generating tests. The request adds that as an **option**: a bundle can
choose to write no new tests. Writing tests stays the **default** (01/2).

The Architect has already decided four rules (log 10:37):

- At the new level the project's **existing test suite is still run**, when the project has one
  (01/3).
- The level is allowed for the kinds **feature, fix and idea — not refactoring** (01/4).
- In an `autonomous` Phase 05 the accept **relies on evidence** — the build, the existing suite and
  a check per acceptance scenario — not on a forced stop (01/5).
- The scope is **tests only**: the level does not lighten Phases 04–05 in any other way (01/6).

**Done when:** hypothesis H-6 — settled in Phase 04.

### Domain Context

speccen is a phase-gated, spec-driven development workflow shipped as a Claude Code plugin of
Markdown skills and a few standard-library Python scripts. The domain is speccen's **test
discipline**: the Test Plan (Phase 04), the test runs and the test register (Phase 05), its
graduation (Phase 06) and its audit (Phase 07), all governed by the configuration key `tests`.

The problem: the discipline has no proportionality at the bottom. For a very small change the
Proof-per-requirement rule forces tests whose cost is out of proportion to the change, so the
developers either skip speccen or write tests nobody needs. The per-row class `none` ("none,
because …") exists, but a bundle cannot be test-free while every requirement needs a Proof row.
The capability served: speccen stays usable for small work, while the default keeps the full
test discipline and the choice to skip tests stays recorded and visible.

### Scope

**In scope**

- A way for a bundle to run with no new tests, chosen per bundle; tests stay the default.
- Running the existing suite at that level (01/3); restricting it to feature, fix and idea (01/4);
  an evidence-based autonomous accept at that level (01/5).
- Every place in this repository that states or enforces the test rules: the governing skill and
  its references, the specification, implementation, close-out and retrospective skills, the
  register script and its tests, the guardrail lock (facts for Phase 02, P02-1).

**Out of scope**

- Any lightening of Phases 01–06 other than the tests (01/6).
- Changing the defaults of the `tests` key (01/2).
- The `light`, `standard` and `full` levels themselves.

**Unclear — carried forward**

- The design choices the analysis proposed and the Architect did not answer one by one
  (H-1 – H-5) — Phase 03.
- Acceptance and "done when" (H-6) — Phase 04.
- Facts about the current text (P02-1 – P02-3) — Phase 02.

<a id="terminology"></a>
### Key Concepts & Terminology

| Term | Meaning in this request |
|---|---|
| **generate tests** | The Architect's term: speccen plans tests in Phase 04 and writes them in Phase 05. "No need to generate tests" means no new tests are planned or written for the bundle. |
| **test level** / **`tests`** | The config key that sets how deep Phase 05 tests: `light`, `standard`, `full` today. The request adds a level with no new tests; the analysis named it `none` (bundle name). |
| **option … default** | The Architect's words "this should be an option, but the default one offcourse": no tests is opt-in; testing stays what a bundle gets when nothing is chosen (01/2). |
| **Proof test** | A test of class `proof-1`, `proof-2` or `proof-3` that proves a requirement and is seen red before the behaviour exists. Today every requirement `R-<n>` needs one. |
| **`none` row** | The existing Test Plan class `none`: one planned row with "none, because …" — not a bundle-wide level. |
| **existing test suite** | The project's tests that already exist before the bundle; at the new level they still run (01/3). |
| **evidence** (autonomous accept) | The Architect's "rely on the evidence": the build, the existing suite and a check per acceptance scenario replace a passing planned test in the autonomous Phase 05 gate (01/5). |
| **kind** | The request kind recorded in Phase 01: feature, refactoring, fix or idea. |
| **test register** | `test-register.md`, regenerated by `test_register.py` from the Test Plan, the test runs and the markers; its divergences block the Phase 05 accept. |

<a id="known-facts"></a>
### Known facts

- The session-start answers: Work kind `feature` (arguments), Mode `autonomous`, Tests `light`
  (log 10:38). The project config sets `stops: proceed` (`.speccen/speccen-config.yaml`).
- The Architect answered the analysis's four questions: "1 yes, 2 agreed, 3 rely on the
  evidence, 4 only tests" (log 10:37).
- The bundle runs on branch `feat/tests-none-level` (log 10:39).

<a id="hypotheses"></a>
## Working Hypotheses

The analysis ([files/brief-tests-none.md](../files/brief-tests-none.md) §2) proposed more than the
four questions the Architect answered. The Architect's "yes, go ahead" (log 10:39) started the
bundle; it is not an answer to each design choice. Each is a hypothesis for Phase 03.

| # | Hypothesis | Confirms / refutes | Settles in |
|---|---|---|---|
| H-1 | The option is a fourth value of the existing `tests` key, named `none`, offered as a fourth option of the session-start Tests question. | Refuted if Phase 02 shows the option fits better elsewhere (for example a new key), or Phase 03 decides another name. | Phase 03 (facts P02-1) |
| H-2 | `none` lifts the obligation to plan tests; it does not forbid them — a test the plan still lists is written and enforced as usual. | Phase 03 decides; refuted if the Architect wants `none` to mean no planned rows at all. | Phase 03 |
| H-3 | The choice is recorded with a reason: the Test Plan states `none, because <reason>`, and the register and Phase 07 check it. | Phase 03 decides. | Phase 03 |
| H-4 | Only the Architect sets `none`: the delegate never chooses it or lowers a bundle to it; lowering after Phase 04 is a deviation, as for any lowering today. | Phase 03 decides; supported by the existing rule that only the Architect changes the config. | Phase 03 |
| H-5 | The project config template goes to `version: 5`, so existing project files receive the documentation of `none` at session start. | Refuted if Phase 02 shows the upgrade rule cannot add a comment line for a new value, or Phase 03 decides no bump. | Phase 03 (facts P02-3) |
| H-6 | Done when: a bundle can choose `none` at session start or in config; at `none` Phases 04–07 and `test_register.py` accept a plan with no new tests and a recorded reason; the existing suite runs; refactoring cannot use it; the defaults and the three existing levels behave as before; the repository's own tests and guardrail check pass. | Phase 04 acceptance scenarios. | Phase 04 |

<a id="open-items"></a>
## Open Questions

| # | Question | Settles in |
|---|---|---|
| O-1 | The design choices H-1 – H-5. | Phase 03 |
| O-2 | Facts P02-1 – P02-3 (below). | Phase 02 |
| O-3 | Acceptance scenarios and "done when" (H-6). | Phase 04 |

**For Phase 02** (facts in the code — not asked in the interview):

| # | Fact to establish | Settles in |
|---|---|---|
| P02-1 | Every place that states or enforces the test rules the level changes: the `tests` key and its values, the per-requirement Proof rule, the session-start Tests question, the autonomous Phase 05 gate, the register's divergences, the close-out graduation, the retrospective's test checks, the code-review Testing domain, `README.md`, `ARCHITECTURE.md`. | Phase 02 |
| P02-2 | How the kind of the request is recorded and read in Phases 03–05, so a rule "not for refactoring" can be checked. | Phase 02 |
| P02-3 | How the config upgrade handles a changed comment line for a new value, and which CORE guardrail sentences the change touches (`scripts/guardrails.lock`). | Phase 02 |

None of these blocks Phase 02: the request names the area (the test discipline of the sdd skills).

<a id="interview"></a>
## Interview

Mode: `autonomous` (bundle config); `stops: proceed` (project config). Four questions were
answered by the Architect before the bundle existed (log 10:37); they are recorded here with the
Architect's words. The delegate answered the rest from the decision basis. No ADR and no standing
decision in `.speccen/decisions/` bears on these questions.

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | Is the kind of this request feature? | — | yes — feature | delegate: feature — basis: session-start arguments "Work kind: feature" (log 10:38) — [DD-1](../delegated-decisions.md#dd-1) |
| 01/2 | Do tests stay the default, with no tests as an opt-in? The Architect wrote "this should be an option, but the default one offcourse", which can be read either way. | — | yes — tests stay the default; no tests is opt-in | delegate: tests stay the default — basis: the analysis stated this reading (brief §2, "Reading of the request") and the Architect answered it without correcting it (log 10:37, 10:39) — [DD-2](../delegated-decisions.md#dd-2) |
| 01/3 | At the no-tests level, is the project's existing test suite still run, when the project has one? | — | yes | Architect: "1 yes" (log 10:37) |
| 01/4 | Is the no-tests level allowed for feature, fix and idea, but not for refactoring? | — | yes | Architect: "2 agreed" (log 10:37) |
| 01/5 | In an `autonomous` Phase 05 at the no-tests level, does the accept rely on evidence (build, existing suite, a check per acceptance scenario) instead of a forced stop? | — | stop (analysis lean) | Architect: "3 rely on the evidence" (log 10:37) |
| 01/6 | Is the scope the tests only, with no other lightening of Phases 04–05? | — | yes | Architect: "4 only tests" (log 10:37) |
| 01/7 | Is the text to change the plugin source in this repository at `aa4140f` (26.1216.1)? | — | yes | delegate: the source in this repository — basis: the analysis read this repository (brief §2) and the Architect started the bundle here (log 10:39) — [DD-3](../delegated-decisions.md#dd-3) |

**Round 2** — the frontier after round 1: the design choices depend on the default (01/2), the
scope (01/6) and the target (01/7).

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/8 | Is the option a fourth value `none` of the `tests` key, and a fourth option of the Tests question? | 01/2, 01/7 | yes, as a working hypothesis | hypothesis: H-1 — settles in Phase 03 |
| 01/9 | Does `none` lift the obligation without forbidding planned tests? | 01/6 | yes, as a working hypothesis | hypothesis: H-2 — settles in Phase 03 |
| 01/10 | Is the choice recorded with a mandatory reason, `none, because <reason>`? | 01/2 | yes, as a working hypothesis | hypothesis: H-3 — settles in Phase 03 |
| 01/11 | Does only the Architect set `none` — never the delegate? | 01/2 | yes, as a working hypothesis | hypothesis: H-4 — settles in Phase 03 |
| 01/12 | Does the config template go to `version: 5`? | 01/7 | yes, as a working hypothesis | hypothesis: H-5 — settles in Phase 03 (facts P02-3) |

**Round 3**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/13 | Done when — as H-6 states? | 01/3 – 01/6, 01/8 – 01/12 | yes, as a working hypothesis | hypothesis: H-6 — settles in Phase 04 |

No question was answered "later". The three delegated decisions are `not material` and `local`.

<a id="binding-for-phase-03"></a>
## Binding decisions for Phase 03

The Architect's answers 01/3, 01/4 and 01/5 each set a rule that every later bundle must follow
(B-1). They were answered by the Architect, not the delegate, so they are not DDs; Phase 03 records
them as ADRs for the Architect to confirm.

| Question | Subject | Tests that hold |
|---|---|---|
| 01/3 | [01/3 \| At the no-tests level the existing test suite still runs] | B-1 — every later bundle at that level must run the suite |
| 01/4 | [01/4 \| The no-tests level is not allowed for refactoring] | B-1 — every later refactoring bundle must test |
| 01/5 | [01/5 \| The autonomous accept at the no-tests level relies on evidence] | B-1 — sets the gate every later autonomous bundle at that level passes |

<a id="outcome"></a>
## Outcome

The request is a **feature**: an opt-in test level with no new tests, with tests staying the
default. The Architect has fixed four rules — the existing suite still runs, not for
refactoring, an evidence-based autonomous accept, tests only. Phase 02 finds every place the test
rules are stated or enforced (P02-1 – P02-3). Phase 03 settles the design choices H-1 – H-5 and
records the three binding answers as ADRs.
