# Factory mode: unattended 01–08 run with repair loops and a draft PR (part 3 of 3)

*Part 3 of 3 of the run-modes redesign. It depends on part 1, #61 (modes, `--mode`, `repairs:`, `decisions.md`) and part 2, #62 (precedence, fence, dependency policy). The design was settled with the Architect in conversation on 2026-12-19. The decisions below are settled and should not be re-asked.*

## 1. Problem

speccen should run in an **automated software factory**: started by hand or by a bot (for example Orca ADE), with nobody at the keyboard. Every delegated mode today eventually "waits for the Architect", at a hard stop, a session-start question or a resume confirmation, and in a factory nobody answers. There's also no step that catches what the plan itself got wrong: the Retrospective (07) reports findings but changes nothing, and it runs only on request.

## 2. Change

### 2.1 The `factory` mode

`factory` runs the complete flow, **phases 01 to 08**, by the AI agent with the speccen skills. The AI acts as the Architect's delegate, so **nothing ever waits for the Architect**. The Architect's role moves to after the run, to the draft PR, where they adopt or override each decision.

- **Started only by `speccen:start --mode factory --brief <issue-url | file> ['<feature-name>']`**, never from config. A manual start and a bot start look the same to speccen.
- **No questions at session start.** Every answer comes from the parameters and the config (brief, name, work kind, base branch, new or resume). If anything is missing, the run ends unfinished at Phase 00, with the missing item named.
- **The resume confirmation is skipped**, so a bot can resume an unfinished run after the basis has been fixed.
- **`lock: true` is in effect**, so a bundle or local file can't weaken the factory's settings.
- **Every run ends one of two ways, finished or unfinished.** Neither waits, and both leave a committed, resumable bundle and a draft PR.

### 2.2 Every stop becomes decide, end unfinished, or out of scope

| # | Stop condition today | In `factory` |
|---|---|---|
| 1 | open material decision | take the proposed answer, marked `MATERIAL — unconfirmed` |
| 2 | ADR vs brief | **the ADR wins**: build within it and record where the brief was overruled. If nothing within the ADR delivers the brief, **end unfinished** |
| 2 | ADR vs ADR | **the newer decided ADR wins**, recorded with both named. A pending ADR never wins over a decided one |
| 3 | new dependency | **within `dependency-policy.yaml`** (part 2, #62): add it, recorded as a binding decision with a placeholder ADR. Otherwise design around it. If that's not possible, **end unfinished** |
| 4 | deviation beyond implementation detail | may change **how**, never **what**. Weakening or removing an acceptance scenario is descoping, so **end unfinished** |
| 5 | gate test still failing after `repairs.gate` | **end unfinished** |
| 6 | planned test still red after `repairs.tests` | **end unfinished**. **No descoping** |
| 7 | irreversible or external action | only the **allowlist**: push to the run's own branch, open a **draft** PR, comment on that PR or its issue. Merge, force-push, deploy, deleting data, touching other branches and filing issues are never part of a run |
| 8 | host can't run a required check | **end unfinished** |

**Fence (part 2, #62) in `factory`:** comply, or, if nothing complies, end unfinished with the fence question. The delegate never bypasses or overrides.

### 2.3 Repair loops, including retrospective repair

`factory` is a self-fixing flow with three **repair loops**, budgeted by `repairs:` (part 1, #61):

| Repair loop | Repairs | Triggered by | Budget |
|---|---|---|---|
| gate repair | a phase's records and documents | a failing gate test | `repairs.gate` |
| test repair | the code in Phase 05 | a planned test still red | `repairs.tests` |
| **retrospective repair** | the spec, then the code | an in-scope **HIGH or CRITICAL** Retrospective finding | `repairs.retrospective` |

```
start (--mode factory --brief …)
  → 01 → 02 → 03 → 04 → 05 ─┐   each phase: gate repair · 05: test repair
                            ▼
                    07 Retrospective (always runs, fresh context)
                            │
     in-scope HIGH/CRITICAL? ── yes, budget left → spec update (a decision per finding) → 04 (or 03) → 05 → 07
                            │
                            no → 06 Close-out → 08 Reference → draft PR
  any repair loop gives up → end unfinished (reason, findings, fence question if any) → draft PR
```

- **07 always runs in `factory`, and before 06.** Close-out graduates lessons and writes the audience documents once, on the final iteration. 08 runs after 06.
- **Each Retrospective runs in a fresh context**: it sees the bundle and the code, not the delegate's reasoning. It reviews the whole change every iteration, not only the fixes.
- **A HIGH finding updates the spec, never weakens it.** It reopens Phase 04 (or 03 when an ADR is involved) to add or correct a requirement, acceptance scenario or test. Each change is a decision in `decisions.md` that names its finding. The refactoring runs in the **same bundle and branch**.
- **A repair loop gives up** when its budget runs out, when the same finding comes back after its fix, or when a fix would cross a fence or weaken the requirements.
- **Out-of-scope findings are only reported.** A HIGH issue in code the change touched but didn't introduce goes into the PR description, as input for a new brief, and never starts a repair.
- **MEDIUM and below** go into the PR description.
- **Retrospective repair is `factory` only.** In every other mode, 07 stays an optional pass that reports and changes nothing.

### 2.4 The draft PR is the review

The PR is always a **draft**; marking it ready is the Architect's call. Its description links to: the decisions (with the `MATERIAL — unconfirmed` ones first), placeholder ADRs, fence records and fence questions, the Retrospective findings of each iteration and the spec changes they caused, out-of-scope findings, the Reference, and, for an unfinished run, the reason. An override re-enters Phase 03 through the ADR Protocol, as for any delegated decision.

## 3. Out of scope

- The bot itself (Orca ADE or another): how it provides the brief and where it relays the draft PR and unfinished reports. speccen only takes the parameters and writes the bundle and the PR text.
- Running `sdd-reconcile` automatically. It stays a manual run after factory branches merge into `main`; automating it can be evaluated later.

## 4. Open, to settle in the run

- A cost and/or time cap per run. If one is added, hitting it ends the run unfinished.

## 5. Where to look

- `commands/start.md`, `skills/sdd/sdd-governing-workflow/SKILL.md` (Session Start Protocol, resume, Autonomous Execution, phase map and the order 05 → 07 → 06 → 08)
- `references/autonomous-execution.md`: stop conditions, gate test, end of run
- `sdd-retrospective` (always-run, fresh context, findings feeding back), `sdd-specification` (reopening for an update), `sdd-implementation`, `sdd-close-out`, `sdd-reference`

