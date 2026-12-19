---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Reference for the fence check, ADR precedence and the dependency policy — C4 descent, policy and records, decisions and why, testing and guardrails
---

<a id="phase-top"></a>
# Chesterton fence and dependency policy — Reference

[Index](../../index.md) · [State](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/STATE.md) · [Log](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/log.md) · Full version: [reference.html](./reference.html)

---

This file is the reduced view of [reference.html](./reference.html). The HTML is the full, authoritative reference, with the six diagrams drawn. This file holds the headings, prose, tables and links. Intent: [specification.html](./specification.html).

A decided ADR is a fence. It stands for a reason, also when the code no longer shows the reason. speccen now makes that reason visible before a decision crosses the fence, and it limits which new dependencies a delegate may add.

- **17/17** — planned tests green (level light, proof-1)
- **53 → 70** — tests in tests/sdd-implementation
- **62 and 98** — tests in code-review and arch-ontology: OK
- **ok** — guardrail check; lock 256 → 278 sentences
- **20** — ADRs, all DECIDED
- **24** — delegated decisions, all ADOPTED
- **2** — deviations, both approved
- **dcb801f … e241a51** — tests dcb801f, code 7d11466, close-out ea852b8, review round e241a51


<a id="scope"></a>
## Scope

This reference covers the rules that protect decided ADRs and limit new dependencies. That is the `### Fences` section of the governing skill (under Gate Enforcement), its `## Dependency policy` section, the two new references `references/fence-check.md` and `references/dependency-policy.md`, and the way each phase meets them: stop conditions 2 and 3, self-check item 8, the pointers in Phases 03 to 07, and Invariants 1 and 12.

A decided ADR is a fence. It stands for a reason, also when the code no longer shows the reason. The change adds three things: precedence rules, a fence record `FR-<n>` for every decision that touches a fence, and a committed dependency policy that allows no new dependency as generated.

> **Service contracts: none.** speccen is a set of skills. It has no DI registration, no controller and no business service. The "contracts" in this feature are skill text that an agent reads. This reference does not invent a service contract.

Out of scope: how `factory` mode resolves fences, conflicts and dependencies without a stop (issue 63). Phase 03 ran no prototype.


<a id="l1"></a>
## L1 Context

The Architect and a delegate agent use the speccen skills. The skills read the fences: decided ADRs in the bundle and active decisions in the durable store. The skills write fence records to the bundle. They write the policy file once and read it afterwards.

> **Diagram (drawn in [reference.html](./reference.html)).** L1 context. The Architect and a delegate agent use the speccen skills. The skills read decided ADRs (bundle and store), write fence records to the bundle, and write then read the new policy file.
>
> Accent boxes and arrows are new or changed. Muted boxes are unchanged context. The Architect owns bypass, override and every change to the policy.

The four modes keep their meaning. Only the way a fence or a dependency is resolved differs.

| Mode | Fence crossing | New dependency |
|---|---|---|
| `interactive`, `guided` | The Architect chooses comply, bypass or override in an interview question. | The Architect decides. The question shows one policy line per dependency. |
| `supervised`, `autonomous` | The delegate complies when a compliant answer exists. Otherwise the run stops with a fence question. | The delegate adds a dependency the policy allows, as a binding decision. Any other new dependency is a stop. |


<a id="l2"></a>
## L2 Parts

The change touches the governing skill, two new references, ten files in seven phase and interview skills, the README and ARCHITECTURE, the guardrail lock and a new test file. `config-upgrade.md` and `.github/` stay unchanged on purpose.

> **Diagram (drawn in [reference.html](./reference.html)).** L2 parts. SKILL.md links to two new references. delegated-execution.md and configuration.md change. The phase skills point to the Fences section. config-upgrade.md and .github stay unchanged.
>
> The rules stay in SKILL.md (guardrail tier CORE). The procedures live in two references that an agent reads at a trigger (DD-11).

