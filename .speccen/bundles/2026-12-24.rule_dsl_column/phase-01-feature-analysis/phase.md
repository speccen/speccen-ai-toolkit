---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: Every business rule of the system ontology gets a generated DSL text (own statements, CEL conditions) next to its STE sentence, with five new rule kinds, a checker, a two-column rule card and regenerated examples
---

<a id="phase-top"></a>
# Rule DSL column — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="feature-description"></a>
## Request Description

### Request Summary

**Kind:** feature.

Each rule record of `speccen.ontology.rules/1` gets an optional formal text, `dsl`, generated from the same
facts as its STE `explanation`. The statements are the project's own; conditions and values are standard CEL.
A shared parser accepts or refuses a text. The domain and behaviour views show STE and DSL in two columns.
The rule model gets five kinds (`failure`, `transaction`, `permission`, `limit`, `correction`). All example ontology
pages are generated again.

**Done when:** every rule of the examples has a `dsl` that the checker accepts, or a stated reason why it has none;
both views show the two columns; the regenerated examples differ only where this change explains it; all suites pass.
Exact scenarios: Phase 04.

### Domain Context

The system ontology holds facts about a codebase, each with its provenance. Its rules store a condition as raw C#
or SQL text, so a script cannot compare, check or search them. Readers of the DSL are architects and agents; the
STE text stays for everyone else.

### Scope

| In | Out (the brief, "Not in this step") |
|---|---|
| five kinds, additive | detection of these kinds by the scanners |
| the `dsl` key and its generation | intended rules (the format must not block them) |
| the conversion of C# and SQL conditions to CEL | the flow diagram |
| grammar document and shared checker | the code graph |
| two-column rule card; DSL in pages and summaries | rules on the component map |
| the four example ontologies, documentation | the components scanner that refuses configuration values |

### Key Concepts & Terminology

| Term | Meaning in the brief |
|---|---|
| STE | Simplified Technical English, the sentence for all readers |
| DSL | the rule language: one statement on each line, an indented block belongs to the line above |
| CEL | Common Expression Language, the standard for conditions and values |
| recovered rule / intended rule | what the code does / what a person wants |
| rule card | the display of one rule, STE left and DSL right |
| checker | the shared parser that accepts or refuses a DSL text |
| limit / correction | a rule that only checks / a rule that also changes a value or a choice |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirmed or refuted by | Phase |
|---|---|---|---|
| H-1 | The 12 existing kinds can be written with the grammar of the brief, with at most small additive extensions | the facts each kind carries in the model code and the samples | 02 |
| H-2 | Most conditions found in the samples and fixtures can be converted to CEL without a guess | an inventory of the condition texts | 02 |
| H-3 | `dsl` can be generated at the place where `explanation` is generated | the code of both layers | 02 |

<a id="open-items"></a>
## Open Questions

| # | Item | Phase |
|---|---|---|
| O-1 | [O-1 \| Which facts does each kind carry, and which are missing for a DSL text?] | 02 |
| O-2 | [O-2 \| Which forms do the C# and SQL conditions take?] | 02 |
| O-3 | [O-3 \| How is a rule without a DSL text recorded?] | 03 |
| O-4 | [O-4 \| Where do the parser and the grammar document live?] | 03 |
| O-5 | [O-5 \| How do the state kinds look in the DSL?] | 03 |

The brief holds no line that asks the run to act. No open question blocks Phase 02.

<a id="interview"></a>
## Interview

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | When is this step done? | — | every sample rule has an accepted DSL text or a stated reason, both views show two columns, all suites pass | delegate: yes — basis: brief, "What to deliver" 2 to 5 — [DD-1](../decisions.md#dd-1) |
| 01/2 | Do the examples need rules of the five new kinds? | — | no: detection is out of scope, so tests prove these kinds | delegate: yes — basis: brief, "Not in this step" — [DD-2](../decisions.md#dd-2) |

## Binding decisions for Phase 03

None. DD-1 and DD-2 are local.

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

A feature: one generated formal text for each rule, checked by one shared parser, shown next to the STE sentence. Three
hypotheses about the existing kinds and conditions go to Phase 02.
