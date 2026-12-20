---
type: Summary
phase: "06 — Close-out"
status: COMPLETE
phase_file: ./phase.md
description: arch-ontology-components-behaviour delivered — integration rules and an explained page per operation; review round done, 10 entries graduated
---

# Phase 06 Summary — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** the skill `arch-ontology-components-behaviour` (scanner, model, view, entry script), the rule model and index extended, eight readers and documents wired, a fixture, 21 test methods (T-1 … T-16) and a four-layer worked example.

**Outcome:** 13 integration rules on 3 operations for the fixture, 17 on 9 operations for the `harbour_events` sample; 138 arch tests, the code-review and sdd-implementation suites and the guardrail check pass.

**Audience documents (expansion seeds — not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)
- Technical → [doc-technical.md](./doc-technical.md)

**Deviations:** 5, all local → [detail](../phase-05-implementation/phase.md#deviations)

**Binding decisions:** 8 · ADRs: 8 (decided 8, pending 0) — `rules_anchored_on_operations_and_call_edges`, `integration_rules_link_domain_rules_by_id`, `request_validation_is_reject`, `operation_page_explains_behaviour`, `call_element_type`, `behaviour_layer_layout`, `integration_rule_ids`, `rules_in_play` → [ADRs](../index.md)

**Delegated decisions:** 23 → [decisions.md](../decisions.md)

**Graduated to durable store:** 8 decisions, 2 lessons; feature node, specification and test register → [.speccen/](../../../index.md)

**Graduation proposal:** decided — G-1 … G-10 promoted, G-11 kept local → [detail](./phase.md#graduation-proposal)