| Part | Change | Status |
|---|---|---|
| `skills/sdd/sdd-governing-workflow/SKILL.md` | `### Fences`, `## Dependency policy`, the **Supersedes** row and `## Superseded` block in the ADR Protocol, Step 0 policy generation, Invariants 1 and 12, layout, type and index rows for `decisions.md`. | changed |
| `references/fence-check.md` | Touch test, `FR-<n>` template, outcomes, fence question, bypass and override records, check points, gate re-check, Phase 07 audit. | new |
| `references/dependency-policy.md` | Policy template (the brief's draft, byte for byte), evaluation order, definition of a new dependency, recording, generation. | new |
| `references/delegated-execution.md` | Architect-only item 8, precedence sentence, self-check item 8 **Fences**, stop conditions 2 and 3, `decisions.md` in any mode. | changed |
| `references/configuration.md` | Hard-stop comment in the project template. | changed |
| Phase skills 02, 03, 04, 05, 06, 07 and interview | One fence-check pointer each, and the policy wording in the dependency stops (details in L3). | changed |
| `README.md`, `ARCHITECTURE.md` | Hard-stop bullet, new section "Fences and the dependency policy", template comment copy, reference list. | changed |
| `tests/sdd-implementation/test_fence_and_policy.py` | 17 text and integration tests, T-1 to T-17. | new |
| `scripts/guardrails.lock` | Regenerated after review of the two changed sentences: 256 to 278 locked sentences. | changed |
| `references/config-upgrade.md`, `.github/` | Not touched. The config version stays 6 (DD-9). The change adds no CI job (DD-22). | unchanged |


<a id="interface"></a>
## Interface: contracts and component API

**Service contracts: none.** The interface is the skill text, the policy file and the records that agents read and write. Skills consume it. No external caller does.

| Part of the interface | Form | Read by | Written by |
|---|---|---|---|
| Fences section and fence-check reference | Markdown rules and one record template | every phase agent, every gate test | the Architect, through a change to the skills |
| Fence record `FR-<n>` | Table under `## Fence records` in `decisions.md` | the gate test, close-out, the Phase 07 audit | the AI, in every mode |
| Fence question | The `FR-<n>` itself, subject `[FR-<n> \| keep the fence of ADR <id> or move it?]` | the Architect, in the stop round or interview | the AI |
| `## Superseded` block | Appended block in a bundle ADR | every reader of an ADR | the AI, after the Architect chooses override |
| `.speccen/dependency-policy.yaml` | YAML, `version: 1`, every rule commented as generated | the delegate; the Architect as guidance | the AI once (Step 0); afterwards only the Architect |
| Policy verdict line | `policy: allowed`, `policy: refused — <rule>` or `policy: not checkable — <rule>` | the Architect | the AI, one line per new dependency |


<a id="l3"></a>
## L3 Components

Two lanes carry the change. The fence lane starts at a decision in Phases 03 to 06 and ends at the gate test and the Phase 07 audit. The policy lane starts at Session Start Step 0 and ends at a recorded decision or at stop condition 3.

> **Diagram (drawn in [reference.html](./reference.html)).** L3 components. Fence lane: phases 03 to 06, the Fences section, fence-check.md, decisions.md, the gate test, the Phase 07 audit. Policy lane: Step 0, the policy file, the Dependency policy section, dependency-policy.md, decisions.md, stop condition 3.
>
> Every box is new or changed. The accent arrows show the path of one decision. Shared rules sit under both lanes.

### How each phase meets the rules

| Phase or skill | What it does with a fence or the policy | File |
|---|---|---|
| 02 Code analysis | Step 2 points to the fence record. | `sdd-code-analysis/SKILL.md` |
| 03 Compliance and review | Section "Enforce decided ADRs — the fence check": the ADR table, precedence, a Definition of Ready line, and the fence question in the Conflicts bullet. | `sdd-compliance-review/SKILL.md`, `references/delegated.md` |
| 04 Specification | Fence check on every plan decision and acceptance scenario. A new dependency goes to the stop round unless the policy allows it. | `sdd-specification/SKILL.md`, `references/delegated.md` |
| 05 Implementation | Fence check on every deviation, before it is decided. The Implementation Constraints name the policy (Deviation 1). The Step 3 stop names the policy. | `sdd-implementation/SKILL.md`, `references/delegated.md` |
| 06 Close-out | Fence check on every graduation candidate before Step 6 resolves graduation (DD-19). | `sdd-close-out/SKILL.md` |
| 07 Retrospective | The delegation audit reads the fence records against the code. | `sdd-retrospective/SKILL.md` |
| Interview | The hard-stop list names the fence question and the policy. | `sdd-interview/SKILL.md` |
| Every gate test | Self-check item 8 **Fences**. A failure that only a change to an ADR would fix is stop condition 5. | `delegated-execution.md` |

### Invariants and Architect-only items

- Invariant 1 lets the AI write `decisions.md` with fence records in every mode. It also lets the AI write `.speccen/dependency-policy.yaml` once, at session start, when the file is missing (DD-21).
- Invariant 12 adds three limits for the delegate. It never bypasses or overrides a fence. It never widens the dependency policy. It never adds a dependency the policy does not allow.
- Item 8 of "What stays with the Architect": bypass or override a fence, and change the dependency policy.


<a id="l4"></a>
## L4 Runtime

### One fence-check run

A delegate makes a plan decision in Phase 04. The decision may touch a decided ADR. The delegate runs the touch test, writes the record and takes the outcome. The first two outcomes need no stop.

> **Diagram (drawn in [reference.html](./reference.html)).** L4 one fence-check run. The delegate runs the touch test against the ADR table and store index, writes FR-<n> quoting the Context or Why row, and takes one of three outcomes. A crossing with no compliant answer stops with a fence question; the Architect answers with bypass or override. The gate test re-checks the records (self-check 8).
>
> Solid arrows are calls. Dashed arrows are returns. Accent arrows are new in this feature. The three boxes are the three outcomes of the table in "Policy and records".

### One delegated dependency decision

A delegate needs a package that the project does not reference yet. The policy decides. The delegate never decides by itself. A rule that the host cannot check counts as not met (DD-4).

> **Diagram (drawn in [reference.html](./reference.html)).** L4 one delegated dependency decision. The delegate reads the policy, checks each active rule, then either records a binding DD and placeholder ADR and adds the package pinned, or stops under stop condition 3 and names the rule.
>
> The delegate checks only active rules. As generated, no rule is active, so every new dependency is refused.


<a id="rules"></a>
## Policy and records

### Fence outcomes per mode

| Situation | `interactive` / `guided` | `supervised` / `autonomous` |
|---|---|---|
| does not cross | recorded, carry on | recorded, carry on |
| crosses, a compliant answer exists | the Architect chooses: comply, bypass or override | the delegate complies and records `complies` |
| crosses, nothing complies | the Architect chooses: bypass or override | stop with a fence question |

The touch test decides if a decision needs a record. A decision touches a fence when at least one condition holds: (a) it decides the same subject as the ADR; (b) it does or avoids something the ADR's Consequences name; (c) it changes a file, component, key or rule the ADR names. When unsure, the decision touches the fence. A "does not cross" record costs one entry.

### Precedence

- An ADR beats the brief.
- A newer decided ADR beats an older one only when it records the relation: a **Supersedes** row (override) or a scoped override (bypass), each with its fence record. Without that record, the contradiction is a crossing with no recorded choice.
- A pending ADR never beats a decided ADR.
- In a delegated mode a conflict stays a stop (stop condition 2). Precedence tells the delegate which side to comply with. It never lets the delegate settle the conflict.

### The fence record

The AI writes every record, in every mode. The file `decisions.md` is created at the first `DD-<n>` or `FR-<n>`. Its type stays `Decisions`. The record quotes the whole **Why** row of a durable decision, or the whole **Context** row of a bundle ADR. When neither states a reason, the record says `no reason recorded` and the fence still stands.

```markdown
<a id="fr-<n>"></a>
## FR-<n> — [short title]

|     | Info |
| --- | --- |
| **Phase** | [phase name] |
| **When** | YYYY-MM-DD HH:MM UTC |
| **Decision** | [the DD-<n>, interview question, plan item, scenario, deviation or candidate it checks] |
| **Fence** | [ADR id and its decision] |
| **Why it stands** | "[the whole Why or Context row, quoted]" — or `no reason recorded` |
| **Crosses** | [yes or no, with evidence] |
| **Outcome** | `does not cross` · `complies` · `bypass` · `override` · `stop — fence question` |
| **Chosen by** | [the Architect's words from log.md, or `delegate: complies`, or `—`] |
```

### Bypass, override and the Superseded block

- A **bypass** is a scoped override on the bundle ADR (`Overrides: <id> — scope: <this feature> — parent still valid elsewhere`). It graduates at close-out with the `overrides` ↔ `has-exception` edges. The ADR still stands.
- An **override** is a new ADR with a **Supersedes** row. The old bundle ADR gets an appended `## Superseded YYYY-MM-DD` block that links the new ADR and the fence record. Its frontmatter and decision table do not change (Invariant 4). An active durable decision becomes `status: superseded` with a **Superseded by** row, written only at close-out.
- Only the Architect chooses either. A fence question is never a placeholder ADR. It has no **Supersedes** row and never becomes basis.

### The dependency policy

One committed file sets the policy: `.speccen/dependency-policy.yaml`. It has no bundle layer and no local layer. No config key changes what it allows. Session Start Step 0 writes it from the template when it is missing, whatever the config version. After that, only the Architect changes it. The file has its own `version: 1`. The config file stays at version 6.

| Key | What it limits | State as generated |
|---|---|---|
| `registries` | where packages may come from, per ecosystem (nuget, npm, pypi) | commented |
| `licences` | allowed SPDX ids; anything else is refused | commented |
| `min_age_days` | a version must be at least this old (supply-chain guard) | commented |
| `pin` | `exact`: no ranges, no floating tags | commented |
| `max_new_per_run` | new direct dependencies per run | commented |
| `deny` | always refused, whatever other rules say | commented |
| `allow` | always allowed, still pinned and counted, still recorded | commented |
| `dev` | keys that replace the top-level value for a dev or test-only dependency | commented |

Evaluation order, for each new dependency:

1. No active rule: refused.
2. A `deny` match: refused.
3. An `allow` match: allowed, still subject to `pin` and `max_new_per_run`.
4. Otherwise allowed only when every active rule passes: `registries`, `licences`, `min_age_days`, `pin`, `max_new_per_run`.

A rule that the delegate cannot check counts as not met. A new dependency is a package, module or tool that a manifest, lock file or build file references for the first time as a direct dependency. A version change of a package the project already references is not new. A transitive package is not counted.

| Worked example | Verdict | Because |
|---|---|---|
| The file as generated | refused | no active rule (step 1) |
| `deny: npm:event-stream` and `allow: npm:*`; the delegate wants `event-stream` | refused | `deny` is checked before `allow` (step 2) |
| `allow: nuget:Microsoft.Extensions.*` with `pin: exact`; the delegate wants a range | refused | `allow` is still subject to `pin` (step 3) |
| `min_age_days: 14` is active; the host has no registry access | refused, rule named | an unchecked rule is not met (DD-4) |

Recording. In `supervised` and `autonomous`, an allowed dependency becomes a binding `DD-<n>` with a placeholder ADR, in the phase that adds it. The ADR has reach B-4 when the codebase did not use the package before, and B-1 otherwise. A refused dependency is stop condition 3, and the stop names the rule. In `interactive` and `guided`, the question carries one policy line per dependency. The Architect decides. The line never decides.


<a id="why"></a>
## Decisions and why

The run was `autonomous`. The delegate took 24 decisions, and 20 of them are binding with a placeholder ADR. In the review round the Architect accepted all of them as proposed. All 20 ADRs are `DECIDED`. All 24 delegated decisions are `ADOPTED`. Six of them were `MATERIAL — unconfirmed` until then: DD-3, DD-7, DD-10, DD-12, DD-13, DD-16. The change crosses no standing decision. Phase 03 ran the fence check by hand on 8 standing decisions, because the check did not exist yet. None was crossed.

### The naming collision

The brief and the store use the same two words for crossed meanings. This is the point of the diagram. A reader who matches "override" to the edge `overrides` gets the wrong mechanism.

> **Diagram (drawn in [reference.html](./reference.html)).** Argument diagram. Brief word bypass maps to store edge overrides (scoped exception, the ADR still stands). Brief word override maps to store edge supersedes (replacement). The similar spelling of override and overrides is the trap.
>
> Bypass maps to the store edge `overrides`. Override maps to `supersedes`. The skills keep the brief's words for outcomes and the store's edge names for records (DD-5).

### All decisions, with status

| Delegated decision | ADR | Decision | Reach | ADR status | Decision status |
|---|---|---|---|---|---|
| [DD-1](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-1) | [fences are decided adrs and active decisions](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.fences_are_decided_adrs_and_active_decisions.md) | Fences are every `DECIDED` bundle ADR and every `active` durable decision. `PENDING` and `superseded` are never fences. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-2](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-2) | [dependency policy generated when missing](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.dependency_policy_generated_when_missing.md) | Step 0 writes the policy file whenever it is missing, whatever the config version. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-3](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-3) | [dependency policy set by project file only](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.dependency_policy_set_by_project_file_only.md) | The one committed file sets the policy. No bundle file, no local file, no config key. | B-1, B-3 | `DECIDED` | `ADOPTED` |
| [DD-4](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-4) | [unchecked policy rule is not met](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.unchecked_policy_rule_is_not_met.md) | A rule that the delegate cannot check counts as not met. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-5](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-5) | [fence outcome names map to store edges](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.fence_outcome_names_map_to_store_edges.md) | Outcomes use the brief's words. Bypass is recorded with `overrides`, override with `supersedes`. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-6](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-6) | [quoted why comes from why or context](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.quoted_why_comes_from_why_or_context.md) | A record quotes the Why row of a durable decision or the Context row of a bundle ADR. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-7](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-7) | [superseded adr marked by appended section](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.superseded_adr_marked_by_appended_section.md) | A superseded bundle ADR gets an appended `## Superseded` block. No edit. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-8](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-8) | [fence records numbered fr in decisions file](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.fence_records_numbered_fr_in_decisions_file.md) | Records are `FR-<n>` entries under `## Fence records` in `decisions.md`, in every mode. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-9](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-9) | [dependency policy keeps config version](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.dependency_policy_keeps_config_version.md) | The config stays at version 6. The policy file has its own `version: 1`. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-10](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-10) | [decision touches adr test](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.decision_touches_adr_test.md) | A three-part touch test. When unsure, record. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-11](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-11) | [fence and policy procedures in references](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.fence_and_policy_procedures_in_references.md) | Rules stay in SKILL.md. Procedures go to two new references. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-12](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-12) | [dependency policy evaluation order](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.dependency_policy_evaluation_order.md) | No active rule, then deny, then allow, then every active rule. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-13](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-13) | [new dependency means new direct package](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.new_dependency_means_new_direct_package.md) | A new dependency is a package first referenced directly. Version changes and transitive packages do not count. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-14](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-14) | [gate self check eighth item fences](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.gate_self_check_eighth_item_fences.md) | The gate self-check gets an eighth item, **Fences**. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-15](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-15) | [fence question is a fence record](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.fence_question_is_a_fence_record.md) | The fence question is the `FR-<n>` with outcome `stop — fence question`. Never a placeholder ADR. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-16](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-16) | [newer adr wins only with recorded relation](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.newer_adr_wins_only_with_recorded_relation.md) | A newer decided ADR wins only through a **Supersedes** row or a scoped override. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-17](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-17) | [interactive fence crossing is an interview question](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.interactive_fence_crossing_is_an_interview_question.md) | In `interactive` and `guided`, a crossing is an interview question. The AI writes the record. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-18](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-18) | [policy verdict shown as guidance](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.policy_verdict_shown_as_guidance.md) | A dependency question carries one policy verdict line per dependency. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-19](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-19) | [graduation fence check blocks contradicting promotion](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.graduation_fence_check_blocks_contradicting_promotion.md) | Close-out runs the fence check on every graduation candidate. | B-1 | `DECIDED` | `ADOPTED` |
| [DD-21](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-21) | [invariants 1 and 12 extended](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/2026-12-19.invariants_1_and_12_extended.md) | Invariants 1 and 12 and the Architect-only list name the record, the policy file and the delegate's limits. | B-1 | `DECIDED` | `ADOPTED` |

