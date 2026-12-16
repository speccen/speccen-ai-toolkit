---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: method_chains, the service contract sidebar, a trace for any method and consumer highlighting implemented; T-1 – T-5 green; 98 tests pass
---

<a id="phase-top"></a>
# Service contract sidebar and consumer highlighting for the component ontology view — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

### Project Conventions Re-Confirmation (Phase 05)

#### `.claude/`
**Re-Read:** — the folder does not exist; there is no `CLAUDE.md`.

#### `.github/SECURITY.md`
**Re-Read:** ✓  
**CRITICAL/MANDATORY Rules Impacting This Implementation:**
- "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests." — not affected by this change.

**Other Rules Impacting This Implementation:**
- In scope: "Prompt-injection weaknesses in the skills and workflows". Component and method names come from scanned code and become page content. `Layout.paneHtml` passes every value through `Core.esc`, and T-2 checks that a name with `<` is shown escaped.

#### `.github/CODEOWNERS`
**Re-Read:** ✓ — ownership only; no rule for the code.

#### `.github/workflows/arch-ontology.yml`
**Re-Read:** ✓  
**Other Rules Impacting This Implementation:**
- Tests run with `python -I -m unittest discover -s tests/arch-ontology`. Every viewer `.js` must pass `node --check`.

#### `skills/arch/arch-ontology-components/SKILL.md` (the skill's own rules)
**Re-Read:** ✓  
**Rules Impacting This Implementation:**
- Rule 6: "never hard-wire IDesign's role names in a report or a decision." `contractList` groups by `data.roles`, and `consumers` reads only `calls`.
- Rule 7: "No file has a timestamp, so unchanged code gives identical files. Never edit generated files by hand." The sample is regenerated with `make_sample.py` and never edited by hand. `method_chains` is sorted by key.
- Standard library only; no install. No new dependency.

Plan confirmed by the delegate — 2026-12-16. The run starts with plan Phase 1 (seams, failing tests) and works through Phases 2–5 without stopping.

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-16

|     | Info |
| --- | --- |
| **Planned** | Plan 1.3: "the 93 earlier tests pass except the two sample tests, which fail because the sample is stale". |
| **Actual** | At the seam commit `8f048c7`, three earlier tests fail on the stale sample: `ContractTests.test_documents_and_sample`, `DesignLanguageTests.test_documents_and_sample_are_current` and `DocumentTests.test_documents_and_sample`. The other 90 pass. Plan 1.3's run happened after the fact, in a throwaway worktree at `8f048c7`: at the time only the five new tests ran (`-k ContractSidebar`). |
| **Reason** | The analysis counted two tests that compare the sample with a fresh build; there are three. Each one compares the committed `view.html`, which inlines the viewer source. This is the cause that lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale` names. |
| **Impact** | None on the rest of the plan: plan 5.2 rebuilds the sample, and all three pass at `dd2b2f8` and `b68754d`. |
| **Purpose preserved?** | Yes. Phase 1's Why (every Proof test red for the right reason before its behaviour exists) holds: T-1 – T-5 failed on assertions. |
| **Reach** | local — a miscount in a plan step; no rule changes |
| **Decision** | APPROVED (delegated) — no scenario, contract or scope changes; recorded as [DD-17](../delegated-decisions.md#dd-17) |

graduation-candidate: none. The lesson it confirms is already in the store (`2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale`).

### Deviation 2 — 2026-12-16

|     | Info |
| --- | --- |
| **Planned** | Plan 3.2: `contractList` gives each component `{ name, inferred, methods: [{ name, key, text, hit }] }`. Plan 4.2: `.list a.meth` is monospace. |
| **Actual** | The first implementation (`dd2b2f8`) named the method field `signature`, had no `inferred`, and used the sans-serif font. A comparison with the plan found this before the gate. `b68754d` brings the code in line with the plan, and the plan stays as written. |
| **Reason** | A slip while writing the code, not a design change. |
| **Impact** | None: no test reads these fields (T-2 reads `name`, `key`, `hit`), and `paneHtml` reads `text` for the row's `title`. |
| **Purpose preserved?** | Yes. |
| **Reach** | local |
| **Decision** | APPROVED (delegated) — the code now follows the plan; recorded as [DD-18](../delegated-decisions.md#dd-18) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Reach | Status | Delegated decision |
|---|---|---|---|
| — | — | — | none: both deviations are local |

<a id="implementation-plan-progress"></a>
## Implementation Plan progress

Every checklist item of [the plan](../phase-04-specification/phase.md#implementation-plan) is done. Phase 04 is frozen, so the ticks are recorded here:

| Plan item | Done | Evidence |
|---|---|---|
| 1.1 three `[seam]` items | ✓ | `8f048c7`: `"method_chains": {}`, `Model.chainOf`, `Layout.consumers` / `contractList` / `paneHtml` stubs |
| 1.2 `ContractSidebarTests` T-1 – T-5 with markers; red on assertions | ✓ | `8f048c7`; see [Test runs](#test-runs) |
| 1.3 earlier tests; `node --check` | ✓ with Deviation 1 | 90 pass, 3 stale-sample tests fail; `node --check` clean |
| 2.1 `_chain` helper; `chains` unchanged | ✓ | `component_model.py` `_chain`; T-1 `method_chains["BookingManager.Book"] == chains[…]` |
| 2.2 `method_chains` for every contract method and operation, sorted | ✓ | T-1 (17 keys) |
| 2.3 no other key, no Markdown page changed | ✓ | `make_sample.py` rewrote only `components.json` and `view.html` (`git status` at `dd2b2f8`) |
| 3.1 `chainOf` with fallback; `trace` uses it | ✓ | T-3 "An older file" |
| 3.2 `marks`, `consumers`, `contractList`, `paneHtml` | ✓ with Deviation 2 | T-2, T-3, T-4 |
| 4.1 `app.js`: `list`, `trace`, `remark`, `showComponent`, `reset` | ✓ | headless check below |
| 4.2 CSS, `index.html` label and legend, `render_view.py` docstring | ✓ | T-5 legend text; `viewer.css` `.list details.comp`, `.list a.meth` |
| 4.3 headless browser check | ✓ | see [Headless check](#headless-check) |
| 5.1 `SKILL.md` format and view sections | ✓ | T-5 |
| 5.2 `make_sample.py` | ✓ | T-5 (37 keys, sample current) |
| 5.3 full suite, `node --check`, register sync | ✓ | 98 tests OK; [test-register](../test-register.md) |

<a id="headless-check"></a>
### Headless check (plan 4.3)

Chrome headless (`--dump-dom`, 3 s virtual time) opened the sample `view.html` at three deep links. The DOM was read after the scripts ran.

| Deep link | Marked nodes (`hi`) | Selected | Marked edges | Detail panel | Sidebar |
|---|---|---|---|---|---|
| `#c=SeatingEngine` | `c:BookingManager` | `c:SeatingEngine` | 1 | "SeatingEngine — Engine …" | — |
| `#c=PricingEngine` | `c:BookingManager` | `c:PricingEngine` | 1 | "PricingEngine — Engine …" | — |
| `#o=SeatingEngine.Assign` | `c:BookingAccess`, `c:EventAccess`, `c:SeatingEngine`, `t:booking.seat_assignment`, `t:core.Speakers`, `t:events.seat` | — | 5 | "Method of SeatingEngine" | the row `SeatingEngine.Assign` has `on` |

