# Resolution — check classes

**Applies when:** Recon seeds Resolution ledger units, and when a reviewer or verifier names a class. The ids are stable: a ledger unit and a record refer to a class only by its id.

| id | name | what to check | source |
|---|---|---|---|
| `resolution.scenario-divergence` | Scenario divergence | On a stated input, the code behaves differently from an acceptance scenario or requirement. | retrospective → Functional requirements; governing skill → Phase 04 scenarios |
| `resolution.missing-requirement` | Missing requirement | A requirement that the change should deliver is not implemented at all. | retrospective → Functional requirements |
| `resolution.adr-violation` | ADR violation | The code does what a bundle ADR or a standing (Tier-2) ADR rules out, with no recorded override. | retrospective → Inputs (ADRs, durable store); governing skill → ADR Protocol |
| `resolution.unrecorded-deviation` | Unrecorded deviation | The code departs from the Implementation Plan in a way that changes behaviour, and no deviation records it. | retrospective → Deviations & scope |
| `resolution.scope-creep` | Unplanned change with an effect | The change alters behaviour outside the plan's scope, and that behaviour reaches a user or a consumer. | retrospective → Deviations & scope ("scope creep") |
| `resolution.unapproved-dependency` | Unapproved dependency | The change adds a dependency that the plan and its deviations do not approve. | retrospective → Deviations & scope ("new dependencies added without approval") |
| `resolution.item-unaddressed` | Intent item not addressed | An intent item from an issue, a PR description or an acceptance list has no change that addresses it. | INTENT.md → intent items |
| `resolution.fix-ineffective` | Fix does not fix | On the reported input, the reported failure still happens after the change. | INTENT.md → 6. The linked issues (reported input) |
| `resolution.fix-symptom-only` | Fix removes a symptom only | The change stops the failure on one path, but the cause still fails the reported input on another path. | sdd-implementation → No Laziness (root cause) |
| `resolution.fix-unpinned` | Fix with no test on the reported input | No test reaches the reported input, so the failure can return unnoticed. Whether the test is strong is Testing's question. | governing skill → Tests (Regression class) |
| `resolution.refactor-behaviour-change` | Refactoring changes behaviour | A change stated as a refactoring gives a different result on some input of a path it touches. | INTENT.md → intent items (`refactoring`) |
| `resolution.refactor-goal-missed` | Refactoring goal not reached | The stated goal of the refactoring (duplication removed, dependency cut, module split) is not reached by the change. | INTENT.md → intent items (`refactoring`) |
