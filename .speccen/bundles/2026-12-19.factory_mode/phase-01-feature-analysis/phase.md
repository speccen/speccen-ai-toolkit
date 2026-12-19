---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: A factory mode that runs phases 01–08 unattended, turns every stop into decide, end unfinished or out of scope, adds retrospective repair, and ends with a draft PR
---

<a id="phase-top"></a>
# Factory mode — Feature Analysis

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

**Kind:** feature (the session-start Work kind, log.md 14:26; the brief adds a new run mode, a new loop and a new end of run).

This is part 3 of 3 of the run-modes redesign. It depends on part 1, #61 (modes, `--mode`, `repairs:`, `decisions.md`), and part 2, #62 (precedence, fence, dependency policy). Both are merged and graduated (durable store: [run modes](../../../features/2026-12-19.run_modes/node.md), [Chesterton fence and dependency policy](../../../features/2026-12-19.chesterton_fence_and_dependency_policy/node.md)). The brief says its decisions "are settled and should not be re-asked" ([brief](../files/gh-63-factory-mode.md), header). The request has four parts:

1. **The `factory` mode** (brief §2.1). A fifth mode, today reserved and refused (governing skill → Configuration). It runs **phases 01 to 08** with the AI as the Architect's delegate, so nothing waits for the Architect; the Architect reviews afterwards, on a draft PR. It starts only from `speccen:start --mode factory --brief <issue-url | file> ['<feature-name>']`, never from config; a manual start and a bot start look the same. It asks no questions at session start: every answer comes from the parameters and the config, and a missing item ends the run unfinished at Phase 00, naming the item. The resume confirmation is skipped. `lock: true` is in effect. Every run ends **finished** or **unfinished**; neither waits.
2. **Every stop becomes decide, end unfinished or out of scope** (brief §2.2): the eight stop conditions each get a factory outcome — an open material decision takes the proposed answer (`MATERIAL — unconfirmed`); the ADR beats the brief; the newer decided ADR beats an older one ([DD-3](../decisions.md#dd-3)); a dependency within `dependency-policy.yaml` is added as a binding decision, otherwise designed around or the run ends unfinished; a deviation may change **how**, never **what** (no descoping); repair budgets exhausted, a check the host cannot run, or an action outside the allowlist end the run unfinished. The allowlist: push to the run's own branch, open a draft PR, comment on that PR or its issue. The fence: comply, or end unfinished with the fence question.
3. **Repair loops** (brief §2.3): gate repair (`repairs.gate`), test repair (`repairs.tests`) and the new **retrospective repair** (`repairs.retrospective`). In factory Phase 07 always runs, in a fresh context, after 05 and **before 06**; an in-scope HIGH or CRITICAL finding, while budget is left, updates the spec (a decision per finding), reopens Phase 04 (or 03 when an ADR is involved), then 05 and 07 again, in the same bundle and branch. A loop gives up when its budget runs out, when the same finding comes back after its fix, or when a fix would cross a fence or weaken the requirements. Out-of-scope findings and MEDIUM-and-below go into the PR description. Then 06, then 08, then the draft PR. Retrospective repair is factory only; in every other mode 07 stays an optional pass that changes nothing.
4. **The draft PR is the review** (brief §2.4). Always a draft. Its description links the decisions (`MATERIAL — unconfirmed` first), placeholder ADRs, fence records and fence questions, each iteration's Retrospective findings and the spec changes they caused, out-of-scope findings, the Reference and, for an unfinished run, the reason. An override re-enters Phase 03 through the ADR Protocol.

**Done when:** open — Phase 04 (working hypothesis [H-1 | What "done" means for the factory mode](#h-1)).

### Domain Context

speccen's governing workflow: the session start, the run modes and their configuration, delegated execution (decision basis, gate test, stop conditions, the end of a run), the phase-to-skill map and its order, and the optional passes 07 and 08. The capability served is **running speccen in an automated software factory** — started by hand or by a bot (for example Orca ADE), with nobody at the keyboard — and **catching what the plan itself got wrong** before the Architect sees the result. The problems it solves (brief §1): every delegated mode eventually waits for the Architect (a hard stop, a session-start question, a resume confirmation), and in a factory nobody answers; the Retrospective reports findings but changes nothing, and runs only on request.

### Scope

**In scope** (brief §2, §5):
- `factory` as a valid mode, started only by `--mode factory --brief …`, never from config; the start parameters; no session-start questions; Phase 00 end; resume without confirmation; `lock: true` in effect;
- the factory outcome of each of the eight stop conditions, the allowlist of external actions, and the fence in factory;
- finished and unfinished ends, each with a committed, resumable bundle and a draft PR (narrowed for a Phase 00 end by [DD-2](../decisions.md#dd-2));
- the order 05 → 07 → 06 → 08 in factory; 07 in a fresh context every iteration; retrospective repair with its trigger, spec update, re-entry point, budget and give-up rules; out-of-scope and MEDIUM-and-below findings reported;
- the draft PR and its description;
- the files the brief names (§5): `commands/start.md`, the governing skill (Session Start Protocol, resume, delegated execution, phase map and order), the delegated-execution reference (stop conditions, gate test, end of run), `sdd-retrospective`, `sdd-specification`, `sdd-implementation`, `sdd-close-out`, `sdd-reference`.

**Out of scope** (brief §3): the bot itself (how it provides the brief, where it relays the PR and the reports); running `sdd-reconcile` automatically. Also out: a cost or time cap per run ([DD-4](../decisions.md#dd-4)). Settled decisions of the brief are not asked again.

**Unclear** — each an open item with the phase that settles it: how factory is remembered on resume ([O-2](#o-2)); the sources of the session-start answers ([O-3](#o-3)); the fresh context of 07 ([O-4](#o-4)); where the review round goes ([O-5](#o-5)); the config version ([O-6](#o-6)); recognising a returning finding ([O-7](#o-7)); what stays with the Architect in factory ([O-8](#o-8)); a host without a remote or the PR tool ([O-9](#o-9)); `--brief` in other modes ([O-10](#o-10)); the repository's checks ([O-1](#o-1)); stale paths in the brief ([O-11](#o-11)); acceptance ([O-12](#o-12)).

### Key Concepts & Terminology

| Term | As the brief uses it |
|---|---|
| **factory** | the mode that "runs the complete flow, **phases 01 to 08**, by the AI agent with the speccen skills" so that "**nothing ever waits for the Architect**" (brief §2.1) |
| **automated software factory** | the setting: speccen "started by hand or by a bot (for example Orca ADE), with nobody at the keyboard" (brief §1) |
| **brief** | the `--brief <issue-url \| file>` parameter: the request a factory run works from (brief §2.1) |
| **Phase 00** | the session start of a factory run, before Phase 01; a missing start item ends the run "unfinished at Phase 00" (brief §2.1); what it leaves: [DD-2](../decisions.md#dd-2) |
| **finished / unfinished** | the two ends of every factory run; "Neither waits, and both leave a committed, resumable bundle and a draft PR" (brief §2.1) |
| **end unfinished** | the factory outcome that replaces a hard stop: the run ends, with its reason, findings and fence question if any (brief §2.2, §2.3) |
| **allowlist** | the only external actions a run takes: push to the run's own branch, open a **draft** PR, comment on that PR or its issue (brief §2.2, row 7) |
| **descoping** | weakening or removing an acceptance scenario; never allowed — it ends the run unfinished (brief §2.2, rows 4 and 6) |
| **how / what** | a factory deviation "may change **how**, never **what**" (brief §2.2, row 4) |
| **repair loop** | a bounded self-fixing loop: gate repair, test repair, retrospective repair (brief §2.3) |
| **retrospective repair** | the loop that turns an in-scope HIGH or CRITICAL Retrospective finding into a spec update and a new 04 (or 03) → 05 → 07 iteration (brief §2.3) |
| **in-scope / out-of-scope finding** | in scope: introduced by the change; out of scope: "a HIGH issue in code the change touched but didn't introduce" — reported only (brief §2.3) |
| **fresh context** | the Retrospective "sees the bundle and the code, not the delegate's reasoning" (brief §2.3) |
| **draft PR** | the run's pull request, always a draft; "marking it ready is the Architect's call"; its description is the review surface (brief §2.4) |
| **gives up** | a repair loop ends the run unfinished: budget used, the same finding back after its fix, or a fix that would cross a fence or weaken the requirements (brief §2.3) |
| **delegate**, **delegated mode** | the AI in the Architect's seat; today `supervised` and `autonomous` (governing skill → Configuration) |

<a id="hypotheses"></a>
## Working Hypotheses

<a id="h-1"></a>
**H-1 — What "done" means for the factory mode.** `factory` is a valid mode in the governing skill, the configuration reference and `commands/start.md`, startable only by `--mode factory --brief …`; the delegated-execution reference gives each stop condition its factory outcome and the allowlist; the phase map states the order 05 → 07 → 06 → 08 for factory; `sdd-retrospective`, `sdd-specification`, `sdd-implementation`, `sdd-close-out` and `sdd-reference` state their factory behaviour (always-run 07, fresh context, retrospective repair, reopening 04/03, the draft PR); the repository's existing checks pass. *Confirms:* the Phase 04 acceptance scenarios cover each point. *Refutes:* the Architect names a different end point. *Settles in:* Phase 04 (from [01/1 | When is the factory mode change done?](#interview)).

<a id="h-2"></a>
**H-2 — The bundle records `factory`, but only `--mode factory` runs it.** The bundle's `speccen-config.yaml` records `mode: factory` at creation, as it records every Mode answer, so a resume knows the run's mode. A file value `factory` counts only when the session was started with `--mode factory`; read without it, it is an invalid value and the run is `interactive` (the fail-safe), so config alone never starts or continues a factory run. A resume with `--mode factory` on a bundle whose mode is not `factory` is reported and ignored, as the active decision [2026-12-19.mode_parameter_at_bundle_creation](../../../decisions/2026-12-19.mode_parameter_at_bundle_creation.md) says for every other `--mode`. *Confirms:* Phase 02 finds no other place the run's mode is kept, and Phase 03 decides this way. *Refutes:* Phase 03 chooses another record (for example `STATE.md`). *Settles in:* Phase 02 (facts), Phase 03 (decision) (from [01/6 | How does a resumed factory run know it is a factory run, when config never starts factory?](#interview)).

<a id="h-3"></a>
**H-3 — The session-start answers come from the parameters, the brief and the config.** Name: the parameter, else the brief's title ([DD-1](../decisions.md#dd-1)). Id prefix: today's date (the default). Work kind: Phase 01 sets it from the brief, as it settles the first guess in every mode. Test level: the effective project `tests` (default `full`), never `none` without the Architect. Base branch: the branch checked out at the start; the run creates its own branch from it. New or resume: a bundle whose id matches is resumed. *Confirms:* Phase 03 decides each source. *Refutes:* Phase 02 finds an answer that has no source in the parameters or the config. *Settles in:* Phase 03 (from [01/7 | Where does each session-start answer come from in factory?](#interview)).

<a id="h-4"></a>
**H-4 — The fresh context of 07 is a subagent unit.** The Retrospective's review already runs as a subagent unit (project config, `retrospective` → "the review runs as a subagent"); in factory it must, so the review sees the bundle and the code and not the delegate's reasoning. A host that cannot run subagents cannot give a fresh context: stop condition 8, so the factory run ends unfinished. *Confirms:* Phase 02 finds the Retrospective's subagent unit and what its work order passes. *Refutes:* the work order carries the delegate's reasoning, or Phase 03 accepts another fresh context. *Settles in:* Phase 02 (facts), Phase 03 (decision) (from [01/8 | What gives the Retrospective a fresh context, and what if the host cannot?](#interview)).

<a id="h-5"></a>
**H-5 — The review round moves to the draft PR.** In `supervised` and `autonomous` the run ends with a report and an offered review round in the session. In factory nobody is in the session: the PR description carries the report's tables, and the review round happens when the Architect answers on the PR or in a later session (an `interactive` resume of the bundle). `STATE.md` records `finished` or `unfinished` and the reason. *Confirms:* Phase 03 decides this. *Refutes:* Phase 03 keeps the round in the session. *Settles in:* Phase 03 (from [01/9 | Where does the end-of-run review happen in factory?](#interview)).

<a id="h-6"></a>
**H-6 — The config version stays 6.** `factory` is a new value of an existing key (`mode`), and `repairs.retrospective` already exists (active decision [2026-12-19.repairs_retrospective_key_added_now](../../../decisions/2026-12-19.repairs_retrospective_key_added_now.md)); no key is added, so the version stays `6`. Only comments change ("factory only; no mode reads it yet"). *Confirms:* Phase 02 finds that the version counts keys only. *Refutes:* factory needs a new key. *Settles in:* Phase 02 (facts), Phase 03 (decision) (from [01/10 | Does factory raise the config version?](#interview)).

<a id="h-7"></a>
**H-7 — A returning finding is recognised by its location and rule.** The Retrospective gives each finding a location (file, symbol) and the rule or reference it breaks. A finding of iteration N+1 with the same rule at the same location (or the same symbol) as a finding fixed in iteration N is "the same finding back", and the loop gives up. *Confirms:* Phase 02 finds what a Retrospective finding records. *Refutes:* findings have no stable location or rule. *Settles in:* Phase 02 (facts), Phase 03 (decision) (from [01/11 | How does the run know the same finding came back after its fix?](#interview)).

<a id="h-8"></a>
**H-8 — Factory keeps every Architect-only item except starting 07 and 08.** Of "What stays with the Architect", factory takes only item 4 in part: it starts Phases 07 and 08 (the brief makes them part of the run), never `sdd-reconcile` or `sdd-remove-bundle`. Every other item stays the Architect's, and in factory it resolves without waiting: ADRs stay placeholders; discretionary promotions are proposed in the PR and left pending; a waiver, test level `none`, a skipped phase or a set-aside extension requirement are never taken — where one would be needed, the run ends unfinished. *Confirms:* Phase 03 decides this. *Refutes:* — . *Settles in:* Phase 03 (from [01/12 | Which Architect-only items does factory take, and how do the rest resolve without waiting?](#interview)).

<a id="h-9"></a>
**H-9 — A run that cannot open the draft PR still ends, with the bundle committed and pushed.** Opening a PR needs a remote and a PR tool (for example `gh`). Without them, the run still ends finished or unfinished, commits the bundle and the code on its own branch, and its report says why no PR exists. *Confirms:* Phase 03 decides it. *Refutes:* Phase 03 makes the PR a required check (stop condition 8 → end unfinished, which still needs the PR). *Settles in:* Phase 03 (from [01/12](#interview), raised with [O-9](#o-9)).

<a id="open-items"></a>
## Open Questions

<a id="o-1"></a>
- **O-1 — Which checks does this repository run?** (tests, evals, validators, guardrails, CI) — for the Done-when and the Test Plan at test level `light`. *Settles in:* Phase 02 (facts in the code).
<a id="o-2"></a>
- **O-2 — How factory is remembered on resume** — [H-2](#h-2). *Settles in:* Phase 02 / Phase 03.
<a id="o-3"></a>
- **O-3 — The source of each session-start answer** — [H-3](#h-3). *Settles in:* Phase 03.
<a id="o-4"></a>
- **O-4 — The fresh context of the Retrospective** — [H-4](#h-4). *Settles in:* Phase 02 / Phase 03.
<a id="o-5"></a>
- **O-5 — Where the end-of-run review happens** — [H-5](#h-5). *Settles in:* Phase 03.
<a id="o-6"></a>
- **O-6 — The config version** — [H-6](#h-6). *Settles in:* Phase 02 / Phase 03.
<a id="o-7"></a>
- **O-7 — Recognising "the same finding came back"** — [H-7](#h-7). *Settles in:* Phase 02 / Phase 03.
<a id="o-8"></a>
- **O-8 — What stays with the Architect in factory** — [H-8](#h-8). *Settles in:* Phase 03.
<a id="o-9"></a>
- **O-9 — A host with no remote or no PR tool** — [H-9](#h-9). *Settles in:* Phase 03.
<a id="o-10"></a>
- **O-10 — Is `--brief` accepted outside factory?** The brief defines it for factory only. *Settles in:* Phase 03.
<a id="o-11"></a>
- **O-11 — Paths in the brief that predate part 1's renames.** The brief cites `references/autonomous-execution.md` and a governing-skill section "Autonomous Execution"; part 1 renamed them (durable store: [2026-12-19.delegated_reference_files_renamed](../../../decisions/2026-12-19.delegated_reference_files_renamed.md)). Phase 02 maps each cited path to the current file. *Settles in:* Phase 02.
<a id="o-12"></a>
- **O-12 — Acceptance** — [H-1](#h-1). *Settles in:* Phase 04.

No open question blocks Phase 02: the area is named (brief §5: `commands/start.md`, the governing skill, the delegated-execution reference and five phase skills).

<a id="interview"></a>
## Interview

**Round 1** — answered under delegation (autonomous), log.md 14:31. Every question is on the frontier: none depends on another.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | When is the factory mode change done? | — | the skills, the command and the config reference state the four parts; the existing checks pass | hypothesis: [H-1](#h-1) — settles in Phase 04 |
| 01/2 | Is the feature name a required parameter of a factory start? | — | no; it defaults to the brief's title | delegate: as proposed — basis: brief §2.1 (`['<feature-name>']`) — [DD-1](../decisions.md#dd-1) (local) |
| 01/3 | What does a run that ends unfinished at Phase 00 leave behind? The brief says both "ends unfinished at Phase 00" and "both leave a committed, resumable bundle and a draft PR". | — | binding (B-5) — record as ADR: nothing; one report in the session output names each missing item | delegate: as proposed, `MATERIAL — unconfirmed` — basis: brief §2.1, §2.2 row 7; bundle id rule — [DD-2](../decisions.md#dd-2) — ADR for Phase 03 |
| 01/4 | In factory, does a newer decided ADR win over an older one without a recorded relation? The brief says "the newer decided ADR wins"; the active decision says only with a **Supersedes** row or a scoped override. | — | binding (B-1, B-6) — record as ADR: the active decision holds; an unrecorded contradiction ends unfinished with the fence question | delegate: as proposed, `MATERIAL — unconfirmed` — basis: Fences → Precedence; active decision `2026-12-19.newer_adr_wins_only_with_recorded_relation`; brief §2.2 Fence — [DD-3](../decisions.md#dd-3) — ADR and fence record for Phase 03 |
| 01/5 | Does this version add a cost or time cap per run? | — | binding (B-5) — record as ADR: no; the repair budgets bound the loops; an outside cap resumes from the last phase commit | delegate: as proposed, `MATERIAL — unconfirmed` — basis: brief §4, §2.3 — [DD-4](../decisions.md#dd-4) — ADR for Phase 03 |
| 01/6 | How does a resumed factory run know it is a factory run, when config never starts factory? | — | the bundle file records `mode: factory`; it counts only with `--mode factory` | hypothesis: [H-2](#h-2) — settles in Phase 02 / 03 |
| 01/7 | Where does each session-start answer come from in factory? | — | parameters, brief title, defaults and project config, as listed | hypothesis: [H-3](#h-3) — settles in Phase 03 |
| 01/8 | What gives the Retrospective a fresh context, and what if the host cannot? | — | a subagent unit; without subagents, end unfinished (stop 8) | hypothesis: [H-4](#h-4) — settles in Phase 02 / 03 |
| 01/9 | Where does the end-of-run review happen in factory? | — | in the draft PR; `STATE.md` records finished or unfinished | hypothesis: [H-5](#h-5) — settles in Phase 03 |
| 01/10 | Does factory raise the config version? | — | no; no new key | hypothesis: [H-6](#h-6) — settles in Phase 02 / 03 |
| 01/11 | How does the run know the same finding came back after its fix? | — | same rule at the same location or symbol | hypothesis: [H-7](#h-7) — settles in Phase 02 / 03 |
| 01/12 | Which Architect-only items does factory take, and how do the rest resolve without waiting? | — | only starting 07 and 08; the rest stay pending or end the run unfinished | hypotheses: [H-8](#h-8), [H-9](#h-9) — settle in Phase 03 |

For Phase 02, not asked: where the brief's cited paths point now ([O-11](#o-11)); which checks the repository runs ([O-1](#o-1)).

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| [DD-2](../decisions.md#dd-2) | [DD-2 \| A run that ends unfinished at Phase 00 writes nothing] | B-5 |
| [DD-3](../decisions.md#dd-3) | [DD-3 \| In factory, a newer decided ADR wins only with a recorded relation] | B-1, B-6 |
| [DD-4](../decisions.md#dd-4) | [DD-4 \| No cost or time cap per run in this version] | B-5 |

<a id="outcome"></a>
## Outcome

A feature with four parts: a `factory` mode that runs phases 01–08 unattended from `--mode factory --brief …`; a factory outcome for each of the eight stop conditions (decide, end unfinished or out of scope, with an allowlist of external actions); three repair loops, including retrospective repair with 07 always run before 06 in a fresh context; and a draft PR as the review surface. Phase 02 maps where each rule lands in the command and the skills and settles the facts behind H-2, H-4, H-6, H-7 and O-1, O-11.
