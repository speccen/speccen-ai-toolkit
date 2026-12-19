---
type: File
description: GitHub issue #62 — Chesterton fence for decided ADRs, ADR precedence, and a dependency policy (part 2 of 3), copied verbatim as the request brief
---

# GH #62 — Chesterton fence for decided ADRs, ADR precedence, and a dependency policy (part 2 of 3)

Source: https://github.com/speccen/speccen-ai-toolkit/issues/62

*Part 2 of 3 of the run-modes redesign. It depends on part 1, #61 (mode names, `decisions.md`). Part 3 (#63, `factory`) depends on this one. The design was settled with the Architect in conversation on 2026-12-19. The decisions below are settled and should not be re-asked.*

## 1. Problem

A decided ADR is a fence: it stands for a reason, even when that reason is no longer visible from the code. Today speccen protects it only in part:

- Phase 03 enforces standing ADRs and records a **scoped override** (`sdd-governing-workflow/SKILL.md:853-855`). Phase 02 reads the store for "fence-awareness". But nothing makes anyone state *why* an ADR stands before deciding to cross it.
- In a delegated mode, the delegate writes binding **placeholder** ADRs (`PENDING`). Nothing explicitly stops a pending ADR from contradicting a decided one, so an in-flow placeholder could overrule a decided ADR just by being newer.
- Conflict rules are incomplete: ADR against ADR and ADR against brief are stops, but there's no precedence rule for when one is needed.
- A new dependency is always a hard stop in a delegated mode. There's no way to say which dependencies the delegate may add on its own.

## 2. Change

### 2.1 Precedence

- **ADR beats brief.** That's the purpose of an ADR.
- **The newer decided ADR beats an older one.**
- **A pending (in-flow) ADR never beats a decided ADR.**
- In `interactive` and `guided`, the Architect can still override an earlier ADR through the ADR Protocol.
- In `supervised` and `autonomous`, conflicts stay stops, as today (`sdd-compliance-review/references/autonomous.md:32-34`). Precedence tells the delegate which side it must comply with; it does not let the delegate settle the conflict.

### 2.2 The Chesterton fence check

Every decision that touches a decided ADR gets a **fence record**, a decision type in `decisions.md`, in **every mode**:

1. **Which fence:** the ADR and its decision.
2. **Why it stands:** the ADR's **Why**, quoted, not paraphrased.
3. **Does the decision cross it?** Yes or no, with evidence.
4. **Outcome:**

| | `interactive` / `guided` | `supervised` / `autonomous` |
|---|---|---|
| does not cross | recorded, carry on | recorded, carry on |
| crosses, a compliant answer exists | the Architect chooses: comply, **bypass** or **override** | the delegate complies and records it |
| crosses, nothing complies | the Architect chooses: **bypass** or **override** | **stop** with a fence question: "ADR-x stands because …; this needs …; keep the fence or move it?" |

- **Bypass** is the existing scoped override: a one-time exception for this bundle, which graduates at close-out. The ADR still stands.
- **Override** supersedes the ADR through the ADR Protocol. The new ADR gets a `Supersedes` row, and the old one is marked superseded.
- **The delegate never bypasses or overrides.** A fence question is a record in the bundle, not a placeholder ADR. It has no `Supersedes` row and never becomes basis.

**Where it is checked:** Phase 03 (main post, the ADR check), Phase 04 (plan decisions and acceptance scenarios), Phase 05 (deviations), Phase 06 (graduation must not contradict a decided ADR). The **gate test** of every phase re-checks every new decision and placeholder ADR against the decided ADRs. A crossing without a recorded choice by the Architect fails the gate, and the repair can't change an ADR, so a delegated run stops. Phase 07's delegation audit checks afterwards that no code or decision crossed a fence anyway.

### 2.3 Dependency policy: `.speccen/dependency-policy.yaml`

- **Always generated** at session start next to `speccen-config.yaml`, and the version-6 upgrade adds it to existing projects. It's a placeholder in which every rule is commented, with examples showing how to configure and use it.
- **With no active rules it allows no new dependency** (fail-safe).
- In `supervised` and `autonomous`: a dependency the policy allows is added and recorded as a binding decision with a placeholder ADR. Otherwise it's a stop, as today.
- In `interactive` and `guided`: the Architect decides, and the policy is shown as guidance.

Draft of the generated file:

```yaml
# speccen dependency policy — committed. Read by the delegate in supervised, autonomous and factory runs.
# A new dependency that this policy does not allow is never added by the delegate.
# In interactive and guided runs the Architect decides; this file is shown as guidance.
#
# With no active rules (everything commented, as generated) NO new dependency is allowed.

version: 1

# Where packages may come from, per ecosystem.
# registries:
#   nuget:  [https://api.nuget.org/v3/index.json]
#   npm:    [https://registry.npmjs.org]
#   pypi:   [https://pypi.org/simple]

# Licences allowed (SPDX ids). Anything else is refused.
# licences: [MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC]

# A version must have been published at least this long ago (guards against fresh supply-chain attacks).
# min_age_days: 14

# Versions must be pinned exactly (no ranges, no floating tags).
# pin: exact

# At most this many new direct dependencies per run.
# max_new_per_run: 2

# Always refused, whatever the rules above say.
# deny:
#   - npm:event-stream
#   - nuget:SomeVendor.*

# Always allowed — still pinned, still recorded as a decision.
# allow:
#   - nuget:Microsoft.Extensions.*
#   - npm:@types/*

# Dev and test-only dependencies: the same rules, unless set here.
# dev:
#   max_new_per_run: 3
```

## 3. Out of scope

- How `factory` resolves conflicts, fences and dependencies without waiting (part 3, #63).

## 4. Where to look

- `skills/sdd/sdd-governing-workflow/SKILL.md`: Gate Enforcement (binding decisions, ADR Protocol), Durable store (fence-awareness, scoped override), Session Start
- `references/autonomous-execution.md`: stop conditions 2 and 3, binding decisions, gate test
- `sdd-code-analysis`, `sdd-compliance-review`, `sdd-specification`, `sdd-implementation`, `sdd-close-out`, `sdd-retrospective`
- the ADR template and the `decisions.md` record format

