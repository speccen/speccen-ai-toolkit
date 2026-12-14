---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Close-out under delegation — three outcome seeds, feature node with specification and test register; 7 binding ADRs and a graduation proposal pending the Architect
---

<a id="phase-top"></a>
# Design language for the component ontology view — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="documentation"></a>
## Documentation

- Checklist: every item in [the plan](../phase-04-specification/phase.md#implementation-plan) is ticked; none skipped.
- Outcome seeds: [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md), [doc-technical.md](./doc-technical.md). The first two link their Phase 04 intent seeds: delivered as intended, with three local deviations.
- Feature node `.speccen/features/2026-12-14.design_language_for_the_component_ontology_view/node.md` (spine, `builds-on`, `specification`, `tests`; `produced: []` until the Architect decides the proposal). The specification and the test register (regenerated with `--final`, exit 0) are copied into the feature folder. The store `index.md` (Features) and `timeline.md` are updated.
- No override of a standing ADR, so path 1 (automatic graduation) writes nothing.

**Binding decisions: 7 · ADRs: 7 (decided 7, pending 0)** — DD-4, DD-7, DD-8, DD-9, DD-10, DD-11, DD-13, each with its binding placeholder in `adrs/`.

<a id="graduation-proposal"></a>
## Graduation Proposal

Decided by the Architect in the review round (log.md 14:42: "yes to all, record them into their ADRs"): 06/1 – 06/9 promoted (7 decisions, 2 lessons written to `.speccen/` with `produced-by` edges; the feature node's `produced` updated; store index and timeline regenerated); 06/10 kept local.

| # | Candidate | Proposed | Evidence |
|---|---|---|---|
| 06/1 | [ADR 2026-12-14.role_style_in_taxonomy \| Where is the visual encoding defined?] | promote, if the review decides ADR 2026-12-14.role_style_in_taxonomy | binding (B-1, B-4, B-6): every later taxonomy and view follows it |
| 06/2 | [ADR 2026-12-14.style_values_validated \| How are style values kept safe?] | promote, if the review decides it | binding (B-1): every later taxonomy file must pass it |
| 06/3 | [ADR 2026-12-14.style_is_optional \| Must a taxonomy without styles still work?] | promote, if the review decides it | binding (B-1, B-6) |
| 06/4 | [ADR 2026-12-14.format_changes_stay_additive \| Must format changes stay additive?] | promote, if the review decides it | binding (B-1, B-6); extends `2026-12-13.additive_components_format` to the taxonomy file |
| 06/5 | [ADR 2026-12-14.client_api_role \| How is Client API recognised?] | promote, if the review decides it | binding (B-1, B-6): a classification rule of the default taxonomy |
| 06/6 | [ADR 2026-12-14.generic_role \| What does Generic mean?] | promote, if the review decides it | binding (B-1, B-6) |
| 06/7 | [ADR 2026-12-14.legend_items_in_the_design_language \| Does the language cover all eight legend items?] | promote, if the review decides it | binding (B-6) |
| 06/8 | [L-1 \| A viewer or taxonomy change makes the committed components sample stale] (lesson) | promote | Deviation 1; two tests compare the sample byte for byte |
| 06/9 | [L-2 \| Validate a value with fullmatch, not with ^…$] (lesson) | promote | Deviation 3: `$` accepted `"#FFC000\n"` |
| 06/10 | [L-3 \| A fake DOM lets node test draw.js and minimap.js] (lesson) | keep local | useful, but specific to this viewer's tests; the tests themselves keep it |

<a id="outcome"></a>
## Outcome

The core workflow is complete under delegation. The implementation is committed. The review round is done: 7 binding ADRs DECIDED, 22 delegated decisions ADOPTED, DD-12 OVERRIDDEN (tables are rectangles), 9 entries graduated.

<a id="open-items"></a>
## Open Items

| # | Item | Awaits |
|---|---|---|
| O-6 | [O-6 \| Pre-existing guardrail failures] `scripts/check_guardrails.py` reports 4 problems on `main` too | the Architect (outside this bundle) |
| O-7 | [O-7 \| Schema abstraction as a cylinder] The Architect (log.md 14:40): "A schema abstraction should be drawn as a cylinder, we don't have this yet;" A schema — the grouping of tables (for example `billing`, `booking`, `core`, `events` in the sample) — is drawn as a cylinder in the legend's Schema colour; tables stay rectangles. The component view has no schema node yet. | a later feature — the Architect starts it |
