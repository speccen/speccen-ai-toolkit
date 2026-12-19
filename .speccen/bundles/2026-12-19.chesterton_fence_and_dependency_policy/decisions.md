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
| **ADR** | [2026-12-19.fences_are_decided_adrs_and_active_decisions](./adrs/2026-12-19.fences_are_decided_adrs_and_active_decisions.md) — binding placeholder written in Phase 03 |
| **Status** | ADOPTED — the Architect, review round 06/7 (log.md 14:09); ADR 2026-12-19.fences_are_decided_adrs_and_active_decisions DECIDED |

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
| **ADR** | [2026-12-19.dependency_policy_generated_when_missing](./adrs/2026-12-19.dependency_policy_generated_when_missing.md) — binding placeholder written in Phase 03 |
| **Status** | ADOPTED — the Architect, review round 06/8 (log.md 14:09); ADR 2026-12-19.dependency_policy_generated_when_missing DECIDED |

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
| **ADR** | [2026-12-19.dependency_policy_set_by_project_file_only](./adrs/2026-12-19.dependency_policy_set_by_project_file_only.md) — binding placeholder written in Phase 03 |
| **Status** | ADOPTED — the Architect, review round 06/1 (log.md 14:09); ADR 2026-12-19.dependency_policy_set_by_project_file_only DECIDED |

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
| **ADR** | [2026-12-19.unchecked_policy_rule_is_not_met](./adrs/2026-12-19.unchecked_policy_rule_is_not_met.md) — binding placeholder written in Phase 03 |
| **Status** | ADOPTED — the Architect, review round 06/9 (log.md 14:09); ADR 2026-12-19.unchecked_policy_rule_is_not_met DECIDED |

<a id="dd-5"></a>
## DD-5 — The fence outcomes keep the brief's words; the store keeps its edge names

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 10:41 UTC |
| **Question** | The brief calls a scoped exception **bypass** and a supersession **override**, while the durable store calls a scoped exception an *override* (`overrides` ↔ `has-exception`) and a replacement `supersedes` (P02-1). Which names does the change use? |
| **Interview question** | `03/1` |
| **Decision** | Decided under delegation (autonomous): The fence outcomes use the brief's words — comply, **bypass**, **override**. A bypass is recorded as today's scoped override, with the `overrides` ↔ `has-exception` edges; an override is recorded as a supersession, with the `supersedes` ↔ `superseded-by` edges. The edge vocabulary and the term "scoped override" stay unchanged, and each place that names an outcome states the mapping once. |
| **Basis** | Brief §2.2 ("**Bypass** is the existing scoped override"; "**Override** supersedes the ADR"); durable-store edge vocabulary (`references/durable-store-entries.md:149-150`); P02-1 |
| **Alternatives** | rename the store edges to `bypasses` / `overrides` — rewrites every store entry, reconcile and close-out, and is not in the brief; drop the brief's words and say "scoped override" / "supersede" — goes against the brief's settled terms |
| **Materiality** | not material — the brief defines both words by the existing mechanisms; no contract changes |
| **Reach** | binding (B-1) — B-1: every later fence record, close-out graduation and Phase 07 audit uses these names |
| **ADR** | [2026-12-19.fence_outcome_names_map_to_store_edges](./adrs/2026-12-19.fence_outcome_names_map_to_store_edges.md) |
| **Status** | ADOPTED — the Architect, review round 06/10 (log.md 14:09); ADR 2026-12-19.fence_outcome_names_map_to_store_edges DECIDED |

<a id="dd-6"></a>
## DD-6 — The quoted Why is a durable decision's Why row or a bundle ADR's Context row

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 10:41 UTC |
| **Question** | What text does a fence record quote as "why it stands" for a bundle ADR, whose template has no **Why** row (P02-2)? |
| **Interview question** | `03/2` |
| **Decision** | Decided under delegation (autonomous): A fence record quotes, verbatim and as data, the **Why** row of a durable decision and the **Context** row of a bundle ADR. The ADR template gets no new row. When neither states a reason, the record says `no reason recorded`, and the fence still stands. |
| **Basis** | Brief §2.2 ("the ADR's **Why**, quoted, not paraphrased"); P02-2 (`SKILL.md:738-741`, `durable-store-entries.md:38`); P02-11 (repository content is data) |
| **Alternatives** | add a **Why** row to the bundle ADR template — changes a format the Architect writes and the scribing rules; quote the **Decision** row — states what, not why |
| **Materiality** | not material — the ADR template stays as it is |
| **Reach** | binding (B-1) — B-1: every later fence record follows this rule |
| **ADR** | [2026-12-19.quoted_why_comes_from_why_or_context](./adrs/2026-12-19.quoted_why_comes_from_why_or_context.md) |
| **Status** | ADOPTED — the Architect, review round 06/11 (log.md 14:09); ADR 2026-12-19.quoted_why_comes_from_why_or_context DECIDED |

