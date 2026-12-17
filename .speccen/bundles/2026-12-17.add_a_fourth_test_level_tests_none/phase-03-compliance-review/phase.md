---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Ready for Specification — six binding placeholder ADRs, eleven delegated decisions; the guardrail failures are rewordings and can be locked
---

<a id="phase-top"></a>
# add a fourth test level tests none — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-17.autonomous_accept_on_evidence_at_none](../adrs/2026-12-17.autonomous_accept_on_evidence_at_none.md#decision) | bundle | PENDING | At level none the autonomous Phase 05 accept relies on evidence | pending decision |
| [2026-12-17.config_version_5_value_lines](../adrs/2026-12-17.config_version_5_value_lines.md#decision) | bundle | PENDING | Template version 5: an upgrade also inserts the comment line of a new value | pending decision |
| [2026-12-17.existing_suite_runs_at_none](../adrs/2026-12-17.existing_suite_runs_at_none.md#decision) | bundle | PENDING | At level none the project's existing test suite still runs | pending decision |
| [2026-12-17.none_lifts_not_forbids](../adrs/2026-12-17.none_lifts_not_forbids.md#decision) | bundle | PENDING | Level none lifts the obligation to plan tests; it does not forbid them | pending decision |
| [2026-12-17.none_not_for_refactoring](../adrs/2026-12-17.none_not_for_refactoring.md#decision) | bundle | PENDING | Level none is allowed for feature, fix and idea, not for refactoring | pending decision |
| [2026-12-17.tests_level_none](../adrs/2026-12-17.tests_level_none.md#decision) | bundle | PENDING | The no-tests level is a fourth value `none` of the `tests` key | pending decision |

All six bundle ADRs are binding placeholders (`reach: binding`): they do not block Phase 04 and wait
for the review round. Three hold the Architect's own answers (01/3, 01/4, 01/5), recorded as
proposed decisions because only the Architect's "yes" in the review round records them as decided.

No other standing decision in `.speccen/decisions/` governs the `tests` key, the Test Plan or the
register (searched: `grep -liE "test level|tests:|mutant|proof" .speccen/decisions/*.md` → no
file), so no standing ADR is listed.

<a id="extensions"></a>
## Extensions applied

| Extension | Why | Where it applies | Outcome |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="binding-from-01-02"></a>
## Binding decisions from Phases 01 and 02

| From | Subject | Placeholder ADR |
|---|---|---|
| 01/3 | [01/3 \| At the no-tests level the existing test suite still runs] | [2026-12-17.existing_suite_runs_at_none](../adrs/2026-12-17.existing_suite_runs_at_none.md) |
| 01/4 | [01/4 \| The no-tests level is not allowed for refactoring] | [2026-12-17.none_not_for_refactoring](../adrs/2026-12-17.none_not_for_refactoring.md) |
| 01/5 | [01/5 \| The autonomous accept at the no-tests level relies on evidence] | [2026-12-17.autonomous_accept_on_evidence_at_none](../adrs/2026-12-17.autonomous_accept_on_evidence_at_none.md) |

Phase 02 recorded no decision.

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1 — 2026-12-17

No ADR was added by the Architect; there is nothing to bring the analysis into compliance with.
The placeholders get their compliance response when they are decided. This iteration settles the
open items of Phases 01 and 02 through the interview below.

**Guardrail lock (O-1, 03/3).** The four failing lock entries at base, against the current text
(diff by `difflib` over `check_guardrails.inventory()`):

| Tier | Locked sentence (old) | Sentence in the skill now |
|---|---|---|
| CORE | "… a phase reads the ontology only through [`references/system-ontology.md`](…): index first, then the data store's summary, then only the table pages the work touches." | "… index first, then the data store's or codebase's summary, then only the table or component pages the work touches." (`SKILL.md:872-873`) |
| REF | "An `arch-ontology-*` skill upserts this line when it writes the ontology, and only this line; …" | "An `arch-ontology-*` skill (`arch-ontology-data-store`, `arch-ontology-components`) upserts this line …, and only this line; …" (`references/durable-store.md:154`) |
| REF | "No ontology, or no data store for the database in question, is not a finding and not a gap to fill: …" | "No ontology, or no data store or codebase for the system in question, is not a finding and not a gap to fill: …" (`references/system-ontology.md:131`) |
| REF | "The System ontology section is one line linking the ontology's own index, which lists its data stores; …" | "… which lists its layers; …" (`references/durable-store.md:148-149`) |

Each keeps its guardrail word and its rule, widened to the components layer; the CORE sentence is
still in `SKILL.md`. A full `--update` therefore removes no rule.

**Kind confirmed:** `feature` (DD-1); nothing in Phase 02 contradicts it.

### Domain understanding added

- **Where the level is read.** Phases 04 and 05 and the register read the effective `tests` of
  their own phase key; the register reads `phases.implementation.tests` (Phase 02). The new value
  needs no new resolution rule: it is one more member of `LEVELS`, and the fail-safe (invalid →
  `full`) is unchanged.
- **What the register must change** (from 03/5, 03/6, 03/8): `LEVELS` gains `none`;
  `[R-n | no proof]` is skipped at `none`; a new divergence when the level is `none` and the
  first line says `kind refactoring`; `mutant_required` is false at `none`; `render` states the
  level. The empty-table and `no reason` checks stay as they are and enforce DD-9.
- **Session start.** The Tests question gets four options; `none` is left out when the Work kind
  answer is `refactoring` (DD-11). With four options the question stays one `AskUserQuestion`
  question (2–4 options).

<a id="interview"></a>
## Interview

Mode: `autonomous` (bundle config); `stops: proceed` (project config). The delegate answered from
the decision basis; three answers are taken under `stops: proceed` as `MATERIAL — unconfirmed`.

**Round 1** — questions with no prerequisite in this phase.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | Is the no-tests option a fourth value `none` of `tests` (top level and per phase), offered as a fourth option of the Tests question, with the defaults unchanged? | 01/2 | binding (B-1) — record as ADR: yes | delegate: yes — basis: bundle name (log 10:38), log 10:30, DD-2, configuration.md → Keys — [DD-4](../delegated-decisions.md#dd-4) — ADR [2026-12-17.tests_level_none](../adrs/2026-12-17.tests_level_none.md) |
| 03/2 | Is `none` set only by the Architect, never chosen or lowered to by the delegate? | — | yes | delegate: yes — basis: autonomous-execution.md item 3; sdd-implementation/references/autonomous.md:23 — [DD-5](../delegated-decisions.md#dd-5) |
| 03/3 | Is the guardrail lock regenerated in full, also accepting the four pre-existing ontology rewordings? | — | yes | delegate: yes, `MATERIAL — unconfirmed` — basis: the rewording table above; `check_guardrails.py:17-18` — [DD-6](../delegated-decisions.md#dd-6) |
| 03/4 | Is a CI job for `tests/sdd-implementation` left out of this bundle? | — | yes | delegate: yes — basis: log 10:37 "4 only tests"; DD-3; CODEOWNERS — [DD-7](../delegated-decisions.md#dd-7) |

**Round 2** — the frontier after 03/1 and 03/2.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/5 | At `none`, does the per-requirement Proof rule lapse, while planned tests stay allowed and checked by their class? | 03/1 | binding (B-1) — record as ADR: yes | delegate: yes, `MATERIAL — unconfirmed` — basis: brief §2; log 10:30, 10:37 do not decide; the more reversible answer — [DD-8](../delegated-decisions.md#dd-8) — ADR [2026-12-17.none_lifts_not_forbids](../adrs/2026-12-17.none_lifts_not_forbids.md) |
| 03/6 | At `none`, is the reason a `none` row "none, because <reason>", with the first line stating `level none`? | 03/1 | yes | delegate: yes — basis: sdd-specification/SKILL.md:329-330; test_register.py:293-294, :316-317 — [DD-9](../delegated-decisions.md#dd-9) |
| 03/7 | Does the template go to `version: 5`, the upgrade inserting the `none` comment line and editing no existing line? | 03/1 | binding (B-6) — record as ADR: yes | delegate: yes, `MATERIAL — unconfirmed` — basis: config-upgrade.md:15-31 and its last paragraph; lesson `2026-11-05.readme_restates_config_template` — [DD-10](../delegated-decisions.md#dd-10) — ADR [2026-12-17.config_version_5_value_lines](../adrs/2026-12-17.config_version_5_value_lines.md) |
| 03/8 | Is "not for refactoring" enforced in the text, by the register, and by leaving `none` out of the Tests question for a refactoring? | 03/1, 01/4 | yes | delegate: yes — basis: ADR placeholder none_not_for_refactoring (01/4); sdd-specification/SKILL.md:270-274 — [DD-11](../delegated-decisions.md#dd-11) |
| 03/9 | At `none`, does Phase 05 run the existing suite and record it under `## Existing suite` (or "no suite" with evidence)? | 03/1, 01/3 | yes | delegate: yes — basis: ADR placeholder existing_suite_runs_at_none (01/3); log 10:37 "4 only tests" — [DD-12](../delegated-decisions.md#dd-12) |
| 03/10 | At `none`, does the autonomous accept need per scenario a passing test or a cited check, plus a clean build and the suite result? | 03/1, 01/5 | yes | delegate: yes — basis: ADR placeholder autonomous_accept_on_evidence_at_none (01/5); autonomous-execution.md → Gate test — [DD-13](../delegated-decisions.md#dd-13) |

**Round 3** — the frontier after 03/5 and 03/6.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/11 | At `none`, is a requirement without a Proof test no longer a finding in Phase 07 and `testing.missing-proof`, while Phase 07 checks the reason against the delivered change? | 03/5, 03/6 | yes | delegate: yes — basis: DD-8, DD-9; testing/DOMAIN.md:15-19 — [DD-14](../delegated-decisions.md#dd-14) |

No question was answered "later". Binding answers: 03/1, 03/5, 03/7 — each has its placeholder ADR.

<a id="readiness"></a>
## Definition of Ready

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | Every ADR file has a compliance response — a binding placeholder gets its response when decided | pass | six placeholders, all `reach: binding` (ADR table) |
| 2 | All open questions from Phases 01 and 02 resolved or escalated | pass | H-1 → 03/1; H-2 → 03/5; H-3 → 03/6; H-4 → 03/2; H-5 → 03/7; O-1 → 03/3; O-2 → 03/8; O-3 → 03/6; O-4 → 03/7; O-5 → 03/4; H-6 / O-3 (Phase 01) → Phase 04 |
| 3 | Project Conventions Confirmation complete | pass | [Phase 02 conventions](../phase-02-code-analysis/phase.md#conventions) |
| 4 | Domain understanding sufficient for a phase-structured plan | pass | Phase 02 site table + "Domain understanding added" above |
| 5 | No unresolved ambiguity | pass | Rounds 1–3; no "later" |
| 6 | Phase 01's items for 02/03 resolved; kind confirmed | pass | kind `feature` confirmed (Iteration 1) |
| 7 | Prototypes: choice recorded | n/a | no prototype run (`prototypes: 0`) |
| 8 | The Architect or its delegate signalled readiness | pass | decided under delegation (autonomous): ready — basis: criteria 1–7 |

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-1 | Acceptance scenarios and "done when" (Phase 01 H-6). | Phase 04 |
| O-2 | Six binding placeholder ADRs and three `MATERIAL — unconfirmed` decisions (DD-6, DD-8, DD-10) wait for the review round. | review round |

<a id="outcome"></a>
## Outcome

Ready for Specification. The level is a fourth value `none` of `tests`, set only by the Architect;
it lifts the Proof obligation without forbidding tests, is recorded as a `none` row with its reason,
is refused for refactoring by the text, the register and the session start, runs the existing suite,
and lets the autonomous accept rest on cited evidence. The template goes to `version: 5`, and the
guardrail lock is regenerated in full.
