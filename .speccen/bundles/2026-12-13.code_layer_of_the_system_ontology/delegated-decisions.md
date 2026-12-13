---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# code layer of the system ontology — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — The request is a feature

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 11:32 UTC |
| **Question** | Is this a feature — a new skill? |
| **Interview question** | `01/1` |
| **Decision** | Feature. — decided under delegation (autonomous). |
| **Basis** | session-start answer "feature" |
| **Alternatives** | idea |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — The component taxonomy is pluggable

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 11:32 UTC |
| **Question** | Is the taxonomy pluggable, with IDesign as the default example and never hard-wired? |
| **Interview question** | `01/2` |
| **Decision** | Yes: a taxonomy is an input; IDesign (Manager, Engine, ResourceAccess) is the default example. — decided under delegation (autonomous). |
| **Basis** | log.md: "inspired by Löwy, but not the only taxonomy supported ofcourse, just mentioned as a line of thinking;" |
| **Alternatives** | IDesign hard-wired |
| **Materiality** | not material — the Architect's words decide it |
| **Reach** | binding (B-1 — later layers and skills must not assume one taxonomy) |
| **ADR** | listed for Phase 03 ([Binding decisions for Phase 03](./phase-01-feature-analysis/phase.md#binding-decisions)) |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — .NET and EF Core only, in this bundle

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 11:32 UTC |
| **Question** | Is .NET with EF Core the only stack in this bundle? |
| **Interview question** | `01/3` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | log.md: "start with .NET and EF Core" |
| **Alternatives** | several stacks at once |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-4"></a>
## DD-4 — The business layer is a later bundle

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 11:32 UTC |
| **Question** | Is the business capability layer out of this bundle? |
| **Interview question** | `01/4` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | carried proposal ("the business layer follows as its own bundle"), answered "inferred and certified; start with .NET and EF Core" |
| **Alternatives** | both layers in one bundle |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-5"></a>
## DD-5 — Read-only and static

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 11:32 UTC |
| **Question** | Is the skill read-only and static — it never builds or runs the target code? |
| **Interview question** | `01/5` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | `arch-ontology-data-store` rule 4 "Read-only and metadata only"; governing Invariant 15 |
| **Alternatives** | build the solution to analyse it |
| **Materiality** | not material |
| **Reach** | local — follows an existing rule |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-6"></a>
## DD-6 — Evidence and provenance on every link

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 11:32 UTC |
| **Question** | Does every link carry `file:line` evidence and a provenance label `declared` / `inferred` / `certified`? |
| **Interview question** | `01/6` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | carried proposal, answered "inferred and certified"; data-store rule 5 "Facts only" |
| **Alternatives** | links without provenance |
| **Materiality** | not material |
| **Reach** | binding (B-1 — the business layer and later layers keep the same provenance model) |
| **ADR** | listed for Phase 03 ([Binding decisions for Phase 03](./phase-01-feature-analysis/phase.md#binding-decisions)) |
| **Status** | DELEGATED |
