---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: Every link target and the state-change join exist in the models; the gaps are rendering only; the search box meets the no-JavaScript decision (O-8)
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** the four views, the behaviour and domain page functions, the two JavaScript viewers' deep links, the view tests and the standing decisions on views and formats were read; all dimensions analysed; conventions confirmed (unchanged since `bd44c64`).

**Outcome:** every fact the request needs is already in `behaviour.json` and `domain.json`; the gaps are rendering only. The domain view has no element anchors. A search box meets `2026-12-19.domain_view_rendered_in_python` and T-14 → [full detail](./phase.md#outcome)

**Open items carried forward:** → [detail](./phase.md#open-items)

| # | Item | Phase |
|---|---|---|
| O-2 | [O-2 \| What does a link show when the target layer is not generated?] | 03 |
| O-3 | [O-3 \| What is the anchor form for an element whose id holds `:`, `#`, `>` or `@`?] | 03 |
| O-4 | [O-4 \| What does the search aid search?] | 04 |
| O-5 | [O-5 \| What exactly does done mean?] | 04 |
| O-6 | [O-6 \| Do the components and data-store views get back-links to the behaviour view?] | 03 |
| O-7 | [O-7 \| Does the kind stay refactoring, given that part 3 adds facts to the steps?] | 03 |
| O-8 | [O-8 \| Is the search box an inline script in a static view, or a JavaScript-free operation index?] | 03 |
| O-9 | [O-9 \| Is the state change stored on the step in `behaviour.json`, or only computed at render time?] | 03 |

**Evolution-gap doc:** not generated — no structural evolution-blocker found; the change slots into the current architecture. The search box is the only part that meets a standing decision (indicator 1 considered): it is one choice among others in Phase 03 (O-8), not a blockage of the request — links, anchors, state changes and readability all work in static pages.

**Delegated decisions:** none in this phase → [decisions.md](../decisions.md)

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 2 corrections (two line citations in Behavioural Analysis corrected before the claims were listed: `behaviour_model.py:429`, `:594-618`; log times corrected to the clock)

| Item | Result | Evidence | Verified |
|---|---|---|---|
| Extensions | pass | no `.speccen/extensions/`; single "No extensions" row | n/a — bundle-internal |
| Architecture overview | pass | [Architecture Overview](./phase.md#architecture) — tree, relative links (K-1), deep links (K-2, K-3), names (K-4) | confirmed (run 1) |
| Behavioural analysis, all paths | pass | [Behavioural Analysis](./phase.md#behaviour) — view card, page, explanation (K-8), state join (K-7, K-9, K-10) | confirmed (run 1) |
| ASCII flow diagram | pass | the `inspect_behaviour.py` flow with exits 2 and 4 | n/a — bundle-internal |
| Data model with cardinalities | pass | [Data Model](./phase.md#data-model) (K-11, K-15) | confirmed (run 1) |
| Conventions scanned and confirmed | pass | [Project Conventions Confirmation](./phase.md#conventions); `.claude/` empty; `.github/` unchanged since `bd44c64` | n/a — bundle-internal |
| Coding patterns and test conventions | pass | [Coding Patterns & Style](./phase.md#patterns) — T-14 bans `<script` (K-12) | confirmed (run 1) |
| Performance | pass | [Performance Characteristics](./phase.md#performance) | n/a — bundle-internal |
| Similar components | pass | [Relationship to Similar Components](./phase.md#similar) (K-1, K-2) | confirmed (run 1) |
| Known issues verbatim | pass | [Known Issues](./phase.md#known-issues) — both docstrings quoted | not on list — low risk |
| Executive summary | pass | [Executive Summary](./phase.md#outcome) — standing decision quote (K-13) | confirmed (run 1) |
| Evolution-gap determination | pass | this summary — not generated, reason stated | n/a — bundle-internal |
| No blocking open question | pass | O-2…O-9 each have a target phase; none blocks Phase 03 | n/a — bundle-internal |
| Domain view anchors and entity headings | pass | K-5, K-6, K-14 | confirmed (run 1) |
| Summary links back; index | pass | links to `./phase.md#outcome`, `#open-items`; index regenerated | n/a — bundle-internal |
| Reach (self-check 7) | pass | no decision recorded in this phase; [Binding decisions for Phase 03](./phase.md#binding-decisions-for-phase-03) says none new | n/a — bundle-internal |
| noticed-1 | `BookingManager.JoinWaitlist` also ends with "No integration rule controls it." | corrected — the Executive Summary's point covers all operations without rules; Phase 04 scenarios name it | K-8 run 1 | — |
| noticed-2 | the sample has no reaction rule | not relevant to a conclusion, because the join rule for reactions is read from `domain_model.py:503-516` (K-10); Phase 04 uses the behaviour fixture, which has `OrderShipped` | K-10 run 1 | — |

Claims

- K-1 (row 2) · components viewer links tables to `../../data-stores/<ds>/view.html#t=` · `sed -n 24p …/components/viewer/app.js` · as stated → confirmed
- K-2 (row 2) · components viewer opens `c=`/`o=`/`m=` from the hash at start · `sed -n 296,299p` · as stated → confirmed
- K-3 (row 2) · data-store viewer reads `#t=` at start · `sed -n 293p …/data-store/viewer/app.js` · as stated → confirmed
- K-4 (row 2) · `behaviour.json` holds `data_store` · `behaviour_model.py:514` · as stated → confirmed
- K-5 (row 14) · behaviour view: 5 hrefs, all own sections · grep href · 5 → confirmed
- K-6 (row 14) · domain view: section ids only · grep id · 6 section ids → confirmed
- K-7 (row 3) · transitions govern the writer method · python over `domain.json` · `BookingAccess.Cancel`, `EventAccess.SetStatus` → confirmed
- K-8 (row 3) · Cancel and Publish end "No integration rule controls it." · `behaviour.json` · both → confirmed
- K-9 (row 3) · step `to` at `:429`, own `method` at `:423` · sed · as stated → confirmed
- K-10 (row 3) · reaction governs property + writer method, names event and transition · `domain_model.py:503-516` · as stated → confirmed
- K-11 (row 5) · defaults by `@default`, groups ≥ 2 · `render_domain_view.py:58-65` · as stated → confirmed
- K-12 (row 7) · T-14 bans `<script` · `test_behaviour_ontology.py:408-418` · as stated → confirmed
- K-13 (row 11) · standing decision: no JavaScript viewer · decision file lines 12-20 · as stated → confirmed
- K-14 (row 14) · entity page rule heading ``### `<id>` `` · `domain_model.py:758` · as stated → confirmed
- K-15 (row 5) · 9 operations, 17 rules; 23 domain rules, 16 side-effect · python count · as stated → confirmed
