---
type: Specification
phase: "04 — Specification"
status: COMPLETE
description: Reduced Markdown projection of specification.html
---

# code-review with verified, domain-based findings

[Index](../../bundles/2026-12-01.code_review_rigor/index.md) · [State](../../bundles/2026-12-01.code_review_rigor/STATE.md) · [Log](../../bundles/2026-12-01.code_review_rigor/log.md) · [HTML](./specification.html) · [Reference](./reference.html) (what was actually built)

---

> Reduced view. [specification.html](./specification.html) is the full, authoritative specification.

Intent specification. The `code-review` skill becomes a static review engine. The person selects the domains. Each finding names the reference it breaks and the concrete consequence. A fresh verifier checks each finding. The skill records the findings in validated JSON and derives the report from them.

- Kind: feature
- Mode: autonomous
- Base: `a06c19f`
- Requirements: 18
- Tests: 30 (proof-1)
- Domains in stage 1: 4
- Delegated decisions: 34

## What the change builds

- Setup takes the name, the scope, the domains and the profile. It asks only for what the arguments do not give.
- Recon maps the changed units, the blueprint and the prior run, and writes the coverage ledger.
- One isolated reviewer per domain returns candidates. A coverage critic looks for gaps.
- A fresh verifier gives each candidate a verdict: confirmed, needs_validation, rejected or consider.
- The validator checks the records. The renderer writes review.md from them.
- The person sets the assessment. Issues and a PR comment go to GitHub only after a confirmation.
- Stage 1 builds four domains: Security, Plan conformance, Testing and Reliability. The other domains come in later stages.

## Where the skill lives (L1)

The person starts the review. The skill reads the repository and the blueprint. It never runs project code.

<svg viewBox="0 0 760 250" width="100%" role="img" aria-label="Context: the person starts a review of a change in a repository; the skill reads the repository and the blueprint, runs reviewer and verifier subagents, writes a run folder, and posts to GitHub only after a confirmation."><defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#8a877d"/></marker><marker id="ahn" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#3f8a4a"/></marker></defs><rect class="box" x="20" y="20" width="170" height="56" rx="6"/><text x="105.0" y="44.0" text-anchor="middle">Person</text><text class="small" x="105.0" y="61.0" text-anchor="middle">Architect or developer</text><rect class="boxchg" x="290" y="20" width="190" height="56" rx="6"/><text x="385.0" y="44.0" text-anchor="middle">/speccen:code-review</text><text class="small" x="385.0" y="61.0" text-anchor="middle">the engine</text><rect class="box" x="570" y="20" width="170" height="56" rx="6"/><text x="655.0" y="44.0" text-anchor="middle">Repository</text><text class="small" x="655.0" y="61.0" text-anchor="middle">diff base..head (read)</text><rect class="box" x="20" y="170" width="170" height="56" rx="6"/><text x="105.0" y="194.0" text-anchor="middle">Blueprint</text><text class="small" x="105.0" y="211.0" text-anchor="middle">bundle / feature / ANALYSIS</text><rect class="boxnew" x="290" y="170" width="190" height="56" rx="6"/><text x="385.0" y="194.0" text-anchor="middle">speccen-worker units</text><text class="small" x="385.0" y="211.0" text-anchor="middle">reviewers, verifiers</text><rect class="boxnew" x="570" y="170" width="170" height="56" rx="6"/><text x="655.0" y="194.0" text-anchor="middle">.speccen/reviews/&lt;id&gt;/</text><text class="small" x="655.0" y="211.0" text-anchor="middle">run-&lt;UTC&gt;/ records</text><path class="arrow" d="M190,48 L288,48"/><path class="arrow" d="M480,48 L568,48"/><path class="arrow" d="M190,198 L288,76"/><path class="arrownew" d="M385,76 L385,168"/><path class="arrownew" d="M480,66 L600,168"/><text class="small" x="560" y="112" text-anchor="start">GitHub: only after a confirm</text></svg>

## The parts that change (L2)

The skill folder gets new references, domain packages and a script. Tests and fixtures stay outside the skill folder, because a skill folder ships to every user.

