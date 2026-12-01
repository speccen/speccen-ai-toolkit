---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# code-review-rigor — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — Bundle scope is stage 1 only

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Does this bundle cover stage 1 only (engine, the four domains Security, Plan conformance, Testing and Reliability, the 12 cleanup fixes), with stages 2 and 3 left to later bundles? |
| **Interview question** | [`01/1`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — stage 1 only; moving `sdd-retrospective` onto the engine, the Delegation domain (stage 2) and the other nine domains (stage 3) are out of scope. |
| **Basis** | Approach answer ([log.md](./log.md), 11:46); `/speccen:start` arguments (11:50); [HANDOFF.md](./files/HANDOFF.md) → Proposed stages. |
| **Alternatives** | all three stages in one bundle; engine only, with no domains |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-2"></a>
## DD-2 — Static review only

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Is the review static only: it reads the code and never runs project code, so a fact that only a runtime could settle becomes `needs_validation`? |
| **Interview question** | [`01/2`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — the engine never executes project code; Cloudflare's sandbox and write-isolation rules are not needed. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Design agreed so far ("Static only: it never executes project code"). |
| **Alternatives** | allow running the project's tests or a reproduction in a sandbox |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-3"></a>
## DD-3 — Rigor applies to every domain

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Does the rigor (the gate, named check classes, severity anchors, verdicts, verification) apply to every selected domain, not only Security? |
| **Interview question** | [`01/3`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | Architect, 05:41 UTC ([log.md](./log.md), carried section): "... but for each domain we identify, not just security". |
| **Alternatives** | deep material for Security only, checklists for the others |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-4"></a>
## DD-4 — Domains are selected at setup

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Does the reviewer choose the domains at the start of each review, through presets or by picking them? |
| **Interview question** | [`01/4`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — presets (Standard, Everything that applies, Security-focused) plus Pick. |
| **Basis** | Architect, 05:38 UTC ([log.md](./log.md), carried section): "eg. multiple domains for code review should/could be selected at start"; [HANDOFF.md](./files/HANDOFF.md) → Domain presets. |
| **Alternatives** | a fixed set of domains in every review |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-5"></a>
## DD-5 — Engine reusable by the retrospective; the move is stage 2

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Should stage 1 build the engine so that `sdd-retrospective` can run on it later, and leave the move of the retrospective onto the engine out of this bundle? |
| **Interview question** | [`01/5`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — the engine's inputs (scope, blueprint, domains) and outputs (`findings.json`) do not assume a standalone invocation; `sdd-retrospective` itself is not changed in this bundle. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Open decision 1 ("Recommended: yes") and Proposed stages 2; [DD-1](#dd-1). |
| **Alternatives** | move the retrospective onto the engine now; keep the two reviews separate for good |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-6"></a>
## DD-6 — Security package copies Cloudflare's files, pinned

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Should the Security package copy Cloudflare's files, pinned to commit `c1c8a8c` with MIT credit and a recorded manual re-sync rule, and not hand off to their skill when it is installed? |
| **Interview question** | [`01/6`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): copy, pinned to `c1c8a8c1471069fb0e188eeaff69b8e8db6564a8`, with the MIT licence text and a provenance note that states the manual re-sync rule. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Design ("Security copies Cloudflare's `ATTACK-CLASSES.md` and companion files with MIT credit"); [DD-3](#dd-3) needs one gate and verdict model for every domain, which a hand-off to another skill does not give. |
| **Alternatives** | hand off to Cloudflare's skill when it is installed; write our own security package |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-7"></a>
## DD-7 — Default profile by scope

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Is the default profile `standard` for a branch or PR, and `quick` for uncommitted changes? |
| **Interview question** | [`01/7`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — the default is offered as the recommended option at setup; the user can pick any profile. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Open decision 4. |
| **Alternatives** | `standard` always; `deep` for a PR |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-8"></a>
## DD-8 — Fixtures are part of stage 1

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Are the fixture repositories with planted defects for the four domains part of stage 1, with each domain's pass threshold set in Phase 04? |
| **Interview question** | [`01/9`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Quality check ("A domain isn't done until it does well enough on its fixtures"). |
| **Alternatives** | defer fixtures to a later stage; check domains by reading only |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-9"></a>
## DD-9 — Security package: verbatim copy plus an engine adapter rule

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Is the Security package a verbatim copy of Cloudflare's `ATTACK-CLASSES.md` and its 10 companion files, with our own `DOMAIN.md` holding the adapter rules ("bounded local test or fixture" → `needs_validation` with a validation plan; `subagent_type` tags → the domain reviewer; "Phase 1" → Recon)? |
| **Interview question** | [`03/1`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — verbatim copies in `references/domains/security/`, plus `LICENSE-cloudflare.txt` (MIT text) and `PROVENANCE.md` (repo, commit `c1c8a8c`, file list, re-sync rule: re-copy verbatim at a new pinned commit, never edit a copy in place); the adapter lives only in our `DOMAIN.md`. |
| **Basis** | DD-6 (copy, pinned); DD-2 (static only); Phase 02 → Relationship table and K-14. |
| **Alternatives** | edit the copies to remove execution wording; copy only `ATTACK-CLASSES.md` |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-10"></a>
## DD-10 — Record model: run.json, coverage-ledger.json, findings.json

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Does every run write three JSON files — `run.json` (scope, refs, profile, domains, prior run, status, assessment), `coverage-ledger.json` (one unit per changed unit × domain × check class, with exclusions and their reason) and `findings.json` (records with verdict `confirmed`, `needs_validation`, `rejected` or `consider`, each with domain, check class, reference, location, evidence and fingerprint) — with `review.md` derived from them? |
| **Interview question** | [`03/2`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — Cloudflare's three verdict branches adapted to static evidence (`execution` → `evidence` quotes; `attack_class` → `domain` + `check_class`), plus `consider` for gate-failing notes (03/11); severity only on `confirmed`. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Phase 4 ("`findings.json` plus a schema and validators"); DD-2, DD-3; Phase 02 → Data Model. |
| **Alternatives** | copy Cloudflare's schema unchanged; Markdown only with no JSON |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-11"></a>
## DD-11 — Run layout: one folder per run under the review id

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Does each run write to `.speccen/reviews/<id>/run-<YYYYMMDDTHHMMSSZ>/` (UTC, so names sort in time order), keeping the existing `<id>` reuse rule, with the newest earlier run folder as the prior run? |
| **Interview question** | [`03/3`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | `code-review` `SKILL.md:46-51` (folder reuse); [HANDOFF.md](./files/HANDOFF.md) → re-runs; store lesson `2026-11-18.same_day_audit_runs_sort_by_id`. |
| **Alternatives** | a sequence number `run-001`; one flat folder with timestamped files |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-12"></a>
## DD-12 — Tests and fixtures live in tests/code-review/, run with unittest

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Do the validator tests and the fixture repositories live in `tests/code-review/` at the repository root (outside the skill folder, which ships flat to users), with the tests written for the standard library `unittest` runner? |
| **Interview question** | [`03/4`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — `python -I -m unittest discover -s tests/code-review -t .`. |
| **Basis** | [Phase 02](./phase-02-code-analysis/phase.md#code-analysis) → Test conventions; stdlib-only script convention; `README.md:117-124`. |
| **Alternatives** | fixtures inside the skill folder; pytest (a new dependency — a hard stop) |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-13"></a>
## DD-13 — Reviewer and verifier units run on speccen-worker; inline fallback

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Do the domain reviewers, the coverage critic, the candidate verifiers and the record checkers run on `speccen-worker` on the session model (its description extended to name these code-review units), and, without subagent support, run one after another in the main session, where verification re-opens the code instead of reading the reviewer's notes and the report states "isolation: none"? |
| **Interview question** | [`03/5`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | standing ADR `2026-11-05.code_search_agent`; `agents/speccen-worker.md:1-5`; governing skill → Subagent Execution ("every skill works without it"). |
| **Alternatives** | the host's general agent; a separate review agent file |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-14"></a>
## DD-14 — Domain packages are our own, seeded from the rubrics

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Are the Plan conformance, Testing and Reliability packages written as review packages of our own (`DOMAIN.md` + `CLASSES.md`), seeded from the audit rubrics, the governing skill's Tests section and the retrospective's test-adequacy checks, with each source cited — and Plan conformance given one companion, `BLUEPRINTS.md`, on how to read a bundle, a feature node or a legacy ANALYSIS document? |
| **Interview question** | [`03/6`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | H-5 confirmed in [Phase 02](./phase-02-code-analysis/phase.md#code-analysis); DD-3; `sdd-retrospective` `SKILL.md:115-136`. |
| **Alternatives** | reuse the rubric files verbatim; no companion for Plan conformance |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-15"></a>
## DD-15 — Remove .claude/review-config.json with no replacement

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Is the `.claude/review-config.json` section removed with no replacement in this bundle, since nothing loads it? |
| **Interview question** | [`03/7`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — remove; project review rules through extensions are left for a later stage. |
| **Basis** | [Phase 02](./phase-02-code-analysis/phase.md#code-analysis) → C-10, K-10. |
| **Alternatives** | implement the config file; replace it with `.speccen/extensions/code-review/` |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-16"></a>
## DD-16 — Stage 1 drops the unverified Conventions and Code-quality checklist

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | In stage 1, do the old checklist's Conventions and Code-quality checks disappear (no unverified checklist pass), with each review's coverage statement naming the domains not yet available? |
| **Interview question** | [`03/8`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — no unverified pass; the coverage statement lists Conventions, Code quality and the other stage-3 domains as "not available in this version". |
| **Basis** | DD-1, DD-3; Architect, 05:41 UTC ("for each domain we identify, not just security"). |
| **Alternatives** | keep the old checklist as Consider notes; pull Conventions into stage 1 |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-17"></a>
## DD-17 — Setup accepts arguments and skips answered questions

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Does setup take name, scope, domains and profile from the arguments and ask only for what is missing, so a run can be non-interactive (fixture runs; later the retrospective, DD-5)? |
| **Interview question** | [`03/9`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | governing skill → Session Start Step 1; DD-5. |
| **Alternatives** | always ask |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-18"></a>
## DD-18 — Profiles change breadth only; no budget key in stage 1

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Do profiles work as follows — `quick`: ledger units coarsened to changed file × domain, candidate verification and record check merged into one fresh verifier; `standard`: units per check class, separate verifier and record check; `deep`: as standard plus a second independent reviewer per domain — with no `budget` key in stage 1? |
| **Interview question** | [`03/10`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Phase 0 ("breadth only, never the evidence bar"); Cloudflare `SKILL.md:107-117`; DD-7. |
| **Alternatives** | copy Cloudflare's budget; a single profile |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-19"></a>
## DD-19 — Gate failures are kept as consider records

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Is a candidate that names a reference but cannot show a concrete consequence kept as a `consider` record (no severity, not eligible for issues) instead of being dropped? |
| **Interview question** | [`03/11`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Gate for every domain. |
| **Alternatives** | drop it; record it as `rejected` |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-20"></a>
## DD-20 — One stdlib script validates and renders

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Is there one standard-library script, `skills/code/code-review/scripts/review_tool.py`, with subcommands `validate` (the three JSON files and their links), `render` (`review.md` from the JSON) and `issues` (one body file per selected finding), writing UTF-8 and exiting 0 / 1 / 2? |
| **Interview question** | [`03/12`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | [Phase 02](./phase-02-code-analysis/phase.md#code-analysis) → Coding Patterns & Style; store lesson `2026-11-18.audit_scorer_needs_utf8_and_fix_changes_hash`; Cloudflare `SKILL.md` anti-pattern 10. |
| **Alternatives** | port the Node validators; separate scripts per file |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-21"></a>
## DD-21 — Fixture format and scoring

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Is a fixture a folder `tests/code-review/fixtures/<domain>/<case>/` with `base/`, `head/`, an optional `blueprint/`, and `expected.json` (planted defects with domain, check class, path and line range, plus decoys that must not be flagged), prepared into a throwaway git repo by `tests/code-review/fixture_tool.py prepare`, and scored by `fixture_tool.py score` as found planted defects and false `confirmed` findings? |
| **Interview question** | [`03/13`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | DD-8; H-7; [HANDOFF.md](./files/HANDOFF.md) → Quality check. |
| **Alternatives** | hand-written expected reports; real repositories |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-22"></a>
## DD-22 — A CI job runs the code-review tests

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Is a workflow `.github/workflows/code-review.yml` added that runs the `tests/code-review` unit tests on pull requests touching `skills/code/code-review/**` or `tests/code-review/**`? |
| **Interview question** | [`03/14`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — Python `3.x`, standard library only, same shape as `guardrails.yml`. |
| **Basis** | `.github/workflows/guardrails.yml`; `.github/CODEOWNERS`; DD-8. |
| **Alternatives** | no CI; extend `guardrails.yml` |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-23"></a>
## DD-23 — Issues: confirmed records only, labels checked, body files

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Are issues offered only for `confirmed` records (preselected: critical, high and medium), titled `[<severity>] <title>`, with the labels `review-finding` and `severity:<level>` checked by `gh label list` and created with `gh label create` only after the user confirms, and bodies passed with `--body-file`, with no "issue type" wording? |
| **Interview question** | [`03/15`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | [Phase 02](./phase-02-code-analysis/phase.md#code-analysis) → C-1, C-2, C-3, C-6, O-b; `.github/SECURITY.md` scope. |
| **Alternatives** | keep Must/Should Fix buckets; skip labels |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-24"></a>
## DD-24 — The Architect sets the assessment

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Is the assessment (`approved`, `changes requested`, `rejected`, or `open`) asked of the person after the report is written, recorded in `run.json` and `review.md`, and never set by the AI? |
| **Interview question** | [`03/16`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Phase 6; [Phase 02](./phase-02-code-analysis/phase.md#code-analysis) → O-a. |
| **Alternatives** | the AI proposes and the person confirms |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-25"></a>
## DD-25 — PR summary comment, only on confirmation

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | When the scope is a PR, does the skill offer one summary comment, posted with `gh pr comment --body-file` only after the user confirms, and no inline comments in stage 1? |
| **Interview question** | [`03/17`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Phase 6. |
| **Alternatives** | inline review comments; no PR output |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-26"></a>
## DD-26 — Legacy reports are not read as prior runs

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Are old `<name>_review_<timestamp>.md` reports left in place and not read as prior runs (they have no ledger or records), with the first new run stating "no prior run"? |
| **Interview question** | [`03/18`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | Cloudflare `SKILL.md:92-105`; 03/3. |
| **Alternatives** | parse old reports |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-27"></a>
## DD-27 — Minimal fix of the retrospective's issue commands

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Does this bundle also apply the minimal fix to `sdd-retrospective` Step 6 — check and create labels only after confirmation, and pass bodies with `--body-file` — without moving it onto the engine? |
| **Interview question** | [`03/19`](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — only Step 6's command and label lines change. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Cleanup finding 1 ("`sdd-retrospective` has the same bug"); K-3; DD-1, DD-5. |
| **Alternatives** | leave the retrospective unchanged until stage 2 |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-28"></a>
## DD-28 — One fixture per domain: three planted defects, two decoys

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-01 11:40 UTC |
| **Question** | Does each of the four domains get one fixture with three planted defects (each a different check class) and two decoys (code that looks suspicious but is correct, which must not be confirmed)? |
| **Interview question** | [`04/1`](./phase-04-specification/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | DD-8, DD-21; [HANDOFF.md](./files/HANDOFF.md) → Quality check. |
| **Alternatives** | two fixtures per domain; planted defects only, no decoys |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-29"></a>
## DD-29 — Threshold: at least 2 of 3 planted defects, no false confirmed

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-01 11:40 UTC |
| **Question** | Does a domain pass its fixture when the review finds at least 2 of the 3 planted defects (verdict `confirmed` or `needs_validation`, same domain, same path, overlapping lines) and confirms no decoy and nothing else that is not planted? |
| **Interview question** | [`04/2`](./phase-04-specification/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — ≥ 2 of 3 found, 0 false `confirmed`. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Quality check ("A domain isn't done until it does well enough on its fixtures"); DD-8. |
| **Alternatives** | 3 of 3 found; a ratio over several fixtures |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-30"></a>
## DD-30 — Eval runs use the standard profile; mutant runs are reviewer-only

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-01 11:40 UTC |
| **Question** | Do the four eval runs use the `standard` profile (the default for a branch), and does each eval's mutant check run only the domain reviewer, with the mutated package, and count whether the target planted defect is still reported? |
| **Interview question** | [`04/3`](./phase-04-specification/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | DD-7, DD-18; governing skill → Tests ("Every Proof test is seen red twice"). |
| **Alternatives** | `quick` for evals; full review for mutants |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-31"></a>
## DD-31 — Planted defects never reach reviewers or verifiers

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-01 11:40 UTC |
| **Question** | During Phase 05 eval runs, does the orchestrating main session pass reviewers and verifiers only the prepared repository and the package paths — never `expected.json`, the fixture folder or this bundle — and record that the orchestrator itself knew the planted defects? |
| **Interview question** | [`04/4`](./phase-04-specification/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | DD-13, DD-21; Phase 03 → Open Items P04-2. |
| **Alternatives** | a second session runs the evals; no disclosure |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-32"></a>
## DD-32 — Docs that change: README, ARCHITECTURE, worker description

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-01 11:40 UTC |
| **Question** | Does the plan update the README code-skills row and the `reviews/` tree line, the ARCHITECTURE code-skills section and its store tree line, and the `speccen-worker` description — and nothing else in the docs? |
| **Interview question** | [`04/5`](./phase-04-specification/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | Phase 02 → K-9 (only README and ARCHITECTURE name code-review); DD-13; store lesson `2026-11-05.readme_restates_config_template`. |
| **Alternatives** | also rewrite the README feature overview |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-33"></a>
## DD-33 — Skill-text checks are proof-1 unit tests

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-01 11:40 UTC |
| **Question** | Are the requirements that live in skill text (setup, verification independence, issues, assessment, cleanup, retrospective, worker, CI, docs) proven by `unittest` text checks in `tests/code-review/test_skill_text.py`, class `proof-1`, each asserting the rule's required wording at its named place? |
| **Interview question** | [`04/6`](./phase-04-specification/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | governing skill → Tests; store lessons `2026-11-11.text_checks_read_their_place`, `2026-11-16.run_error_checks_on_planned_text`; DD-12. |
| **Alternatives** | a bundle-local check script (not durable; markers would sit under `.speccen/`, which the register does not scan) |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-34"></a>
## DD-34 — The schema is RECORDS.md, enforced by the validator

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-01 11:40 UTC |
| **Question** | Is the schema the field tables in `references/RECORDS.md` (types, enums, which fields each verdict must and must not have), enforced by `review_tool.py validate`, without a separate JSON Schema file? |
| **Interview question** | [`04/7`](./phase-04-specification/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | DD-10, DD-20; [HANDOFF.md](./files/HANDOFF.md) → Phase 4 ("a schema and validators"). |
| **Alternatives** | JSON Schema files plus a consistency test; JSON Schema only |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-35"></a>
## DD-35 — Implementation Plan and Test Plan approved

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-01 11:55 UTC |
| **Question** | Approve the Implementation Plan (7 phases) and the Test Plan (T-1 – T-30, all `proof-1`) as the go for Phase 05? |
| **Interview question** | — (gate decision; [gate check](./phase-04-specification/summary.md#delegate-gate-check)) |
| **Decision** | Decided under delegation (autonomous): approved. No test is waived. |
| **Basis** | DD-1 – DD-34; Phase 03 Definition of Ready; the traceability check in the Phase 04 gate check. |
| **Alternatives** | another Phase 04 iteration |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-36"></a>
## DD-36 — Untrack `__pycache__` and ignore it

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-01 11:20 UTC |
| **Question** | Commit 456da1c included four `tests/code-review/__pycache__/*.pyc` files. Remove them from the index and add `__pycache__/` and `*.pyc` to `.gitignore`, although `.gitignore` is not in the plan? |
| **Interview question** | — (implementation detail; [Deviation 1](./phase-05-implementation/phase.md#deviations)) |
| **Decision** | Decided under delegation (autonomous): yes, in commit 2444292. |
| **Basis** | Implementation constraints "minimal impact" and "no generated files"; build output is never source. |
| **Alternatives** | keep the files tracked; delete them only |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-37"></a>
## DD-37 — Strengthen the T-18 text check after its mutant survived

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-01 11:25 UTC |
| **Question** | The T-18 mutant (the assessment asked before `review.md` exists) survived the first check. Tighten the check to read only `OUTPUT.md` → `## The assessment` and require "after … `review.md` exists … ask"? |
| **Interview question** | — (Step 4.3: a surviving mutant is fixed before the accept gate; [Deviation 2](./phase-05-implementation/phase.md#deviations)) |
| **Decision** | Decided under delegation (autonomous): yes, in commit 2444292. Green on the real text, red on the mutant and on a heading move. |
| **Basis** | Governing skill → Tests ("every Proof test is seen red twice"); Phase 04 plan Step 4.3. |
| **Alternatives** | waive the mutant for T-18 |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-38"></a>
## DD-38 — The reliability fixture carried unplanted defects: fix it and run the eval again

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-01 11:45 UTC |
| **Question** | The first T-22 run found all 3 planted defects, but its coverage critic and gap review also surfaced a true defect that is not planted: `transfer` closed its connection only on the success path (confirmed, medium), and it ignored an UPDATE that matched no account (needs_validation). `score` counts the first as a false confirmed, so the threshold is not met. Fix the fixture so that `transfer` closes on every path and raises on an unknown account, keep the planted autocommit partial write (R-1, lines move to 20-27), and run the whole reliability eval again? |
| **Interview question** | — (implementation detail; [Deviation 3](./phase-05-implementation/phase.md#deviations)) |
| **Decision** | Decided under delegation (autonomous): yes, in commit eeb7681. The first run's score is kept as evidence. |
| **Basis** | DD-29 (a false confirmed is a skill error only when the fixture has no other defect); the same rule already made the testing fixture add `test_unknown_coupon_raises` during Phase 05; RA-2 (the orchestrator knows the planted defects — the fix removes an extra defect and gives the reviewers no hint). |
| **Alternatives** | list the leak as a planted defect after the fact (moves the goal posts); accept the "not met" score |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-39"></a>
## DD-39 — Recon makes module-level changes a unit

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-01 11:47 UTC |
| **Question** | In three of four evals, the coverage critic found changed module-level code (imports, constants such as `SORT_COLUMNS` and `INVOICE_DIR`) that no unit covered, because `RECON.md` split files only by symbol. Add to `RECON.md` that changed lines outside every symbol are one more unit with `symbol` null? |
| **Interview question** | — (implementation detail; [Deviation 4](./phase-05-implementation/phase.md#deviations)) |
| **Decision** | Decided under delegation (autonomous): yes, one sentence in `references/RECON.md` §2, commit eeb7681. No test changes; the critic remains the backstop. |
| **Basis** | R-2 (the coverage ledger: every changed unit is in it); the eval evidence in the Phase 05 test runs. |
| **Alternatives** | leave it to the coverage critic |
| **Materiality** | not material |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |

<a id="dd-40"></a>
## DD-40 — Fix attempt for the surviving eval mutants: a family mutant, run once

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-01 11:52 UTC |
| **Question** | The plan 7.2 mutant (remove the target planted defect's class row, reviewer only) survived in all four evals: each reviewer re-routed the defect to a neighbouring class (`security.wildcard`, `plan-conformance.scenario-divergence`, `testing.mirrors-implementation`, `reliability.degradation-missing`). As the one fix attempt, run a family mutant — the target class plus the class it was re-routed to — once, with the rule fixed before the run, and record survivors as survivors? |
| **Interview question** | — (Step 4.3 fix attempt; [Deviation 5](./phase-05-implementation/phase.md#deviations)) |
| **Decision** | Decided under delegation (autonomous): yes. Result: T-21 and T-22 killed; T-19 (re-routed to `security.access-control`) and T-20 (re-routed to `plan-conformance.unrecorded-deviation`) survived. No further redesign: it would change what DD-30 decides, so the remainder is a stop ([O-1](./phase-05-implementation/phase.md#open-items)). |
| **Basis** | DD-30 and the Phase 04 risk "the mutant per eval shows that the class drives the finding"; plan Step 4.3 ("a surviving mutant is fixed before the accept gate"). |
| **Alternatives** | stop at once after the single-row mutants; keep removing classes until killed (goal-seeking) |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | ADOPTED — the Architect, review round 2026-12-01: "accept" |
