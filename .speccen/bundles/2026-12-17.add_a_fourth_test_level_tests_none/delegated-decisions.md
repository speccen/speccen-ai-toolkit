---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# add a fourth test level tests none — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — Kind of request: feature

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 09:42 UTC |
| **Question** | Is the kind of this request feature? |
| **Interview question** | [`01/1`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): feature. |
| **Basis** | Session-start arguments "Work kind: feature" ([log.md](./log.md), 10:38). |
| **Alternatives** | fix — the request removes a limit that blocks small work |
| **Materiality** | not material |
| **Reach** | local — sets no rule beyond this bundle |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — Tests stay the default; no tests is opt-in

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 09:42 UTC |
| **Question** | Do tests stay the default, with no tests as an opt-in? The Architect wrote "this should be an option, but the default one offcourse", which can be read either way. |
| **Interview question** | [`01/2`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): tests stay the default; the no-tests level is chosen only on purpose. |
| **Basis** | The pre-bundle analysis stated this reading ([files/brief-tests-none.md](./files/brief-tests-none.md) §2, "Reading of the request"); the Architect answered its questions without correcting it ([log.md](./log.md), 10:37) and said "yes, go ahead" (10:39). |
| **Alternatives** | no tests as the default |
| **Materiality** | not material — the Architect's answers already rest on this reading |
| **Reach** | local — the defaults of the `tests` key do not change, so no new rule binds later code |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — Target: the plugin source in this repository

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 09:42 UTC |
| **Question** | Is the text to change the plugin source in this repository at `aa4140f` (26.1216.1)? |
| **Interview question** | [`01/7`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): the plugin source in this repository, from `aa4140f`. |
| **Basis** | The analysis read this repository ([files/brief-tests-none.md](./files/brief-tests-none.md) §2); the Architect started the bundle here ([log.md](./log.md), 10:39). |
| **Alternatives** | the installed plugin cache |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |
