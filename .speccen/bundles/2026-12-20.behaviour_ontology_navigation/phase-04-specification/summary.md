---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Six-phase plan; 8 requirements, 13 tests (2 safety-net, 10 proof-1, 1 logic); one binding placeholder raised (shared link module)
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** Implementation Plan in six phases; Test Plan of 13 tests at level light; specification assembled (8 requirements, 11 scenarios); interview 04/1–04/5 answered under delegation (DD-12…DD-16).

**Outcome:** one shared link module, `state_changes` joined from the domain layer, and rewritten static views and pages that link to the owning layer by `<key>=<id>` anchors, only to views that exist → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** 1 binding placeholder, pending → [table](./phase.md#adrs-raised)

**Open items carried forward:** → [detail](./phase.md#open-items)

| # | Item | Phase |
|---|---|---|
| DD-14 | [DD-14 \| Link helpers in one shared module `skills/arch/ontology_links.py`] — binding | review |
| — | [Residual \| Domain back-links depend on the order in which the layers are generated (DD-15)] | 05 |

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 0 corrections

| Item | Result | Evidence | Verified |
|---|---|---|---|
| Extensions | pass | no `.speccen/extensions/`; single row | n/a — bundle-internal |
| Proposed changes summary with change types | pass | [Proposed Changes Summary](./phase.md#implementation-plan) — create / modify / delete tables; data stores: none | n/a — bundle-internal |
| Target-state flow, linked to Phase 02 | pass | Target-State Execution Flow; link to `../phase-02-code-analysis/phase.md#behaviour` | n/a — bundle-internal |
| Strategy evaluation | pass | settled in Phase 03 and interview 04/1–04/5; no open alternative | n/a — bundle-internal |
| Phases numbered, each with Build and Validate | pass | Phases 1–6, each ends with "Build and Validate" | n/a — bundle-internal |
| Checklist items specific and traceable | pass | items name functions and files; plan anchors in code K-1…K-8 | confirmed (run 1) |
| Every phase has a Why with a source | pass | Phase 1 DD-1, DD-9; 2 DD-7, 11, 14; 3 log.md + DD-2, 3, 7, 10, 12, 16; 4 DD-5; 5 Phase 02 + DD-3, 7, 8; 6 DD-6, 15 + lesson | n/a — bundle-internal |
| Risk table | pass | six risks with mitigations | n/a — bundle-internal |
| Test Plan table, behaviours, Not covered, coverage intent | pass | [Test Plan](./phase.md#test-plan), [Not covered](./phase.md#not-covered) | n/a — bundle-internal |
| Classes; Proof per requirement; safety-net Retire when; no proof-2/3 | pass | R-1…R-8 each have a proof-1 row; T-1, T-2 retire on merge; none proof-2/3 | n/a — bundle-internal |
| Seams tagged | pass | plan 1.2: two `[seam]` items | n/a — bundle-internal |
| `test_register.py plan` exits 0 | pass | `ok`, exit 0 | n/a — bundle-internal |
| Intent seeds in STE, no TCO | pass | doc-executive.md, doc-business.md | n/a — bundle-internal |
| Deviations protocol | pass | stated, with the delegated-mode note | n/a — bundle-internal |
| Specification assembled; requirements and scenarios; renders | pass | specification.html rendered with `qlmanage` (dark mode, readable); `specification.md` projection | n/a — bundle-internal |
| Binding decisions have placeholders | pass | DD-14 ↔ `2026-12-20.shared_ontology_links_module`; listed under ADRs raised | n/a — bundle-internal |
| Summary links; index | pass | links to plan, specification, seeds; index regenerated | n/a — bundle-internal |
| Reach (self-check 7) | pass | DD-12…DD-16 each have a reach | n/a — bundle-internal |
| noticed-1 | the `files` line also calls `model_mod.render(model)` for the JSON | not relevant, because the plan does not change the JSON render call | K-4 run 1 | — |
| noticed-2 | `domain_model.py` names `rule_model.py` in its docstring | not relevant, because K-8 needs one layer script that loads it by path, and `behaviour_model.py:39` does | K-8 run 1 | — |

### Traceability

| Source | Requirement / ADR | Scenarios | Tests |
|---|---|---|---|
| Architect (earlier session): "lacking human readability" | R-6, R-2 | R-6 card; R-2 state change | T-10, T-5 |
| Architect: "links to the other ontology parts, eg. from the biz operations mentioned to components ontology" | R-3, R-8 | R-3 all targets, missing target; R-8 page | T-6, T-7, T-12, T-13 |
| Architect: "and even to the components domain, cause a behaviour is triggered by domain state changes anyway" | R-1, R-2, R-3, R-5 | R-1 transition and reaction, no domain; R-5 back-links | T-3, T-4, T-5, T-6, T-9 |
| Architect: "a human should be able to navigate around" | R-3, R-4, R-5, R-7 | R-4 marks and rows; R-7 every link resolves | T-6, T-8, T-9, T-11 |
| ADR `view_links_to_the_owning_layer` (DD-2) | R-3 | R-3 all targets | T-6 |
| ADR `views_link_by_relative_path_and_hash` (DD-3) | R-3, R-5, R-7 | R-7 | T-6, T-9, T-11 |
| ADR `state_changes_joined_from_the_domain_layer` (DD-4) | R-1 | R-1 both | T-3, T-4 |
| ADR `anchor_keys_for_ontology_elements` (DD-7) | R-4, R-5 | R-4, R-5 | T-8, T-9, T-13 |
| ADR `state_changes_stored_on_steps` (DD-11) | R-1 | R-1 | T-3 |
| ADR `shared_ontology_links_module` (DD-14) | R-3 | R-3 | T-13 |
| DD-1 (rule records unchanged) | — (refactoring guard) | — | T-1, T-2 (safety-net) |

Every requirement has a scenario and a proof-1 test; every scenario has a test; every
specification item traces to Phase 01 intent, a Phase 03 decision or an ADR.

Claims

- K-1 (row 6) · `behaviour_model.py` has `build`, nested `steps`, `explain_operation`, `summary_page`, `operation_page`, `pages(model)` · `grep -n "def build\|def steps\|def explain_operation\|def summary_page\|def operation_page\|def pages" skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py` · six matches → confirmed
- K-2 (row 6) · `render_behaviour_view.render(model)` and `render_domain_view.render(model)` take one argument · grep `def render` in both · `def render(model):` twice → confirmed
- K-3 (row 6) · `domain_model.py` has `entity_page(model, entity)` and `pages(model)` · grep · two matches → confirmed
- K-4 (row 6) · both `write_layer` build `files` with `view_mod.render(model)` and `model_mod.pages(model)` · grep `view_mod.render(model)` in both inspect scripts · one line each → confirmed
- K-5 (row 6) · `examples/components-behaviour-ontology/make_sample.py` builds the domain layer before the behaviour layer · `grep -n "domain.build(out)\|write_layer" …/make_sample.py` · `domain.build` line before `inspect.write_layer` line → confirmed
- K-6 (row 6) · `test_behaviour_ontology.py` defines `class Workspace` with `with_domain` · grep · `def __init__(self, source=FIXTURE / "src", with_components=True, with_domain=True)` → confirmed
- K-7 (row 6) · `skills/arch/ontology_links.py` does not exist yet · `ls skills/arch/ontology_links.py` · no such file → confirmed
- K-8 (row 6) · `rule_model.py` is loaded by path by the layer scripts (the pattern DD-14 follows) · `grep -rn "rule_model.py" skills/arch/*/scripts/*.py | head -3` · at least one `_load(…rule_model.py…)` → confirmed
