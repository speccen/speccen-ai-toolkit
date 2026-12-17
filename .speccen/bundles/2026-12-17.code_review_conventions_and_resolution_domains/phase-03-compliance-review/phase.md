---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: All open items settled under delegation; 6 binding placeholder ADRs wait for the review round; ready for Specification
---

<a id="phase-top"></a>
# code-review conventions and resolution domains — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-17.convention_rule_sources](../adrs/2026-12-17.convention_rule_sources.md#decision) | bundle | PENDING | Convention rules come from written sources and from cited patterns; inferred-rule findings are capped at low; linters are read, never run | pending decision |
| [2026-12-17.conventions_gate](../adrs/2026-12-17.conventions_gate.md#decision) | bundle | PENDING | A Conventions finding is a quoted rule plus the breaching lines; its consequence is the cost the rule prevents; severity anchors high/medium/low/info | pending decision |
| [2026-12-17.recon_reads_issue_and_pr_text](../adrs/2026-12-17.recon_reads_issue_and_pr_text.md#decision) | bundle | PENDING | Recon reads the PR description and referenced issues read-only with gh, as data, in a fixed source order | pending decision |
| [2026-12-17.resolution_domain_replaces_plan_conformance](../adrs/2026-12-17.resolution_domain_replaces_plan_conformance.md#decision) | bundle | PENDING | Plan conformance is widened into a Resolution domain with the id resolution; earlier fingerprints map across | pending decision |
| [2026-12-17.resolution_json_record](../adrs/2026-12-17.resolution_json_record.md#decision) | bundle | PENDING | A new validated run file resolution.json holds the intent sources and one item per intent with a status, rendered as a Resolution section | pending decision |
| [2026-12-17.review_units_run_concurrently](../adrs/2026-12-17.review_units_run_concurrently.md#decision) | bundle | PENDING | Reviewers, verifiers and record checkers of one step are launched at the same time; steps stay in order | pending decision |

All six are **binding placeholders** (`reach: binding`): they hold the delegate's proposed
answer, block no gate, and wait for the Architect in the review round. No standing (Tier-2) ADR
governs `code-review`: `.speccen/decisions/` was read; its format decisions
(`2026-12-13.additive_components_format`, `2026-12-14.format_changes_stay_additive`) are scoped
to `components.json` and the taxonomy file, and the process decisions do not touch the review
engine.

<a id="extensions"></a>
## Extensions

| Extension | Applies | Requirement | Status |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1 — 2026-12-17

- **Binding decisions from Phases 01–02** (DD-1 – DD-5) got their binding placeholder ADRs at
  phase start, grouped with the Phase 03 decisions that refine them (table above).
- **ADR compliance responses:** none yet — every ADR in scope is a binding placeholder; each
  gets its response when the Architect decides it (governing skill → Binding decisions).
- **Phase files changed:** none. The Phase 01 and 02 analysis stands; this phase only settles
  what they left open.

### Open items from Phases 01 and 02 — resolutions

| # | Item | Resolution |
|---|---|---|
| H-1 | Reviewers already concurrent? | refuted in Phase 02 (B-1) → DD-13 |
| H-2 | Intent source precedence | DD-9 |
| H-3 | Kind of change source | DD-12 |
| H-4 | Linters read, not run | confirmed → DD-11 |
| H-5 | CI-enforced rules not reported | confirmed → DD-11 |
| H-6 | Standard preset includes both | confirmed → DD-14 |
| H-7 | Schema needs a place for the table | confirmed in Phase 02 → DD-7 |
| H-8 | Fixture pattern extends | confirmed in Phase 02 |
| O-1 | Rename the domain id? | DD-6 |
| O-2 | Conventions severity anchors | DD-10 |
| O-3 | "Can't tell statically" vs needs_validation | DD-7 (`unknown` needs a `missing_fact`) |
| O-4 | Done criteria | carried to Phase 04 |
| O-5 | Where the Resolution table lives | DD-7 |
| O-6 | Conventions consequence | DD-8 |
| O-7 | Concurrency rules | DD-13 |
| O-8 | Resolution vs Testing boundary | DD-15 |

### Domain understanding deepened

- **Per-kind checks (the Resolution classes to specify in Phase 04).** The six existing classes
  (`scenario-divergence`, `missing-requirement`, `adr-violation`, `unrecorded-deviation`,
  `scope-creep`, `unapproved-dependency`) keep their meaning under the new prefix. The request
  adds, by kind: an intent item the change does not address (any kind); for a fix — the
  reported failure still occurs on the reported input, the cause stays reachable on another
  input (symptom-only fix), no test reaches the reported input; for a refactoring — observable
  behaviour changes on a stated input, the stated structural goal is not reached.
- **Conventions classes to specify in Phase 04.** The rule families the sources above carry:
  naming, error handling, layer and dependency boundaries, project idioms and patterns, test
  conventions, formatting and file-layout rules from settings, documentation and comment rules.
- **Prompt injection.** Issue and PR text is written by anyone who can open an issue. It
  enters the review only as quoted data in work orders (Rule 2); `.github/SECURITY.md:39` puts
  "Prompt-injection weaknesses in the skills and workflows" in scope, so the work order line
  that marks repository text as data must also cover fetched GitHub text.
- **Evals without network.** The fixture bar (R-12) needs a Resolution fixture whose intent
  comes from a local source (a named path holding an issue export), because a fixture eval
  cannot call GitHub.
- **AskUserQuestion limits.** At most 4 options per question
  (`skills/sdd/sdd-governing-workflow/SKILL.md:224`) — six domains cannot be one Pick list
  (DD-14).

<a id="interview"></a>
## Interview

**Round 1** — answered under delegation (autonomous, `stops: proceed`).

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 03/1 | Does the domain id become `resolution`, with earlier `plan-conformance` fingerprints mapped across? | DD-1 | binding (B-1) — record as ADR: rename with mapping | delegate: yes (MATERIAL — unconfirmed) — basis: log.md 14:08, DD-1, Phase 02 B-7 — [DD-6](../delegated-decisions.md#dd-6) — ADR 2026-12-17.resolution_domain_replaces_plan_conformance |
| 03/2 | Does the Resolution table live in a new validated `resolution.json`, with `unknown` needing a `missing_fact`? | 03/1 | binding (B-1) — record as ADR: yes | delegate: yes (MATERIAL — unconfirmed) — basis: Phase 02 H-7, log.md 14:08 — [DD-7](../delegated-decisions.md#dd-7) — ADR 2026-12-17.resolution_json_record |
| 03/3 | Does a Conventions finding fill the existing consequence fields, leaving Rule 3 and V-25 as they are? | DD-4 | binding (B-1) — record as ADR: yes | delegate: yes — basis: DD-4, Phase 02 B-5 — [DD-8](../delegated-decisions.md#dd-8) — ADR 2026-12-17.conventions_gate |
| 03/4 | Are all intent sources read, in the order blueprint → named path → PR → issues, with conflicts reported? | DD-2 | binding (B-1, B-4) — record as ADR: yes | delegate: yes — basis: DD-2, Phase 02 B-2/B-3, SECURITY.md:39 — [DD-9](../delegated-decisions.md#dd-9) — ADR 2026-12-17.recon_reads_issue_and_pr_text |
| 03/5 | Are the Conventions severity anchors high / medium / low / info, with no critical? | 03/3 | binding (B-1) — record as ADR: yes | delegate: yes — basis: DD-3 — [DD-10](../delegated-decisions.md#dd-10) — ADR 2026-12-17.conventions_gate |
| 03/6 | Are linter settings read, never run, and CI-enforced rules left out? | DD-3 | binding (B-1) — record as ADR: yes | delegate: yes — basis: Rule 1, DD-3 — [DD-11](../delegated-decisions.md#dd-11) — ADR 2026-12-17.convention_rule_sources |
| 03/7 | Is the kind of change set per intent item from its source, and asked after Recon only when missing? | 03/4 | yes | delegate: yes — basis: log.md 14:08, Phase 02 B-6 — [DD-12](../delegated-decisions.md#dd-12) |
| 03/8 | Do the units of each step launch at the same time, Resolution one reviewer per intent item, with the steps in order? | DD-5 | binding (B-2) — record as ADR: yes | delegate: yes — basis: DD-5, Phase 02 B-1 — [DD-13](../delegated-decisions.md#dd-13) — ADR 2026-12-17.review_units_run_concurrently |
| 03/9 | Does Standard hold all six domains, with Pick split into two multi-select questions? | 03/1 | yes | delegate: yes — basis: governing skill → Structured questions — [DD-14](../delegated-decisions.md#dd-14) |
| 03/10 | Does Resolution check only that a test reaches the reported input, leaving its strength to Testing? | 03/1 | binding (B-1) — record as ADR: yes | delegate: yes — basis: Phase 02 → Relationship to Similar Components — [DD-15](../delegated-decisions.md#dd-15) — ADR 2026-12-17.resolution_domain_replaces_plan_conformance |

### Definition of Ready

| Criterion | Result | Evidence |
|---|---|---|
| Every ADR has a compliance response (binding placeholders when decided) | met | 6 ADRs, all binding placeholders → response on decision |
| Open questions from Phases 01–02 resolved or escalated | met | resolutions table above; O-4 carried to Phase 04 |
| Project Conventions Confirmation complete | met | [Phase 02 → conventions](../phase-02-code-analysis/phase.md#conventions) |
| Understanding sufficient for a phase-structured plan | met | Domain understanding deepened (classes per kind, rule families, injection, evals) |
| No unresolved ambiguity that misleads the plan | met | 2 MATERIAL — unconfirmed answers (DD-6, DD-7) are reversible before Phase 05 and go to the review round |
| Phase 01/02 open items resolved; kind confirmed | met | kind: feature (no change found that makes it a refactoring or fix) |
| Prototypes | n/a | `prototypes: 0`; none run |
| Readiness signalled | met | delegate readiness decision: this table, under `autonomous` (bundle config) |

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect or its delegate.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-4 | `[O-4 \| What observable criteria define "done" for this feature?]` | Phase 04 |
| DD-6 | `[DD-6 \| The domain id becomes resolution; earlier fingerprints map across]` — MATERIAL — unconfirmed | review round |
| DD-7 | `[DD-7 \| The Resolution table lives in a new resolution.json]` — MATERIAL — unconfirmed | review round |

<a id="outcome"></a>
## Outcome

Every open item of Phases 01 and 02 except O-4 is settled under delegation (DD-6 – DD-15); the
binding ones and DD-1 – DD-5 are recorded as six binding placeholder ADRs for the review
round. The Definition of Ready is met.
