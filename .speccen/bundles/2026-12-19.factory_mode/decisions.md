---
type: Decisions
description: Decisions taken under delegation — review, adopt or override
---

# Factory mode — Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — The feature name of a factory start is optional; it defaults to the brief's title

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 13:31 UTC |
| **Question** | Is `'<feature-name>'` a required parameter of `speccen:start --mode factory --brief …`, so that a start without it ends unfinished at Phase 00? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (autonomous): the name is optional. Without it, the name is the brief's title — the issue title for an issue URL, the first `#` heading for a file. Only a brief with no title and no name parameter ends unfinished at Phase 00, naming the missing name. |
| **Basis** | Brief §2.1: the start syntax puts the name in brackets (`['<feature-name>']`), which marks it optional; "Every answer comes from the parameters and the config" — the brief is a parameter. [files/gh-63-factory-mode.md](./files/gh-63-factory-mode.md), named in log.md 14:25. |
| **Alternatives** | require the name — a bot must compose one, and a missing name ends the run although the brief names the work |
| **Materiality** | not material — the brief's brackets decide it |
| **Reach** | local — follows the brief's start syntax; B-1 to B-6 do not hold (the start syntax itself is the brief's rule, not this decision's) |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — A run that ends unfinished at Phase 00 writes nothing

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 13:31 UTC |
| **Question** | The brief says a missing start item ends the run "unfinished at Phase 00", and also that every run "leave[s] a committed, resumable bundle and a draft PR". Before the bundle id is known there is no bundle to commit. Which statement holds for a Phase 00 end? |
| **Interview question** | `01/3` |
| **Decision** | Decided under delegation (autonomous): a Phase 00 end writes nothing — no bundle, no branch, no commit, no PR. It ends with one report in the session output that names each missing or unreadable item. "Both leave a committed, resumable bundle and a draft PR" holds for every run that got past Phase 00. |
| **Basis** | Brief §2.1, both statements quoted in the question; the bundle id needs the name (governing skill → Bundle location and id format), and a bundle cannot be committed before it exists; the allowlist (brief §2.2, row 7) permits a draft PR only on "the run's own branch", which a Phase 00 end has not created. |
| **Alternatives** | create a placeholder bundle and a draft PR for the failed start — writes a bundle with an invented id; comment on the brief's issue — allowed by the allowlist, but not needed for the bot, which reads the session output (brief §3: how the bot relays reports is out of scope) |
| **Materiality** | MATERIAL — unconfirmed — it narrows a stated outcome of the brief (what every run leaves) |
| **Reach** | binding (B-5) — B-5: a lasting limit operators and bots see: a failed start leaves no PR, only the session output |
| **ADR** | written in Phase 03 (Binding decisions for Phase 03) |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — In factory, a newer decided ADR wins only with a recorded relation

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 13:31 UTC |
| **Question** | The brief's stop table says for ADR vs ADR in factory: "the newer decided ADR wins, recorded with both named". The active durable decision [2026-12-19.newer_adr_wins_only_with_recorded_relation](../../decisions/2026-12-19.newer_adr_wins_only_with_recorded_relation.md) says a newer decided ADR wins "only when it records the relation: a **Supersedes** row (override) or a scoped override (bypass)", and otherwise is "a stop (condition 2) in a delegated mode". Which holds in factory? |
| **Interview question** | `01/4` |
| **Decision** | Decided under delegation (autonomous): the active decision holds. In factory a newer decided ADR wins when it records the relation (a **Supersedes** row or a scoped override), and the run records the win with both ADRs named, as the brief asks. A newer ADR that contradicts an older one without that record is a fence crossing with no recorded choice: factory ends unfinished with the fence question. The brief's "newer wins" is read as applying to a recorded relation; where it would go further, the brief is overruled and the bundle records where. |
| **Basis** | Governing skill → Fences → Precedence ("An ADR beats the brief"); the active decision above (decided by the Architect in review round 06/6 of the #62 bundle, after the brief was written: the brief's header dates its design to the conversation of 2026-12-19, #62's review round closed at 14:09); brief §2.2 Fence paragraph: "comply, or, if nothing complies, end unfinished with the fence question. The delegate never bypasses or overrides." A compliant reading of the brief exists, so this is a compliance, not a conflict stop. |
| **Alternatives** | newer always wins by date in factory — crosses the active decision and lets a factory run remove a fence silently, the problem #62 §1 names; stop the run as an ADR-vs-brief conflict (stop condition 2) — not needed while a compliant reading exists |
| **Materiality** | MATERIAL — unconfirmed — it overrules part of the brief's text for one stop row |
| **Reach** | binding (B-1, B-6) — B-1: every later factory run resolves ADR-vs-ADR conflicts this way; B-6: applies the standing decision to a mode it did not yet name |
| **ADR** | written in Phase 03 (Binding decisions for Phase 03); Phase 03 also writes its fence record |
| **Status** | DELEGATED |

<a id="dd-4"></a>
## DD-4 — No cost or time cap per run in this version

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 13:31 UTC |
| **Question** | Brief §4 leaves open "a cost and/or time cap per run. If one is added, hitting it ends the run unfinished." Does this version add one? |
| **Interview question** | `01/5` |
| **Decision** | Decided under delegation (autonomous): no. The run has no cost or time cap of its own; the repair budgets (`repairs.gate`, `repairs.tests`, `repairs.retrospective`) bound its loops. A cap set by the host or the bot that ends the session mid-phase leaves the last phase-boundary commit as the resume point; a factory resume continues from there (H-2). |
| **Basis** | Brief §4 ("If one is added" — optional); brief §2.3: the repair loops are budgeted by `repairs:`; governing skill → Transitions: "The phase-boundary commits are the Architect's revert points." A speccen skill cannot read the cost of its own session on every host, so a cap it cannot measure would make every run end at stop condition 8. Most reversible: a cap can be added later as a new key. |
| **Alternatives** | a `cap:` key with a time or token limit — the skill cannot measure cost on every host; a cap counted in phases or repair attempts — duplicates `repairs:` |
| **Materiality** | MATERIAL — unconfirmed — it settles a scope question the brief left open |
| **Reach** | binding (B-5) — B-5: operators see no in-run budget and must cap a run from outside |
| **ADR** | written in Phase 03 (Binding decisions for Phase 03) |
| **Status** | DELEGATED |
