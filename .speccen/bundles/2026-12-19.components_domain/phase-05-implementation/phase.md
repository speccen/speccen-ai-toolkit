---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: Plan phases 1–7 implemented; 15 planned tests red first and green; 3 local deviations decided under delegation; 113 tests pass
---

<a id="phase-top"></a>
# Components domain — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none — `.speccen/extensions/implementation/` does not exist | — | — |

### Project Conventions Re-Confirmation (Phase 05)

#### `.claude/` — no `.md` files (the folder is empty); no root `CLAUDE.md`
**Re-Read:** ✓  

#### `.github/SECURITY.md`
**Re-Read:** ✓  
**CRITICAL/MANDATORY Rules Impacting This Implementation:**
- none applies to the files changed (the policy covers reporting vulnerabilities)

**Other Rules Impacting This Implementation:**
- Secrets are in scope (`2026-12-13.configuration_values_never_recorded` cites this file). The domain output gets the configuration-value leak check (DD-14).

#### `.github/workflows/arch-ontology.yml`, `guardrails.yml`
**Re-Read:** ✓  
**Other Rules Impacting This Implementation:**
- `python -I -m unittest discover -s tests/arch-ontology`: standard library only, isolated mode.
- A new example folder goes in `arch-ontology.yml` → `paths` (plan 6.4).
- A changed locked sentence in the governing skill's references needs `scripts/guardrails.lock` in the same change (`check_guardrails.py`).

#### Durable store (standing decisions binding this change)
- `2026-12-13.code_layer_stdlib_scanner`: no new dependency, text scanner only.
- `2026-12-13.certification_file`: the skill never writes `certified.json` or `proposals.json`.
- `2026-12-14.format_changes_stay_additive`: `components.json` and the taxonomy are unchanged.

### Plan confirmation

Plan confirmed by the delegate, 2026-12-19, under delegation (autonomous). Execution order:
fixture and seams, failing tests, then plan phases 2–7.

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-19

