---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Four-phase plan — seams and tests, scanner, model and texts, pages with sample and documents; 9 requirements, 9 proof-1 tests at level standard; repair 1 adds two regression tests
---

<a id="phase-top"></a>
# Behaviour failure and permission rules — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---


<a id="implementation-plan"></a>
## Implementation Plan

#### Proposed Changes Summary

| File | Change |
|---|---|
| `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py` | calls with `this.`; how a result is used; what a `catch` block does; authorization attributes; the members that show a fault |
| `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py` | the two kinds, the lines under "Needs attention", counts, pages |
| `skills/arch/arch-ontology-components-behaviour/scripts/render_behaviour_view.py` | titles, colours, legend |
| `skills/arch/arch-ontology-components-behaviour/scripts/inspect_behaviour.py` | the line of counts |
| `skills/arch/rule_dsl_text.py` | conditions around the call, gaps, a thrown exception on a fault, `anonymous` |
| `skills/arch/ontology_index.py` | the counts in the index |
| `tests/arch-ontology/test_failure_and_permission.py` | new: T-1 to T-9 |
| `examples/components-ontology/src/` | new: a catering manager with its access component |
| the example ontologies | built again |
| the skill, `rule-model.md`, `rule-dsl.md`, `system-ontology.md`, `README.md`, `ARCHITECTURE.md`, `examples/README.md` | the two kinds |

Files deleted: none. Data stores whose structure changes: None.

#### Target-State Execution Flow

```
        ┌───────────────────────────────┐
        │ component call, joined to its │
        │ call record                   │
        └───────────────┬───────────────┘
                        ▼
          ┌──────────────────────────┐ no
          │ return type holds a fault?├─────► no fault rule
          └─────────────┬────────────┘
                    yes ▼
   ┌──────────────┬─────┴────────┬───────────────────┐
   │ statement    │ returned, or │ tested, then      │ other use
   │ of its own   │ tested and   │ another value or  │
   ▼              ▼ returned     ▼ exception         ▼
 ignore +       return         translate          no rule, one line
 one line                                         "cannot tell"

        ┌───────────────────────────────┐
        │ catch block around the call   │
        └───────────────┬───────────────┘
                        ▼
         calls a component? ── yes ──► sequence (as today)
                        │ no
                        ▼
         only log calls and a throw? ── no ──► no rule
                        │ yes
                        ▼
         ignore · return · translate

        ┌───────────────────────────────┐
        │ operation and its contract    │
        └───────────────┬───────────────┘
                        ▼
         AllowAnonymous? ── yes ──► allow Anyone
                        │ no
                        ▼
         Authorize? ── yes ──► permission rule for each attribute
                        │ no
                        ▼
         another member has one? ── yes ──► one line "needs attention"
```

