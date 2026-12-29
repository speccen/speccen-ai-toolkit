---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: An agent writes the business rules and the code-comment differences of a codebase; a script checks each proof and makes the pages
---

<a id="phase-top"></a>
# Rules read from code and comments — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="feature-description"></a>
## Request Description

### Request Summary

**Kind:** feature.

A new skill reads the code and the comments of a codebase, subject by subject. The agent writes each business rule in plain
English, and each place where code and comment disagree, into one text file. Each line has a proof: a file and a piece of text.
A script finds the line of each proof, refuses a file with a problem, and writes pages for people, agents and scripts. The
person decides about bugs.

**Done when:** DD-1. Exact scenarios: Phase 04.

### Domain Context

The system ontology has rules that show in the structure of the code: one rule for each place. A team also needs the meaning, the
rules inside calculations, and the comments that promise something else than the code does. Such a difference is often a bug.

### Scope

| In | Out (the brief, "Not in this step"; the specification, "Not in scope") |
|---|---|
| the skill text, with the strict second check and the optional issue step | running the application; proving a bug with a test |
| `proof.py`, shared and without knowledge of rules | fixing code or comments |
| the script, with `rules.json`, `rules.md` and `view.html`, and `--update` | a change of the domain or behaviour scanner |
| the layer in the index, the links and the start page | the status of a layer; `update_architecture.py`; `progress.json`; `shared-rules.md` |
| an example and the documentation | reading a real codebase; creating a real issue |

### Key Concepts & Terminology

| Term | Meaning in the brief |
|---|---|
| subject | one topic of the business, for example "lock of a document"; one round of reading |
| rule | what the code does, in one text, with a proof |
| difference | a place where a comment or a name says something else than the code does |
| conclusion | `code`, `comment` or `unused`: what is probably wrong |
| proof | `path ~ text`, or with an anchor: `path ~ anchor >> text`, `path ~ anchor << text` |
| gone | the text of a proof is not in the file any more |
| check again | the mark of a rule or a difference with a proof that is gone, in an update without a person |
| closed key | the key of a solved or withdrawn difference; it is never used again |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirmed or refuted by | Phase |
|---|---|---|---|
| H-1 | The check for configuration values can be used without a scan of the C# code | the check in the components command | 02 |
| H-2 | A new layer needs a change in the index, the links and the start page only | the shared modules | 02 |
| H-3 | The page writer of the domain layer has parts that a new view can use | the domain view | 02 |
| H-4 | The invented sample has comments that a difference can use | the sample sources | 02 |

<a id="open-items"></a>
## Open Questions

| # | Item | Phase |
|---|---|---|
| O-1 | [O-1 \| What is the anchor of a rule that has no key?] | 03 |
| O-2 | [O-2 \| Does the anchor text of a proof count when only the anchor is gone, or occurs more than once?] | 03 |
| O-3 | [O-3 \| Which settings files give the configuration values, when a proof can be in any file?] | 02, 03 |
| O-4 | [O-4 \| How does the start page show a list of differences and stay small?] | 03 |

The brief holds no line that asks the run to act outside its scope. No open question blocks Phase 02.

<a id="interview"></a>
## Interview

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | When is this step done? | — | the acceptance criteria as changed by the decisions, the example, the unchanged other layers, all suites | delegate: yes — basis: brief, "What to deliver" — [DD-1](../decisions.md#dd-1) |
| 01/2 | On which code is the skill checked in this run? | — | the invented sample and small test inputs only | delegate: yes — basis: brief, "Not in this step" — [DD-2](../decisions.md#dd-2) |

## Binding decisions for Phase 03

None. DD-1 and DD-2 are local.

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

A feature: the agent reads and writes, a script proves and publishes, the person decides. Four hypotheses about shared parts of
the toolkit go to Phase 02.
