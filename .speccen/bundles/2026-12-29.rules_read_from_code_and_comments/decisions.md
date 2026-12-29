---
type: Decisions
description: Delegated decisions and fence records — review, adopt or override
---

# Rules read from code and comments — Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — When this step is done

|     | Info |
| --- | --- |
| **Phase** | Feature Analysis |
| **When** | 2026-12-29 10:07 UTC |
| **Question** | When is this step done? |
| **Interview question** | `01/1` |
| **Decision** | Decided under delegation (factory): each acceptance criterion of the received specification holds, as changed by decisions 1 to 11 of the brief; the example shows the new layer on its own pages, in the index and on the start page; no output of another layer changes except its links and the index; all suites of `tests/arch-ontology` pass |
| **Basis** | brief, "What to deliver", "Decisions already taken", "Limits" |
| **Alternatives** | done when only the script and its tests exist |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — The skill is checked on the invented sample only

|     | Info |
| --- | --- |
| **Phase** | Feature Analysis |
| **When** | 2026-12-29 10:07 UTC |
| **Question** | On which code is the skill checked in this run? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (factory): only on the invented sample codebase and on small test inputs. The Architect tests it on a real codebase afterwards |
| **Basis** | brief, "Not in this step": any reading of a real codebase |
| **Alternatives** | a local run on a real codebase, not recorded |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | DELEGATED |