On the `#c=SeatingEngine` page (read at `dd2b2f8`), the list holds 17 `<details class="comp" open>` groups (one per component), 37 method rows and one "no contract methods" (corrected in Phase 06: the first count, 18, also counted the template string in the inlined `layout.js`), and has no Operations heading. The role headings run in taxonomy order, from ClientApi to Utility. Not checked: what a person sees when closing a group (needs a real click) and the look (not covered, per the Test Plan).

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | 8f048c7 | assertion: `Lists differ: [] != ['AuditEngine.Record', …]` |
| T-2 | red-first | red | 8f048c7 | assertion: `Lists differ: [] != ['Manager', 'Engine', 'ResourceAccess', 'unclassified']` |
| T-3 | red-first | red | 8f048c7 | assertion: `'c:PricingEngine' not found in []` |
| T-4 | red-first | red | 8f048c7 | assertion: `{'nodes': [], 'edges': []} != {'nodes': ['c:BookingManager'], …}` |
| T-5 | red-first | red | 8f048c7 | assertion: `'method_chains' not found in` SKILL.md |
| T-1 | green | pass | b68754d | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 98 tests, OK |
| T-2 | green | pass | b68754d | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 98 tests, OK |
| T-3 | green | pass | b68754d | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 98 tests, OK |
| T-4 | green | pass | b68754d | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 98 tests, OK |
| T-5 | green | pass | b68754d | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 98 tests, OK |

Test level `light`: no mutant check is required for any test.

<a id="implementation-summary"></a>
## Implementation Summary

| File | Change |
|---|---|
| `scripts/component_model.py` | `_chain()` holds the walk that `build` had inline; `chains` uses it as before; new `method_chains`, one entry per contract method and operation, sorted |
| `viewer/model.js` | `chainOf(data, key)`: `method_chains`, else `chains`; `trace` uses it |
| `viewer/layout.js` | `marks` uses `chainOf`; new `consumers`, `contractList`, `paneHtml` |
| `viewer/app.js` | the sidebar comes from `paneHtml` (no Operations section); `trace` takes any method ("Method of" / "Operation of"); `showComponent` marks the consumers and their edges; `remark` marks every overload row and `hiEdges`; `reset` clears `hiEdges` |
| `viewer/viewer.css` | groups, summary marker, indented monospace method rows, `hit`, "no contract methods" |
| `viewer/index.html` | side pane label, search label, legend text |
| `scripts/render_view.py` | docstring |
| `SKILL.md` | the sidebar, the consumer highlight, `#o=` for any method, `method_chains` |
| `tests/arch-ontology/test_components_ontology.py` | `ContractSidebarTests` (T-1 – T-5) |
| `examples/components-ontology/…/harbour_events/` | `components.json` (+ `method_chains`), `view.html` regenerated |

Commits: `8f048c7` (seams, failing tests), `dd2b2f8` (implementation, sample), `b68754d` (plan alignment, sample).

<a id="outcome"></a>
## Outcome

The plan is implemented. T-1 – T-5 pass, the 93 earlier tests pass, and the register shows no divergence. Two local deviations were decided under delegation.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| DD-6, DD-7, DD-12 | MATERIAL — unconfirmed decisions (consumers only, direct callers only, groups open by default) | review round |
| ADR `2026-12-16.chain_for_every_contract_method`, `2026-12-16.method_chains_key` | binding placeholders, PENDING | review round |