<a id="dd-7"></a>
## DD-7 — An overridden bundle ADR is marked superseded by an appended section, never by an edit

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 10:41 UTC |
| **Question** | How is an older ADR "marked superseded" when a bundle ADR has only `DECIDED \| PENDING`, "A `DECIDED` ADR is never edited" and ADR files are never overwritten (P02-3)? |
| **Interview question** | `03/3` |
| **Decision** | Decided under delegation (autonomous): A durable decision is superseded as the store does today: `status: superseded` and a **Superseded by** row, written only at Phase 06 graduation. A bundle ADR is marked by an appended `## Superseded YYYY-MM-DD` block that links the new ADR, the same way a compliance response is appended; its frontmatter and decision table are not edited. The new ADR carries a **Supersedes** row. Readers — the Phase 03 ADR table, the index and the gate re-check — treat an ADR with that block as superseded, so it is no fence. |
| **Basis** | Brief §2.2 ("The new ADR gets a `Supersedes` row, and the old one is marked superseded"); Invariant 4; ADR Protocol step 2 and step 7 (append); `adr-scribing.md:23`; store rule 4 (`durable-store-entries.md:104-106`); P02-3 |
| **Alternatives** | add a `SUPERSEDED` status and allow that one frontmatter edit — an exception to Invariant 4 and to the scribing rule; mark nothing in the old ADR and rely on the new ADR's row — the old ADR would still read as a fence |
| **Materiality** | MATERIAL — unconfirmed — it sets how the never-overwrite rule (Invariant 4) applies to a superseded bundle ADR; the brief does not decide it |
| **Reach** | binding (B-1, B-6) — B-1: every later override follows it; B-6: it extends the ADR Protocol's append rule (a project convention) |
| **ADR** | [2026-12-19.superseded_adr_marked_by_appended_section](./adrs/2026-12-19.superseded_adr_marked_by_appended_section.md) |
| **Status** | ADOPTED — the Architect, review round 06/2 (log.md 14:09); ADR 2026-12-19.superseded_adr_marked_by_appended_section DECIDED |

<a id="dd-8"></a>
## DD-8 — Fence records are FR-<n> entries in decisions.md, in every mode

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 10:41 UTC |
| **Question** | How are fence records numbered and shaped in `decisions.md`, which today holds only delegated decisions (`DD-<n>`, status `DELEGATED`) and exists only in a delegated mode (P02-4)? |
| **Interview question** | `03/4` |
| **Decision** | Decided under delegation (autonomous): Fence records get their own id, `FR-<n>`, under a `## Fence records` heading in `decisions.md`, with their own rows: Phase, When, Decision (the `DD-<n>`, interview question, plan item or deviation it checks), Fence (ADR id and its decision), Why it stands (quoted), Crosses (yes or no, with evidence), Outcome, Chosen by. `decisions.md` is created at the first DD or FR, in any mode; its `type` stays `Decisions`, and its description names both kinds. |
| **Basis** | Brief §2.2 ("a decision type in `decisions.md`, in **every mode**"); [2026-12-19.decisions_file_type_renamed](../../decisions/2026-12-19.decisions_file_type_renamed.md) (`type: Decisions`); P02-4 |
| **Alternatives** | a `DD-<n>` with a Type row — a DD's Status and Materiality rows mean nothing for an Architect's choice in `interactive`; a separate `fences.md` — against the brief's "in `decisions.md`" |
| **Materiality** | not material — a bundle record format |
| **Reach** | binding (B-1) — B-1: every later bundle writes and reads fence records in this form |
| **ADR** | [2026-12-19.fence_records_numbered_fr_in_decisions_file](./adrs/2026-12-19.fence_records_numbered_fr_in_decisions_file.md) |
| **Status** | ADOPTED — the Architect, review round 06/12 (log.md 14:09); ADR 2026-12-19.fence_records_numbered_fr_in_decisions_file DECIDED |

