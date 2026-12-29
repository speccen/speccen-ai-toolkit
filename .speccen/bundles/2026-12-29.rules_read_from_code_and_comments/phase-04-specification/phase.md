---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Five-phase plan — tests, proof, layer, index and start page, skill and example; 8 requirements, 8 proof-1 tests at level standard
---

<a id="phase-top"></a>
# Rules read from code and comments — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="implementation-plan"></a>
## Implementation Plan

#### Proposed Changes Summary

| File | Change |
|---|---|
| `skills/arch/proof.py` | new: a proof and its line |
| `skills/arch/arch-ontology-rules-reading/SKILL.md` | new: the method |
| `…/scripts/build_rules.py`, `…/scripts/render_rules.py` | new: the checks, the model and the pages |
| `skills/arch/ontology_index.py`, `skills/arch/ontology_links.py` | one more layer |
| `render_domain_view.py`, `render_behaviour_view.py` | one more name under "Other layers" |
| `skills/arch/render_start_page.py`, `start-page/start.js`, `start-page/start.css` | the layer, an anchor in a search item, the list of differences |
| `tests/arch-ontology/test_rules_reading.py` | new: T-1 to T-8 |
| `examples/components-ontology/src/`, `examples/components-behaviour-ontology/` | comments at the end of lines; the new layer |
| `README.md`, `ARCHITECTURE.md`, `examples/README.md`, `rule-model.md`, `system-ontology.md`, the governing skill, the CI workflow | the layer is described where the others are |

Files deleted: none. Data stores whose structure changes: None.

#### Target-State Execution Flow

```
        ┌──────────────────────────────────┐
        │ rules.txt, written by the agent  │
        └────────────────┬─────────────────┘
                         ▼
          ┌────────────────────────────┐ yes
          │ a line has a configuration ├──────► exit 4, names the line,
          │ value?                     │        nothing written
          └──────────────┬─────────────┘
                      no ▼
        ┌──────────────────────────────────┐
        │ read each line; check the keys   │
        │ over all codebases; find each    │
        │ proof with proof.py              │
        └────────────────┬─────────────────┘
                         ▼
          ┌────────────────────────────┐ yes
          │ an error in the file?      ├──────► exit 1, one list,
          └──────────────┬─────────────┘        nothing written
                      no ▼
          ┌────────────────────────────┐ yes, no --update ──► exit 1, same list
          │ a proof is gone?           │
          │                            ├─ yes, --update ────► mark "check again",
          └──────────────┬─────────────┘                      write, exit 3
                      no ▼
        ┌──────────────────────────────────┐
        │ rules.json, rules.md, view.html, │
        │ index.md: exit 0                 │
        └──────────────────────────────────┘
```