Four delegated decisions have no ADR, because they are local to this bundle. All four are `ADOPTED`.

| Delegated decision | Decision | Status |
|---|---|---|
| [DD-20](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-20) | The README describes fences and the policy. It holds no copy of the policy template. | `ADOPTED` |
| [DD-22](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-22) | The change does not add `tests/sdd-implementation` to CI. `.github/` belongs to the team leads. | `ADOPTED` |
| [DD-23](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-23) | Deviation 1: the Implementation Constraints name the policy too. | `ADOPTED` |
| [DD-24](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-24) | Deviation 2: T-12 reads folded paragraphs, not lines. | `ADOPTED` |

### Rejected alternatives and verdicts

Phase 03 ran no prototype, so the evidence is the delegate's recorded alternatives. The verdict column is this reference's reading of the recorded reason. The Architect did not assign it. **Required**: the brief demands it. **Correctness**: needed to keep an existing rule true. **Choice**: a placement or form that could differ.

### Fence rules

| Decision | Alternative not taken | Why not | Verdict |
|---|---|---|---|
| [DD-1](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-1) | bundle ADRs only | Leaves the standing decisions, the main Chesterton case, unprotected. | required |
| [DD-1](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-1) | durable-store decisions only | Leaves a decision of the same bundle unprotected. | required |
| [DD-5](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-5) | rename the store edges to `bypasses` / `overrides` | Rewrites every store entry, reconcile and close-out. Not in the brief. | correctness |
| [DD-5](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-5) | drop the brief's words and say "scoped override" and "supersede" | Goes against the brief's settled terms. | correctness |
| [DD-6](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-6) | add a **Why** row to the bundle ADR template | Changes a format the Architect writes and the scribing rules. | correctness |
| [DD-6](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-6) | quote the **Decision** row | States what, not why. | correctness |
| [DD-7](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-7) | add a `SUPERSEDED` status and one frontmatter edit | An exception to Invariant 4 and to the rule that ADR files are never overwritten. | correctness |
| [DD-7](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-7) | mark nothing in the old ADR | The old ADR would still read as a fence. | correctness |
| [DD-8](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-8) | a `DD-<n>` with a Type row | A DD's Status and Materiality rows mean nothing for an Architect's choice in `interactive`. | choice |
| [DD-8](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-8) | a separate `fences.md` | Against the brief's "in `decisions.md`". | choice |
| [DD-10](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-10) | only a decision that contradicts the ADR | A "does not cross" outcome would never be recorded. | required |
| [DD-10](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-10) | every decision in a component the ADR names | A record for most decisions. | required |
| [DD-11](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-11) | all text in SKILL.md | Every session pays for procedures used only at a trigger. | choice |
| [DD-11](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-11) | one shared reference | Two topics with different triggers. | choice |
| [DD-14](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-14) | a separate check beside the self-check | A second list for one question. | choice |
| [DD-14](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-14) | a verifier claim | The verifier never reads the bundle. | choice |
| [DD-15](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-15) | a separate question file | A second record of the same crossing. | required |
| [DD-16](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-16) | the newer ADR always wins by date | Lets an ADR silently remove a fence. That is the problem in the brief's section 1. | correctness |
| [DD-17](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-17) | the Architect writes the record | A record the Architect must type by hand in every bundle. | choice |
| [DD-17](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-17) | a separate `AskUserQuestion` call | A series of decisions goes through the interview. | choice |
| [DD-19](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-19) | check only the automatic overrides | A discretionary promotion could still contradict a standing decision. | required |
| [DD-19](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-19) | leave it to the Architect in review | The brief asks for a check. | required |

