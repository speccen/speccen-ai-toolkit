---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Three outcome seeds written; feature node, specification and test register graduated; five binding ADRs and the graduation proposal decided
---

<a id="phase-top"></a>
# ossie export for data store ontology — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="documentation"></a>
## Documentation

- Checklist: 44 items ticked, none skipped ([plan](../phase-04-specification/phase.md#implementation-plan)).
- [doc-technical.md](./doc-technical.md) · [doc-business.md](./doc-business.md) · [doc-executive.md](./doc-executive.md)

## Binding check

Binding decisions: 5 · ADRs: 5 (decided 5, pending 0) — DD-2, DD-6, DD-7, DD-8, DD-15, each with
its placeholder in `adrs/`. No deviation is binding (DD-21 – DD-23 local).

## Graduation (mechanical)

- Overrides (path 1): none — no bundle ADR overrides a standing decision.
- Feature node `.speccen/features/2026-12-13.ossie_export_for_data_store_ontology/node.md`, with
  `specification.html`, `specification.md` and `test-register.md` (regenerated with `--final`, exit 0).
- Store `index.md` (Features) and `timeline.md` regenerated.

<a id="graduation-proposal"></a>
## Graduation Proposal

Decided by the Architect in the review round — G-1 – G-7 promoted, G-8 kept local.

| # | Candidate | Proposed | Evidence |
|---|---|---|---|
| G-1 | `[ADR 2026-12-13.schema_json_stays_source \| schema.json stays the source of truth]` | promote, if the review decides it | binding (B-1): later ontology layers and `probe.py` read `schema.json` |
| G-2 | `[ADR 2026-12-13.ossie_version_0_3_0_dev0 \| Ossie 0.3.0.dev0]` | promote, if the review decides it | binding (B-4, B-5) |
| G-3 | `[ADR 2026-12-13.ossie_file_json_next_to_schema \| ossie.json in JSON]` | promote, if the review decides it | binding (B-1): later layers refer to the path |
| G-4 | `[ADR 2026-12-13.ossie_names \| naming rules]` | promote, if the review decides it | binding (B-1): mapping documents refer to the names |
| G-5 | `[ADR 2026-12-13.ossie_validation_without_dependency \| validation without a dependency]` | promote, if the review decides it | binding (B-4): first vendored third-party schema in the tests |
| G-6 | `[L-1 \| Validate a third-party format with a vendored, pinned schema and a stdlib checker; run the real validator once outside the repository]` | promote as a lesson | Phase 05: the Ossie validator needs `pyyaml` and `jsonschema`; CI installs nothing |
| G-7 | `[L-2 \| An example value in a scenario comes from the fixture, not from a derived name]` | promote as a lesson | Deviation 1 (DD-21) |
| G-8 | `[L-3 \| Case-insensitive name resolution needs quotes for names that differ only in case]` | keep local | Deviation 2 (DD-22); specific to this export |

<a id="outcome"></a>
## Outcome

The core workflow is complete. The review round and the graduation proposal wait for the Architect.

<a id="open-items"></a>
## Open Items

| # | Item | Awaits |
|---|---|---|
| ADRs | five binding placeholders | review round |
| DDs | 23 delegated decisions, 5 `MATERIAL — unconfirmed` (DD-6, DD-7, DD-8, DD-15, DD-22) | review round |
| R-1 | `[R-1 \| Bare regular names on PostgreSQL]` — residual risk of DD-9 | review round |
| G | graduation proposal G-1 – G-8 | Architect |

<a id="review-round"></a>
## Review round — 2026-12-13

The round put the five binding ADRs, the 23 delegated decisions and the graduation proposal to
the Architect, each with the delegate's proposed answer. Answer: "accept" (log.md).

| # | Question | Proposed | Answer |
|---|---|---|---|
| ADR 2026-12-13.schema_json_stays_source | Does schema.json stay the source of truth? | yes | Architect: "accept" |
| ADR 2026-12-13.ossie_version_0_3_0_dev0 | Ossie 0.3.0.dev0? | yes | Architect: "accept" |
| ADR 2026-12-13.ossie_file_json_next_to_schema | `ossie.json`, JSON, next to `schema.json`? | yes | Architect: "accept" |
| ADR 2026-12-13.ossie_names | The naming rules? | yes | Architect: "accept" |
| ADR 2026-12-13.ossie_validation_without_dependency | Validation without a dependency? | yes | Architect: "accept" |
| DD-1 – DD-23 | adopt | adopt | Architect: "accept" → ADOPTED |
| R-1 | `[R-1 \| Bare regular names on PostgreSQL]` — keep DD-9 as is | keep | Architect: "accept" |
| G-1 – G-8 | graduation proposal as listed | G-1 – G-7 promote, G-8 keep local | waits for the closing question |

Closing question: "Record these decisions into their ADRs, and graduate G-1 – G-7? — yes / not yet" — Architect: "yes". The five ADRs are scribed (`DECIDED`, compliance appended); G-1 – G-5 written to `.speccen/decisions/`, G-6, G-7 to `.speccen/lessons/`; G-8 kept local; the feature node lists all seven under `produced`.
