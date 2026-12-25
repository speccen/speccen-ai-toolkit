---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: The facts are available in the call records and the scanner; the scan misses calls written with this., which must be corrected first
---

<a id="phase-top"></a>
# Behaviour failure and permission rules — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---


<a id="code-analysis"></a>
## Code Analysis

### Architecture Overview

| Part | Role for this change |
|---|---|
| `arch-ontology-components-behaviour/scripts/scan_behaviour.py` | reads method bodies as text: call sites, branches, exits, `try` statements |
| `arch-ontology-components-behaviour/scripts/behaviour_model.py` | joins the sites to the call records of the components layer and makes the rules |
| `arch-ontology-components-behaviour/scripts/render_behaviour_view.py` | writes `view.html`; one colour for each kind |
| `rule_dsl_text.py` | already writes the STE sentence and the DSL text of `failure` and `permission` |
| `rule_model.py` | already has both kinds and validates the records |
| `ontology_index.py` | shows the counts for each kind in the ontology index |

### Behavioural Analysis

```
  components.json      C# source
        │                  │
        │                  ▼
        │       ┌────────────────────────┐
        │       │ scan(): sites, chains, │
        │       │ exits, tries           │
        │       └───────────┬────────────┘
        ▼                   ▼
  ┌────────────────────────────────────┐
  │ build(): site matches a call record?│
  └──────┬──────────────────────┬──────┘
      no │                      │ yes
         ▼                      ▼
  ┌──────────────┐   ┌─────────────────────────────┐
  │ needs        │   │ gate, route, reject, derive │
  │ attention    │   └──────────────┬──────────────┘
  └──────────────┘                  ▼
                     ┌─────────────────────────────┐
                     │ catch block calls component?│
                     └──────┬───────────────┬──────┘
                        yes │               │ no
                            ▼               ▼
                     ┌────────────┐  ┌──────────────────┐
                     │ sequence   │  │ silent? → needs  │
                     │            │  │ attention        │
                     └─────┬──────┘  └────────┬─────────┘
                           └────────┬─────────┘
                                    ▼
                     ┌─────────────────────────────┐
                     │ validators, attributes,     │
                     │ events, operations, pages   │
                     └─────────────────────────────┘
```

- **Return type (H-1, confirmed).** Each call record holds `signature.returns`: the text, and `unwrapped`, which is the type
  inside `Task<…>`. `Task<Outcome<Order>>` gives `Outcome<Order>`.
- **Result type (H-2, confirmed in part).** A type in the scanned source has its properties in the scanner facts. A type
  from another folder or a package has none. Then only its use shows it: a test such as `saved.IsFault`.
- **`catch` blocks.** A block with no component call gives no rule today. When it also has no `throw`, it is listed under
  "Needs attention".
- **Attributes.** The scanners read attributes of properties only. No fact holds an attribute of a method or a type.

### Data Model

| Record | Key that this change uses |
|---|---|
| call record | `signature.returns.unwrapped` |
| operation of a component | `contract`: the interface member that it implements |
| site (scan) | `offset`, `close`, `path`, `block` |
| catch (scan) | `type`, `filter`, `rethrows`, `silent`, `throws` |

### Coding Patterns & Style

- One script for each step, loaded by path; standard library only; facts first, then rules, then pages.
- A fact that is not certain gives no rule, or a rule with `dsl_gap`.
- **Tests:** `unittest` in `tests/arch-ontology/`, run by `python -I -m unittest discover -s tests/arch-ontology`. A test runs the commands
  on a fixture codebase in a temporary folder. The marker `<bundle id>/T-<n>` is a comment above the test.

<a id="conventions"></a>
## Project Conventions Confirmation

#### `.github/SECURITY.md`
**Read:** ✓ — how to report a vulnerability. No rule for code. Other categories: N/A.

There is no `.claude/` folder and no `CLAUDE.md` in the repository. The binding conventions are the active decisions in `.speccen/decisions/`.

### Performance Characteristics

The scan reads each method body a fixed number of times. The new checks look at the text of one method for each call
site, so the cost grows with the sites in a method, as today.

### Relationship to Similar Components

`scan_csharp.py` accepts `this.` before a receiver (its `CALL` pattern). `scan_domain.py` does not (its `INVOKE` pattern), and the
behaviour scan uses that second pattern.

### Known Issues & Code Commentary

- **P02-1: the behaviour scan misses calls written with `this.`** A probe with `_orders.Save(order)` and
  `this.orderAccess.Save(order)` gave two call records, but one site. A codebase that always writes `this.` gets no
  integration rule at all, and no message says so.
- **P02-2: baseline.** On Windows with `core.autocrlf=true`, the tests that compare the committed samples fail on line endings only, and
  `test_layout_sizes_per_level` fails. Both were seen on the unchanged code.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| O-1 | [O-1 \| When does a return type hold a fault?] | 03 |
| O-2 | [O-2 \| Which handling has a certain DSL text, and which has a gap?] | 03 |
| O-3 | [O-3 \| Which condition and outcome does an authorization attribute state?] | 03 |
| O-4 | [O-4 \| Is the correction of P02-1 part of this step?] | 03 |

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Executive Summary

The change fits the structure: the texts, the ids and the record exist, and the return types are in the call records. The
dominant finding is P02-1. Without its correction, the new rules stay invisible in code that writes `this.` before a field, and
that is the pattern of the brief.
