---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: The scanner has most facts of a diagram, the model keeps few of them; two writing styles hide calls from every operation
---

<a id="phase-top"></a>
# Operation sequence diagrams — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="code-analysis"></a>
## Code Analysis

### Architecture Overview

| Part | Role for this change |
|---|---|
| `skills/arch/csharp_path.py` | the conditions on the way to a statement; how a block ends |
| `arch-ontology-components-behaviour/scripts/scan_behaviour.py` | the calls, early exits, branches and `try` blocks of each method |
| `arch-ontology-components-behaviour/scripts/behaviour_model.py` | joins calls to call records, makes the rules and the step tree of an operation |
| `arch-ontology-components-behaviour/scripts/render_behaviour_view.py` | writes `view.html` in Python, without a script |
| the three `inspect_*.py` commands | check every output for configuration values, then write |

### Behavioural Analysis

```
  C# source ──► scan ──► calls, exits, branches, tries (each with its path)
                              │
                              ▼
               ┌──────────────────────────────┐ no
               │ call matches a call record?  ├────► needs attention
               └──────────────┬───────────────┘
                          yes ▼
               ┌──────────────────────────────┐
               │ rules, step tree             │
               └──────────────┬───────────────┘
                              ▼
               ┌──────────────────────────────┐ yes
               │ an output has a              ├────► exit 4,
               │ configuration value?         │      nothing written
               └──────────────┬───────────────┘
                           no ▼
                        pages
```

- **Order (H-1, confirmed in part).** The step tree is in the order of the lines. It holds only calls with a call record, own
  methods, raised events and the exits that have a rule.
- **Conditions (H-2, confirmed in part).** The scanner has the path of each call and each exit. The step tree does not keep it.
- **Checks without a rule (H-3, confirmed in part).** The scanner knows an `if` whose first statement is `return` or `throw`. It
  does not know a longer block that ends with one, or a call such as `SomeException.ThrowIf…(…)`.
- **Refusals (H-4, confirmed).** A run on a real codebase, outside the repository: 4 of 62 checked values are in the outputs. The four look like the names of
  namespaces, and those names are also folder names of the source. None has the form of a password or a key.

### Data Model

| Record | Key that this change uses |
|---|---|
| method (scan) | `sites`, `exits`, `chains`, `tries`; each has a `path` |
| operation (`behaviour.json`) | `steps`: the call tree |
| rule | `enforced_at`: file and line |

### Coding Patterns & Style

- One script for each step, loaded by path; standard library only; facts first, then rules, then pages.
- Generated names link by relative path and hash. A link exists only when its target exists.
- **Tests:** `unittest` in `tests/arch-ontology/`, run by `python -I -m unittest discover -s tests/arch-ontology`. A test runs the
  commands on a fixture codebase in a temporary folder. The marker `<bundle id>/T-<n>` is a comment above the test.

<a id="conventions"></a>
## Project Conventions Confirmation

#### `.github/SECURITY.md`
**Read:** ✓ — how to report a vulnerability. No rule for code. Other categories: N/A.

There is no `.claude/` folder and no `CLAUDE.md` in the repository. The binding conventions are the active decisions in
`.speccen/decisions/`.

### Performance Characteristics

The scan reads each method body a fixed number of times. A flow for each method adds one more reading of the bodies that
hold a call or an exit. A page that opens each called method again at each place can grow very fast in a deep call chain.

### Relationship to Similar Components

The components view has a call chain for each operation, without conditions and stops. The domain view draws its state
diagrams as SVG in Python.

### Known Issues & Code Commentary

- **P02-1: calls through a lazy field are missed.** `_engine.Value.Import(…)` on a `Lazy<IEngine>` gives no call record and no site. On
  the real codebase every operation of the largest manager has an empty step tree for this reason, without a message.
- **P02-2: a component that is given to another class.** `Document.Create(file, _access)` calls the component inside
  `Document`. No layer sees that call, and the operation looks shorter than it is.
- **P02-3: line endings.** The commands write pages with the line endings of the computer. The hash of a layer then differs between
  Windows and Linux, which broke the examples in the last run.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| O-2 | [O-2 \| How is a configuration value left out of a page without making the page wrong?] | 03 |
| O-3 | [O-3 \| What does the diagram show for an operation with many steps?] | 03 |
| O-4 | [O-4 \| How is the diagram drawn: by the page writer, or by a script in the page?] | 03 |
| O-5 | [O-5 \| Where are the facts of the diagram kept, so that rules and the step tree do not change?] | 03 |
| O-6 | [O-6 \| Does the diagram show the calls of P02-1 and P02-2, which have no call record?] | 03 |
| O-7 | [O-7 \| Do the commands write Linux line endings (P02-3)?] | 03 |

O-1 is answered: the diagram needs the path of each step, every stop, handled exceptions, loops, and the calls of P02-1 and P02-2.

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

The scanner already has most facts of a diagram. The model drops the conditions and the checks without a rule. The dominant
finding is P02-1 with P02-2: without them, the diagram of an operation can be empty or too short in real code.
