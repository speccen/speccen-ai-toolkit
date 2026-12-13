---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# service contract and navigation for the component ontology view — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — The request is a feature

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 19:58 UTC |
| **Question** | Is this a feature (an extension of arch-ontology-components) rather than a refactoring? |
| **Interview question** | `01/1` |
| **Decision** | Feature. The session-start guess "refactoring" is not kept: the brief adds recorded facts and view behaviour. — decided under delegation (autonomous). |
| **Basis** | log.md: "at least the service contract public method should be registered in the models and visible in the HTML representation"; session-start answer "refactoring" (a first guess that Phase 01 settles) |
| **Alternatives** | refactoring |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — Both readers are served

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 19:58 UTC |
| **Question** | Are people (view.html) and agents and scripts (components.json, pages) both served? |
| **Interview question** | `01/2` |
| **Decision** | Both. — decided under delegation (autonomous). |
| **Basis** | log.md: "registered in the models and visible in the HTML representation" |
| **Alternatives** | view only; data only |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — Every classified component gets a service contract

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 19:58 UTC |
| **Question** | Does every classified component get a service contract, not only the roles that own operations? |
| **Interview question** | `01/4` |
| **Decision** | Yes. Operations stay with the roles that own them; the contract is recorded for every classified component. — decided under delegation (autonomous). |
| **Basis** | log.md: "the public service contract methods with their parameters and also the return type" (no role named); the confirmed scope "for all roles, not only Managers" — "yes, create it and start Phase 01" |
| **Alternatives** | Managers only (the operations) |
| **Materiality** | MATERIAL — unconfirmed (it changes the data model; the basis supports it but the Architect did not name the roles) |
| **Reach** | binding (B-1) — readers of components.json, such as the business-capability layer, will rely on a contract for every component |
| **ADR** | carried to Phase 03, which writes the binding placeholder |
| **Status** | DELEGATED |

<a id="dd-4"></a>
## DD-4 — What a contract method records

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 19:58 UTC |
| **Question** | Does each contract method record ordered parameters (name, type as written, nullability, default, model link), the return type (as written, unwrapped, async), file:line and provenance? |
| **Interview question** | `01/5` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | log.md: "with their parameters and also the return type"; standing ADR provenance_on_every_link |
| **Alternatives** | parameter types only; model types only (today) |
| **Materiality** | not material — the basis determines it |
| **Reach** | binding (B-1) — it fixes a part of the components.json format that later layers read |
| **ADR** | carried to Phase 03, which writes the binding placeholder |
| **Status** | DELEGATED |

<a id="dd-5"></a>
## DD-5 — Existing behaviour stays

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 19:58 UTC |
| **Question** | Must takes / returns, the deep links, a self-contained byte-identical view.html and read-only access to the code stay? |
| **Interview question** | `01/6` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | standing ADRs code_layer_layout and code_layer_stdlib_scanner |
| **Alternatives** | replace takes / returns with the signature |
| **Materiality** | not material |
| **Reach** | local — it follows the standing ADRs |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-6"></a>
## DD-6 — The benchmark's navigation aids, without dragging

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 19:58 UTC |
| **Question** | Does the benchmark bring zoom percentage, double-click zoom-to, + / - keys and a sidebar toggle, but not dragging boxes and Reset layout? |
| **Interview question** | `01/7` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | log.md: "the data store ontology HTML representation is the benchmark for the component ontology HTML representation"; dragging was out of the confirmed scope |
| **Alternatives** | minimap only; full parity including dragging |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |
