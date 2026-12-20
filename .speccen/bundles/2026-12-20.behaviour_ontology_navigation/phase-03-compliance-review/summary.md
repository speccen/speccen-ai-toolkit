---
type: Summary
phase: "03 — Compliance & Review"
status: COMPLETE
phase_file: ./phase.md
description: Compliant with every standing ADR, no override; 6 open questions answered under delegation; 5 binding placeholders wait for the review round; Definition of Ready met
---

# Phase 03 Summary — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** binding placeholders written for DD-2, DD-3, DD-4 (Phase 01) and DD-7, DD-11 (this phase); nine standing ADRs checked; interview round 03/1–03/6 answered under delegation (DD-6…DD-11) → [decisions.md](../decisions.md).

**Outcome:** Definition of Ready satisfied — compliant with every standing ADR, no scoped override; the static views stay script-free and the formats additive → [full detail](./phase.md#compliance)

**ADRs in scope:** 5 bundle (all binding placeholders, PENDING) + 9 standing → [table](./phase.md#adrs)
**Binding ADRs:** 5 raised, 0 decided / 5 pending → [table](./phase.md#adrs)
**Open items carried forward:** → [detail](./phase.md#open-items)

| # | Item | Phase |
|---|---|---|
| O-4 | [O-4 \| What does the operation index list and how is it grouped?] | 04 |
| O-5 | [O-5 \| What exactly does done mean?] | 04 |
| DD-7 | [DD-7 \| Anchors are `<key>=<element id>`] — MATERIAL — unconfirmed, binding | review |
| DD-8 | [DD-8 \| No back-links from the components and data-store viewers in this bundle] — MATERIAL — unconfirmed | review |
| DD-10 | [DD-10 \| No search box: a JavaScript-free operation index instead] — MATERIAL — unconfirmed | review |
| DD-11 | [DD-11 \| State changes stored on steps in `behaviour.json`] — MATERIAL — unconfirmed, binding | review |

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 1 correction (three standing-ADR Decision cells replaced by the entries' own titles)

| Item | Result | Evidence | Verified |
|---|---|---|---|
| Extensions | pass | no `.speccen/extensions/`; single "No extensions" row | n/a — bundle-internal |
| Every ADR has a compliance response (placeholders when decided) | pass | five binding placeholders (`reach: binding`), no Architect ADR in `adrs/` | n/a — bundle-internal |
| Open questions resolved or escalated | pass | 03/1–03/6; O-4, O-5 to Phase 04 | n/a — bundle-internal |
| Affected phase files updated | pass | none needed — [Compliance Iterations](./phase.md#compliance) "Analysis updates. None" | n/a — bundle-internal |
| Domain understanding deepened where needed | pass | constraints for Phase 04 — T-14 counts `class="op"` (K-1), no page links `#op-` (K-2), the writers know the ontology root (K-3) | confirmed (run 1) |
| ADR table first, current | pass | [ADRs in scope](./phase.md#adrs) — 14 rows, Decision = each entry's own description or title | n/a — bundle-internal |
| Definition of Ready, eight criteria | pass | [Definition of Ready](./phase.md#ready) | n/a — bundle-internal |
| Prototypes | n/a | `prototypes` 0; none run | n/a — bundle-internal |
| Binding decisions of Phases 01–03 have placeholders | pass | DD-2, 3, 4, 7, 11 ↔ five ADRs, linked both ways in `decisions.md` and the ADR rows | n/a — bundle-internal |
| No standing ADR overridden; no ADR conflict | pass | standing-ADR check table; DD-10 keeps `2026-12-19.domain_view_rendered_in_python` | n/a — bundle-internal |
| No blocking `PENDING` placeholder | pass | all five are binding placeholders — they do not block | n/a — bundle-internal |
| Summary links back; index | pass | `./phase.md#compliance`, `#adrs`, `#open-items`; index regenerated | n/a — bundle-internal |
| Reach (self-check 7) | pass | DD-6…DD-11 each have a reach | n/a — bundle-internal |
| Subjects (self-check 6) | pass | every open item and question carries `[number \| text]` | n/a — bundle-internal |
| noticed-1 | the behaviour view source has no literal `#op-` link | not relevant, because no view links into an operation card today (Phase 02 K-5); the `op-` id is only a target | K-2 run 1 | — |

Claims

- K-1 (row 5) · T-14 counts `class="op"`, no assertion on `id='op-` · `test_behaviour_ontology.py:408-418` · as stated → confirmed
- K-2 (row 5) · no file refers to `#op-` · grep over skills, tests, examples · 0 → confirmed
- K-3 (row 5) · both `write_layer(onto, …)` · grep · `inspect_domain.py:69`, `inspect_behaviour.py:72` → confirmed
