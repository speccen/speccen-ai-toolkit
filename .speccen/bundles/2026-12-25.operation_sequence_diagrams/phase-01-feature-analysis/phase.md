---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: The behaviour view shows a generated sequence diagram for each operation, and a codebase with configuration values can be scanned
---

<a id="phase-top"></a>
# Operation sequence diagrams — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="feature-description"></a>
## Request Description

### Request Summary

**Kind:** feature.

The view of the behaviour layer shows a sequence diagram for each operation: a lane for each component, the calls in
order, the conditions, and the places where the operation stops. Each step links to its rules. The diagram comes from the
facts of the scan. The scan of a codebase whose code holds the same text as a configuration value writes its pages, and
leaves the value out.

**Done when:** DD-1. Exact scenarios: Phase 04.

### Domain Context

The behaviour layer explains operations to architects and agents. A page made by hand showed that a diagram answers "what
happens, in which order, and where does it stop" faster than a call tree and tables. The refusal of the components scan
makes the layers unusable for a codebase with common words in its configuration.

### Scope

| In | Out (the brief, "Not in this step") |
|---|---|
| lanes, calls in order, conditions, choices, stops, inner steps, events | the "As documented" view |
| links from a step to its rules; an ignored fault as a visible problem | the code graph |
| a check without a rule says so | rules on the component map |
| leaving a configuration value out instead of refusing | `transaction` rules |
| examples, comparison, documentation | short labels written by a person or an agent |

### Key Concepts & Terminology

| Term | Meaning in the brief |
|---|---|
| operation | a public method of a component that the ontology lists |
| lane | the vertical line of one component in the diagram |
| stop | a place where the operation returns or throws before its last step |
| ignored fault | a fault of a call that the caller does not look at |
| configuration value | a value in a settings file of the codebase; it is never written to a page |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirmed or refuted by | Phase |
|---|---|---|---|
| H-1 | The step tree of an operation holds the calls and stops in the order of the code | the behaviour model | 02 |
| H-2 | The condition of a call is available for each step, not only in its rule | the behaviour model | 02 |
| H-3 | A check that stops before the last call but has no rule is known to the scanner | the scanner facts | 02 |
| H-4 | Most refusals come from short or common text, not from a secret | the refusal check, on a real codebase | 02 |

<a id="open-items"></a>
## Open Questions

| # | Item | Phase |
|---|---|---|
| O-1 | [O-1 \| Which facts must be added to the step tree for a diagram?] | 02 |
| O-2 | [O-2 \| How is a configuration value left out of a page without making the page wrong?] | 03 |
| O-3 | [O-3 \| What does the diagram show for an operation with many steps?] | 03 |
| O-4 | [O-4 \| How is the diagram drawn: by the page writer, or by a script in the page?] | 03 |

The brief holds no line that asks the run to act. No open question blocks Phase 02.

<a id="interview"></a>
## Interview

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | When is this step done? | — | the examples, a scan with configuration values, the comparison, stable ids, all suites | delegate: yes — basis: brief, "What to deliver" — [DD-1](../decisions.md#dd-1) |
| 01/2 | Where does the result of the comparison go? | — | the page stays local; the bundle has general words only | delegate: yes — basis: brief, "Limits" — [DD-2](../decisions.md#dd-2) |

## Binding decisions for Phase 03

None. DD-1 and DD-2 are local.

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

A feature: the facts of the behaviour layer become a diagram for each operation, and the scan no longer refuses a codebase
because of its configuration. Four hypotheses about the available facts go to Phase 02.
