---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: All six plan phases done; 13 planned tests green (2 safety-net, 10 proof-1, 1 logic); 2 deviations decided under delegation; samples regenerated
---

<a id="phase-top"></a>
# behaviour-ontology-navigation — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

### Project Conventions Re-Confirmation (Phase 05)

#### `.claude/`
**Re-Read:** ✓ — empty.

#### `.github/SECURITY.md`
**Re-Read:** ✓  
**CRITICAL/MANDATORY Rules Impacting This Implementation:** none — "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests." does not bind this code.  
**Other Rules Impacting This Implementation:** prompt-injection scope: the views render facts already in the models; no new input is read.

#### `.github/workflows/*.yml`
**Re-Read:** ✓  
**Other Rules Impacting This Implementation:** `arch-ontology.yml` runs `python -I -m unittest discover -s tests/arch-ontology`; `guardrails.yml` runs `scripts/check_guardrails.py`. Standard library only (no new dependency).

**Standing decisions that bind the code:** `2026-12-19.domain_view_rendered_in_python` (no script in the static views), `2026-12-14.format_changes_stay_additive` (one added key), `2026-12-20.generated_ste_explanation` (STE, ≤ 20 words per sentence).

Plan confirmed by the delegate, 2026-12-20.

<a id="implementation-summary"></a>
## Implementation Summary

| Plan phase | Result |
|---|---|
| 1 — Safety net, seams, failing tests | T-1, T-2 written and passing on `8e037ca` (snapshots in `tests/arch-ontology/fixtures/navigation/`); seams `ontology_links.py` (NotImplementedError) and `targets=None` on `render`/`pages`; T-3 … T-12 red (Deviation 2 for T-4, T-7) |
| 2 — Link helpers and state changes | `ontology_links.anchor`, `href`, `view_targets` (+ `store_tables`, Deviation 1); `state_changes` on call and own-method steps, transitions before reactions; explanation sentences "It sets … to …." / "This raises …." |
| 3 — Behaviour view | `render_behaviour_view.py` rewritten: legend, operation index, cards (`o=`), state changes, rule lines, entry checks, call tree with folded sources and stopped calls, in-play with folded defaults, rule rows (`r=`) with operations and domain links; no script |
| 4 — Behaviour pages | step lines link component pages; state-change lines under steps; domain rules linked to entity page anchors; `r=` anchors in the summary's rule tables |
| 5 — Domain view and pages | entities section (`e=`), `r=` on rows, grouped defaults and lifecycle figures; Operations column linked to behaviour or components; `<a id="r=…">` before each rule heading on entity pages; operations link to behaviour pages when the layer exists |
| 6 — Wiring, documents, samples | both `write_layer` pass `view_targets`; both `SKILL.md`, `rule-model.md`; behaviour `make_sample.py` writes the domain layer again; both samples regenerated; dark render checked with `qlmanage` (light not rendered: `qlmanage` follows the system appearance) |

**Files created:** `skills/arch/ontology_links.py`, `tests/arch-ontology/test_ontology_navigation.py`, `tests/arch-ontology/fixtures/navigation/behaviour_before.json`, `domain_before.json`.

**Files modified:** `behaviour_model.py`, `render_behaviour_view.py`, `inspect_behaviour.py`, `domain_model.py`, `render_domain_view.py`, `inspect_domain.py`, both `SKILL.md`, `rule-model.md`, `examples/components-behaviour-ontology/make_sample.py`, `tests/arch-ontology/test_domain_ontology.py` (selector only, Deviation 2), the regenerated samples under `examples/components-behaviour-ontology/ontology/` and `examples/components-domain-ontology/ontology/`.

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-20

