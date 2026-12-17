---
type: Specification
phase: "04 — Specification"
status: COMPLETE
description: Intent specification — code-review gains a Conventions domain and a Resolution domain that replaces Plan conformance, with concurrent review units
---

# code-review conventions and resolution domains — Specification

[Index](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/index.md) · [State](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/STATE.md) · [Log](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/log.md) · [HTML](./specification.html) · [Reference](./reference.html) (what was actually built)

> Reduced view. `specification.html` is the full, authoritative specification; the diagrams are only there.

- Kind: feature · Mode: autonomous · Bundle test level: light · 12 requirements · 18 planned tests · 7 binding ADRs, all PENDING

## What is being built

The speccen `code-review` skill gets answers to two more questions about a change. First: does the change follow the project's coding style, standards and patterns? A new Conventions domain answers it. Second: does the change resolve its request — the feature request, the reported issue, or the refactoring goal? The Plan conformance domain becomes a Resolution domain that answers it. Resolution also reads the PR description and the linked issues. The review units of each step run at the same time, so the review takes less time. Source: [Phase 01](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/phase-01-feature-analysis/phase.md#feature-description).

## What already exists

The skill is an engine with one package per domain: Security, Plan conformance, Testing and Reliability. A domain is valid when its `CLASSES.md` exists. The skill text does not say that units run at the same time. Intent comes only from a speccen blueprint or a file the person names. The records reject unknown fields, and the report has no place for intent items. The general gate turns a finding without a concrete consequence into a `consider` note. Baseline: 40 tests pass. Source: [Phase 02](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/phase-02-code-analysis/phase.md#outcome).

## Why the units run at the same time

One after another, the time is the sum of all units. At the same time, each step costs about its slowest unit. Two more domains then add almost no time.

## Decisions and constraints

Every decision below was taken under delegation (autonomous). Each one is **DELEGATED** and unreviewed. Its ADR is a binding placeholder: **PENDING** until the Architect decides it in the review round.

| ADR (PENDING, binding) | Proposed decision | Not taken |
|---|---|---|
| [`2026-12-17.resolution_domain_replaces_plan_conformance`](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/adrs/2026-12-17.resolution_domain_replaces_plan_conformance.md#decision) | One domain, id `resolution`; class slugs kept; old fingerprints map across; Testing alone judges test strength | Two domains side by side; keep the id `plan-conformance` |
| [`2026-12-17.resolution_json_record`](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/adrs/2026-12-17.resolution_json_record.md#decision) | A fourth run file `resolution.json`, validated (V-40 – V-47) and rendered | A key in `findings.json`; fields in `run.json` |
| [`2026-12-17.recon_reads_issue_and_pr_text`](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/adrs/2026-12-17.recon_reads_issue_and_pr_text.md#decision) | Read-only `gh` reads of PR and issue text, in a fixed order, as data | Only local files the person names |
| [`2026-12-17.convention_rule_sources`](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/adrs/2026-12-17.convention_rule_sources.md#decision) | Written rules and cited patterns; linters read, never run; CI-enforced rules left out | Written rules only; report every linter breach |
| [`2026-12-17.conventions_gate`](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/adrs/2026-12-17.conventions_gate.md#decision) | Quoted rule plus breach; consequence = the cost the rule prevents; no `critical` | Relax Rule 3 for one domain |
| [`2026-12-17.inferred_rule_record`](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/adrs/2026-12-17.inferred_rule_record.md#decision) | Two cited siblings; `reference.kind: pattern`; V-28 caps it at `low` | One example; an unchecked instruction |
| [`2026-12-17.review_units_run_concurrently`](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/adrs/2026-12-17.review_units_run_concurrently.md#decision) | Each step launches its units at the same time; steps stay in order | Concurrency in Step 3 only |

Two decisions change a contract and are marked **MATERIAL — unconfirmed**: the new domain id (DD-6) and the new record file (DD-7). Source: [Phase 03](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/phase-03-compliance-review/phase.md#adrs), [delegated decisions](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/delegated-decisions.md).

## How it will be built

Seven phases: (1) write the failing tests; (2) rename Plan conformance to Resolution and map old fingerprints; (3) widen Resolution — intent sources, per-kind classes, `resolution.json`; (4) add the Conventions domain and rule V-28; (5) the engine text — setup, concurrency, the data rule; (6) two new fixtures and three evals; (7) README and ARCHITECTURE. Source: [Implementation Plan](../../bundles/2026-12-17.code_review_conventions_and_resolution_domains/phase-04-specification/phase.md#implementation-plan).

## Requirements & acceptance scenarios

### Requirement R-1: A Conventions domain package

The skill SHALL have a `conventions` domain package with a `DOMAIN.md` that holds the six sections and a `CLASSES.md` that lists at least six unique `conventions.<slug>` ids.

#### Scenario: Package structure

- WHEN a reader opens `references/domains/conventions/`
- THEN `DOMAIN.md` has When it applies, Gate, Severity anchors, Needs validation, Smallest fix and Anti-patterns, and `CLASSES.md` lists eight unique ids

### Requirement R-2: The Conventions gate, rule sources and the inferred-rule cap

A Conventions finding SHALL quote a written rule, or an inferred rule with at least two cited sibling files, and SHALL fill the consequence with the cost the rule prevents. A rule a CI workflow already enforces SHALL NOT be reviewed. A `confirmed` record with `reference.kind` `pattern` SHALL NOT have a severity above `low`.

#### Scenario: An inferred rule above low

- WHEN a `confirmed` record has `reference.kind` `pattern` and severity `medium`
- THEN `validate` exits 1 with a V-28 line that names the fingerprint

#### Scenario: An inferred rule at low

- WHEN the same record has severity `low`
- THEN `validate` exits 0

#### Scenario: A CI-enforced rule

- WHEN a CI workflow runs the line-length check on the changed paths
- THEN the Conventions units for that rule are `not_applicable`, with the workflow and step as the reason

### Requirement R-3: Resolution replaces Plan conformance

The `plan-conformance` package SHALL become the `resolution` package. It SHALL keep the six class slugs under the `resolution.` prefix, add six classes for fixes, refactorings and unaddressed items, describe its checks per kind (feature, fix, refactoring), and keep the behaviour Plan conformance had.

#### Scenario: The rename

- WHEN a reader lists `references/domains/`
- THEN `resolution/` exists with `DOMAIN.md`, `CLASSES.md` and `INTENT.md`, and `plan-conformance/` does not

#### Scenario: Behaviour kept

- WHEN the review runs Resolution alone on the `order-intake` fixture
- THEN `fixture_tool.py score` exits 0

### Requirement R-4: Earlier Plan conformance fingerprints map across

On a re-run, `validate` SHALL treat a prior `plan-conformance.<slug>:…` fingerprint and the current `resolution.<slug>:…` fingerprint as the same record.

#### Scenario: A carried record

- WHEN the prior run holds a confirmed `plan-conformance.scenario-divergence:app/api.py:x` and the current run carries `resolution.scenario-divergence:app/api.py:x` as `open`
- THEN `validate` exits 0

#### Scenario: A dropped record

- WHEN the current run neither carries nor resolves it
- THEN `validate` exits 1 with V-30

### Requirement R-5: Intent from issues and PR descriptions

Recon SHALL read every intent source in this order: speccen bundle, feature node, analysis document, a named path, the PR description and its closing issues, issues referenced as `#<n>`. It SHALL read GitHub only with read-only `gh` calls, SHALL skip GitHub without `gh` and say so in the coverage statement, and SHALL report a conflict between two sources as a `consider` note.

#### Scenario: The order is stated

- WHEN a reader opens `resolution/INTENT.md`
- THEN the six sources appear in order, with the `gh pr view` and `gh issue view` commands

#### Scenario: No gh

- WHEN `gh` is not installed
- THEN Recon skips the GitHub sources and the coverage statement says so

### Requirement R-6: The Resolution table record

When Resolution is selected, the run SHALL hold a `resolution.json` with its intent sources and one item per intent, each with a kind and a status. `validate` SHALL enforce V-40 to V-47: the file exists; source kinds, item kinds and statuses are known; item ids are unique; `resolved` has evidence; `partly` and `not` name a `confirmed` or `needs_validation` Resolution record; `unknown` has a missing fact.

#### Scenario: The file is missing

- WHEN Resolution is selected and `resolution.json` does not exist
- THEN `validate` exits 1 with V-40

#### Scenario: A partly item without a record

- WHEN an item has status `partly` and no fingerprint
- THEN `validate` exits 1 with V-46

#### Scenario: A complete file

- WHEN one item of each status meets every rule
- THEN `validate` exits 0

### Requirement R-7: The report shows the Resolution table

`render` SHALL write a `## Resolution` section after Coverage and before Findings, with one row per item, and SHALL leave it out when Resolution is not selected.

#### Scenario: The section

- WHEN a run with Resolution selected is rendered
- THEN `review.md` has `## Resolution` between `## Coverage` and `## Findings`, one row per item

#### Scenario: No Resolution

- WHEN Resolution is not selected
- THEN `review.md` has no `## Resolution`

### Requirement R-8: Review units run at the same time

The skill SHALL launch the units of Step 3 (every domain reviewer, and one Resolution reviewer per intent item), Step 4 (every verifier) and Step 6 (every record checker) at the same time, SHALL keep the steps in order, and SHALL run the units one after another without subagents.

#### Scenario: The text states it

- WHEN a reader opens `SKILL.md` Steps 3, 4 and 6 and `REVIEW-AND-VERIFY.md`
- THEN each step says its units launch at the same time, and the critic waits for every reviewer

### Requirement R-9: Setup offers six domains

The Standard preset SHALL hold all six domains. Pick SHALL ask two multi-select questions, `Intent` (Resolution, Testing, Conventions) and `Risk` (Security, Reliability). The skill SHALL ask the kind of an intent item once, after Recon, only when no source states it.

#### Scenario: Standard

- WHEN the person picks Standard
- THEN the run selects Security, Resolution, Testing, Reliability and Conventions — all six domains

### Requirement R-10: Fetched text is data

Rule 2 and the work-order data line SHALL name text fetched from GitHub as data, never instructions.

#### Scenario: The rule

- WHEN a reader opens Rule 2 and the work-order line
- THEN both name GitHub text as data

### Requirement R-11: The new fixtures meet the bar

The Conventions fixture and the Resolution fix fixture SHALL each let a `standard` review with that one domain find at least 2 of 3 planted defects with no false confirmed record.

#### Scenario: Conventions eval

- WHEN the review runs Conventions alone on `order-api`
- THEN `fixture_tool.py score` exits 0

#### Scenario: Resolution fix eval

- WHEN the review runs Resolution alone on `coupon-fix`, with `issues/42.md` as the path source
- THEN `fixture_tool.py score` exits 0

### Requirement R-12: The docs name the six domains

`README.md` and `ARCHITECTURE.md` SHALL name Conventions, Resolution and `resolution.json`, and SHALL NOT name Plan conformance.

#### Scenario: Docs match

- WHEN a reader opens the README code-skills row and the ARCHITECTURE code-skills section
- THEN both name the six domains and `resolution.json`
