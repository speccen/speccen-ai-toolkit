---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# run modes — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — In `guided`, the closing "yes" and the passed gate test start Phase 02

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 09:10 UTC |
| **Question** | In `guided`, does Phase 01 still end with "Is this where we stand?", and do its "yes" and the passed gate test start Phase 02 without a separate go? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (autonomous): yes. `guided` keeps the whole Phase 01 interview, its closing question included — the Architect is present for it. The "yes" confirms the understanding; once the gate test passes, Phase 02 starts with no separate go signal. "not yet" keeps the interview going, as in `interactive`. |
| **Basis** | log.md 10:05 — "in gated, runninh phase 01 and 02 without stopping"; "but phase 01 should hold a interview round to clarify the task, requirement, specification, ..." |
| **Alternatives** | Drop the closing question in `guided`, so the last interview answer is followed directly by the gate test. |
| **Materiality** | `MATERIAL — unconfirmed` (taken under `stops: proceed`) — it sets the 01 → 02 gate of a mode (the phase structure); the basis supports both readings |
| **Reach** | binding (B-1) — every later `guided` run follows this rule for leaving Phase 01 |
| **ADR** | listed for Phase 03 |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — In `guided`, the AI runs the Phase 01 gate test

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 09:10 UTC |
| **Question** | In `guided`, does the AI run the Phase 01 gate test and write it under `## Delegate gate check`, stopping for the Architect if a repair within `repairs.gate` does not pass it? |
| **Interview question** | `01/3` |
| **Decision** | Decided under delegation (autonomous): yes. The Phase 01 gate test runs as in a delegated mode — the Quality Criteria item by item with evidence, the self-check, no verifier (Phase 01 has no code evidence) — and is written under the same heading. A failure is repaired within `repairs.gate`; if it still fails, the run stops and asks the Architect, who is present in `guided`. |
| **Basis** | brief §2.1 — "In `guided`, the gate test replaces the go signal at 01 → 02." |
| **Alternatives** | A lighter check for `guided` with its own heading; or no check, the closing "yes" alone. |
| **Materiality** | not material — the brief decides that the gate test replaces the go signal; the heading and the repair budget follow existing rules |
| **Reach** | binding (B-1) — every later `guided` run leaves Phase 01 this way |
| **ADR** | listed for Phase 03 |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — `--mode` applies only at bundle creation

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 09:10 UTC |
| **Question** | Does `--mode` apply only when a bundle is created, so a different `--mode` on resume is reported in one line and ignored? |
| **Interview question** | `01/4` |
| **Decision** | Decided under delegation (autonomous): yes. `--mode` answers the Mode question at bundle creation and is written to the bundle's `speccen-config.yaml`, like a Mode answer. On resume, a `--mode` equal to the bundle's mode is accepted silently; a different one is reported in one line and ignored — changing a running bundle's mode stays the Architect's edit of the config file. |
| **Basis** | log.md 10:05 — "4: one per flow/run"; brief §2.1 — "The mode is chosen at session start and kept for the whole bundle." |
| **Alternatives** | `--mode` on resume switches the bundle's mode. |
| **Materiality** | material — determined by the basis (one mode per run), not open |
| **Reach** | binding (B-1) — a public parameter of `speccen:start` that later runs and bots rely on |
| **ADR** | listed for Phase 03 |
| **Status** | DELEGATED |

<a id="dd-4"></a>
## DD-4 — `repairs.retrospective` is added now, `factory`-only

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 09:10 UTC |
| **Question** | Is `repairs.retrospective` added in this bundle, although only `factory` (#63) reads it? |
| **Interview question** | `01/8` |
| **Decision** | Decided under delegation (autonomous): yes. The key is part of the v6 `repairs:` block, documented as `factory`-only; no mode reads it until #63. |
| **Basis** | brief §2.2 — the config block lists `retrospective: 2   # 0–5  — factory only, see part 3`. |
| **Alternatives** | Add the key in #63 together with `factory`, needing a v7 config upgrade. |
| **Materiality** | not material — determined by the brief |
| **Reach** | binding (B-1) — a config key later projects and #63 rely on |
| **ADR** | listed for Phase 03 |
| **Status** | DELEGATED |
