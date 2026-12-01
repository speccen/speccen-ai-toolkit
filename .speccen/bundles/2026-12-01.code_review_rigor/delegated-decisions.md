---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# code-review-rigor — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — Bundle scope is stage 1 only

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Does this bundle cover stage 1 only (engine, the four domains Security, Plan conformance, Testing and Reliability, the 12 cleanup fixes), with stages 2 and 3 left to later bundles? |
| **Interview question** | [`01/1`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — stage 1 only; moving `sdd-retrospective` onto the engine, the Delegation domain (stage 2) and the other nine domains (stage 3) are out of scope. |
| **Basis** | Approach answer ([log.md](./log.md), 11:46); `/speccen:start` arguments (11:50); [HANDOFF.md](./files/HANDOFF.md) → Proposed stages. |
| **Alternatives** | all three stages in one bundle; engine only, with no domains |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — Static review only

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Is the review static only: it reads the code and never runs project code, so a fact that only a runtime could settle becomes `needs_validation`? |
| **Interview question** | [`01/2`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — the engine never executes project code; Cloudflare's sandbox and write-isolation rules are not needed. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Design agreed so far ("Static only: it never executes project code"). |
| **Alternatives** | allow running the project's tests or a reproduction in a sandbox |
| **Materiality** | not material |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — Rigor applies to every domain

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Does the rigor (the gate, named check classes, severity anchors, verdicts, verification) apply to every selected domain, not only Security? |
| **Interview question** | [`01/3`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | Architect, 05:41 UTC ([log.md](./log.md), carried section): "... but for each domain we identify, not just security". |
| **Alternatives** | deep material for Security only, checklists for the others |
| **Materiality** | not material |
| **Status** | DELEGATED |

<a id="dd-4"></a>
## DD-4 — Domains are selected at setup

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Does the reviewer choose the domains at the start of each review, through presets or by picking them? |
| **Interview question** | [`01/4`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — presets (Standard, Everything that applies, Security-focused) plus Pick. |
| **Basis** | Architect, 05:38 UTC ([log.md](./log.md), carried section): "eg. multiple domains for code review should/could be selected at start"; [HANDOFF.md](./files/HANDOFF.md) → Domain presets. |
| **Alternatives** | a fixed set of domains in every review |
| **Materiality** | not material |
| **Status** | DELEGATED |

<a id="dd-5"></a>
## DD-5 — Engine reusable by the retrospective; the move is stage 2

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Should stage 1 build the engine so that `sdd-retrospective` can run on it later, and leave the move of the retrospective onto the engine out of this bundle? |
| **Interview question** | [`01/5`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — the engine's inputs (scope, blueprint, domains) and outputs (`findings.json`) do not assume a standalone invocation; `sdd-retrospective` itself is not changed in this bundle. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Open decision 1 ("Recommended: yes") and Proposed stages 2; [DD-1](#dd-1). |
| **Alternatives** | move the retrospective onto the engine now; keep the two reviews separate for good |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | DELEGATED |

<a id="dd-6"></a>
## DD-6 — Security package copies Cloudflare's files, pinned

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Should the Security package copy Cloudflare's files, pinned to commit `c1c8a8c` with MIT credit and a recorded manual re-sync rule, and not hand off to their skill when it is installed? |
| **Interview question** | [`01/6`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): copy, pinned to `c1c8a8c1471069fb0e188eeaff69b8e8db6564a8`, with the MIT licence text and a provenance note that states the manual re-sync rule. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Design ("Security copies Cloudflare's `ATTACK-CLASSES.md` and companion files with MIT credit"); [DD-3](#dd-3) needs one gate and verdict model for every domain, which a hand-off to another skill does not give. |
| **Alternatives** | hand off to Cloudflare's skill when it is installed; write our own security package |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | DELEGATED |

<a id="dd-7"></a>
## DD-7 — Default profile by scope

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Is the default profile `standard` for a branch or PR, and `quick` for uncommitted changes? |
| **Interview question** | [`01/7`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes — the default is offered as the recommended option at setup; the user can pick any profile. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Open decision 4. |
| **Alternatives** | `standard` always; `deep` for a PR |
| **Materiality** | not material |
| **Status** | DELEGATED |

<a id="dd-8"></a>
## DD-8 — Fixtures are part of stage 1

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-01 10:55 UTC |
| **Question** | Are the fixture repositories with planted defects for the four domains part of stage 1, with each domain's pass threshold set in Phase 04? |
| **Interview question** | [`01/9`](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Decided under delegation (autonomous): yes. |
| **Basis** | [HANDOFF.md](./files/HANDOFF.md) → Quality check ("A domain isn't done until it does well enough on its fixtures"). |
| **Alternatives** | defer fixtures to a later stage; check domains by reading only |
| **Materiality** | MATERIAL — unconfirmed |
| **Status** | DELEGATED |