|     | Info |
| --- | --- |
| **Planned** | Tables link to the data-store view `#t=` when the data-store view exists (plan 3.2, DD-6). |
| **Actual** | A table links only when the data store's `schema.json` holds it. `ontology_links.store_tables(onto, data_store)` returns those names; `inspect_behaviour.write_layer` passes them as `targets["tables"]`. |
| **Reason** | T-11 found a broken link: a chain's table `core.Speakers` (a `DbSet` name with no exact table) is not in the data store. The components viewer applies the same rule (`viewer/app.js:23-24`, only matched tables). |
| **Impact** | One added helper; no scenario changes. |
| **Purpose preserved?** | Yes — plan Phase 3's Why holds; R-3 ("only when that view exists") and R-7 ("every link resolves") are met. |
| **Reach** | local — applies DD-6 to an element that does not exist |
| **Decision** | APPROVED (delegated) — implementation detail of DD-6; recorded as [DD-17](../decisions.md#dd-17) |

### Deviation 2 — 2026-12-20

|     | Info |
| --- | --- |
| **Planned** | T-4 and T-7 red first; existing tests changed only where they read replaced markup. |
| **Actual** | T-4 and T-7 passed before the behaviour existed (red-first: pass). Both were rewritten to add the contrasting case from their scenarios: T-4 also asserts that the same step has `state_changes` with a domain layer; T-7 also asserts that links to the existing components and domain views appear. Both then failed on assertions. T-12's line selector was narrowed to the step line (it matched the explanation). `test_domain_ontology.py` `test_repeated_defaults_are_grouped`: the row selector now includes the new `id` attribute; what it asserts is unchanged. |
| **Reason** | A negative-only test cannot fail before the behaviour exists; the scenarios R-1 and R-3 hold both cases. The other two are selectors on markup this change replaces (allowed by the plan). |
| **Impact** | None on scenarios or classes; no assertion weakened. |
| **Purpose preserved?** | Yes |
| **Reach** | local |
| **Decision** | APPROVED (delegated) — strengthens tests from their scenarios; recorded as [DD-18](../decisions.md#dd-18) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | safety-net | pass | 8e037ca | `python3 -I -m unittest discover -s tests/arch-ontology -p test_ontology_navigation.py -k SafetyNet` — 2 tests OK on the unchanged code |
| T-2 | safety-net | pass | 8e037ca | same run |
| T-3 | red-first | red | 8e037ca + seams | assertion: `'transition:Order.Status->Shipped@ShippingAccess.Ship' not found in {}` |
| T-4 | red-first | pass | 8e037ca + seams | passed: no step had `state_changes` yet — Deviation 2 |
| T-4 | red-first | red | 8e037ca + seams | assertion: "the same step has state changes when the domain layer exists" |
| T-5 | red-first | red | 8e037ca + seams | assertion: "It sets `Order.Status` to `Shipped`." not found |
| T-6 | red-first | red | 8e037ca + seams | assertion: no card `id="o=OrderManager.Place"` |
| T-7 | red-first | pass | 8e037ca + seams | passed: the view had no link at all — Deviation 2 |
| T-7 | red-first | red | 8e037ca + seams | assertion: "the components view exists" |
| T-8 | red-first | red | 8e037ca + seams | assertion: no card `id="o=CustomerManager.Register"` |
| T-9 | red-first | red | 8e037ca + seams | assertion: `0 != 1 : lifecycle:Order.Status` |
| T-10 | red-first | red | 8e037ca + seams | assertion: no card `id="o=OrderManager.Place"` |
| T-11 | red-first | red | 8e037ca + seams | assertion: `11 not greater than 100` |
| T-12 | red-first | red | 8e037ca + seams | assertion: component page link `MailAccess.md` not found |
| T-1 | green | pass | 8e037ca + implementation (working tree) | `python3 -I -m unittest discover -s tests/arch-ontology` — 151 tests OK |
| T-2 | green | pass | 8e037ca + implementation (working tree) | same run |
| T-3 | green | pass | 8e037ca + implementation (working tree) | same run |
| T-4 | green | pass | 8e037ca + implementation (working tree) | same run |
| T-5 | green | pass | 8e037ca + implementation (working tree) | same run |
| T-6 | green | pass | 8e037ca + implementation (working tree) | same run |
| T-7 | green | pass | 8e037ca + implementation (working tree) | same run |
| T-8 | green | pass | 8e037ca + implementation (working tree) | same run |
| T-9 | green | pass | 8e037ca + implementation (working tree) | same run |
| T-10 | green | pass | 8e037ca + implementation (working tree) | same run |
| T-11 | green | pass | 8e037ca + implementation (working tree) | same run — after Deviation 1 |
| T-12 | green | pass | 8e037ca + implementation (working tree) | same run |
| T-13 | green | pass | 8e037ca + implementation (working tree) | same run |

Mutant checks: none required at level light.

Other suites: `tests/code-review` OK, `tests/sdd-implementation` OK; `python3 scripts/check_guardrails.py` → ok.

<a id="outcome"></a>
## Outcome

The four parts are in place. The rule records are unchanged (T-1, T-2). Every link of the sample's
four views resolves (T-11). `behaviour.json` gains `state_changes` on 3 steps of the sample.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| — | The domain view's back-links to behaviour need the domain skill to run after the behaviour skill (DD-15; documented in both `SKILL.md`) | review |
| — | Light-mode render not checked by eye (`qlmanage` follows the system appearance) | review |