### Policy rules

| Decision | Alternative not taken | Why not | Verdict |
|---|---|---|---|
| [DD-2](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-2) | add the file only in the version-6 upgrade | No project already at version 6 would ever get it. | correctness |
| [DD-2](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-2) | a version-7 upgrade that adds it | A version bump for a file that is not a config key. | correctness |
| [DD-3](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-3) | a bundle file that may only tighten | The brief names one file and a fail-safe. A layer can be added later without loosening any run. | required |
| [DD-3](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-3) | bundle and local files that may widen | The brief names one committed file. Widening is the less restrictive side. | required |
| [DD-4](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-4) | skip a rule that cannot be checked and record the skip | The brief says a dependency the policy does not allow is never added. Stop condition 8 already covers a check the host cannot run. | required |
| [DD-4](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-4) | ask the Architect for only that rule | Same basis: the dependency is not allowed, so the run stops. | required |
| [DD-9](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-9) | config version 7 | A version bump with no key, and an upgrade line for a file DD-2 already generates. | choice |
| [DD-12](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-12) | `allow` skips every rule, `pin` included | Against "still pinned". | required |
| [DD-12](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-12) | `allow` must also pass `licences` and `min_age_days` | Then `allow` means nothing more than the other rules. | required |
| [DD-13](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-13) | count transitive packages | Unworkable without a resolver on every host. | correctness |
| [DD-13](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-13) | count version changes | The brief speaks only of new dependencies. | correctness |
| [DD-18](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-18) | show the whole policy file | Long, and the Architect must evaluate it. | choice |
| [DD-18](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-18) | show nothing unless asked | The brief says the policy is shown. | choice |
| [DD-21](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-21) | leave the Invariants as they are | Invariant 1 would forbid what the change needs. | correctness |
| [DD-20](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-20) | copy the policy template into the README | A second copy to keep equal. | choice |