<a id="dd-9"></a>
## DD-9 — The dependency policy does not raise the config version

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 10:41 UTC |
| **Question** | Does adding `.speccen/dependency-policy.yaml` raise the version of `speccen-config.yaml`? |
| **Interview question** | `03/6` |
| **Decision** | Decided under delegation (autonomous): No. `speccen-config.yaml` stays at version 6, because it gains no key. The policy file carries its own `version: 1`. |
| **Basis** | P02-10 (`config-upgrade.md`: "When the template gains a key, its `version` goes up by one"); brief §2.3 draft (`version: 1`); [DD-2](#dd-2) |
| **Alternatives** | a config version 7 that announces the policy file — a version bump with no key, and an upgrade line for a file DD-2 already generates |
| **Materiality** | not material — no config key or value changes |
| **Reach** | binding (B-1) — B-1: later upgrades and readers count versions this way |
| **ADR** | [2026-12-19.dependency_policy_keeps_config_version](./adrs/2026-12-19.dependency_policy_keeps_config_version.md) |
| **Status** | ADOPTED — the Architect, review round 06/13 (log.md 14:09); ADR 2026-12-19.dependency_policy_keeps_config_version DECIDED |

<a id="dd-10"></a>
## DD-10 — A decision touches a decided ADR when it is about what the ADR decides, names or forbids

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 10:41 UTC |
| **Question** | When does a decision "touch" a decided ADR, so that it needs a fence record? |
| **Interview question** | `03/7` |
| **Decision** | Decided under delegation (autonomous): A decision touches a fence when at least one holds: (a) it decides the same subject as the ADR's **Subject** or **Decision** (a durable decision's title or **What**); (b) it does or avoids something the ADR's **Consequences** (DO / NOT) name; (c) it changes a file, component, key or rule the ADR names. The delegate or the AI finds candidates from the Phase 03 ADR table and the store index titles, then reads the candidate entries. When unsure, the decision touches the fence and gets a record — a "does not cross" record costs one entry. |
| **Basis** | Brief §2.2 ("Every decision that touches a decided ADR"); the reach rule's "when not sure, binding" (governing skill → Binding decisions); P02 Performance (index titles as the first filter) |
| **Alternatives** | only a decision that contradicts the ADR — the brief's "does not cross" outcome would never be recorded; every decision in a component an ADR names — a record for most decisions |
| **Materiality** | MATERIAL — unconfirmed — it sets how much the fence check catches, and so the acceptance scenarios of the feature; the brief does not define "touches" |
| **Reach** | binding (B-1) — B-1: every later decision in every mode is tested this way |
| **ADR** | [2026-12-19.decision_touches_adr_test](./adrs/2026-12-19.decision_touches_adr_test.md) |
| **Status** | ADOPTED — the Architect, review round 06/3 (log.md 14:09); ADR 2026-12-19.decision_touches_adr_test DECIDED |

<a id="dd-11"></a>
## DD-11 — Fence rules stay in SKILL.md; the fence and policy procedures live in two new references

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 10:41 UTC |
| **Question** | Where do the new rules live: in the always-loaded `SKILL.md`, or in references read at a trigger (O-11)? |
| **Interview question** | `03/8` |
| **Decision** | Decided under delegation (autonomous): The rules — precedence, the fence check's existence and outcomes per mode, "the delegate never bypasses or overrides", the policy's fail-safe and the Invariant changes — stay in `SKILL.md` (guardrail tier CORE). The procedures go to two new references: `references/fence-check.md` (the touch test, the record template, the check points, the gate re-check, the fence question) and `references/dependency-policy.md` (the template, the evaluation order, the recording). Each has an **Applies when:** line and is linked from the Reference files table. |
| **Basis** | Governing skill → Reference files ("This skill keeps every rule resident"); `scripts/check_guardrails.py:4-14`; P02 Performance (context cost) |
| **Alternatives** | all of it in `SKILL.md` — every session pays for procedures used only at a trigger; one shared reference — two topics with different triggers |
| **Materiality** | not material — placement of text |
| **Reach** | binding (B-1) — B-1: later changes to the fence and the policy follow this placement |
| **ADR** | [2026-12-19.fence_and_policy_procedures_in_references](./adrs/2026-12-19.fence_and_policy_procedures_in_references.md) |
| **Status** | ADOPTED — the Architect, review round 06/14 (log.md 14:09); ADR 2026-12-19.fence_and_policy_procedures_in_references DECIDED |

