---
type: Decisions
description: Decisions taken under delegation — review, adopt or override
---

# Chesterton fence and dependency policy — Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — Fences are the decided ADRs of the bundle and the active decisions of the durable store

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 10:31 UTC |
| **Question** | Which ADRs count as a "decided ADR", and so as a fence that a decision can cross? |
| **Interview question** | `01/3` |
| **Decision** | Decided under delegation (autonomous): a fence is every `status: DECIDED` ADR in the bundle's `adrs/` and every `status: active` decision in the durable store (`.speccen/decisions/`). A `PENDING` placeholder ADR and a `superseded` durable decision are never fences. |
| **Basis** | Brief §2.1 ("A pending (in-flow) ADR never beats a decided ADR") and §2.2 ("Every decision that touches a decided ADR") — [files/gh-62-chesterton-fence-and-dependency-policy.md](./files/gh-62-chesterton-fence-and-dependency-policy.md), named in log.md 11:27; governing skill → Delegated Execution → Decision basis, source 1 (bundle ADRs and the standing decisions in the durable store; a `PENDING` placeholder holds no decision); durable-store status values `active` / `superseded` (`.speccen/decisions/2026-11-11.fix_budget_ceiling_10.md`) |
| **Alternatives** | bundle ADRs only — leaves the standing decisions, the main Chesterton case, unprotected; durable-store decisions only — leaves a decision of the same bundle unprotected |
| **Materiality** | not material — the brief and the decision basis determine it |
| **Reach** | binding (B-1) — B-1: every later phase and every later run applies the fence check to this set |
| **ADR** | none yet — Phase 01 writes no ADR; listed for Phase 03 ([phase.md#binding-decisions](./phase-01-feature-analysis/phase.md#binding-decisions)) |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — The dependency policy file is generated at session start whenever it is missing

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 10:31 UTC |
| **Question** | How does a project that is already at config version 6 get `.speccen/dependency-policy.yaml`, when the version-6 upgrade has already run for it? |
| **Interview question** | `01/5` |
| **Decision** | Decided under delegation (autonomous): Session Start Step 0 generates `.speccen/dependency-policy.yaml` from its template whenever the file is missing, whatever the config version: for a new project, for a project the version-6 upgrade has just brought up, and for a project already at version 6. An existing policy file is never rewritten. |
| **Basis** | Brief §2.3 ("**Always generated** at session start next to `speccen-config.yaml`, and the version-6 upgrade adds it to existing projects"); durable store: [run modes](../../features/2026-12-19.run_modes/node.md) is `active` and [2026-12-19.v6_upgrade_rewrites_project_file_only](../../decisions/2026-12-19.v6_upgrade_rewrites_project_file_only.md) is `active` — version 6 has shipped, and this repository's project file was upgraded to version 6 at this session's start (log.md 11:28) |
| **Alternatives** | add it only in the version-6 upgrade, as the brief's second half says — no project already at version 6 would ever get it; a version-7 upgrade that adds it — a config version bump for a file that is not a config key (see [H-5 \| The dependency policy does not change the config version](./phase-01-feature-analysis/phase.md#h-5)) |
| **Materiality** | not material — the brief's "always generated at session start" determines it; the alternative leaves the brief's second half without effect |
| **Reach** | binding (B-1) — B-1: every later session start follows this rule |
| **ADR** | none yet — Phase 01 writes no ADR; listed for Phase 03 ([phase.md#binding-decisions](./phase-01-feature-analysis/phase.md#binding-decisions)) |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — Only the committed project file sets the dependency policy

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 10:31 UTC |
| **Question** | Can a bundle file or a personal (local) file widen the dependency policy, as the config files can override the project config? |
| **Interview question** | `01/6` |
| **Decision** | Decided under delegation (autonomous): no. The one committed file `.speccen/dependency-policy.yaml` sets the policy. There is no bundle or local policy file, and no config key changes what the policy allows. |
| **Basis** | Brief §2.3 names one file, `.speccen/dependency-policy.yaml`, "committed"; it does not mention bundle or personal overrides. The brief's fail-safe ("With no active rules it allows no new dependency") and the governing skill's fail-safe ("every doubt resolves to `interactive`") both resolve doubt to the restrictive side. Of the options, this is the most reversible: an override layer can be added later without loosening any run that exists. |
| **Alternatives** | a bundle file that may only tighten the policy; a bundle file and a local file that may widen it, as for the config keys |
| **Materiality** | MATERIAL — unconfirmed — security: it sets who can widen what the delegate may add to a codebase; the brief does not decide it |
| **Reach** | binding (B-1, B-3) — B-1: every later delegated run reads the policy from this one place; B-3: a data-safety rule on a shared, committed file |
| **ADR** | none yet — Phase 01 writes no ADR; listed for Phase 03 ([phase.md#binding-decisions](./phase-01-feature-analysis/phase.md#binding-decisions)) |
| **Status** | DELEGATED |

<a id="dd-4"></a>
## DD-4 — A policy rule the delegate cannot check counts as not met

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 10:31 UTC |
| **Question** | What does the delegate do when an active policy rule cannot be checked on this host — for example `licences` or `min_age_days` without registry access? |
| **Interview question** | `01/7` |
| **Decision** | Decided under delegation (autonomous): a rule that cannot be checked counts as not met, so the dependency is not allowed and the run stops, as for any dependency the policy does not allow. The stop names the rule that could not be checked. |
| **Basis** | Brief §2.3 ("A new dependency that this policy does not allow is never added by the delegate"; "Otherwise it's a stop, as today"); governing skill → Delegated Execution → Stop conditions, condition 8 ("this host cannot run a check the gate test requires") |
| **Alternatives** | skip a rule that cannot be checked and record that it was skipped; ask the Architect for only that rule |
| **Materiality** | not material — the brief's fail-safe and stop condition 8 determine it |
| **Reach** | binding (B-1) — B-1: every later delegated run applies this rule to every new dependency |
| **ADR** | none yet — Phase 01 writes no ADR; listed for Phase 03 ([phase.md#binding-decisions](./phase-01-feature-analysis/phase.md#binding-decisions)) |
| **Status** | DELEGATED |
