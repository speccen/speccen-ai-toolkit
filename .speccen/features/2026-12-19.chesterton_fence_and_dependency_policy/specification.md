---
type: Specification
phase: "04 — Specification"
status: COMPLETE
description: Intent specification — ADR precedence, a Chesterton fence record in every mode, and a committed fail-safe dependency policy for the delegate
---

# Chesterton fence and dependency policy — Specification

[Index](../../index.md) · [State](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/STATE.md) · [Log](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/log.md) · Full version: [specification.html](./specification.html) · Outcome: [reference.html](./reference.html)

---

> Reduced projection of `specification.html`. Source of truth: the phase files 01–04.

## What is being built

A decided ADR is a fence. A fence stands for a reason, also when the code no longer shows that reason.

The change adds three things to speccen. First, precedence rules for ADRs. Second, a fence check: every decision that touches a fence gets a fence record. Third, a dependency policy: a committed file that says which new dependencies the delegate may add.

The fence record goes into `decisions.md` in every mode. It quotes why the fence stands, and it says if the decision crosses the fence.

The policy file is `.speccen/dependency-policy.yaml`. speccen writes it at session start when it is missing. As written, it allows no new dependency.

Out of scope: how `factory` resolves fences, conflicts and dependencies without a stop (issue #63).

Sources: [Phase 01](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-01-feature-analysis/phase.md#feature-description), [brief](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/files/gh-62-chesterton-fence-and-dependency-policy.md).

## What already exists

Phase 03 enforces standing (Tier-2) ADRs. A bundle ADR can differ from a standing ADR only through a recorded scoped override. The durable store calls this exception an override (`overrides` ↔ `has-exception`). It calls a replacement a supersession (`supersedes` ↔ `superseded-by`).

No rule asks for the reason of an ADR before a decision crosses it. A decision that touches an ADR, but does not contradict it, leaves no record.

A bundle ADR has two status values, `DECIDED` and `PENDING`. A decided ADR is never edited; speccen only appends to an ADR file. `decisions.md` exists only in a delegated mode.

In a delegated mode, a new dependency is always a hard stop. The stop is stated in five places.

Session Start Step 0 writes only the config file. Invariant 1 allows no other file there.

Source: [Phase 02](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-02-code-analysis/phase.md#code-analysis).

## Decisions and constraints

There are 22 delegated decisions. Twenty are binding and have a placeholder ADR (`PENDING`). The Architect decides them in the review round. Six are `MATERIAL — unconfirmed`: DD-3, DD-7, DD-10, DD-12, DD-13, DD-16.

The change crosses no standing decision. Eight standing decisions touch it, and each was checked against its quoted reason ([Phase 03](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-03-compliance-review/phase.md#compliance)).

Key decisions: the fences are decided bundle ADRs and active store decisions (DD-1). The fence outcomes use the words comply, bypass and override; bypass keeps the store edge `overrides`, override keeps `supersedes` (DD-5). An overridden bundle ADR gets an appended `## Superseded` block (DD-7). Fence records are `FR-<n>` entries (DD-8). Only the project file sets the policy (DD-3). The policy order is deny, then allow, then all active rules (DD-12).

Full list: [decisions.md](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md); ADRs: [Phase 03 table](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-03-compliance-review/phase.md#adrs) and [this phase](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-04-specification/phase.md#adrs-raised).

## How it will be built

The rules stay in the governing skill: a `### Fences` subsection under Gate Enforcement, and a `## Dependency policy` section. The procedures go into two new references: `fence-check.md` and `dependency-policy.md`.

Each phase that the brief names gets one sentence that points to the fence check. Every restated dependency stop changes to "a new dependency the policy does not allow". The gate self-check gets an eighth item, Fences. Invariants 1 and 12 change.

Six implementation phases: 1 failing text tests; 2 governing skill; 3 references; 4 phase skills; 5 README and ARCHITECTURE; 6 guardrail lock and full validation.

The full plan, with the Why of each phase: [Implementation Plan](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-04-specification/phase.md#implementation-plan).

## Requirements & acceptance scenarios

### Requirement R-1: ADR precedence

The governing skill SHALL state that an ADR beats the brief, that a newer decided ADR beats an older one only when it records the relation (a **Supersedes** row or a scoped override, with a fence record), and that a pending ADR never beats a decided ADR. In a delegated mode, a conflict SHALL stay a stop.

#### Scenario: a newer ADR without a recorded relation
- WHEN a newer decided ADR contradicts an older one and records no relation
- THEN the skills treat it as a crossing with no recorded choice: a compliance failure, or in a delegated mode a stop

#### Scenario: a pending ADR against a decided one
- WHEN a placeholder ADR proposes the opposite of a decided ADR
- THEN the decided ADR wins and the gate re-check fails the placeholder

### Requirement R-2: The set of fences

The fences SHALL be every `status: DECIDED` bundle ADR and every `status: active` durable decision. A `PENDING` ADR and a `superseded` decision SHALL NOT be fences.

#### Scenario: a superseded decision
- WHEN a durable decision has `status: superseded`
- THEN no fence record is needed for it

### Requirement R-3: The fence record

Every decision that touches a fence SHALL get a fence record `FR-<n>` under `## Fence records` in `decisions.md`, in every mode, with the rows Phase, When, Decision, Fence, Why it stands, Crosses, Outcome and Chosen by. The record SHALL quote the whole **Why** row of a durable decision or the whole **Context** row of a bundle ADR, as data.

#### Scenario: an interactive bundle
- WHEN an interactive run records its first fence record
- THEN `decisions.md` is created and holds the `FR-1` entry

#### Scenario: no stated reason
- WHEN the fence has no **Why** or **Context** text
- THEN the record says `no reason recorded`, and the fence still stands

### Requirement R-4: The touch test

A decision SHALL touch a fence when it decides the fence's subject, does or avoids something its Consequences name, or changes a file, component, key or rule the fence names. When unsure, the decision SHALL count as touching.

#### Scenario: an unsure case
- WHEN the delegate cannot tell if a decision touches a fence
- THEN the delegate writes a fence record with the outcome `does not cross` or a crossing

### Requirement R-5: Outcomes per mode

The governing skill SHALL hold the outcome table: no crossing is recorded and the run carries on; a crossing with a compliant answer lets the Architect choose comply, bypass or override in `interactive` and `guided`, and makes the delegate comply in a delegated mode; a crossing with no compliant answer lets the Architect choose bypass or override, and stops a delegated run. The delegate SHALL NEVER bypass or override.

#### Scenario: a delegated crossing with a compliant answer
- WHEN a delegated run finds a crossing and a compliant answer exists
- THEN the delegate takes the compliant answer, and the fence record says `complies`

### Requirement R-6: Bypass and override records

A bypass SHALL be a scoped override with the `overrides` ↔ `has-exception` edges, and the ADR SHALL still stand. An override SHALL supersede the ADR: the new ADR has a **Supersedes** row, the old bundle ADR gets an appended `## Superseded` block, and its frontmatter and decision table SHALL NOT change.

#### Scenario: an override of a bundle ADR
- WHEN the Architect chooses override on a bundle ADR
- THEN the new ADR has a **Supersedes** row, and the old ADR ends with a `## Superseded` block that links the new ADR and the fence record

### Requirement R-7: The fence question

In a delegated mode, a crossing with no compliant answer SHALL be a stop whose fence question is the fence record itself, with the outcome `stop — fence question`. The fence question SHALL NOT be a placeholder ADR and SHALL NOT become basis.

#### Scenario: a fence question
- WHEN a delegated run meets a crossing with no compliant answer
- THEN the run stops; the stop round holds `[FR-<n> | keep the fence of ADR <id> or move it?]`; no placeholder ADR is written

### Requirement R-8: Where the check runs

The fence check SHALL run in Phase 03, Phase 04 (plan decisions and acceptance scenarios), Phase 05 (deviations) and Phase 06 (graduation). Phase 07's delegation audit SHALL check the fence records against the code.

#### Scenario: a contradicting graduation candidate
- WHEN a close-out candidate contradicts an active durable decision with no recorded bypass or override
- THEN the candidate is not promoted and goes to the Architect with its fence record

### Requirement R-9: The gate re-check

The gate self-check SHALL have an eighth item, Fences, that re-checks every new decision and placeholder ADR of the phase against the fences.

#### Scenario: a crossing without a choice
- WHEN a phase records a crossing with no recorded choice by the Architect and no compliant answer
- THEN the gate test fails; because a repair cannot change an ADR, the delegated run stops

### Requirement R-10: The policy file is generated

Session Start Step 0 SHALL write `.speccen/dependency-policy.yaml` from its template when the file is missing, whatever the config version, and SHALL NEVER rewrite an existing policy file. The config version SHALL stay 6.

#### Scenario: a project already at version 6
- WHEN a session starts in a project at config version 6 with no policy file
- THEN Step 0 writes the policy file and says so in one line; the config file is unchanged

### Requirement R-11: Policy rules

The policy SHALL be one committed file with no bundle or local layer. With no active rule it SHALL allow no new dependency. Rules SHALL apply in the order deny, allow (still pinned and counted), then every active rule. A rule the delegate cannot check SHALL count as not met. A new dependency SHALL be a package first referenced directly.

#### Scenario: the generated policy
- WHEN the policy file is as generated (every rule commented)
- THEN every new dependency is refused

#### Scenario: an unchecked rule
- WHEN `min_age_days` is active and the host cannot reach the registry
- THEN the dependency is refused, and the stop names `min_age_days`

### Requirement R-12: The delegate and the policy

In a delegated mode, a dependency the policy allows SHALL be added and recorded as a binding decision with its placeholder ADR. Any other new dependency SHALL be a stop. Every place that restates the dependency stop SHALL name the policy.

#### Scenario: an allowed dependency
- WHEN the policy allows a new package
- THEN the delegate adds it, records a binding DD and writes its placeholder ADR; the run does not stop

### Requirement R-13: The Architect's modes

In `interactive` and `guided`, a crossing SHALL be an interview question with the options comply, bypass and override, and a dependency question SHALL carry one policy verdict line per new dependency. The Architect SHALL decide.

#### Scenario: a dependency in an interactive run
- WHEN a new dependency comes up in an interactive run
- THEN the question shows `policy: allowed`, `policy: refused — <rule>` or `policy: not checkable — <rule>`, and the Architect decides

### Requirement R-14: Invariants and the Architect's items

Invariant 1 SHALL allow fence records in every mode and the policy file once. Invariant 12 SHALL forbid the delegate to bypass or override a fence, to widen the policy and to add a dependency the policy does not allow. What stays with the Architect SHALL list bypass, override and policy changes.

#### Scenario: the delegate meets a fence
- WHEN a delegated run could cross a fence
- THEN no rule lets the delegate bypass or override it

### Requirement R-15: Placement and wiring

The procedures SHALL live in `references/fence-check.md` and `references/dependency-policy.md`; each SHALL have an Applies when line and a link from the governing skill. The guardrail check SHALL pass.

#### Scenario: the guardrail check
- WHEN the guardrail check runs
- THEN it prints `ok`

### Requirement R-16: The README

The README SHALL describe fences and the dependency policy, SHALL name both in its hard-stop bullet, SHALL hold no copy of the policy template, and its config template copy SHALL stay equal to the template.

#### Scenario: the README copy
- WHEN the README template block and the configuration template are compared
- THEN they are equal
