# Plan conformance — check classes

**Applies when:** Recon seeds Plan conformance ledger units, and when a reviewer or verifier names a class. The ids are stable: a ledger unit and a record refer to a class only by its id.

| id | name | what to check | source |
|---|---|---|---|
| `plan-conformance.scenario-divergence` | Scenario divergence | On a stated input, the code behaves differently from an acceptance scenario or requirement. | retrospective → Functional requirements; governing skill → Phase 04 scenarios |
| `plan-conformance.missing-requirement` | Missing requirement | A requirement that the change should deliver is not implemented at all. | retrospective → Functional requirements |
| `plan-conformance.adr-violation` | ADR violation | The code does what a bundle ADR or a standing (Tier-2) ADR rules out, with no recorded override. | retrospective → Inputs (ADRs, durable store); governing skill → ADR Protocol |
| `plan-conformance.unrecorded-deviation` | Unrecorded deviation | The code departs from the Implementation Plan in a way that changes behaviour, and no deviation records it. | retrospective → Deviations & scope |
| `plan-conformance.scope-creep` | Unplanned change with an effect | The change alters behaviour outside the plan's scope, and that behaviour reaches a user or a consumer. | retrospective → Deviations & scope ("scope creep") |
| `plan-conformance.unapproved-dependency` | Unapproved dependency | The change adds a dependency that the plan and its deviations do not approve. | retrospective → Deviations & scope ("new dependencies added without approval") |
