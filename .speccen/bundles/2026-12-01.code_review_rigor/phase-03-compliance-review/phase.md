---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: No bundle ADRs; two standing ADRs apply and are complied with; P03-1 – P03-10 settled in three interview rounds (DD-9 – DD-27, three MATERIAL — unconfirmed); Definition of Ready met in iteration 1
---

<a id="phase-top"></a>
# code-review-rigor — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| `.speccen/decisions/2026-11-05.code_search_agent.md` | standing | active | Searches run on `speccen-worker`, not on a host's built-in search agent | compliant (03/5: code-review units run on `speccen-worker`) |
| `.speccen/decisions/2026-11-15.labels_travel_inside_subjects.md` | standing | active | Labels stay and travel inside a `[number \| text]` subject — never a bare label | compliant (the engine's sets put to the user — finding pick list, label creation, assessment — carry `[number \| text]` subjects; Phase 04 plans the text) |

The bundle has no ADRs of its own (`adrs/` is empty). The other seven standing ADRs were checked
and are not in scope, because each governs the workflow's own gate machinery, which this change
does not touch:
- `2026-11-05.bundle_store_lookup_unit`
- `2026-11-05.code_search_tier`
- `2026-11-05.self_check_interview_structure`
- `2026-11-11.fix_budget_ceiling_10`
- `2026-11-11.fix_progress_by_breaches`
- `2026-11-12.fix_budget_default_5`
- `2026-11-15.record_repair_is_not_a_stop`

<a id="extensions"></a>
## Extensions applied

| Extension | Why | Where it applies | Outcome |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="compliance"></a>
## Compliance Iterations

**Iteration 1 (2026-12-01).** There were no bundle ADRs to process. I checked the analysis against
the two standing ADRs in scope. Neither is contradicted, so no override is needed. The open items
P03-1 – P03-10 ([Phase 02](../phase-02-code-analysis/phase.md#open-items)) and O-2
([Phase 01](../phase-01-feature-analysis/phase.md#open-items)) went through three interview rounds
([interview](#interview)). No phase file needed a correction.

### Resolution of carried open items

| # | Open item | Resolved by |
|---|---|---|
| P03-1 | [P03-1 \| How is the Security package copied?] | 03/1 (DD-9) |
| P03-2 | [P03-2 \| What do the schema and ledger look like?] | 03/2 (DD-10), 03/11 (DD-19) |
| P03-3 | [P03-3 \| Which validator, in which language?] | 03/12 (DD-20) |
| P03-4 | [P03-4 \| Where do tests and fixtures live, and how do they run?] | 03/4 (DD-12), 03/14 (DD-22) |
| P03-5 | [P03-5 \| Which agent runs reviewers and verifiers; what is the fallback?] | 03/5 (DD-13) |
| P03-6 | [P03-6 \| How are domain packages built?] | 03/6 (DD-14) |
| P03-7 | [P03-7 \| How does the fixture harness score?] | 03/13 (DD-21); threshold → Phase 04 (O-3) |
| P03-8 | [P03-8 \| How are issues and PR output made safe?] | 03/15 (DD-23), 03/16 (DD-24), 03/17 (DD-25), 03/19 (DD-27) |
| P03-9 | [P03-9 \| What replaces review-config.json?] | 03/7 (DD-15) |
| P03-10 | [P03-10 \| What is the run layout; which docs change?] | 03/3 (DD-11), 03/18 (DD-26); docs → Phase 04 plan |
| O-2 | [O-2 \| Phase 03 decisions from Phase 01] | all of the above; 01/8 settled as 03/6 |
| — | [03/8 \| Stage-1 domain gap] (raised in this phase) | 03/8 (DD-16) |
| — | [03/9 \| Non-interactive setup] (raised in this phase) | 03/9 (DD-17) |
| — | [03/10 \| Profile semantics] (raised in this phase) | 03/10 (DD-18) |

<a id="domain-understanding"></a>
## Domain Understanding (deepened)

The decisions above give the engine this shape, which Phase 04 plans in detail:

```
 /speccen:code-review [name] [scope] [domains] [profile]
        │
        ▼
 Setup ── ask only what the arguments leave open (03/9) ──▶ run-<UTC>/run.json
        │
        ▼
 Recon ── changed units (diff base..head) × selected domains × check classes
        │   blueprint: bundle / feature node / ANALYSIS (Plan conformance, BLUEPRINTS.md)
        │   companion selection (Security: Cloudflare companions by boundary)
        │   prior run: newest earlier run-*/ (03/3); legacy reports ignored (03/18)
        ▼   ──▶ coverage-ledger.json (units planned / not_applicable / out_of_scope)
 Domain review ── one isolated reviewer per domain on speccen-worker (03/5)
        │           returns structured candidates; coverage critic looks for gaps
        ▼
 Verification ── fresh verifier per candidate: confirmed / needs_validation / rejected,
        │          gate failure → consider (03/11)
        ▼
 Records ── findings.json; review_tool.py validate (03/12) — fix until it passes
        │
        ▼
 Record check (standard, deep) ── fresh checker per confirmed / needs_validation record
        │
        ▼
 Report ── review_tool.py render → review.md (coverage statement incl. unavailable domains, 03/8)
        │
        ▼
 Person sets the assessment (03/16) ─▶ optional issues (03/15) / PR summary comment (03/17)
```

Facts that shape the plan:
- **Static only (DD-2).** A Cloudflare "bounded local test" is a `needs_validation` with a
  validation plan. This is the only adapter rule the Security copies need (03/1).
- **The gate for every domain** is the handoff's table: the reference it breaks → the concrete
  result. Plan conformance, Testing and Reliability state theirs in `DOMAIN.md`. Security uses
  Cloudflare's "Require a boundary and result" (03/1, 03/6).
- **Without subagents** the units run in sequence in the main session, and the report states
  "isolation: none" (03/5).
- **Cost** is in agent calls: 4 domain reviewers, a critic, and 1–2 verifier calls per candidate.
  `quick` coarsens the units (03/10).
- **Security of the skill itself.** Everything a reviewer reads is untrusted data. Bodies reach
  `gh` only as files (03/15, 03/17). These risks are in scope under `.github/SECURITY.md`.

<a id="interview"></a>
## Interview

All answers were given under delegation (autonomous; `stops: proceed`, project config). Each
material answer that the basis did not settle is marked `MATERIAL — unconfirmed` and goes to the
review round.

**Round 1**

| # | Question | Why it matters | Depends on | Proposed | Answer |
|---|---|---|---|---|---|
| 03/1 | Is the Security package a verbatim copy of Cloudflare's `ATTACK-CLASSES.md` and its 10 companion files, with our own `DOMAIN.md` holding the adapter rules ("bounded local test or fixture" → `needs_validation` with a validation plan; `subagent_type` tags → the domain reviewer; "Phase 1" → Recon)? | 12 of 15 Cloudflare `.md` files cite bounded local tests (K-14), which the static engine cannot run; editing the copies would make every re-sync a manual merge | 01/6 (DD-6) | yes | delegate: yes — verbatim copies in `references/domains/security/`, plus `LICENSE-cloudflare.txt` (MIT text) and `PROVENANCE.md` (repo, commit `c1c8a8c`, file list, re-sync rule: re-copy verbatim at a new pinned commit, never edit a copy in place); the adapter lives only in our `DOMAIN.md` — basis: DD-6 (copy, pinned); DD-2 (static only); Phase 02 → Relationship table and K-14 — [DD-9](../delegated-decisions.md#dd-9) |
| 03/2 | Does every run write three JSON files — `run.json` (scope, refs, profile, domains, prior run, status, assessment), `coverage-ledger.json` (one unit per changed unit × domain × check class, with exclusions and their reason) and `findings.json` (records with verdict `confirmed`, `needs_validation`, `rejected` or `consider`, each with domain, check class, reference, location, evidence and fingerprint) — with `review.md` derived from them? | This is the new output contract of the skill; Cloudflare's model is single-domain and execution-based (`execution` field), so it is adapted rather than copied | 01/2, 01/3 | yes | delegate: yes — Cloudflare's three verdict branches adapted to static evidence (`execution` → `evidence` quotes; `attack_class` → `domain` + `check_class`), plus `consider` for gate-failing notes (03/11); severity only on `confirmed` — basis: [HANDOFF.md](../files/HANDOFF.md) → Phase 4 ("`findings.json` plus a schema and validators"); DD-2, DD-3; Phase 02 → Data Model — [DD-10](../delegated-decisions.md#dd-10) (MATERIAL — unconfirmed) |
| 03/3 | Does each run write to `.speccen/reviews/<id>/run-<YYYYMMDDTHHMMSSZ>/` (UTC, so names sort in time order), keeping the existing `<id>` reuse rule, with the newest earlier run folder as the prior run? | Re-runs need their ledger and findings side by side; the store lesson `2026-11-18.same_day_audit_runs_sort_by_id` shows that names which do not sort in time order pick the wrong prior run | — | yes | delegate: yes — basis: `code-review` `SKILL.md:46-51` (folder reuse); [HANDOFF.md](../files/HANDOFF.md) → re-runs; store lesson `2026-11-18.same_day_audit_runs_sort_by_id` — [DD-11](../delegated-decisions.md#dd-11) |
| 03/4 | Do the validator tests and the fixture repositories live in `tests/code-review/` at the repository root (outside the skill folder, which ships flat to users), with the tests written for the standard library `unittest` runner? | The repo has no test suite (K-12); a skill folder is copied flat into users' skills directories (`README.md:117-124`), so fixtures inside it would ship to every user | — | yes | delegate: yes — `python -I -m unittest discover -s tests/code-review -t .` — basis: [Phase 02](../phase-02-code-analysis/phase.md#code-analysis) → Test conventions; stdlib-only script convention; `README.md:117-124` — [DD-12](../delegated-decisions.md#dd-12) |
| 03/5 | Do the domain reviewers, the coverage critic, the candidate verifiers and the record checkers run on `speccen-worker` on the session model (its description extended to name these code-review units), and, without subagent support, run one after another in the main session, where verification re-opens the code instead of reading the reviewer's notes and the report states "isolation: none"? | Standing ADR `2026-11-05.code_search_agent` puts searches on `speccen-worker` because it takes the model at launch and forbids decisions; its description today covers only speccen phase units (K-8); the governing skill says every skill works without subagents | 01/2 | yes | delegate: yes — basis: standing ADR `2026-11-05.code_search_agent`; `agents/speccen-worker.md:1-5`; governing skill → Subagent Execution ("every skill works without it") — [DD-13](../delegated-decisions.md#dd-13) |
| 03/6 | Are the Plan conformance, Testing and Reliability packages written as review packages of our own (`DOMAIN.md` + `CLASSES.md`), seeded from the audit rubrics, the governing skill's Tests section and the retrospective's test-adequacy checks, with each source cited — and Plan conformance given one companion, `BLUEPRINTS.md`, on how to read a bundle, a feature node or a legacy ANALYSIS document? | The rubrics score a codebase at levels 0–4 and have no gate or verdicts (Phase 02 → Relationship table); a review checks a change against a reference | 01/8 (H-5) | yes | delegate: yes — basis: H-5 confirmed in [Phase 02](../phase-02-code-analysis/phase.md#code-analysis); DD-3; `sdd-retrospective` `SKILL.md:115-136` — [DD-14](../delegated-decisions.md#dd-14) |
| 03/7 | Is the `.claude/review-config.json` section removed with no replacement in this bundle, since nothing loads it? | C-10: documented, never loaded, uppercase defaults (K-10); domains and profile are now chosen per run | — | yes | delegate: yes — remove; project review rules through extensions are left for a later stage — basis: [Phase 02](../phase-02-code-analysis/phase.md#code-analysis) → C-10, K-10 — [DD-15](../delegated-decisions.md#dd-15) |
| 03/8 | In stage 1, do the old checklist's Conventions and Code-quality checks disappear (no unverified checklist pass), with each review's coverage statement naming the domains not yet available? | Stage 1 has four domains (DD-1); keeping the old checklist would put unverified findings beside verified ones, which DD-3 rules out; dropping it removes checks a user gets today until stage 3 | 01/1 (DD-1), 01/3 (DD-3) | yes | delegate: yes — no unverified pass; the coverage statement lists Conventions, Code quality and the other stage-3 domains as "not available in this version" — basis: DD-1, DD-3; Architect, 05:41 UTC ("for each domain we identify, not just security") — [DD-16](../delegated-decisions.md#dd-16) (MATERIAL — unconfirmed) |
| 03/9 | Does setup take name, scope, domains and profile from the arguments and ask only for what is missing, so a run can be non-interactive (fixture runs; later the retrospective, DD-5)? | The governing skill's Session Start Step 1 already skips fields given in the arguments; fixture runs and DD-5 need a run without questions | — | yes | delegate: yes — basis: governing skill → Session Start Step 1; DD-5 — [DD-17](../delegated-decisions.md#dd-17) |
| 03/10 | Do profiles work as follows — `quick`: ledger units coarsened to changed file × domain, candidate verification and record check merged into one fresh verifier; `standard`: units per check class, separate verifier and record check; `deep`: as standard plus a second independent reviewer per domain — with no `budget` key in stage 1? | Cloudflare's profiles change breadth and redundancy, never the evidence bar (`SKILL.md:107-117`); its budget machinery is sized for long audits, not a change review | 01/7 (DD-7) | yes | delegate: yes — basis: [HANDOFF.md](../files/HANDOFF.md) → Phase 0 ("breadth only, never the evidence bar"); Cloudflare `SKILL.md:107-117`; DD-7 — [DD-18](../delegated-decisions.md#dd-18) |

**Round 2**

| # | Question | Why it matters | Depends on | Proposed | Answer |
|---|---|---|---|---|---|
| 03/11 | Is a candidate that names a reference but cannot show a concrete consequence kept as a `consider` record (no severity, not eligible for issues) instead of being dropped? | [HANDOFF.md](../files/HANDOFF.md) → Gate: "Without a consequence it is a 'Consider' note, not a finding"; keeping it makes the note visible and stops a re-run from re-raising it as new | 03/2 | yes | delegate: yes — basis: [HANDOFF.md](../files/HANDOFF.md) → Gate for every domain — [DD-19](../delegated-decisions.md#dd-19) |
| 03/12 | Is there one standard-library script, `skills/code/code-review/scripts/review_tool.py`, with subcommands `validate` (the three JSON files and their links), `render` (`review.md` from the JSON) and `issues` (one body file per selected finding), writing UTF-8 and exiting 0 / 1 / 2? | Cloudflare's validators are Node (K-13); the repo's scripts are stdlib Python with exit 0/1/2 (`test_register.py:1-23`); rendering from JSON keeps prose and JSON in agreement (Cloudflare anti-pattern 10) | 03/2, 03/3 | yes | delegate: yes — basis: [Phase 02](../phase-02-code-analysis/phase.md#code-analysis) → Coding Patterns & Style; store lesson `2026-11-18.audit_scorer_needs_utf8_and_fix_changes_hash`; Cloudflare `SKILL.md` anti-pattern 10 — [DD-20](../delegated-decisions.md#dd-20) |
| 03/13 | Is a fixture a folder `tests/code-review/fixtures/<domain>/<case>/` with `base/`, `head/`, an optional `blueprint/`, and `expected.json` (planted defects with domain, check class, path and line range, plus decoys that must not be flagged), prepared into a throwaway git repo by `tests/code-review/fixture_tool.py prepare`, and scored by `fixture_tool.py score` as found planted defects and false `confirmed` findings? | A review needs a base and a head to have a change; the reviewers must not see `expected.json`; thresholds are set in Phase 04 (O-3) | 03/2, 03/4, 03/9 | yes | delegate: yes — basis: DD-8; H-7; [HANDOFF.md](../files/HANDOFF.md) → Quality check — [DD-21](../delegated-decisions.md#dd-21) |
| 03/14 | Is a workflow `.github/workflows/code-review.yml` added that runs the `tests/code-review` unit tests on pull requests touching `skills/code/code-review/**` or `tests/code-review/**`? | Without CI the validator tests protect only when someone runs them; `.github/` is owned by `@speccen/team-leads` (CODEOWNERS), so the PR needs their review | 03/4 | yes | delegate: yes — Python `3.x`, standard library only, same shape as `guardrails.yml` — basis: `.github/workflows/guardrails.yml`; `.github/CODEOWNERS`; DD-8 — [DD-22](../delegated-decisions.md#dd-22) (MATERIAL — unconfirmed) |
| 03/15 | Are issues offered only for `confirmed` records (preselected: critical, high and medium), titled `[<severity>] <title>`, with the labels `review-finding` and `severity:<level>` checked by `gh label list` and created with `gh label create` only after the user confirms, and bodies passed with `--body-file`, with no "issue type" wording? | Fixes C-1, C-2, C-3 and C-6 at the root: one eligibility rule (verdict + severity), no missing labels, no shell quoting of untrusted text (O-b) | 03/2, 03/12 | yes | delegate: yes — basis: [Phase 02](../phase-02-code-analysis/phase.md#code-analysis) → C-1, C-2, C-3, C-6, O-b; `.github/SECURITY.md` scope — [DD-23](../delegated-decisions.md#dd-23) |
| 03/16 | Is the assessment (`approved`, `changes requested`, `rejected`, or `open`) asked of the person after the report is written, recorded in `run.json` and `review.md`, and never set by the AI? | O-a: the template has the AI fill the assessment while the skill claims not to auto-approve; [HANDOFF.md](../files/HANDOFF.md) → Phase 6: "The Architect decides the assessment" | 03/2 | yes | delegate: yes — basis: [HANDOFF.md](../files/HANDOFF.md) → Phase 6; [Phase 02](../phase-02-code-analysis/phase.md#code-analysis) → O-a — [DD-24](../delegated-decisions.md#dd-24) |
| 03/17 | When the scope is a PR, does the skill offer one summary comment, posted with `gh pr comment --body-file` only after the user confirms, and no inline comments in stage 1? | [HANDOFF.md](../files/HANDOFF.md) → Phase 6 ("Issues and PR comments are generated from `findings.json`"); inline comments need line mapping on the PR diff, which is extra scope | 03/12 | yes | delegate: yes — basis: [HANDOFF.md](../files/HANDOFF.md) → Phase 6 — [DD-25](../delegated-decisions.md#dd-25) |
| 03/18 | Are old `<name>_review_<timestamp>.md` reports left in place and not read as prior runs (they have no ledger or records), with the first new run stating "no prior run"? | A re-run builds on ledger and records (Cloudflare `SKILL.md:92-105`); a Markdown report has neither | 03/3 | yes | delegate: yes — basis: Cloudflare `SKILL.md:92-105`; 03/3 — [DD-26](../delegated-decisions.md#dd-26) |

**Round 3**

| # | Question | Why it matters | Depends on | Proposed | Answer |
|---|---|---|---|---|---|
| 03/19 | Does this bundle also apply the minimal fix to `sdd-retrospective` Step 6 — check and create labels only after confirmation, and pass bodies with `--body-file` — without moving it onto the engine? | C-1 and C-3 hold in the retrospective too (K-3); DD-1/DD-5 keep the move to the engine for stage 2, but the bug is a cleanup finding the handoff lists | 03/15 | yes | delegate: yes — only Step 6's command and label lines change — basis: [HANDOFF.md](../files/HANDOFF.md) → Cleanup finding 1 ("`sdd-retrospective` has the same bug"); K-3; DD-1, DD-5 — [DD-27](../delegated-decisions.md#dd-27) |

No question was answered "later". No placeholder ADR was needed.

<a id="readiness"></a>
## Definition of Ready

| # | Criterion | Met | Evidence |
|---|---|---|---|
| 1 | Every ADR file has a compliance response | yes | the bundle has no ADRs (`adrs/` empty); standing ADRs need no file response, see [ADRs in scope](#adrs) |
| 2 | All open questions from Phases 01 and 02 resolved or escalated | yes | [Resolution of carried open items](#compliance); O-3 is carried explicitly to Phase 04 |
| 3 | Project Conventions Confirmation complete | yes | [Phase 02 conventions](../phase-02-code-analysis/phase.md#conventions) |
| 4 | Understanding sufficient for a detailed plan | yes | [Domain Understanding](#domain-understanding) and DD-9 – DD-27 fix every structural choice |
| 5 | No ambiguity that could mislead the plan | yes | the only open item is O-3 (thresholds and scenarios), which is Phase 04's own work |
| 6 | Phase 01 items for 02/03 resolved; kind confirmed | yes | H-1 – H-6, H-8 confirmed in Phase 02; H-7 settled by 03/13; kind: **feature** (confirmed) |
| 7 | Prototypes: choice recorded | n/a | no prototypes (`prototypes: 0`, project config) |
| 8 | Readiness signalled by the Architect or its delegate | yes | readiness decided under delegation, on the basis of rows 1–7 |

No `status: PENDING` placeholder ADR exists.

<a id="open-items"></a>
## Open Items

| # | Open item | Settles in |
|---|---|---|
| O-3 | [O-3 \| Fixture thresholds per domain, the acceptance scenarios per engine phase, and the final "Done when"] | Phase 04 |
| P04-1 | [P04-1 \| Which docs change: README code-skills table and `reviews/` line, the ARCHITECTURE code-skills section, the speccen-worker description] | Phase 04 (plan) |
| P04-2 | [P04-2 \| How Phase 05 runs the fixtures without the orchestrator's knowledge of the planted defects reaching the reviewers] | Phase 04 (Test Plan) |

<a id="outcome"></a>
## Outcome

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect
or its delegate. The engine design is fixed by DD-9 – DD-27. Three of these are
`MATERIAL — unconfirmed`, and they go to the review round:
- DD-10: the record model, which is the skill's new output contract;
- DD-16: stage 1 drops the unverified Conventions and Code-quality checks;
- DD-22: a new CI job.