<svg viewBox="0 0 760 330" width="100%" role="img" aria-label="Parts: the rewritten SKILL.md links four new reference files, four new domain packages and the new review_tool.py; tests and fixtures sit outside the skill folder; the retrospective, the worker, the docs and CI change."><defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#8a877d"/></marker><marker id="ahn" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#3f8a4a"/></marker></defs><text x="20" y="18" class="small">skills/code/code-review/ (ships to users)</text><rect class="boxchg" x="20" y="28" width="220" height="50" rx="6"/><text x="130.0" y="49.0" text-anchor="middle">SKILL.md</text><text class="small" x="130.0" y="66.0" text-anchor="middle">rewritten: the engine</text><rect class="boxnew" x="270" y="28" width="220" height="50" rx="6"/><text x="380.0" y="49.0" text-anchor="middle">references/*.md</text><text class="small" x="380.0" y="66.0" text-anchor="middle">4 procedure files</text><rect class="boxnew" x="520" y="28" width="220" height="50" rx="6"/><text x="630.0" y="49.0" text-anchor="middle">scripts/review_tool.py</text><text class="small" x="630.0" y="66.0" text-anchor="middle">validate · render · issues</text><rect class="boxnew" x="20" y="100" width="160" height="50" rx="6"/><text x="100.0" y="121.0" text-anchor="middle">domains/security</text><text class="small" x="100.0" y="138.0" text-anchor="middle">11 Cloudflare copies</text><rect class="boxnew" x="200" y="100" width="170" height="50" rx="6"/><text x="285.0" y="121.0" text-anchor="middle">domains/plan-</text><text class="small" x="285.0" y="138.0" text-anchor="middle">conformance + BLUEPRINTS</text><rect class="boxnew" x="390" y="100" width="160" height="50" rx="6"/><text x="470.0" y="121.0" text-anchor="middle">domains/testing</text><text class="small" x="470.0" y="138.0" text-anchor="middle">DOMAIN + CLASSES</text><rect class="boxnew" x="570" y="100" width="170" height="50" rx="6"/><text x="655.0" y="121.0" text-anchor="middle">domains/reliability</text><text class="small" x="655.0" y="138.0" text-anchor="middle">DOMAIN + CLASSES</text><path class="arrownew" d="M240,53 L268,53"/><path class="arrownew" d="M490,53 L518,53"/><path class="arrownew" d="M130,78 L100,98"/><text x="20" y="190" class="small">outside the skill folder</text><rect class="boxnew" x="20" y="200" width="230" height="50" rx="6"/><text x="135.0" y="221.0" text-anchor="middle">tests/code-review/</text><text class="small" x="135.0" y="238.0" text-anchor="middle">unittest + fixture_tool + 4 fixtures</text><rect class="boxnew" x="270" y="200" width="220" height="50" rx="6"/><text x="380.0" y="221.0" text-anchor="middle">.github/workflows/</text><text class="small" x="380.0" y="238.0" text-anchor="middle">code-review.yml</text><rect class="boxchg" x="520" y="200" width="220" height="50" rx="6"/><text x="630.0" y="221.0" text-anchor="middle">agents/speccen-worker.md</text><text class="small" x="630.0" y="238.0" text-anchor="middle">names the review units</text><rect class="boxchg" x="20" y="268" width="230" height="50" rx="6"/><text x="135.0" y="289.0" text-anchor="middle">sdd-retrospective</text><text class="small" x="135.0" y="306.0" text-anchor="middle">Step 6 commands only</text><rect class="boxchg" x="270" y="268" width="220" height="50" rx="6"/><text x="380.0" y="289.0" text-anchor="middle">README · ARCHITECTURE</text><text class="small" x="380.0" y="306.0" text-anchor="middle">code-skills text</text><rect class="box" x="520" y="268" width="220" height="50" rx="6"/><text x="630.0" y="289.0" text-anchor="middle">other skills</text><text class="small" x="630.0" y="306.0" text-anchor="middle">unchanged</text></svg>

## The gate for every finding

A finding must name the reference it breaks, the place in the code, the concrete consequence and the evidence. Without a consequence, the candidate is a consider note. When the decisive fact is outside the source, the candidate is needs_validation, with no severity.