Every table row above is a decision that the Architect accepted in the review round. A verdict of "choice" marks a placement or form decision. Another form was possible.


<a id="testing"></a>
## Testing and guardrails

The test level is `light`. The plan has 17 tests, all `proof-1`: 16 text tests and 1 integration test (T-15, which runs the guardrail check). Each test was red first on an assertion at commit dcb801f, and green at commit 7d11466. The register shows no divergence. A mutant check is not required at level `light`.

| ID | Test | Proves | Type |
|---|---|---|---|
| T-1 | test_precedence | R-1 precedence | text |
| T-2 | test_which_adrs_are_fences | R-2 the set of fences | text |
| T-3 | test_fence_record | R-3 the record and its rows | text |
| T-4 | test_touch_test | R-4 the touch test | text |
| T-5 | test_outcome_table | R-5 outcomes per mode | text |
| T-6 | test_bypass_and_override | R-6 bypass and override records | text |
| T-7 | test_fence_question | R-7 the fence question | text |
| T-8 | test_where_the_check_runs | R-8 check points | text |
| T-9 | test_eighth_self_check | R-9 gate re-check | text |
| T-10 | test_policy_file_generated_at_step_0 | R-10 generation at Step 0 | text |
| T-11 | test_template_order_and_section | R-11 policy rules and template | text |
| T-12 | test_delegate_and_restated_sites | R-12 every restated stop names the policy | text |
| T-13 | test_interactive_question_and_verdict_line | R-13 the Architect's modes | text |
| T-14 | test_invariant_12_and_architect_items | R-14 Invariants and Architect items | text |
| T-15 | test_references_wired_and_guardrails | R-15 placement and wiring | integration |
| T-16 | test_readme | R-16 the README | text |
| T-17 | test_decisions_file_in_any_mode | R-3 `decisions.md` in any mode | text |