New: everything before the last box. The last box is as for the other layers. Compare the [current-state flow](../phase-02-code-analysis/phase.md#code-analysis).

#### Implementation Phases

#### Phase 1: Seams and failing tests

**Why:** Each test must fail on an assertion before the behaviour exists. — source: brief, "Tests"

- [ ] [seam] `skills/arch/proof.py` with `Wrong`, `Reader(root)` and `Reader.find(text)`, no behaviour
- [ ] [seam] `arch-ontology-rules-reading/scripts/build_rules.py` with `main(argv)` and `write_layer(onto, name, root, update, settings)`, no behaviour
- [ ] Write T-1 to T-8 in `tests/arch-ontology/test_rules_reading.py`; each is red on an assertion

#### Phase 2: The proof

**Why:** The layer and three later skills need the line of a proof. — source: brief, "What to deliver" 2; [DD-4](../decisions.md#dd-4)

- [ ] `proof.py`: the form, the text of a file, the line, the reasons and the warnings
- [ ] Build and validate: T-1 is green

#### Phase 3: The layer

**Why:** The agent needs its errors in one list, and a person needs the pages. — source: brief, "What to deliver" 1; [DD-3](../decisions.md#dd-3), [DD-6](../decisions.md#dd-6), [DD-9](../decisions.md#dd-9)

- [ ] `build_rules.py`: the lines, the keys over all codebases, the configuration check, `--update`, the exit codes
- [ ] `render_rules.py`: `rules.md` and `view.html`
- [ ] Build and validate: T-2 to T-5 are green

#### Phase 4: Index, links and start page

**Why:** A person finds the layer only through these pages. — source: brief, "What to deliver" 3; [DD-5](../decisions.md#dd-5), [DD-8](../decisions.md#dd-8)

- [ ] `ontology_index.py`: the section and the store line; `ontology_links.py`: the layer; "Other layers" in the domain and behaviour views
- [ ] `render_start_page.py`, `start.js`, `start.css`: the layer, the anchor of a search item, the list with its filter
- [ ] Build and validate: T-6 and T-7 are green; the tests of the other layers stay green

#### Phase 5: Skill, example and documents

**Why:** The script checks, but the agent needs the method. — source: brief, "What to deliver" 1 and 4; [DD-7](../decisions.md#dd-7)

- [ ] `arch-ontology-rules-reading/SKILL.md`
- [ ] comments in the invented source, `rules.txt`, `make_sample.py`, the built example
- [ ] `README.md`, `ARCHITECTURE.md`, `examples/README.md`, `rule-model.md`, `system-ontology.md`, the governing skill, the CI paths
- [ ] a look at both pages in a browser, light and dark
- [ ] Build and validate: T-8 is green, and all of `tests/arch-ontology`

#### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| a proof finds the wrong line | High | the nearest hit from the anchor; a warning for more than one hit; T-1 |
| a value of the configuration gets into a page | High | each line and each output is checked first; T-5 |
| outputs of other layers change | Medium | text of the new layer only when it exists; T-6 and the tests of the other layers |
| comments in the invented source change the other examples | Medium | only at the end of existing lines; the example tests |

<a id="test-plan"></a>
#### Test Plan

Test Plan — kind feature, profile default, level standard.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | proof.py | unit | proof-1 | R-1 | first | — | the seven scenarios, on small files — catches: a link goes to the wrong line, and a developer reads code that is not the proof |
| T-2 | the input file | integration | proof-1 | R-2 | first | — | one file with each error, two codebases, a file with CRLF and a mark — catches: an agent repairs one error per run, or a key gets a second meaning |
| T-3 | the pages | integration | proof-1 | R-3 | first | — | each link has its file and line; the bytes of two builds; a text with signs of HTML and Markdown — catches: a broken link, or a page that changes without a reason |
| T-4 | --update | integration | proof-1 | R-4 | first | — | a proof that is gone, and a second error — catches: an update deletes a rule without a word, or hides an error |
| T-5 | configuration value | integration | proof-1 | R-5 | first | — | a value in a line, and a value that is a folder name — catches: a password is in a page or in the message |
| T-6 | index, links, rule ids | integration | proof-1 | R-6 | first | — | the sample layers with and without the new layer — catches: a link to a rule that does not exist, or a changed output of another layer |
| T-7 | start page | integration | proof-1 | R-7 | first | — | the page and the search in node — catches: a search result opens the top of the page, or a solved difference looks open |
| T-8 | skill and example | integration | proof-1 | R-8 | first | — | the committed example against a new build; the skill text — catches: an agent calls something a bug without the second check, or creates an issue without a go |

Mutant checks: required T-1; not required T-2, T-3, T-4, T-5, T-6, T-7, T-8.

<a id="not-covered"></a>
**Not covered:**

- that a rule or a difference is true: the script checks only that the text of the proof is there;
- a proof whose text is still there after the code around it changed;
- configuration values in other files than `appsettings*.json`, and in an `appsettings` file that is not strict JSON; the other layers have the same limit;
- a file in another old encoding than Windows-1252;
- the quality of the reading by an agent on a real codebase: the Architect checks this ([DD-2](../decisions.md#dd-2)).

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

None beyond DD-4, which waits for the review round.

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

One approach: a shared module for the proof, a script that checks and writes, and the layer in the shared index, links and start page.