Changed: the parts below the join are new. Compare the [current-state flow](../phase-02-code-analysis/phase.md#code-analysis).

#### Implementation Phases

#### Phase 1: Seams and failing tests

**Why:** The tests must fail on an assertion before the behaviour exists. — source: brief, "Limits"

- [x] Write T-1 to T-9 against the commands, which exist already, so no new seam is needed
- [x] Run them and record that each one fails on an assertion

#### Phase 2: Scanner facts

**Why:** Every rule rests on a fact of the scanner, and P02-1 hides all calls with `this.`. — source: Phase 02 P02-1, DD-5

- [x] `_sites`: accept `this.`; keep `offset` on the receiver and add the start of the full call
- [x] `_use`: ignored, returned, tested (with what the test does), or other
- [x] `_tries`: the first line of a `catch` block that is not a log call or a `throw`
- [x] the authorization attributes of types and members, with file and line; the member that shows a fault
- [x] Build and validate: T-7 is green; the existing behaviour tests stay green

#### Phase 3: Rules and texts

**Why:** The model joins the facts to the call records and makes the rules. — source: DD-2, DD-3, DD-4

- [x] fault types from the declaration or from the use; `failure` rules; the two kinds of lines
- [x] `failure` rules from `catch` blocks
- [x] `permission` rules and the missing authorization
- [x] `_failure` and `_permission` in the DSL writer
- [x] Build and validate: T-1 to T-6 are green

#### Phase 4: Pages, sample and documents

**Why:** A rule that no page shows does not help a reader. — source: brief, "What to deliver" 6 to 8

- [x] view, summary, count line, index
- [x] sample codebase, then all example ontologies with their `make_sample.py`
- [x] documents
- [x] Build and validate: T-8 and T-9 are green, and the full suite passes

#### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| correct code shown as "ignored" | High | a closed list of forms; T-3 and T-6 |
| the correction for `this.` changes existing texts | Medium | T-9 compares each earlier id and text |
| many lines "cannot tell" in a large codebase | Low | one line for each call, no rule |

<a id="test-plan"></a>
#### Test Plan

Test Plan — kind feature, profile default, level standard.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | ignored fault, end to end | integration | proof-1 | R-1 | first | — | a statement call with a fault type gives the rule, the text and the line; a call without a fault type gives nothing — catches: the scan reports no lost save, or reports every call; an architect misses a real defect |
| T-2 | returned and translated fault | integration | proof-1 | R-2 | first | — | the four forms give `return` or `translate` with the right value — catches: a translated fault shown as returned, so a reader trusts a wrong contract |
| T-3 | handled exceptions | integration | proof-1 | R-3 | first | — | five blocks give ignore, return, translate, no rule and a sequence — catches: a block with other work shown as "ignored", which accuses correct code |
| T-4 | permission rules | integration | proof-1 | R-4 | first | — | the attribute at each of its four places, roles, policy and anonymous — catches: a role test lost, so an operation looks open to every user |
| T-5 | missing authorization | integration | proof-1 | R-5 | first | — | one line with "2 of 3"; no line for the other two scenarios — catches: the open operation is not listed, or an anonymous one is |
| T-6 | uncertain use of a result | integration | proof-1 | R-6 | first | — | a table of uses gives no rule and one line each — catches: a stored result shown as ignored |
| T-7 | calls with `this.` | integration | proof-1 | R-7 | first | — | both styles give the same rule ids — catches: a codebase in this style gets no rules, without a message |
| T-8 | pages, view, index and counts | integration | proof-1 | R-8 | first | — | both kinds in each output — catches: a kind in the JSON that no page shows |
| T-9 | the sample | integration | proof-1 | R-9 | first | — | the seven cases, and every earlier id with its text — catches: a changed id that makes certifications stale |
| T-10 | overloads with different results | integration | regression | R-1 | first | — | seven pairs of overloads and a call: only a certain call of the overload with a fault gives "ignored" — catches: correct code is accused, or a lost save is hidden (F-1.1) |
| T-11 | two implementations of one contract | integration | regression | R-5 | first | — | each open operation of each component is listed once, with its own count — catches: a second class hides an open operation (F-1.3) |

Mutant checks: required none; not required T-1, T-2, T-3, T-4, T-5, T-6, T-7, T-8, T-9 (each runs the commands on source files, so its type is not fast).

<a id="retrospective-repair-1"></a>
## Retrospective repair 1

Trigger: [F-1.1](../phase-07-retrospective/retrospective-1.md#f-1-1) and [F-1.3](../phase-07-retrospective/retrospective-1.md#f-1-3). Decisions: [DD-8](../decisions.md#dd-8), [DD-9](../decisions.md#dd-9), [DD-10](../decisions.md#dd-10). No requirement, scenario or test becomes weaker; two scenarios and two tests are new. Fence check: no fence is touched, because no id and no text form changes.

- [x] Write T-10 and T-11; each is red for the right reason
- [x] `behaviour_model.py`: the overloads that fit a call; one list of members for each component
- [x] The limits in the skill; samples, full suite

<a id="not-covered"></a>
**Not covered:**

- a result that is tested through a method of the project, a pattern (`is { IsFault: true }`) or a second variable: it is listed as "cannot tell";
- authorization in endpoint set-up code, a gateway or the configuration;
- a custom attribute that inherits from `Authorize`;
- a result type outside the source that no code tests: its calls give no rule;
- the comparison with a real codebase: step 5 of the larger plan.

**Coverage intent:** each requirement has one test; no numeric target.

#### Deviations Protocol

> "Any deviation from this Implementation Plan during Phase 05 must be:
> 1. Stopped immediately
> 2. Documented in `phase-05-implementation/phase.md` under the `deviations` anchor
> 3. Reviewed by the Architect before implementation continues"

In factory the delegate decides a deviation that changes how, never what.

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

<a id="open-items"></a>
## Open Items

None beyond DD-2 to DD-4, which wait for the review round.

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

One approach: facts in the scanner, rules in the model, texts in the shared writer. The plan has four phases and nine tests.