The tests read the skill text. They prove that the rules exist where the plan puts them. They do not run an agent against the rules.

### Suites and guardrails

| Check | Before | After |
|---|---|---|
| `tests/sdd-implementation` | 53 tests | 70 tests, OK |
| `tests/code-review` | — | 62 tests, OK |
| `tests/arch-ontology` | — | 98 tests, OK |
| `scripts/check_guardrails.py` | lock of 256 sentences | `ok`; lock of 278 sentences (22 rules added) |
| Places that restate the dependency stop and name the policy | 0 of 8 | 8 of 8 |

### Deviations

| Deviation | Planned | Actual and resolution |
|---|---|---|
| [Deviation 1](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-05-implementation/phase.md#deviation-1) | Three restated dependency stops get the policy wording. | The Implementation Constraints in `sdd-implementation/SKILL.md` also restated the rule ("No new dependencies"). The plan's search found only the singular. One sentence was added. Approved under delegation ([DD-23](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-23)), adopted in the review round. |
| [Deviation 2](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-05-implementation/phase.md#deviation-2) | T-12 scans every line that holds "new dependency". | The line scan failed on the policy text itself and on wrapped sentences. The scan now reads folded paragraphs and list items. It skips the text that defines the policy. R-12 did not change. Approved under delegation ([DD-24](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md#dd-24)), adopted in the review round. |

The review round graduated 20 decisions and 3 lessons to the durable store. The lessons: search restated rules in every word form; an exhaustive text scan reads folded paragraphs; no line starts with a bold word in checked text.


<a id="limits"></a>
## Limits

- The rules are skill text. Nothing enforces them at run time except the agent that reads them, the gate test and the Phase 07 audit.
- The touch test needs judgment. The rule "when unsure, record" keeps the cost of a wrong guess to one entry.
- A policy rule that the host cannot check counts as not met. A host with no registry access refuses a dependency under an active `licences` or `min_age_days` rule.
- This bundle has no `FR-<n>` entry. The check did not exist while the bundle ran. Phase 03 ran it by hand on 8 standing decisions.
- How `factory` mode resolves fences, conflicts and dependencies is open (issue 63).
- `tests/sdd-implementation` runs in no CI workflow (DD-22).


<a id="sources"></a>
## Sources

| Topic | Source |
|---|---|
| Rules: fences, precedence, outcomes, policy | `skills/sdd/sdd-governing-workflow/SKILL.md` (`### Fences`, `## Dependency policy`, ADR Protocol, Invariants) |
| Procedures | `references/fence-check.md`, `references/dependency-policy.md`, `references/delegated-execution.md` |
| Tests | `tests/sdd-implementation/test_fence_and_policy.py`; [test register](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/test-register.md) |
| Guardrails | `scripts/guardrails.lock`, `scripts/check_guardrails.py` |
| Brief | [GH 62 brief](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/files/gh-62-chesterton-fence-and-dependency-policy.md) |
| Bundle phases | [01](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-01-feature-analysis/phase.md), [02](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-02-code-analysis/phase.md), [03](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-03-compliance-review/phase.md), [04](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-04-specification/phase.md), [05](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-05-implementation/phase.md), [06](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-06-close-out/phase.md) |
| Decisions | [decisions.md](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/decisions.md); the 20 ADRs in [adrs/](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/adrs/) |
| Close-out seeds | [technical](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-06-close-out/doc-technical.md), [business](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-06-close-out/doc-business.md), [executive](../../bundles/2026-12-19.chesterton_fence_and_dependency_policy/phase-06-close-out/doc-executive.md) |
| Durable store | `.speccen/features/2026-12-19.chesterton_fence_and_dependency_policy/node.md`; decisions and lessons dated 2026-12-19 |
| Specification (intent) | [specification.html](./specification.html) |

---

Reference for bundle 2026-12-19.chesterton_fence_and_dependency_policy. Full version: [reference.html](./reference.html).
