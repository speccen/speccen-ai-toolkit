---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Four-phase plan — tests, facts, model and configuration values, view with examples and documents; 8 requirements, 17 proof-1 tests at level standard, three retrospective repairs
---

<a id="phase-top"></a>
# Operation sequence diagrams — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="implementation-plan"></a>
## Implementation Plan

#### Proposed Changes Summary

| File | Change |
|---|---|
| `skills/arch/csharp_path.py` | one more question to a method body: how the block at a place ends, and which loops are around a place |
| `arch-ontology-components-behaviour/scripts/scan_behaviour.py` | the flow of each method: calls, own methods, stops, caught exceptions, with their conditions |
| `arch-ontology-components-behaviour/scripts/behaviour_model.py` | the key `flows`: joins the flow to components, rules, events and other classes |
| `arch-ontology-components-behaviour/scripts/render_sequence.py` | new: one SVG for each operation |
| `arch-ontology-components-behaviour/scripts/render_behaviour_view.py` | puts the diagram in the card of the operation |
| the three `inspect_*.py` commands; `skills/arch/config_values.py` (new) | replace configuration values; write LF |
| `tests/arch-ontology/test_sequence_diagrams.py` | new: T-1 to T-8 |
| `test_behaviour_ontology.py`, `test_rule_dsl.py` | three tests that expect a refusal now expect the value to be left out |
| `examples/components-ontology/src/`, the example ontologies | the missing cases; built again |
| the skills, `README.md`, `ARCHITECTURE.md`, `examples/README.md`, `system-ontology.md` | the diagram, the limits, the replaced values |

Files deleted: none. Data stores whose structure changes: None.

#### Target-State Execution Flow

```
        ┌──────────────────────────────────┐
        │ method body, read by the scan    │
        └────────────────┬─────────────────┘
                         ▼
        ┌──────────────────────────────────┐
        │ flow of the method: calls, own   │
        │ methods, stops, caught exceptions│
        │ in the order of the code         │
        └────────────────┬─────────────────┘
                         ▼
          ┌────────────────────────────┐ no    ┌────────────────────────┐
          │ call has a call record?    ├──────►│ certain in another way?│
          └──────────────┬─────────────┘       └──────┬──────────┬──────┘
                     yes ▼                        yes │       no │
        ┌──────────────────────────────────┐          ▼          ▼
        │ step with its rules              │    step without   step that says
        └────────────────┬─────────────────┘    a rule         "not certain"
                         ▼
        ┌──────────────────────────────────┐
        │ values of the configuration are  │
        │ replaced by a fixed word         │
        └────────────────┬─────────────────┘
                         ▼
        ┌──────────────────────────────────┐
        │ SVG for each operation, pages    │
        └────────────────┬─────────────────┘
                         ▼
          ┌────────────────────────────┐ yes
          │ an output still has a value├──────► exit 4, nothing written
          └──────────────┬─────────────┘
                      no ▼
                       write
```

