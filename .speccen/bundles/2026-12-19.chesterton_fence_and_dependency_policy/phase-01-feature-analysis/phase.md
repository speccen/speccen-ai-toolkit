---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: Protect decided ADRs with a Chesterton fence check, add ADR precedence rules, and let a committed dependency policy say which dependencies the delegate may add
---

<a id="phase-top"></a>
# Chesterton fence and dependency policy — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="feature-description"></a>
## Request Description

### Request Summary

**Kind:** feature (the session-start Work kind, log.md 11:28; the brief adds a record type, precedence rules and a new committed file).

This is part 2 of 3 of the run-modes redesign. It depends on part 1, #61 (run modes, `decisions.md`), which is merged and graduated (durable store: [run modes](../../../features/2026-12-19.run_modes/node.md)). The brief says its decisions "are settled and should not be re-asked" ([brief](../files/gh-62-chesterton-fence-and-dependency-policy.md), header). The request has three parts:

1. **ADR precedence** (brief §2.1). An ADR beats the brief. A newer decided ADR beats an older one. A pending (in-flow) ADR never beats a decided ADR. In `interactive` and `guided`, the Architect can still override an earlier ADR through the ADR Protocol. In `supervised` and `autonomous`, a conflict stays a stop: precedence tells the delegate which side it must comply with, and it does not let the delegate settle the conflict.
2. **The Chesterton fence check** (brief §2.2). Every decision that touches a decided ADR gets a **fence record**, a decision type in `decisions.md`, in every mode. The record holds: which fence (the ADR and its decision), why it stands (the ADR's **Why**, quoted), whether the decision crosses it (yes or no, with evidence), and the outcome:

   | | `interactive` / `guided` | `supervised` / `autonomous` |
   |---|---|---|
   | does not cross | recorded, carry on | recorded, carry on |
   | crosses, a compliant answer exists | the Architect chooses: comply, **bypass** or **override** | the delegate complies and records it |
   | crosses, nothing complies | the Architect chooses: **bypass** or **override** | **stop** with a fence question |

   **Bypass** is the existing scoped override: a one-time exception for this bundle that graduates at close-out, while the ADR still stands. **Override** supersedes the ADR through the ADR Protocol: the new ADR gets a `Supersedes` row and the old one is marked superseded. The delegate never bypasses or overrides. A fence question is a record in the bundle, never a placeholder ADR, and never becomes basis. The check runs in Phase 03 (the ADR check), Phase 04 (plan decisions and acceptance scenarios), Phase 05 (deviations) and Phase 06 (graduation must not contradict a decided ADR). The gate test of every phase re-checks every new decision and placeholder ADR against the decided ADRs; a crossing without the Architect's recorded choice fails the gate, and a repair cannot change an ADR, so a delegated run stops. Phase 07's delegation audit checks afterwards that no code or decision crossed a fence.
3. **A dependency policy** (brief §2.3): `.speccen/dependency-policy.yaml`, generated at session start as a placeholder with every rule commented out and examples. With no active rules it allows no new dependency (fail-safe). In `supervised` and `autonomous`, a dependency the policy allows is added and recorded as a binding decision with a placeholder ADR; any other new dependency is a stop, as today. In `interactive` and `guided`, the Architect decides and the policy is shown as guidance. The brief gives a draft of the generated file (`registries`, `licences`, `min_age_days`, `pin`, `max_new_per_run`, `deny`, `allow`, `dev`).

**Done when:** open — Phase 04 (working hypothesis [H-1 | What "done" means for the fence and the dependency policy](#h-1)).

### Domain Context

speccen's governing workflow: the ADR Protocol, the binding-decision rules, the decision basis and stop conditions of a delegated mode, the gate test, and the durable store's standing decisions. The capability served is **protecting a decided ADR until someone states why it stands and chooses, on the record, to keep it or move it** (Chesterton's fence: do not remove a fence before you know why it was put up), and **letting the Architect say in advance which dependencies the delegate may add**. The problems it solves (brief §1): nothing makes anyone state why an ADR stands before crossing it; nothing stops a newer pending placeholder from overruling a decided ADR; the conflict rules have no precedence; and a new dependency is always a hard stop, with no way to allow some in advance. It prepares part 3 (#63, `factory`), which must resolve conflicts, fences and dependencies without waiting.

### Scope

**In scope** (brief §2, §4):
- the precedence rules and their place in the conflict stops (stop condition 2);
- the fence record as a decision type in `decisions.md`, in every mode, and its four fields;
- the outcomes per mode; bypass (scoped override) and override (superseding through the ADR Protocol, `Supersedes` row, old ADR marked superseded);
- the fence question as a bundle record, never a placeholder ADR and never basis;
- the check in Phases 03, 04, 05 and 06, the re-check in every phase's gate test, and Phase 07's audit;
- `.speccen/dependency-policy.yaml`: generated at session start, every rule commented, fail-safe with no active rules; used by the delegate in `supervised` and `autonomous` (an allowed dependency is a binding decision with a placeholder ADR; otherwise a stop) and shown as guidance in `interactive` and `guided`;
- the ADR template and the `decisions.md` record format, and the skills the brief names (§4): the governing workflow, the delegated-execution reference, `sdd-code-analysis`, `sdd-compliance-review`, `sdd-specification`, `sdd-implementation`, `sdd-close-out`, `sdd-retrospective`.

**Out of scope** (brief §3): how `factory` resolves conflicts, fences and dependencies without waiting (#63). Settled decisions of the brief are not asked again.

**Unclear** — each an open item with the phase that settles it: where the quoted "Why" comes from for a bundle ADR ([O-2](#o-2)); how an older ADR is marked superseded under Invariant 4 ([O-3](#o-3)); how fence records are numbered ([O-4](#o-4)); the config version ([O-5](#o-5)); what "touches" means ([O-6](#o-6)); the repository's checks ([O-1](#o-1)); stale paths in the brief ([O-7](#o-7)); acceptance ([O-8](#o-8)).

### Key Concepts & Terminology

| Term | As the brief uses it |
|---|---|
| **fence** | a decided ADR: it "stands for a reason, even when that reason is no longer visible from the code" (brief §1); which ADRs count: [DD-1](../decisions.md#dd-1) |
| **Chesterton fence check** | the check, for every decision that touches a decided ADR, of why the ADR stands and whether the decision crosses it (brief §2.2) |
| **fence record** | "a decision type in `decisions.md`, in **every mode**" with four parts: which fence, why it stands, does the decision cross it, outcome (brief §2.2) |
| **Why** | the ADR's reason, "quoted, not paraphrased" (brief §2.2); its source for a bundle ADR: [H-2](#h-2) |
| **crosses** | the decision goes against the ADR's decision (brief §2.2) |
| **comply** | choose an answer that does not cross the fence (brief §2.2) |
| **bypass** | "the existing scoped override: a one-time exception for this bundle, which graduates at close-out. The ADR still stands." (brief §2.2) |
| **override** | "supersedes the ADR through the ADR Protocol. The new ADR gets a `Supersedes` row, and the old one is marked superseded." (brief §2.2) |
| **fence question** | the stop a delegated run makes when nothing complies: "ADR-x stands because …; this needs …; keep the fence or move it?" — "a record in the bundle, not a placeholder ADR" that "never becomes basis" (brief §2.2) |
| **precedence** | which side of a conflict wins: ADR over brief, newer decided ADR over older, never pending over decided (brief §2.1) |
| **pending (in-flow) ADR** | a `status: PENDING` ADR, for example a binding placeholder written by the delegate (brief §1, §2.1) |
| **dependency policy** | `.speccen/dependency-policy.yaml`, the committed rules for which new dependencies the delegate may add (brief §2.3) |
| **active rule** | a policy rule that is not commented out; with none, no new dependency is allowed (brief §2.3) |
| **delegate**, **delegated mode** | the AI in the Architect's seat; `supervised` and `autonomous` (governing skill → Configuration) |

<a id="hypotheses"></a>
## Working Hypotheses

<a id="h-1"></a>
**H-1 — What "done" means for the fence and the dependency policy.** The governing skill, the delegated-execution reference and the phase skills the brief names state the precedence rules, the fence record and its outcomes per mode, the check points and the gate re-check; the ADR template and the `decisions.md` format carry what the fence record and an override need; Session Start generates `.speccen/dependency-policy.yaml` from a template matching the brief's draft, and stop condition 3 reads the policy; the repository's existing checks pass. *Confirms:* the Phase 04 acceptance scenarios cover each point. *Refutes:* the Architect names a different end point. *Settles in:* Phase 04 (from [01/1 | When is the fence and dependency-policy change done?](#interview)).

<a id="h-2"></a>
**H-2 — The quoted "Why" is the decision's Why row, or a bundle ADR's Context row.** A durable-store decision has a **Why** row (for example `.speccen/decisions/2026-12-19.decisions_file_type_renamed.md`); the bundle ADR template has **Context**, **Decision** and **Consequences** but no **Why** (governing skill → ADR Protocol). So the fence record quotes the **Why** row of a durable decision and the **Context** row of a bundle ADR. An ADR with no stated reason is recorded as "no reason recorded" and still stands. *Confirms:* Phase 02 finds no other reason field in the ADRs and decisions the skills write. *Refutes:* a reason field exists elsewhere, or Phase 03 decides to add a **Why** row to the ADR template. *Settles in:* Phase 02 (the formats), Phase 03 (the decision) (from [01/2 | What text is the quoted "Why" for a bundle ADR, which has no Why row?](#interview)).

<a id="h-3"></a>
**H-3 — "Marked superseded" appends; it never overwrites.** For a durable decision, superseding already exists: `status: superseded` and a **Superseded by** row (for example `.speccen/decisions/2026-11-11.fix_budget_ceiling_10.md`), and Invariant 4 allows it ("Durable entries are superseded, never deleted"). For a bundle ADR, Invariant 4 forbids overwriting the file, so the mark is appended below the decision, as a compliance response is today. *Confirms:* Phase 02 finds that the skills already append to ADR files and nowhere rewrite them. *Refutes:* Phase 03 chooses another way to mark it. *Settles in:* Phase 02 (the facts), Phase 03 (the decision) (from [01/4 | How is the older ADR "marked superseded" when Invariant 4 forbids overwriting an ADR file?](#interview)).

<a id="h-4"></a>
**H-4 — Fence records share the decision record but are told apart.** The brief makes the fence record "a decision type in `decisions.md`, in every mode", so an `interactive` or `guided` bundle gets a `decisions.md` too, which today exists only in a delegated mode (delegated-execution → Decisions record). A fence record carries its own id (for example `F-<n>`) or a type row on a `DD-<n>`. *Confirms:* Phase 03 chooses one of the two. *Refutes:* — . *Settles in:* Phase 03 (from [01/8 | How are fence records numbered in decisions.md?](#interview)).

<a id="h-5"></a>
**H-5 — The dependency policy does not change the config version.** `.speccen/dependency-policy.yaml` is a new file with its own `version: 1` (brief draft), not a key of `speccen-config.yaml`, so the config version stays `6`. *Confirms:* Phase 02 finds that the config version counts only `speccen-config.yaml` keys (config-upgrade: "When the template gains a key, its `version` goes up by one"). *Refutes:* the version also counts files next to it. *Settles in:* Phase 02 (facts), Phase 03 (decision) (from [01/9 | Does adding the dependency policy raise the config version?](#interview)).

<a id="h-6"></a>
**H-6 — A decision "touches" a decided ADR when it is about what the ADR decides.** It touches the ADR when it is about the same subject, rule or component as the ADR's **Decision** or its **Consequences** (DO / NOT). A decision that touches no ADR needs no fence record. *Confirms:* Phase 03 defines a test a delegate can apply the same way every time. *Refutes:* the test needs a wider net (for example, every decision in a component an ADR names). *Settles in:* Phase 03 (from [01/10 | When does a decision "touch" a decided ADR?](#interview)).

<a id="open-items"></a>
## Open Questions

<a id="o-1"></a>
- **O-1 — Which checks does this repository run?** (tests, evals, validators, guardrails, CI) — for the Done-when and the Test Plan at test level `light`. *Settles in:* Phase 02 (facts in the code).
<a id="o-2"></a>
- **O-2 — The source of the quoted "Why" for a bundle ADR** — [H-2](#h-2). *Settles in:* Phase 02 / Phase 03.
<a id="o-3"></a>
- **O-3 — Marking an older ADR superseded under Invariant 4** — [H-3](#h-3). *Settles in:* Phase 02 / Phase 03.
<a id="o-4"></a>
- **O-4 — Numbering of fence records** — [H-4](#h-4). *Settles in:* Phase 03.
<a id="o-5"></a>
- **O-5 — The config version** — [H-5](#h-5). *Settles in:* Phase 02 / Phase 03.
<a id="o-6"></a>
- **O-6 — What "touches a decided ADR" means** — [H-6](#h-6). *Settles in:* Phase 03.
<a id="o-7"></a>
- **O-7 — Paths in the brief that predate part 1's renames.** The brief cites `references/autonomous-execution.md` and `sdd-compliance-review/references/autonomous.md:32-34`; part 1 renamed the delegated reference files (durable store: [2026-12-19.delegated_reference_files_renamed](../../../decisions/2026-12-19.delegated_reference_files_renamed.md)). Phase 02 maps each cited path and line to the current file. *Settles in:* Phase 02.
<a id="o-8"></a>
- **O-8 — Acceptance** — [H-1](#h-1). *Settles in:* Phase 04.

No open question blocks Phase 02: the area is named (brief §4: the governing workflow, the delegated-execution reference, six phase skills, the ADR template and the `decisions.md` format).

<a id="interview"></a>
## Interview

**Round 1** — answered under delegation (autonomous), log.md 11:31. Every question is on the frontier: none depends on another.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | When is the fence and dependency-policy change done? | — | the skills, templates and records state the three parts; the existing checks pass | hypothesis: [H-1](#h-1) — settles in Phase 04 |
| 01/2 | What text is the quoted "Why" for a bundle ADR, which has no Why row? | — | the **Why** row of a durable decision; the **Context** row of a bundle ADR | hypothesis: [H-2](#h-2) — settles in Phase 02 / 03 |
| 01/3 | Which ADRs are fences? | — | binding (B-1) — record as ADR: every `DECIDED` bundle ADR and every `active` durable decision; never `PENDING`, never `superseded` | delegate: as proposed — basis: brief §2.1, §2.2; Decision basis, source 1 — [DD-1](../decisions.md#dd-1) — ADR for Phase 03 |
| 01/4 | How is the older ADR "marked superseded" when Invariant 4 forbids overwriting an ADR file? | — | durable: `status: superseded` + **Superseded by**; bundle ADR: an appended section | hypothesis: [H-3](#h-3) — settles in Phase 02 / 03 |
| 01/5 | When is the dependency policy generated for a project already at config version 6? | — | binding (B-1) — record as ADR: at Session Start Step 0, whenever the file is missing, whatever the version | delegate: as proposed — basis: brief §2.3; store: run modes `active` — [DD-2](../decisions.md#dd-2) — ADR for Phase 03 |
| 01/6 | Can a bundle or personal file widen the dependency policy? | — | binding (B-1, B-3) — record as ADR: no; only the committed project file sets the policy | delegate: as proposed, `MATERIAL — unconfirmed` — basis: brief §2.3 (one committed file); the fail-safes — [DD-3](../decisions.md#dd-3) — ADR for Phase 03 |
| 01/7 | What does the delegate do when it cannot check a policy rule on this host? | — | binding (B-1) — record as ADR: the rule counts as not met; the run stops and names the rule | delegate: as proposed — basis: brief §2.3; stop condition 8 — [DD-4](../decisions.md#dd-4) — ADR for Phase 03 |
| 01/8 | How are fence records numbered in `decisions.md`? | — | their own id, or a type row on a `DD-<n>` | hypothesis: [H-4](#h-4) — settles in Phase 03 |
| 01/9 | Does adding the dependency policy raise the config version? | — | no; the policy file has its own `version: 1` | hypothesis: [H-5](#h-5) — settles in Phase 02 / 03 |
| 01/10 | When does a decision "touch" a decided ADR? | — | when it is about the subject, rule or component of the ADR's Decision or Consequences | hypothesis: [H-6](#h-6) — settles in Phase 03 |

For Phase 02, not asked: where the brief's cited paths and lines point now ([O-7](#o-7)); which checks the repository runs ([O-1](#o-1)).

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| [DD-1](../decisions.md#dd-1) | [DD-1 \| Fences are the decided ADRs of the bundle and the active decisions of the durable store] | B-1 |
| [DD-2](../decisions.md#dd-2) | [DD-2 \| The dependency policy file is generated at session start whenever it is missing] | B-1 |
| [DD-3](../decisions.md#dd-3) | [DD-3 \| Only the committed project file sets the dependency policy] | B-1, B-3 |
| [DD-4](../decisions.md#dd-4) | [DD-4 \| A policy rule the delegate cannot check counts as not met] | B-1 |

<a id="outcome"></a>
## Outcome

A feature with three parts: ADR precedence (ADR over brief, newer decided over older, never pending over decided; conflicts stay stops in a delegated mode), a Chesterton fence record in `decisions.md` in every mode with outcomes per mode and checks in Phases 03–07, and a committed, fail-safe `.speccen/dependency-policy.yaml` that the delegate reads before it adds a dependency. Phase 02 maps where each rule lands in the skills and settles the facts behind H-2, H-3, H-5 and O-1, O-7.
