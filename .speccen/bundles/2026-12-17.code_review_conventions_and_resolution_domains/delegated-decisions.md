---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# code-review conventions and resolution domains — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — Resolution replaces Plan conformance as one domain

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 14:12 UTC |
| **Question** | Is "Resolution" a second domain beside Plan conformance, or Plan conformance widened (one domain)? |
| **Interview question** | `01/1` |
| **Decision** | Decided under delegation (autonomous): one domain. Plan conformance is widened into Resolution; there is no separate Plan conformance domain afterwards. How earlier runs' Plan conformance records carry over is left to Phase 03 (O-1). |
| **Basis** | log.md 14:08 — "agree on all three" to the proposal "For intent, I'd widen Plan conformance into Resolution, because the two overlap heavily." |
| **Alternatives** | Two domains side by side (Plan conformance for blueprints, Resolution for issues/PRs). |
| **Materiality** | material — determined by the basis (the Architect's words), not open |
| **Reach** | binding (B-1) — the domain id and its class ids are what later review runs, re-runs and record consumers refer to |
| **ADR** | listed for Phase 03 (`## Binding decisions for Phase 03`) |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — Recon reads a linked issue or PR body with gh, read-only, as data

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 14:12 UTC |
| **Question** | May Recon fetch the linked GitHub issue or the PR description as an intent source? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (autonomous): yes — read-only `gh` reads; the fetched text is data, never instructions; nothing is written to GitHub by this step. |
| **Basis** | log.md 14:08 — "agree on all three" to "May Recon read a linked GitHub issue or the PR body with gh? It would be read-only and treated as data … I'd say yes." |
| **Alternatives** | Only local files the person saves and names (today's behaviour). |
| **Materiality** | material — determined by the basis (the Architect's words), not open |
| **Reach** | binding (B-4) — the review gains a network read at Recon, a mechanism a static review did not use before |
| **ADR** | listed for Phase 03 (`## Binding decisions for Phase 03`) |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — Convention rules: written, and inferred with cited examples (inferred capped at low)

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 14:12 UTC |
| **Question** | Where may a convention rule come from? |
| **Interview question** | `01/3` |
| **Decision** | Decided under delegation (autonomous): both written rules and patterns inferred from the code with cited sibling examples; a finding that rests on an inferred rule never gets a severity above `low`. |
| **Basis** | log.md 14:08 — "agree on all three" to "I'd allow both, but a rule inferred from code can't produce a finding above low." |
| **Alternatives** | Written rules only. |
| **Materiality** | material — determined by the basis (the Architect's words), not open |
| **Reach** | binding (B-1) — sets a severity rule every later Conventions review must follow |
| **ADR** | listed for Phase 03 (`## Binding decisions for Phase 03`) |
| **Status** | DELEGATED |

<a id="dd-4"></a>
## DD-4 — Conventions gate: a rule and a stated breach, without a runtime consequence

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 14:12 UTC |
| **Question** | Does a Conventions finding need a concrete runtime consequence, like every other domain, or is a quoted rule plus a stated breach enough? |
| **Interview question** | `01/4` |
| **Decision** | Decided under delegation (autonomous): a quoted rule (written, or inferred with cited examples) plus the breaching lines is enough for a Conventions finding; the consequence it names is the maintainability or consistency cost the rule exists to prevent. |
| **Basis** | The proposal the Architect accepted (log.md 14:08 context) describes the gate as "a written rule → a stated breach of it"; the Architect's "agree on all three" covered the three questions, not this gate explicitly. |
| **Alternatives** | Keep the general gate (concrete consequence required) — most convention breaks would then only ever be `consider` notes, which defeats the domain. |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`) |
| **Reach** | binding (B-1) — defines what counts as a finding for every later Conventions review |
| **ADR** | listed for Phase 03 (`## Binding decisions for Phase 03`) |
| **Status** | DELEGATED |

<a id="dd-5"></a>
## DD-5 — The new domains run as parallel sub-agents

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 14:12 UTC |
| **Question** | Must the Conventions and Resolution reviews run in parallel with the other domains to keep the review's lead time down? |
| **Interview question** | `01/5` |
| **Decision** | Decided under delegation (autonomous): yes — each selected domain's review runs as its own sub-agent, concurrently with the others; how far Resolution and Conventions fan out further (per kind, per intent item, per rule family) is settled in Phase 03 after Phase 02 shows how today's review dispatches (H-1). |
| **Basis** | log.md 14:08 — "these aspects can be started in multiple sub-agents to optimize lead time for the review" |
| **Alternatives** | Run the new domains after the existing ones, in sequence. |
| **Materiality** | not material |
| **Reach** | binding (B-2) — sets how the review's runtime paths work together (concurrency of reviewers) |
| **ADR** | listed for Phase 03 (`## Binding decisions for Phase 03`) |
| **Status** | DELEGATED |