<svg viewBox="0 0 760 210" width="100%" role="img" aria-label="Argument: a candidate becomes a finding only when it names both the reference it breaks and a concrete consequence; without a consequence it is a consider note; when the decisive fact is outside the source it is needs_validation without a severity."><defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#8a877d"/></marker><marker id="ahn" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#3f8a4a"/></marker></defs><rect class="box" x="20" y="75" width="150" height="56" rx="6"/><text x="95.0" y="99.0" text-anchor="middle">Candidate</text><text class="small" x="95.0" y="116.0" text-anchor="middle">from a reviewer</text><rect class="box" x="230" y="75" width="170" height="56" rx="6"/><text x="315.0" y="99.0" text-anchor="middle">Reference broken?</text><text class="small" x="315.0" y="116.0" text-anchor="middle">plan · rule · boundary</text><rect class="boxnew" x="470" y="10" width="270" height="50" rx="6"/><text x="605.0" y="31.0" text-anchor="middle">confirmed</text><text class="small" x="605.0" y="48.0" text-anchor="middle">reference + consequence + evidence</text><rect class="boxchg" x="470" y="80" width="270" height="50" rx="6"/><text x="605.0" y="101.0" text-anchor="middle">needs_validation</text><text class="small" x="605.0" y="118.0" text-anchor="middle">fact outside the source; no severity</text><rect class="box" x="470" y="150" width="270" height="50" rx="6"/><text x="605.0" y="171.0" text-anchor="middle">consider</text><text class="small" x="605.0" y="188.0" text-anchor="middle">reference, but no consequence</text><path class="arrow" d="M170,103 L228,103"/><path class="arrownew" d="M400,92 L468,40"/><path class="arrow" d="M400,103 L468,105"/><path class="arrow" d="M400,116 L468,170"/><text class="small" x="230" y="160">no reference → rejected</text></svg>

## Decisions

The bundle has no ADRs. The delegate took these decisions under delegation. A `DELEGATED` decision is not reviewed yet.

