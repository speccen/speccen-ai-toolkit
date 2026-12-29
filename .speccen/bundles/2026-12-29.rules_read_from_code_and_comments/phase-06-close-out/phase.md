---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Three audience documents; 4 binding decisions with pending ADRs; graduation proposal waits for the Architect
---

<a id="phase-top"></a>
# Rules read from code and comments — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="documentation"></a>
## Documentation

[doc-executive.md](./doc-executive.md) · [doc-business.md](./doc-business.md) · [doc-technical.md](./doc-technical.md). All items of the Implementation Plan are ticked.

Binding decisions: 4 · ADRs: 4 (decided 4, pending 0)

The check of the binding decisions found one without an ADR: DD-9 is in part an exception to a standing decision (FR-2), but its record said
`local`. The record is corrected and the placeholder is written. What was decided did not change.

<a id="graduation-proposal"></a>
## Graduation Proposal

**Decided 2026-12-29** in the review round ("accept"): G-1 to G-4 are promoted, and the two older decisions have their link to the exception. The text below is the proposal as it was.

Pending. Nothing of this table is in the store. The two exceptions (FR-1, FR-2) would graduate by necessity, but their ADRs are still pending, and
a pending ADR holds no decision. They graduate, with the link on the older decision, when the Architect decides them.

| # | Candidate | Proposed | Evidence |
|---|---|---|---|
| G-1 | [G-1 \| ADR [2026-12-29.anchors_of_read_rules](../adrs/2026-12-29.anchors_of_read_rules.md)] | promote, if the review decides ADR 2026-12-29.anchors_of_read_rules | binding (B-1): a page of a team and later layers link to these anchors ([DD-3](../decisions.md#dd-3)) |
| G-2 | [G-2 \| ADR [2026-12-29.how_a_proof_finds_its_line](../adrs/2026-12-29.how_a_proof_finds_its_line.md)] | promote, if the review decides ADR 2026-12-29.how_a_proof_finds_its_line | binding (B-1): three later skills use `proof.py`; F-1.1 shows the limit ([DD-4](../decisions.md#dd-4)) |
| G-3 | [G-3 \| ADR [2026-12-29.format_of_read_rules](../adrs/2026-12-29.format_of_read_rules.md)] | promote, if the review decides ADR 2026-12-29.format_of_read_rules | binding (B-1, B-6): each reader uses the format; exception to `2026-12-19.rule_id_and_record_format` ([DD-6](../decisions.md#dd-6)) |
| G-4 | [G-4 \| ADR [2026-12-29.configuration_value_of_an_agent_is_refused](../adrs/2026-12-29.configuration_value_of_an_agent_is_refused.md)] | promote, if the review decides ADR 2026-12-29.configuration_value_of_an_agent_is_refused | binding (B-6): exception to `2026-12-25.configuration_values_left_out` ([DD-9](../decisions.md#dd-9)) |

Fence check: G-1 and G-2 touch FR-3 and no other fence, and do not cross it. G-3 and G-4 are the bypasses FR-1 and FR-2.

**Written to the store:** the feature node, the specification, the test register, the store index and the timeline.

**Stale ontology:** none. The repository has no ontology of its own.

<a id="open-items"></a>
## Open Items

| # | Item | Where it goes |
|---|---|---|
| O6-1 | [O6-1 \| The findings F-1.1 to F-1.7 stay as known limits] | the pull request |

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

The core work is complete. The review round of the Architect is open.
