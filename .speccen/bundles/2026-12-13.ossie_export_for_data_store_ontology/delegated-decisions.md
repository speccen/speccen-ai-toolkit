---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# ossie export for data store ontology — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — The request is a feature

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 09:55 UTC |
| **Question** | Is this a feature (a new output), not a refactoring? |
| **Interview question** | `01/1` |
| **Decision** | Feature — decided under delegation (autonomous). The session-start guess `refactoring` is replaced: a new file is added and nothing existing is restructured. |
| **Basis** | log.md: "add the ossie export via the speccen workflow" |
| **Alternatives** | refactoring |
| **Materiality** | not material |
| **Reach** | local — B-1 to B-6 do not hold: a classification of this request only |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — schema.json stays the source of truth

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 09:55 UTC |
| **Question** | Does `schema.json` stay the source of truth, with the Ossie file derived from it and never read back? |
| **Interview question** | `01/2` |
| **Decision** | Yes — decided under delegation (autonomous). |
| **Basis** | log.md: "add the ossie export via the speccen workflow", given in reply to the recommendation to keep `schema.json` and add a derived export (carried prompts: "should the custom schema.json be replaced with an apache ossie model?") |
| **Alternatives** | replace `schema.json` with an Ossie model; keep both as equal sources |
| **Materiality** | not material — it keeps the data model as it is |
| **Reach** | binding (B-1) — later ontology layers and every script must read `schema.json`, not the export |
| **ADR** | listed for Phase 03 ([Binding decisions for Phase 03](./phase-01-feature-analysis/phase.md#binding-decisions)) |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — Declared facts only

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 09:55 UTC |
| **Question** | Does the export hold only declared facts — no metrics, no inferred relationships or meaning? |
| **Interview question** | `01/3` |
| **Decision** | Yes — decided under delegation (autonomous). |
| **Basis** | `skills/arch/arch-ontology-data-store/SKILL.md` rule 5 "Facts only" (project convention) |
| **Alternatives** | add inferred relationships or metrics |
| **Materiality** | not material — the convention decides it |
| **Reach** | local — it follows an existing rule (B-6 does not hold: the rule is applied, not changed) |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-4"></a>
## DD-4 — arch-data-probe and the viewer unchanged

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 09:55 UTC |
| **Question** | Are `arch-data-probe` and the viewer left unchanged? |
| **Interview question** | `01/4` |
| **Decision** | Yes — decided under delegation (autonomous). |
| **Basis** | DD-2 (nothing reads the export); the Architect's words name only the export |
| **Alternatives** | let the probe or the viewer read the Ossie file |
| **Materiality** | not material |
| **Reach** | local — a scope boundary of this feature |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-5"></a>
## DD-5 — Both engines in scope

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 09:55 UTC |
| **Question** | Are both engines (SQL Server, PostgreSQL) in scope? |
| **Interview question** | `01/5` |
| **Decision** | Yes — decided under delegation (autonomous). |
| **Basis** | DD-2 — the export is built from `schema.json`, which both engines produce |
| **Alternatives** | one engine first |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |
