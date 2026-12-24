---
type: Decisions
description: Delegated decisions and fence records — review, adopt or override
---

# Rule DSL column — Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — When this step is done

|     | Info |
| --- | --- |
| **Phase** | Feature Analysis |
| **When** | 2026-12-24 14:47 UTC |
| **Question** | When is this step done? |
| **Interview question** | `01/1` |
| **Decision** | Decided under delegation (factory): every sample rule has an accepted DSL text or a stated reason, both views show two columns, the examples are regenerated, all suites pass |
| **Basis** | brief, "What to deliver" 2 to 5 |
| **Alternatives** | count only the rules that convert |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — The new kinds are proven by tests, not by the examples

|     | Info |
| --- | --- |
| **Phase** | Feature Analysis |
| **When** | 2026-12-24 14:47 UTC |
| **Question** | Do the examples need rules of the five new kinds? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (factory): no; the scanners do not find these kinds yet, so tests prove the ids, the texts and the validation |
| **Basis** | brief, "Not in this step" |
| **Alternatives** | hand-written sample rules, which would show output that the skills do not produce |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | DELEGATED |