|     | Info |
| --- | --- |
| **Planned** | Plan 1.2 lists the seams. It has none for `examples/components-domain-ontology/make_sample.py`. |
| **Actual** | A seam `make_sample.py` with `build(root)` raising `NotImplementedError` was added before T-15 ran. |
| **Reason** | Without it, T-15 was red on `FileNotFoundError`, a setup error, which the red-first rule does not accept. |
| **Impact** | None on the remaining plan: plan 6.4 replaces the seam with the real script. |
| **Purpose preserved?** | Yes. Plan Phase 1 still makes every Proof test fail for the right reason before its behaviour exists. |
| **Reach** | local |
| **Decision** | APPROVED (delegated) — a missing seam is implementation detail. No scenario, contract or scope changes. [DD-19](../decisions.md#dd-19) |

### Deviation 2 — 2026-12-19

|     | Info |
| --- | --- |
| **Planned** | T-12: "the Data stores and Components sections are byte-identical to a build without the domain folder". |
| **Actual** | The test's section extractor returned each section with its trailing blank line. That line exists only when another section follows. The extractor now strips the trailing newlines before the comparison. |
| **Reason** | The test contradicted its own row: the sections' content was identical, but the separator before `## Domain` is not part of the Components section. The code was right. |
| **Impact** | None. The assertion still compares both sections byte for byte. |
| **Purpose preserved?** | Yes. Plan Phase 5's Why ("without erasing the others") is still proven. |
| **Reach** | local |
| **Decision** | APPROVED (delegated) — a defect in a test helper, not a weaker assertion. No scenario changes. [DD-20](../decisions.md#dd-20) |

### Deviation 3 — 2026-12-19

|     | Info |
| --- | --- |
| **Planned** | The Proposed Changes Summary does not list `examples/data-store-ontology/ontology/index.md` or `examples/components-ontology/ontology/index.md`. |
| **Actual** | Both were regenerated with their own `make_sample.py`. Only the index intro changed (the Domain bullet and the regenerate line from plan 5.4). |
| **Reason** | Their tests (`test_committed_sample_is_current`, `test_documents_and_sample`, `test_documents_page_and_sample`) check the committed output. Plan 5.4 changes the shared intro, as lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale` predicts. |
| **Impact** | Two more files changed; no other sample file changed (`git diff --stat`: 2 files). |
| **Purpose preserved?** | Yes. |
| **Reach** | local |
| **Decision** | APPROVED (delegated) — a consequence of a planned change. [DD-21](../decisions.md#dd-21) |

Fence check on each deviation: none touches a decided ADR (touch test: no ADR names the sample
seam, the test helper or the sample index files). No fence record.


<a id="implementation-summary"></a>
## Implementation Summary

| Plan phase | Delivered | Commit |
|---|---|---|
| 1 Fixture, seams, failing tests | `tests/arch-ontology/fixtures/domain/` (11 C# files, `schema.json`); seams; T-1–T-15 red | 33928af |
| 2 Rule model | `skills/arch/rule_model.py`, `skills/arch/rule-model.md` | 79ca749 |
| 3 Domain scanner | `scan_domain.py`: writes, guards, conditions, EF rules, save hooks, events, invocations (for one-level tracing) | 79ca749 |
| 4 Domain model | `domain_model.py`: state properties, transitions with traced values and operations, states and `held_as_data`, six rule kinds, statements, certification, needs attention | 79ca749 |
| 5 Outputs, view, index | `domain.json`, `summary.md`, `entities/*.md`, `view.html` (`render_domain_view.py`); `inspect_domain.py`; `ontology_index.py` Domain section and store line | 79ca749 |
| 6 Skill, readers, docs, sample | `SKILL.md`; `system-ontology.md`, governing `SKILL.md`, `durable-store.md` + lock, `RECON.md`, `arch-data-probe/SKILL.md`; README, ARCHITECTURE, examples README, CI path; `examples/components-domain-ontology/` | 79ca749 |
| 7 Validation | 113 tests OK; `check_guardrails.py` ok; 481 sample links, 0 broken; `py_compile -W error` clean | 79ca749 |

**Observations from the realistic sample** (lesson `2026-12-13.realistic_sample_finds_what_fixtures_miss`):
- `Event.StatusCode → published` is traced from `EventManager.Publish` through `EventAccess.SetStatus`.
- Both lookup tables are `held_as_data`.
- `event_period_check` and `invoice_party_check` become invariants. The audit `created_at` defaults become side effects.
- A filtered index is no visibility filter. The skill records it `inferred` with that reason, and `rule-model.md` says so.

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | 33928af | `NotImplementedError` from the `rule_model.rule_id` seam |
| T-2 | red-first | red | 33928af | `NotImplementedError` from the `inspect_domain.main` seam |
| T-3 | red-first | red | 33928af | `NotImplementedError` from the `inspect_domain.main` seam (shared run) |
| T-4 | red-first | red | 33928af | `NotImplementedError` from the `inspect_domain.main` seam (shared run) |
| T-5 | red-first | red | 33928af | `NotImplementedError` from the `inspect_domain.main` seam (shared run) |
| T-6 | red-first | red | 33928af | `NotImplementedError` from the `inspect_domain.main` seam (shared run) |
| T-7 | red-first | red | 33928af | `NotImplementedError` from the `inspect_domain.main` seam (shared run) |
| T-8 | red-first | red | 33928af | `NotImplementedError` from the `inspect_domain.main` seam (shared run) |
| T-9 | red-first | red | 33928af | `NotImplementedError` from the `inspect_domain.main` seam (shared run) |
| T-10 | red-first | red | 33928af | `NotImplementedError` from the `inspect_domain.main` seam (shared run) |
| T-11 | red-first | red | 33928af | `NotImplementedError` from the `inspect_domain.main` seam |
| T-12 | red-first | red | 33928af | `NotImplementedError` from the `inspect_domain.main` seam (shared run) |
| T-13 | red-first | red | 33928af | assertion: `'domain/<codebase>/' not found` in `system-ontology.md` |
| T-14 | red-first | red | 33928af | `NotImplementedError` from the `inspect_domain.main` seam (shared run) |
| T-15 | red-first | red | 33928af | `NotImplementedError` from the `make_sample.build` seam (Deviation 1) |
| T-1 | green | pass | 79ca749 | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 113 tests, OK |
| T-2 | green | pass | 79ca749 | same run |
| T-3 | green | pass | 79ca749 | same run |
| T-4 | green | pass | 79ca749 | same run |
| T-5 | green | pass | 79ca749 | same run |
| T-6 | green | pass | 79ca749 | same run |
| T-7 | green | pass | 79ca749 | same run |
| T-8 | green | pass | 79ca749 | same run |
| T-9 | green | pass | 79ca749 | same run |
| T-10 | green | pass | 79ca749 | same run |
| T-11 | green | pass | 79ca749 | same run |
| T-12 | green | pass | 79ca749 | same run (after Deviation 2) |
| T-13 | green | pass | 79ca749 | same run |
| T-14 | green | pass | 79ca749 | same run |
| T-15 | green | pass | 79ca749 | same run |
| T-17 | red-first | red | fa6d416 | assertion: `<code>Booking.StatusCode</code>` not found in the sample view |
| T-18 | red-first | red | fa6d416 | assertion: 0 != 1 group rows for `created_at` |
| T-17 | green | pass | 6bb2f92 | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 115 tests, OK |
| T-18 | green | pass | 6bb2f92 | same run |
| T-15 | green | pass | 6bb2f92 | same run (sample regenerated) |
| T-19 | red-first | red | a86b75d | assertion: `invariant:Order#764907a4` has no explanation |
| T-20 | red-first | red | a86b75d | `KeyError: 'explanation'` — the key does not exist yet |
| T-19 | green | pass | 01a1999 | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 117 tests, OK |
| T-20 | green | pass | 01a1999 | same run |
| T-15 | green | pass | 01a1999 | same run (sample regenerated) |
| T-17 | green | pass | 01a1999 | same run |
| T-18 | green | pass | 01a1999 | same run |

Mutant checks: none required at level `light` (Phase 04 Test Plan).

<a id="repair-1"></a>
## Repair 1 — 2026-12-19

Requested by the Architect after close-out (log.md 23:40: "fix the flaws, update the specs and repair").
Plan: [Phase 04 → Repair 1](../phase-04-specification/phase.md#repair-1); decision [DD-22](../decisions.md#dd-22).
T-17 and T-18 written first and seen red at `fa6d416`; the fix in `render_domain_view.py` and the
regenerated sample view at `6bb2f92`. `domain.json`, `summary.md` and the entity pages are unchanged.
115 tests pass.

<a id="repair-2"></a>
## Repair 2 — 2026-12-20

Requested by the Architect (log.md 00:02 "the domain rules are not explained in STE english?", 00:05 "yes").
Plan: [Phase 04 → Repair 2](../phase-04-specification/phase.md#repair-2); decision [DD-23](../decisions.md#dd-23)
(binding placeholder ADR `2026-12-20.generated_ste_explanation`), fence record FR-12.
T-19 and T-20 written first and seen red at `a86b75d`. At `01a1999`: `domain_model.explain` gives every rule an
STE `explanation` from its facts; the summary, entity pages and view show it; `SKILL.md` Step 3 requires STE
statements; the sample keeps STE statements in `proposals.json`. Found while reading every generated text
and fixed before the commit: "1 known states" (grammar), a lifecycle that said no write changes it when a save
hook does, a vague and a passive sample statement. 117 tests pass.

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| [2026-12-20.generated_ste_explanation](../adrs/2026-12-20.generated_ste_explanation.md#decision) | PENDING | B-1 | Every rule gets a generated STE explanation from its facts; agent statements are STE too |

<a id="outcome"></a>
## Outcome

The plan is implemented as written, with three local deviations decided under delegation. Every
planned test was seen red for the right reason at `33928af` and passes at `79ca749`. The full
suite (113 tests) passes.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| — | none | — |