Changed: the flow, the step without a rule, the replacement and the SVG are new. Compare the [current-state flow](../phase-02-code-analysis/phase.md#code-analysis).

#### Implementation Phases

#### Phase 1: Failing tests

**Why:** The tests must fail on an assertion before the behaviour exists. — source: brief, "Limits"

- [x] Write T-1 to T-8 against the commands, which exist already
- [x] Run them and record that each one fails on an assertion

#### Phase 2: Facts of a flow

**Why:** The diagram shows only what the scan knows, and P02-1 and P02-2 hide calls. — source: Phase 02 P02-1 and P02-2, DD-3, DD-4

- [x] the flow of each method in the scan
- [x] `flows` in the model, with the rules of each step and the line under "Needs attention"
- [x] Build and validate: the existing behaviour tests stay green

#### Phase 3: Configuration values and line endings

**Why:** The largest codebase cannot be scanned today. — source: log.md, the confirmed scope; DD-5, DD-8

- [x] the shared replacement, used by the three commands; LF
- [x] Build and validate: T-7 is green

#### Phase 4: Diagram, examples and documents

**Why:** The Architect asked for the diagram on the page. — source: brief, "What to deliver" 1, 2, 4, 6; DD-6, DD-7

- [x] the SVG, the card and the legend
- [x] sample code, then all example ontologies
- [x] a look at the diagrams in a browser, light and dark
- [x] the comparison on the real codebase, outside the repository; documents
- [x] Build and validate: T-1 to T-8 are green, and the full suite passes, also with LF

#### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| a diagram states a flow that the code does not have | High | conditions only from the path module; "not certain" in words; T-1 to T-5 |
| a value stays in an output in a form that the replacement does not know | High | the check of each output stays; T-7 |
| texts in the SVG cover each other | Medium | one row for each step; a look in the browser |
| existing pages change | Medium | `flows` is a new key; T-8 |

<a id="test-plan"></a>
#### Test Plan

Test Plan — kind feature, profile default, level standard.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | diagram, end to end | integration | proof-1 | R-1 | first | — | lanes, arrows and order of a small codebase, read from the SVG — catches: a call is lost or is in the wrong order, and an architect reads a flow that the code does not have |
| T-2 | conditions and loops | integration | proof-1 | R-2 | first | — | `if`, `else`, `switch`, `foreach` and an uncertain path — catches: a call under a condition looks as if it always happens |
| T-3 | stops | integration | proof-1 | R-3 | first | — | five forms of a stop, in the operation and in a called method — catches: a check that ends the operation is not in the diagram, or a normal block is shown as a stop |
| T-4 | problems and rule links | integration | proof-1 | R-4 | first | — | ignored fault, returned fault and caught exceptions — catches: a lost save looks normal, or a handled fault looks like a problem |
| T-5 | calls without a record | integration | proof-1 | R-5 | first | — | a lazy field, another class, two classes that fit — catches: the diagram of an operation is empty or too short, or it shows the steps of the wrong class |
| T-6 | large and circular operations | integration | proof-1 | R-6 | first | — | repeated, circular and deep call chains — catches: the command never ends, or the page has millions of steps |
| T-7 | configuration values | integration | proof-1 | R-7 | first | — | three commands on a source with the value as text, as an escaped text and as a folder name; and a value that stays — catches: a value is written in one of its forms, or a normal codebase is refused |
| T-8 | examples | integration | proof-1 | R-8 | first | — | the committed examples against the version before this change, and the bytes of the written files — catches: a diagram without a target for its links, a changed rule id, or a hash that differs between computers |
| T-9 | place of a stop | integration | proof-1 | R-3 | first | — | a call in a `return`, in a block, in a `throw` and in a `catch` — catches: the diagram shows a call after the end of the method |
| T-10 | other forms of a call | integration | proof-1 | R-1 | first | — | two classes with one interface, a method as an argument, `?.`, `this.`, a base class — catches: a call is not in the diagram, and nobody knows |
| T-11 | `catch` clauses | integration | proof-1 | R-4 | first | — | a filter, and a stop in the second of two clauses — catches: a handled exception looks wider than it is, or a stop has the rule of another clause |
| T-12 | type of the object, local function | integration | proof-1 | R-5 | first | — | a type outside the source, a type in the source, a local function — catches: the diagram shows the steps of a class that does not run |
| T-13 | value with a quote | integration | proof-1 | R-7 | first | — | three commands on a value with a quote and braces — catches: a password with a quote is in a page |
| T-14 | class that runs | integration | proof-1 | R-1 | first | — | a virtual and an abstract step of a base class, in a manager and in an engine; an overload in the base class — catches: the diagram shows a call that does not run |
| T-15 | inherited call in an expression | integration | proof-1 | R-1 | first | — | after `=>`, `??` and `?`; a local function; `nameof` — catches: an operation with `=>` has an empty diagram, or a name is shown as a call |
| T-16 | ordinary forms of code | integration | proof-1 | R-1 | first | — | a table of 43 forms with the calls that each one has — catches: a common way to write a call is not in the diagram |
| T-17 | abstract class as a dependency | integration | proof-1 | R-5 | first | — | one class below it, two classes below it, a method that no class overrides — catches: the diagram shows a version that never runs |

Mutant checks: required none; not required T-1, T-2, T-3, T-4, T-5, T-6, T-7, T-8, T-9, T-10, T-11, T-12, T-13, T-14, T-15, T-16, T-17 (each runs the commands on source files, so its type is not fast).

Three earlier tests expect code 4 for a text in the code that is also a configuration value. The scope that the Architect
confirmed changes this result. The tests keep their assertion that no value is written, and get the check for the fixed word.
The two earlier tests that put a value in the facts by hand do not change.

## Retrospective repair 1

Trigger: [F-1.1](../phase-07-retrospective/retrospective-1.md#f-1-1), [F-1.2](../phase-07-retrospective/retrospective-1.md#f-1-2) and [F-1.3](../phase-07-retrospective/retrospective-1.md#f-1-3). Decisions: DD-9 to DD-12 in [decisions](../decisions.md#dd-9). No requirement, scenario or test becomes weaker; seven scenarios and five tests are new. Fence check: DD-9 complies with [FR-6](../decisions.md#fr-6), and DD-11 with [FR-2](../decisions.md#fr-2). No rule id and no rule text changes.

- [x] Write T-9 to T-13; each is red for the right reason
- [x] `scan_flow.py`: the place of a stop, the other forms of a call, the clause of a stop, the type of the object
- [x] `behaviour_model.py` and the drawing: a call with no certain target, the filter
- [x] `config_values.py`: one list of forms for the replacement and the check
- [x] The limits in the skill; samples; full suite on Windows and with LF; the real codebase again

## Retrospective repair 2

Trigger: [F-2.1](../phase-07-retrospective/retrospective-2.md#f-2-1) and [F-2.2](../phase-07-retrospective/retrospective-2.md#f-2-2). Decisions: [DD-13](../decisions.md#dd-13), [DD-14](../decisions.md#dd-14). No requirement, scenario or test becomes weaker; two scenarios and two tests are new. Fence check: DD-13 complies with [FR-6](../decisions.md#fr-6).

- [x] Write T-14 and T-15; each is red for the right reason
- [x] The class that runs, the overload that fits, the place of an inherited call
- [x] F-2.3 to F-2.6 in the same functions
- [x] The skill; samples; full suite on Windows and with LF; the real codebase again

## Retrospective repair 3

Trigger: [F-3.1](../phase-07-retrospective/retrospective-3.md#f-3-1) and [F-3.2](../phase-07-retrospective/retrospective-3.md#f-3-2). The budget of two repairs was used; the Architect lifted it: "yes to both, do the third repair and run until it works, no limit on rounds" ([log](../log.md)). Decisions: [DD-15](../decisions.md#dd-15) to [DD-17](../decisions.md#dd-17). No requirement, scenario or test becomes weaker; three scenarios and two tests are new. Fence check: DD-15 complies with [FR-5](../decisions.md#fr-5) and [FR-7](../decisions.md#fr-7), and DD-17 with [FR-6](../decisions.md#fr-6).

- [x] Write T-16 and T-17; each is red for the right reason
- [x] Inherited fields; the rule for a local function; type arguments; own methods as arguments; interpolated texts
- [x] The class that runs for an abstract class
- [x] The skill; samples; full suite on Windows and with LF; the real codebase again

<a id="not-covered"></a>
**Not covered:**

- a call on an object that is not a component, and that gets no component: its result can be in a condition, but it is no step;
- a component in a list, a property or a factory result;
- a stop in a `switch` section or in an expression: a later step shows it as its condition or as not certain;
- the components layer still has no record of a call through a lazy field;
- a name that the person gives to the codebase or the data store and that is also a configuration value: still code 4.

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

None beyond DD-3 to DD-5, which wait for the review round.

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

One approach: a flow for each method in the scan, joined to rules in the model, drawn as SVG in Python. The plan has four
phases and eight tests.
