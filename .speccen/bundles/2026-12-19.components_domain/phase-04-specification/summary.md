---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Seven-phase plan for the shared rule model and arch-ontology-components-domain; 15 requirements; 15 proof-1 rows and 1 none row at level light; 2 binding placeholder ADRs raised
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** an Implementation Plan in 7 phases:
1. fixture and seams;
2. rule model;
3. domain scanner;
4. domain model;
5. outputs, view and index;
6. skill, readers, documents and sample;
7. validation.

A Test Plan with 16 rows, 15 requirements, the assembled specification and two intent seeds.

**Outcome:** a new skill with its own scanner on `scan_csharp.py`'s helpers. It reads
`components.json` and `schema.json` and writes `ontology/domain/<codebase>/` in the shared rule
format. → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** 2. Decided: 0. Pending: 2, both binding placeholders:
`rule_id_and_record_format` (B-1) and `domain_view_rendered_in_python` (B-4) →
[table](./phase.md#adrs-raised)

**Delegated decisions:** 3 new (DD-16 `MATERIAL — unconfirmed`, DD-17, DD-18), 18 in the bundle
([decisions](../decisions.md)).

**Open items carried forward:** none. Residual risks are in [Risk Mitigation](./phase.md#implementation-plan).
→ [detail](./phase.md#open-items)

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 2 corrections (T-1/R-1 now prove the integration family exists in the model; T-13/R-13 now prove triggers are named as a gap, DD-12).

| Item | Result | Evidence | Verified |
|---|---|---|---|
| Extensions in the Extensions table | pass | [Extensions](./phase.md#extensions): none, because `.speccen/extensions/specification/` does not exist | n/a — bundle-internal |
| Proposed changes list every affected file with its change type | pass | [Proposed Changes Summary](./phase.md#implementation-plan): 10 created, 9 modified, 0 deleted, no data-store change | confirmed (run 1) — claims 4–10, 12 |
| Target-state flow as ASCII, linked to Phase 02 | pass | [Target-State Execution Flow](./phase.md#target-flow) | n/a — bundle-internal |
| Strategy evaluation present | pass | Strategy Evaluation: 3 strategies, DD-10 selected | n/a — bundle-internal |
| Phases numbered and sequenced | pass | Phases 1–7 | n/a — bundle-internal |
| Checklist items specific and traceable | pass | each item names a file, function or fixture member | confirmed (run 1) — claims 1, 2, 3, 11 |
| Each phase ends with Build and Validate | pass | 1.4, 2.3, 3.3, 4.6, 5.5, 6.5, 7.1 | n/a — bundle-internal |
| Every phase states a Why with a source | pass | Phases 1–7 each cite the governing skill, DDs, standing decisions, log.md or a lesson | n/a — bundle-internal |
| Risk mitigation populated | pass | 6 risks | n/a — bundle-internal |
| Test Plan is the exact table, with behaviours, Not covered and coverage intent | pass | [Test Plan](./phase.md#test-plan); [Not covered](./phase.md#not-covered) | n/a — bundle-internal |
| Classes, Proof rows, witnesses, Retire when, `proof-3` | pass | R-1–R-15 each have a `proof-1` row (T-1–T-15); no `proof-2`/`proof-3`/`safety-net` rows; T-16 `none` with reason | n/a — bundle-internal |
| Seams in the first phase, tagged `[seam]` | pass | 1.2: 6 `[seam]` items | n/a — bundle-internal |
| `test_register.py plan` exits 0 | pass | run after the last edit: `ok` | confirmed (run 1) — claim 14 |
| Intent seeds written, `expandable: true` | pass | [doc-executive](./doc-executive.md), [doc-business](./doc-business.md) | n/a — bundle-internal |
| Seeds in STE style | pass | short active sentences, one term per meaning ("state rule", "record type") | n/a — bundle-internal |
| Executive seed keeps TCO out of scope | pass | Scope Note | n/a — bundle-internal |
| Deviations protocol stated | pass | Deviations Protocol | n/a — bundle-internal |
| `specification.html` assembled, `specification.md` its projection | pass | [specification.html](./specification.html), built from the phase files; [specification.md](./specification.md) | n/a — bundle-internal |
| Requirements & acceptance scenarios with error and edge cases | pass | R-2 (missing layer), R-4 (untraceable value), R-6 (single-column check), R-11 (config value, stale ids) | n/a — bundle-internal |
| Diagrams verified to render | pass | the SVG parses as XML; the flow is a `<pre>` block; the page parses with `html.parser`. No browser render was run | n/a — bundle-internal |
| Binding decisions have binding ADRs, listed | pass | DD-16, DD-17 → [ADRs raised](./phase.md#adrs-raised) | n/a — bundle-internal |
| Plan decisions and scenarios touching a fence have records | pass | FR-10 (DD-16), FR-11 (DD-17); scenarios R-1/R-11 (certification ids) covered by FR-6/FR-10; R-12 (index) by FR-2 | n/a — bundle-internal |
| Summary links plan, spec and seeds | pass | this file | n/a — bundle-internal |
| `index.md` lists every file this phase wrote | pass | [index](../index.md) | n/a — bundle-internal |
| noticed-1 | `scan_csharp.py:653` pops `config.values` | not relevant, because the pop is in `main()` only (`scan_csharp.py:651`, after `facts = scan(argv[0])`); `scan()` returns the values, as plan 5.3 uses them | `scan_csharp.py:645-653` | — |
| noticed-2 | `method_chains` is a dict; some `reaches` are empty | not relevant, because plan 4.2 reads `reaches` per key and an empty list links no operation | verifier run 1 | — |

**Traceability**

| Source | Requirement / decision | Scenario(s) | Tests |
|---|---|---|---|
| log.md "an ontology is not an ontology if is not aware of biz rules" | rules as first-class records | R-1, R-4–R-10 | T-1, T-4–T-10 |
| log.md "biz rules … should drive the behaviour of component integration" | integration family defined now, extracted by the next bundle (Phase 01 Scope) | R-1 (`gate` in family `integration`) | T-1 |
| log.md "internal state handling biz rule that not really surface in the behaviour" | the six state kinds | R-3–R-10 | T-3–T-10 |
| log.md "two additional skills … arch-ontology-components-domain" / "i would keep with arch-ontology-components-domain …" | the skill and its name | R-2, R-11, R-13 | T-2, T-11, T-13 |
| log.md "all arch-ontolog-* skills will inventorize the system, useable for an AI agent, skill, etc ..." | agent-first pages, index, readers | R-11, R-12, R-13 | T-11, T-12, T-13 |
| log.md "yes, go ahead" (confirmed scope incl. view.html, readers) | view; readers | R-13, R-14 | T-13, T-14 |
| ADR `state_and_component_side_of_a_rule` (DD-1) | state side only | R-9, R-10 | T-9, T-10 |
| ADR `fixed_rule_kinds_additive` (DD-2) | fixed kinds | R-1 | T-1 |
| ADR `transition_links_to_operations` (DD-5) | operations per transition | R-4 | T-4 |
| ADR `shared_rule_model_module` (DD-7) | `rule_model.py` | R-1, R-11 | T-1, T-11 |
| ADR `state_set_held_as_data` (DD-9) | held as data | R-5 | T-5 |
| ADR `domain_scanner_reuses_text_helpers` (DD-10) | own scanner, components skill unchanged | R-4–R-10; existing suite | T-4–T-10; T-16 (`none`, existing tests pin it) |
| ADR `transition_value_one_call_level` (DD-11) | one-level trace | R-4, R-13 | T-4, T-13 |
| ADR `triggers_out_of_scope` (DD-12) | triggers named as a gap | R-13 | T-13 |
| ADR `domain_layer_layout` (DD-15) | layout, index | R-11, R-12 | T-11, T-12 |
| ADR `rule_id_and_record_format` (DD-16) | ids, record | R-1, R-11 | T-1, T-11 |
| ADR `domain_view_rendered_in_python` (DD-17) | static view | R-14 | T-14 |
| Phase 02 O-2 / Phase 03 O-5; lesson `realistic_sample_finds_what_fixtures_miss` | worked example | R-15 | T-15 |

Every requirement has a `proof-1` row; no row lacks a source; no `proof-2`, `proof-3` or `safety-net` rows.

Claims (run 1):
1. `inspect_components.py:57` `secret_fragments` → confirmed
2. `scan()` (`:534`) fills `config.values` (`:630`); `TYPE_DECL` :35, `Source` :248, `_namespaces` :259, `_namespace_at` :269 → confirmed
3. `ontology_index.py` `INDEX_INTRO` :20, `build_index` :104, `store_line` :119 → confirmed
4. `RECON.md` step 3 reads standing decisions → confirmed
5. `arch-data-probe/SKILL.md:78` Step 2 → confirmed
6. the `REF` sentence → slip: wraps over `durable-store.md:153-154`; one line at `guardrails.lock:169` (plan 6.2 edits both; corrected citation)
7. governing `SKILL.md:1052` System Ontology → confirmed
8. five headings in `system-ontology.md` (:10, :54, :90, :111, :119) → confirmed
9. `arch-ontology.yml:10` example path → confirmed
10. `examples/components-ontology/make_sample.py:41,55` → confirmed
11. `calls` have `file`/`line`; `method_chains` values have `reaches` → confirmed
12. `README.md:76`, `examples/README.md:52` → confirmed
13. `check_guardrails.py` exits 0 → confirmed
14. `test_register.py` reads Requirement headings → confirmed