<a id="dd-12"></a>
## DD-12 — Policy order: deny, then allow, then every active rule must pass

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 10:41 UTC |
| **Question** | How do the policy's rules combine for one new dependency? |
| **Interview question** | `03/9` |
| **Decision** | Decided under delegation (autonomous): In this order: (1) no active rule → refused; (2) a `deny` match → refused; (3) an `allow` match → allowed, still subject to `pin` and `max_new_per_run`; (4) otherwise allowed only when every other active rule passes (`registries`, `licences`, `min_age_days`, `pin`, `max_new_per_run`). Keys under `dev` replace the top-level value of the same key for a dev or test-only dependency. A rule that cannot be checked is not met ([DD-4](#dd-4)). |
| **Basis** | Brief §2.3 draft comments ("Always refused, whatever the rules above say"; "Always allowed — still pinned, still recorded as a decision"; "the same rules, unless set here"); "With no active rules it allows no new dependency" |
| **Alternatives** | `allow` skips every rule including `pin` — against "still pinned"; `allow` must also pass `licences` and `min_age_days` — makes `allow` mean nothing more than the other rules |
| **Materiality** | MATERIAL — unconfirmed — security: it decides which dependencies the delegate may add |
| **Reach** | binding (B-1) — B-1: every later delegated run evaluates dependencies in this order |
| **ADR** | [2026-12-19.dependency_policy_evaluation_order](./adrs/2026-12-19.dependency_policy_evaluation_order.md) |
| **Status** | ADOPTED — the Architect, review round 06/4 (log.md 14:09); ADR 2026-12-19.dependency_policy_evaluation_order DECIDED |

<a id="dd-13"></a>
## DD-13 — A new dependency is a package the project did not reference before, added directly

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 10:41 UTC |
| **Question** | What counts as a "new dependency" for the policy and the stop? |
| **Interview question** | `03/10` |
| **Decision** | Decided under delegation (autonomous): A new dependency is a package, module or tool that a project manifest, lock file or build file references for the first time as a direct dependency (including dev and test-only ones, which `dev` covers). A version change of a package the project already references is not new and is not under the policy; it is an ordinary implementation decision. A transitive package that a new direct dependency brings in is not counted separately. |
| **Basis** | Brief §1 ("A new dependency is always a hard stop"), §2.3 (`max_new_per_run`: "new direct dependencies"; `dev`: "Dev and test-only dependencies") |
| **Alternatives** | count transitive packages too — unworkable without a resolver on every host; count version changes — the brief speaks only of new dependencies |
| **Materiality** | MATERIAL — unconfirmed — security: it sets which changes the policy and the stop cover |
| **Reach** | binding (B-1) — B-1: every later delegated run classifies dependency changes this way |
| **ADR** | [2026-12-19.new_dependency_means_new_direct_package](./adrs/2026-12-19.new_dependency_means_new_direct_package.md) |
| **Status** | ADOPTED — the Architect, review round 06/5 (log.md 14:09); ADR 2026-12-19.new_dependency_means_new_direct_package DECIDED |

<a id="dd-14"></a>
## DD-14 — The gate self-check gets an eighth item: fences

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 10:41 UTC |
| **Question** | How does every phase's gate test re-check new decisions and placeholder ADRs against the decided ADRs? |
| **Interview question** | `03/11` |
| **Decision** | Decided under delegation (autonomous): As an eighth self-check item, **Fences**: every decision and placeholder ADR this phase recorded that touches a fence has its `FR-<n>`; no record says "crosses" without the Architect's recorded choice (bypass or override) or, in a delegated mode, a compliant answer; no placeholder ADR proposes to cross a fence. A failure that only a change to an ADR would fix is stop condition 5. |
| **Basis** | Brief §2.2 ("The **gate test** of every phase re-checks every new decision and placeholder ADR against the decided ADRs"); P02-12 (`delegated-execution.md:92-107, 143-144`) |
| **Alternatives** | a separate check beside the self-check — a second list for one question; a verifier claim — the verifier never reads the bundle |
| **Materiality** | not material — the brief settles the re-check; this places it |
| **Reach** | binding (B-1) — B-1: every later gate test runs it |
| **ADR** | [2026-12-19.gate_self_check_eighth_item_fences](./adrs/2026-12-19.gate_self_check_eighth_item_fences.md) |
| **Status** | ADOPTED — the Architect, review round 06/15 (log.md 14:09); ADR 2026-12-19.gate_self_check_eighth_item_fences DECIDED |

<a id="dd-15"></a>
## DD-15 — A fence question is the fence record with outcome stop, put in the stop round

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 10:41 UTC |
| **Question** | Where does the fence question of a delegated stop live? |
| **Interview question** | `03/5` |
| **Decision** | Decided under delegation (autonomous): It is the `FR-<n>` itself, with **Outcome** `stop — fence question` and the question in the brief's form — "ADR-x stands because …; this needs …; keep the fence or move it?" — and it goes into the stop round with the subject `[FR-<n> \| keep the fence of ADR <id> or move it?]`. It never becomes a placeholder ADR, has no **Supersedes** row and is never basis. The Architect's answer is logged and recorded in the record's **Chosen by** row. |
| **Basis** | Brief §2.2 ("A fence question is a record in the bundle, not a placeholder ADR. It has no `Supersedes` row and never becomes basis."); [DD-8](#dd-8); [2026-11-15.labels_travel_inside_subjects](../../decisions/2026-11-15.labels_travel_inside_subjects.md) |
| **Alternatives** | a separate question file — a second record of the same crossing |
| **Materiality** | not material — the brief settles it; this places it in the record format of DD-8 |
| **Reach** | binding (B-1) — B-1: every later delegated stop on a fence uses this form |
| **ADR** | [2026-12-19.fence_question_is_a_fence_record](./adrs/2026-12-19.fence_question_is_a_fence_record.md) |
| **Status** | ADOPTED — the Architect, review round 06/16 (log.md 14:09); ADR 2026-12-19.fence_question_is_a_fence_record DECIDED |

<a id="dd-16"></a>
## DD-16 — A newer decided ADR beats an older one only through a recorded bypass or override

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 10:41 UTC |
| **Question** | The brief says "the newer decided ADR beats an older one"; Phase 03 says a Tier-2 ADR governs and a bundle ADR may diverge "**only** through an explicit, recorded **scoped override**" (P02-6). How do the two hold together? |
| **Interview question** | `03/12` |
| **Decision** | Decided under delegation (autonomous): A newer decided ADR beats an older one only when it records the relation: a **Supersedes** row (override) or a scoped override (bypass), each with its fence record. A newer ADR that contradicts an older one without that record is a fence crossing with no choice recorded: a compliance failure in `interactive` and `guided`, a stop (condition 2) in a delegated mode. Precedence tells the delegate which side to comply with; it never settles the conflict. |
| **Basis** | Brief §2.1 (precedence; "it does not let the delegate settle the conflict") and §2.2 (bypass, override); `sdd-compliance-review/SKILL.md:82-97`; stop condition 2 |
| **Alternatives** | the newer ADR always wins by date — lets an ADR silently remove a fence, which the brief's §1 names as the problem |
| **Materiality** | MATERIAL — unconfirmed — it narrows the brief's precedence rule by the fence check, and so sets an acceptance scenario |
| **Reach** | binding (B-1, B-6) — B-1: every later conflict between ADRs resolves this way; B-6: it extends Phase 03's Tier-2 precedence rule to every decided ADR |
| **ADR** | [2026-12-19.newer_adr_wins_only_with_recorded_relation](./adrs/2026-12-19.newer_adr_wins_only_with_recorded_relation.md) |
| **Status** | ADOPTED — the Architect, review round 06/6 (log.md 14:09); ADR 2026-12-19.newer_adr_wins_only_with_recorded_relation DECIDED |

<a id="dd-17"></a>
## DD-17 — In interactive and guided, a crossing is an interview question; the AI writes the fence record

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 10:52 UTC |
| **Question** | In `interactive` and `guided`, who writes a fence record, and how is a crossing put to the Architect? |
| **Interview question** | `04/1` |
| **Decision** | Decided under delegation (autonomous): The AI writes every fence record, in every mode. In `interactive` and `guided` a crossing is an interview question with the subject `[FR-<n> \| keep the fence of ADR <id> or move it?]` and the options comply (only when a compliant answer exists), bypass and override; the **Chosen by** row quotes the Architect's answer from `log.md`. |
| **Basis** | Brief §2.2 (outcome table: "the Architect chooses: comply, **bypass** or **override**"); [DD-8](#dd-8), [DD-15](#dd-15); `sdd-interview` → The round |
| **Alternatives** | the Architect writes the fence record — a record the Architect must type by hand in every bundle; a separate `AskUserQuestion` call — a series of decisions goes through the interview (governing skill → Structured questions) |
| **Materiality** | not material — the brief settles who chooses; this sets how the choice is asked and recorded |
| **Reach** | binding (B-1) — B-1: every later `interactive` and `guided` run asks a crossing this way |
| **ADR** | [2026-12-19.interactive_fence_crossing_is_an_interview_question](./adrs/2026-12-19.interactive_fence_crossing_is_an_interview_question.md) |
| **Status** | ADOPTED — the Architect, review round 06/17 (log.md 14:09); ADR 2026-12-19.interactive_fence_crossing_is_an_interview_question DECIDED |

<a id="dd-18"></a>
## DD-18 — In interactive and guided, a dependency question shows the policy's verdict per rule

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 10:52 UTC |
| **Question** | How is the dependency policy "shown as guidance" in `interactive` and `guided`? |
| **Interview question** | `04/2` |
| **Decision** | Decided under delegation (autonomous): When a new dependency comes up, the question to the Architect carries one line, `policy: allowed` or `policy: refused — <rule>` or `policy: not checkable — <rule>`, for each new dependency. The Architect decides; the line never decides. |
| **Basis** | Brief §2.3 ("In `interactive` and `guided`: the Architect decides, and the policy is shown as guidance"); [DD-12](#dd-12), [DD-4](#dd-4) |
| **Alternatives** | show the whole policy file — long, and the Architect must evaluate it; show nothing unless asked — the brief says it is shown |
| **Materiality** | not material — the Architect still decides |
| **Reach** | binding (B-1) — B-1: every later `interactive` and `guided` dependency question carries this line |
| **ADR** | [2026-12-19.policy_verdict_shown_as_guidance](./adrs/2026-12-19.policy_verdict_shown_as_guidance.md) |
| **Status** | ADOPTED — the Architect, review round 06/18 (log.md 14:09); ADR 2026-12-19.policy_verdict_shown_as_guidance DECIDED |

<a id="dd-19"></a>
## DD-19 — Close-out runs the fence check on every graduation candidate

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 10:52 UTC |
| **Question** | How does Phase 06 make sure that graduation does not contradict a decided ADR? |
| **Interview question** | `04/3` |
| **Decision** | Decided under delegation (autonomous): Before Step 6 resolves graduation, it runs the fence check on every candidate. A candidate that would contradict an active durable decision graduates only as a recorded bypass (path 1, with both edges) or after the Architect's override (a supersession). Otherwise it is not promoted, and the review round puts it to the Architect with its fence record. |
| **Basis** | Brief §2.2 ("Phase 06 (graduation must not contradict a decided ADR)"); `sdd-close-out/SKILL.md:254-259` (path 1); [DD-5](#dd-5) |
| **Alternatives** | check only the automatic overrides — a discretionary promotion could still contradict a standing decision; let the Architect find it in review — the brief asks for a check |
| **Materiality** | not material — the brief settles the rule; this places it |
| **Reach** | binding (B-1) — B-1: every later close-out runs it |
| **ADR** | [2026-12-19.graduation_fence_check_blocks_contradicting_promotion](./adrs/2026-12-19.graduation_fence_check_blocks_contradicting_promotion.md) |
| **Status** | ADOPTED — the Architect, review round 06/19 (log.md 14:09); ADR 2026-12-19.graduation_fence_check_blocks_contradicting_promotion DECIDED |

<a id="dd-20"></a>
## DD-20 — The README describes fences and the policy; it holds no copy of the policy template

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 10:52 UTC |
| **Question** | Does the README hold a copy of the policy template, as it does for the config template? |
| **Interview question** | `04/4` |
| **Decision** | Decided under delegation (autonomous): No. The README gets a short section on fences and the dependency policy, updates its hard-stop bullet and its copy of the config template comment, and links the policy template in `references/dependency-policy.md`. |
| **Basis** | Lesson [2026-11-05.readme_restates_config_template](../../lessons/2026-11-05.readme_restates_config_template.md) (every copy must change together); P02-8 |
| **Alternatives** | a full copy of the policy template in the README — a second copy to keep equal |
| **Materiality** | not material — documentation layout |
| **Reach** | local — a documentation layout that binds no later code |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 06/21 (log.md 14:09) |

<a id="dd-21"></a>
## DD-21 — Invariants 1 and 12 name the fence record, the policy file and the delegate's limits

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 10:52 UTC |
| **Question** | How do the Invariants change? |
| **Interview question** | `04/5` |
| **Decision** | Decided under delegation (autonomous): Invariant 1 allows `decisions.md` with fence records in every mode, and `.speccen/dependency-policy.yaml` once at session start when it is missing. Invariant 12 adds that the delegate never bypasses or overrides a fence, never widens the dependency policy and never adds a dependency the policy does not allow. **What stays with the Architect** gains item 8: bypass or override a fence, and change the dependency policy. |
| **Basis** | Brief §2.2 ("The delegate never bypasses or overrides"), §2.3; P02-9 (`SKILL.md:948-951`); [DD-2](#dd-2), [DD-3](#dd-3), [DD-8](#dd-8) |
| **Alternatives** | leave the Invariants and state the rules only in the new sections — Invariant 1 would forbid what the change needs |
| **Materiality** | not material — the brief settles the rules; this states them where the Invariants list writes and limits |
| **Reach** | binding (B-1) — B-1: every later phase reads these Invariants |
| **ADR** | [2026-12-19.invariants_1_and_12_extended](./adrs/2026-12-19.invariants_1_and_12_extended.md) |
| **Status** | ADOPTED — the Architect, review round 06/20 (log.md 14:09); ADR 2026-12-19.invariants_1_and_12_extended DECIDED |

<a id="dd-22"></a>
## DD-22 — The change does not add tests/sdd-implementation to CI

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 10:52 UTC |
| **Question** | Does the change add the `tests/sdd-implementation` suite to a CI workflow (Phase 02: it runs in none)? |
| **Interview question** | `04/6` |
| **Decision** | Decided under delegation (autonomous): No. The new tests run locally in Phase 05 with the existing suites and the guardrail check; adding a CI job is outside the brief, and `/.github/` is owned by the team leads (CODEOWNERS). |
| **Basis** | Brief §3, §4 (no CI); `.github/CODEOWNERS` (`/.github/ @speccen/team-leads`); P02 Test conventions |
| **Alternatives** | add a `tests/sdd-implementation` job to a workflow |
| **Materiality** | not material — no acceptance scenario depends on CI |
| **Reach** | local — no rule for later code |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 06/22 (log.md 14:09) |

<a id="dd-23"></a>
## DD-23 — Deviation 1: the Implementation Constraints name the policy too

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-19 12:26 UTC |
| **Question** | `sdd-implementation/SKILL.md:64-66` restates the dependency rule and is not in the plan; add the policy sentence there? |
| **Interview question** | — (Deviation 1) |
| **Decision** | Decided under delegation (autonomous): approved — add "In a delegated mode, a new dependency the dependency policy allows is approved in advance (governing skill → Dependency policy)." |
| **Basis** | R-12 (specification); [DD-3](#dd-3); `sdd-implementation/references/delegated.md` → Step 5 (a deviation that changes no scenario, contract or scope is the delegate's) |
| **Alternatives** | leave the constraint as it is — it would contradict the policy in a delegated run |
| **Materiality** | not material |
| **Reach** | local — follows the binding rule of DD-3 |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 06/23 (log.md 14:09) |

<a id="dd-24"></a>
## DD-24 — Deviation 2: T-12's scan reads paragraphs, not lines

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-19 12:26 UTC |
| **Question** | T-12's line-level exhaustive scan fails on the planned Dependency policy text itself. Change the scan's unit to folded paragraphs and list items, and skip the text that defines the policy? |
| **Interview question** | — (Deviation 2) |
| **Decision** | Decided under delegation (autonomous): approved — the scan reads folded paragraphs and items; it skips the governing skill's `## Dependency policy` section, `dependency-policy.md` and `config-upgrade.md`. |
| **Basis** | R-12 (unchanged); Phase 05 Step 4.2 (a test that contradicts the contract is a deviation); lesson run_error_checks_on_planned_text |
| **Alternatives** | rewrap the skill text so every line holds "policy" — distorts the planned text for a line-based check; drop the exhaustive clause — loses R-12's coverage |
| **Materiality** | not material — no scenario changes; flagged for the review round because a planned assertion changed form |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 06/24 (log.md 14:09) |