| Decision | Title | Materiality | Status |
|---|---|---|---|
| [DD-1](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-1) | Bundle scope is stage 1 only | MATERIAL — unconfirmed | DELEGATED |
| [DD-2](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-2) | Static review only | not material | DELEGATED |
| [DD-3](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-3) | Rigor applies to every domain | not material | DELEGATED |
| [DD-4](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-4) | Domains are selected at setup | not material | DELEGATED |
| [DD-5](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-5) | Engine reusable by the retrospective; the move is stage 2 | MATERIAL — unconfirmed | DELEGATED |
| [DD-6](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-6) | Security package copies Cloudflare's files, pinned | MATERIAL — unconfirmed | DELEGATED |
| [DD-7](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-7) | Default profile by scope | not material | DELEGATED |
| [DD-8](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-8) | Fixtures are part of stage 1 | MATERIAL — unconfirmed | DELEGATED |
| [DD-9](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-9) | Security package: verbatim copy plus an engine adapter rule | not material | DELEGATED |
| [DD-10](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-10) | Record model: run.json, coverage-ledger.json, findings.json | MATERIAL — unconfirmed | DELEGATED |
| [DD-11](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-11) | Run layout: one folder per run under the review id | not material | DELEGATED |
| [DD-12](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-12) | Tests and fixtures live in tests/code-review/, run with unittest | not material | DELEGATED |
| [DD-13](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-13) | Reviewer and verifier units run on speccen-worker; inline fallback | not material | DELEGATED |
| [DD-14](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-14) | Domain packages are our own, seeded from the rubrics | not material | DELEGATED |
| [DD-15](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-15) | Remove .claude/review-config.json with no replacement | not material | DELEGATED |
| [DD-16](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-16) | Stage 1 drops the unverified Conventions and Code-quality checklist | MATERIAL — unconfirmed | DELEGATED |
| [DD-17](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-17) | Setup accepts arguments and skips answered questions | not material | DELEGATED |
| [DD-18](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-18) | Profiles change breadth only; no budget key in stage 1 | not material | DELEGATED |
| [DD-19](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-19) | Gate failures are kept as consider records | not material | DELEGATED |
| [DD-20](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-20) | One stdlib script validates and renders | not material | DELEGATED |
| [DD-21](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-21) | Fixture format and scoring | not material | DELEGATED |
| [DD-22](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-22) | A CI job runs the code-review tests | MATERIAL — unconfirmed | DELEGATED |
| [DD-23](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-23) | Issues: confirmed records only, labels checked, body files | not material | DELEGATED |
| [DD-24](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-24) | The Architect sets the assessment | not material | DELEGATED |
| [DD-25](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-25) | PR summary comment, only on confirmation | not material | DELEGATED |
| [DD-26](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-26) | Legacy reports are not read as prior runs | not material | DELEGATED |
| [DD-27](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-27) | Minimal fix of the retrospective's issue commands | not material | DELEGATED |
| [DD-28](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-28) | One fixture per domain: three planted defects, two decoys | not material | DELEGATED |
| [DD-29](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-29) | Threshold: at least 2 of 3 planted defects, no false confirmed | MATERIAL — unconfirmed | DELEGATED |
| [DD-30](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-30) | Eval runs use the standard profile; mutant runs are reviewer-only | not material | DELEGATED |
| [DD-31](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-31) | Planted defects never reach reviewers or verifiers | not material | DELEGATED |
| [DD-32](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-32) | Docs that change: README, ARCHITECTURE, worker description | not material | DELEGATED |
| [DD-33](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-33) | Skill-text checks are proof-1 unit tests | not material | DELEGATED |
| [DD-34](../../bundles/2026-12-01.code_review_rigor/delegated-decisions.md#dd-34) | The schema is RECORDS.md, enforced by the validator | not material | DELEGATED |

### Rejected alternatives

| Alternative | Why not |
|---|---|
| Add checklist items per domain | The Architect set Cloudflare's level as the target, for every domain. |
| Hand off Security to Cloudflare's skill | One gate and one verdict model must apply to every domain. |
| Copy Cloudflare's Node validators | The project uses standard-library Python scripts. |
| Keep the old checklist for Conventions and Code quality | Unverified findings would sit beside verified ones. |

## How it is built

Seven plan phases. The full plan is in [phase.md](../../bundles/2026-12-01.code_review_rigor/phase-04-specification/phase.md#implementation-plan).

| Phase | Builds | Why |
|---|---|---|
| 1 | Seams and failing tests | Proof tests must run and fail on an assertion before the behaviour exists. |
| 2 | The record contract and review_tool.py | The JSON records are the contract that every later part writes to. |
| 3 | Fixture tool and fixtures | The fixtures measure each domain; their planted defects come from each domain's gate. |
| 4 | Domain packages | Each package gives its reviewer the gate, the classes and the severity anchors. |
| 5 | The engine in SKILL.md and its references | The skill text ties setup, recon, review, verification, records and output together. |
| 6 | Retrospective, docs and CI | These parts restate or depend on code-review and change with it. |
| 7 | Validation | Proof tests count only when seen red twice; the fixture evals are the acceptance bar. |

## Requirements & acceptance scenarios

### Requirement R-1: Setup and the run folder

The skill SHALL take the name, scope, domains and profile from the arguments, ask for the missing fields in one `AskUserQuestion` call, and write each run to `.speccen/reviews/<id>/run-<YYYYMMDDTHHMMSSZ>/`.

#### Scenario: A run with all fields in the arguments

- WHEN the person gives name, scope, domains and profile
- THEN the skill asks no setup question and writes `run.json` in a new `run-<UTC>` folder

#### Scenario: A run id that does not match its folder

- WHEN `run.json` holds a `run_id` that differs from the folder name
- THEN `review_tool.py validate` exits 1 and names `run_id`

Source: DD-4, DD-11, DD-17 · Tests: T-1, T-2

### Requirement R-2: The coverage ledger

Recon SHALL write `coverage-ledger.json` with one unit for each changed unit, selected domain and check class (in `quick`: each changed file and domain), and SHALL give every unit it does not review a reason from a source fact.

#### Scenario: An excluded unit without a reason

- WHEN a unit has status `not_applicable` and no `reason`
- THEN `validate` exits 1 for that unit

#### Scenario: An unknown check class

- WHEN a unit names a `check_class` that its domain's `CLASSES.md` does not list
- THEN `validate` exits 1

#### Scenario: Quick coarsening

- WHEN the profile is `quick` and a unit has `check_class: "*"`
- THEN `validate` accepts the unit; with `standard` it rejects the unit

Source: DD-10, DD-18 · Tests: T-3, T-4, T-30

### Requirement R-3: The verdict contract

Every record SHALL have one verdict — `confirmed`, `needs_validation`, `rejected` or `consider` — and SHALL have the fields that verdict requires and none that it forbids; only `confirmed` has a severity.

#### Scenario: Severity on an unconfirmed record

- WHEN a `needs_validation` record has a `severity`
- THEN `validate` exits 1 and names the fingerprint

#### Scenario: A complete valid run

- WHEN a run has one record of each verdict and a consistent ledger
- THEN `validate` exits 0

Source: DD-10, DD-19; Cloudflare `SKILL.md` §Separate priority from certainty · Tests: T-5, T-6

### Requirement R-4: Record integrity

`review_tool.py validate` SHALL reject duplicate fingerprints, records without a ledger unit, `candidate` units without a record and a complete run with planned units (exit 1), and SHALL exit 2 when it cannot read its input.

#### Scenario: A candidate without a record

- WHEN a ledger unit has status `candidate` and no record names it
- THEN `validate` exits 1

#### Scenario: Unreadable input

- WHEN `findings.json` is missing or is not JSON
- THEN `validate` exits 2

Source: DD-20 · Tests: T-7, T-8

### Requirement R-5: The derived report

`review_tool.py render` SHALL write `review.md` from the JSON files alone, with a coverage statement and every record under its verdict, and two renders of the same run SHALL be identical.

#### Scenario: The coverage statement

- WHEN a run selects two domains and excludes some units
- THEN `review.md` names the domains, the unit counts, each exclusion reason, the domains not available in this version, the isolation and the prior run

#### Scenario: Same input, same output

- WHEN the person renders the same run twice
- THEN the two files are byte-identical

Source: DD-10, DD-16, DD-20 · Tests: T-9

### Requirement R-6: Independent verification

A candidate SHALL get its verdict from a verifier that is not its reviewer; without subagents the verifier step SHALL re-open the code and the run SHALL record `isolation: none`.

#### Scenario: Reviewer verifies its own candidate

- WHEN a record has the same `verifier` and `reviewer`
- THEN `validate` exits 1

#### Scenario: No subagent support

- WHEN the host cannot run subagents
- THEN the skill runs the domains in turn, the verifier re-opens the code, and `run.json` holds `isolation: none`

Source: DD-13; Cloudflare `VALIDATION-AND-REPORTING.md` Phase 3 and 5 · Tests: T-10, T-11

### Requirement R-7: One package per domain

Each of the four domains SHALL have a `DOMAIN.md` with the sections When it applies, Gate, Severity anchors, Needs validation, Smallest fix and Anti-patterns, and a `CLASSES.md` with stable class ids.

#### Scenario: Package structure

- WHEN a reader opens `references/domains/<domain>/`
- THEN `DOMAIN.md` has the six sections and `CLASSES.md` lists at least six unique ids `<domain>.<slug>`

Source: DD-3, DD-9, DD-14 · Tests: T-12

### Requirement R-8: Faithful Security copy

The Security package SHALL hold the eleven Cloudflare files unchanged from commit `c1c8a8c`, the MIT licence text and a provenance file with the upstream blob hashes.

#### Scenario: A changed copy

- WHEN one copied file differs from its upstream blob
- THEN the hash check fails and names the file

Source: DD-6, DD-9 · Tests: T-13

### Requirement R-9: Re-runs build on the prior run

When a prior run exists, every prior `confirmed` or `needs_validation` record SHALL be carried with status `open` or `regressed`, or listed as resolved.

#### Scenario: A dropped prior finding

- WHEN a prior `confirmed` fingerprint is neither carried nor resolved
- THEN `validate` exits 1 and names the fingerprint

#### Scenario: A complete re-run

- WHEN one prior record is carried and one is resolved
- THEN `validate` exits 0

Source: DD-11, DD-26; Cloudflare `SKILL.md` §Coverage and prior runs · Tests: T-14, T-15

### Requirement R-10: Safe GitHub output

The skill SHALL offer issues only for `confirmed` records, SHALL check and create labels only after the person confirms, and SHALL pass every issue or comment body as a file.

#### Scenario: Body text with shell characters

- WHEN a confirmed record holds backticks, `$` and quotes
- THEN `review_tool.py issues` writes them to the body file unchanged

#### Scenario: A record that is not confirmed

- WHEN the person selects a `needs_validation` record
- THEN `issues` exits 1 and writes nothing

Source: DD-23, DD-25; Phase 02 C-1, C-2, C-3, C-6, O-b · Tests: T-16, T-17

### Requirement R-11: The person sets the assessment

The skill SHALL ask the person for the assessment after `review.md` exists and SHALL never set the assessment itself.

#### Scenario: Report written

- WHEN `review.md` exists and the assessment is `open`
- THEN the skill asks for `approved`, `changes requested`, `rejected` or `open`, and records the answer

Source: DD-24; Phase 02 O-a · Tests: T-18, T-9

### Requirement R-12: Each domain meets its fixture bar

Each of the four domains SHALL find at least 2 of the 3 planted defects in its fixture and SHALL confirm no decoy and no other defect that was not planted.

#### Scenario: Fixture eval

- WHEN the review runs on the prepared fixture with only that domain and the `standard` profile
- THEN `fixture_tool.py score` exits 0

Source: DD-8, DD-28, DD-29 · Tests: T-19, T-20, T-21, T-22

### Requirement R-13: The cleanup findings are gone

The new `code-review` text SHALL contain none of the twelve cleanup defects and SHALL read conventions from `CLAUDE.md`, `AGENTS.md`, `.claude/` and `.github/`.

#### Scenario: Stale text

- WHEN a reader searches the skill and its references
- THEN none of the stale phrases is present, and `/speccen:code-review` is the invocation

Source: Phase 01 scope; Phase 02 C-1 – C-12 · Tests: T-23

### Requirement R-14: Retrospective issue commands

`sdd-retrospective` Step 6 SHALL check labels, create missing labels only after the confirmation and pass bodies with `--body-file`.

#### Scenario: Step 6 text

- WHEN a reader opens Step 6
- THEN it names `gh label list`, label creation after the confirmation and `--body-file`, and has no inline `--body`

Source: DD-27 · Tests: T-24

### Requirement R-15: The fixture tool

`fixture_tool.py prepare` SHALL build a two-commit repository from a fixture without its expectations, and `score` SHALL count found, missed and falsely confirmed defects against the fixture's bar.

#### Scenario: Prepare

- WHEN the tool prepares a fixture
- THEN the repository has a base and a head commit and no `expected.json`

#### Scenario: Score

- WHEN a findings file confirms a decoy
- THEN `score` reports one false confirmed and exits 1

Source: DD-21 · Tests: T-25, T-26

### Requirement R-16: The worker runs code-review units

The `speccen-worker` description SHALL name the code-review domain review, coverage critic, candidate verification and record check, and SHALL keep its Never list.

#### Scenario: Worker text

- WHEN a host reads the agent file
- THEN the description names the four units

Source: DD-13; standing ADR `2026-11-05.code_search_agent` · Tests: T-27

### Requirement R-17: CI runs the tests

A workflow SHALL run the `tests/code-review` unit tests on pull requests that change `skills/code/code-review/` or `tests/code-review/`.

#### Scenario: Pull request

- WHEN a pull request changes `review_tool.py`
- THEN the workflow runs `python -I -m unittest discover -s tests/code-review`

Source: DD-22 · Tests: T-28

### Requirement R-18: The docs match

The README and ARCHITECTURE descriptions of `code-review` SHALL describe the domain review with verified, structured findings and its run folder, and SHALL not mention `ANALYSIS` documents or a Markdown-only output.

#### Scenario: Docs

- WHEN a reader opens the code-skills sections
- THEN they name the run folder and `findings.json`

Source: DD-32; store lesson `2026-11-05.readme_restates_config_template` · Tests: T-29

## Tests

Every requirement has a proof-1 test. Twenty-six tests are unit tests in tests/code-review/. Four tests are agent evals on the fixtures. Each test fails before the behaviour exists, and fails again against a mutant after the implementation. The full table is in [phase.md](../../bundles/2026-12-01.code_review_rigor/phase-04-specification/phase.md#test-plan).

## Not covered

- Review quality on real repositories beyond the four fixtures.
- The fallback without subagents.
- The Copilot CLI host.
- The deep profile.
- The real gh calls: label creation, issue creation and the PR comment.
- Security companion selection beyond the fixture's boundary.
