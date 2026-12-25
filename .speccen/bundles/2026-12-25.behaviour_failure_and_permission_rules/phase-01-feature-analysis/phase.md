---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: The behaviour scan finds failure and permission rules, and lists ignored faults and operations without authorization under Needs attention
---

<a id="phase-top"></a>
# Behaviour failure and permission rules — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="feature-description"></a>
## Request Description

### Request Summary

**Kind:** feature.

The behaviour layer gets rules of two kinds that the rule model already defines: `failure` (what a caller does with a
fault or an exception of a component call) and `permission` (who can call an operation). Two facts are also listed
under "Needs attention": a fault that the caller ignores, and an operation without authorization in a contract where
other operations have it.

**Done when:** the sample shows one example of each case, both facts are listed with their `file:line`, no existing rule id
changes, and all suites pass. Exact scenarios: Phase 04.

### Domain Context

The behaviour layer describes how components call each other, as facts with provenance. A review by hand found two
serious defects that this layer cannot show today. Readers are architects and agents.

### Scope

| In | Out (the brief, "Not in this step") |
|---|---|
| faults: ignore, return, translate | `transaction` rules |
| exceptions: ignore, throw again, throw another one | retry settings and retry libraries |
| authorization attributes and `AllowAnonymous` | layer permissions |
| the two lists under "Needs attention" | `limit` and `correction` rules |
| pages, view, sample, documentation | authorization in set-up code, gateways or configuration |
|  | the components scanner that refuses configuration values; flow diagram; code graph; component map |

### Key Concepts & Terminology

| Term | Meaning in the brief |
|---|---|
| fault | a failure that a component returns as a value, not as an exception |
| result type | the declared return type that can hold a fault |
| ignored | the caller does not look at the result; stored, returned, passed on or tested is not ignored |
| translate | the caller returns or throws another failure |
| needs attention | a list of facts for a person, not verdicts |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirmed or refuted by | Phase |
|---|---|---|---|
| H-1 | The declared return type of a called component is available to the behaviour layer | the call records | 02 |
| H-2 | The code can show that a type holds a fault, also when its declaration is outside the scanned folder | the scanner facts | 02 |
| H-3 | The new kinds fit the pages without a new layout | the page writers | 02 |

<a id="open-items"></a>
## Open Questions

| # | Item | Phase |
|---|---|---|
| O-1 | [O-1 \| When does a return type hold a fault?] | 03 |
| O-2 | [O-2 \| Which handling has a certain DSL text, and which has a gap?] | 03 |
| O-3 | [O-3 \| Which condition and outcome does an authorization attribute state?] | 03 |

The brief holds no line that asks the run to act. No open question blocks Phase 02.

<a id="interview"></a>
## Interview

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | When is this step done? | — | the sample shows each case, both facts are listed, ids stay, all suites pass | delegate: yes — basis: brief, "What to deliver" 1 to 7 — [DD-1](../decisions.md#dd-1) |

## Binding decisions for Phase 03

None. DD-1 is local.

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

A feature: two existing rule kinds get detection, and two facts reach the person. Three hypotheses about the available
facts go to Phase 02.
