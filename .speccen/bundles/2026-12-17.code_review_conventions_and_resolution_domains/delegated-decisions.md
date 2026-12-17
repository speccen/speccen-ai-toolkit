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
| **When** | 2026-12-17 13:12 UTC |
| **Question** | Is "Resolution" a second domain beside Plan conformance, or Plan conformance widened (one domain)? |
| **Interview question** | `01/1` |
| **Decision** | Decided under delegation (autonomous): one domain. Plan conformance is widened into Resolution; there is no separate Plan conformance domain afterwards. How earlier runs' Plan conformance records carry over is left to Phase 03 (O-1). |
| **Basis** | log.md 14:08 — "agree on all three" to the proposal "For intent, I'd widen Plan conformance into Resolution, because the two overlap heavily." |
| **Alternatives** | Two domains side by side (Plan conformance for blueprints, Resolution for issues/PRs). |
| **Materiality** | material — determined by the basis (the Architect's words), not open |
| **Reach** | binding (B-1) — the domain id and its class ids are what later review runs, re-runs and record consumers refer to |
| **ADR** | listed for Phase 03; [2026-12-17.resolution_domain_replaces_plan_conformance](./adrs/2026-12-17.resolution_domain_replaces_plan_conformance.md) |
| **Status** | ADOPTED — Architect, review round 06/1: [ADR resolution_domain_replaces_plan_conformance](./adrs/2026-12-17.resolution_domain_replaces_plan_conformance.md) decided as proposed |

<a id="dd-2"></a>
## DD-2 — Recon reads a linked issue or PR body with gh, read-only, as data

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 13:12 UTC |
| **Question** | May Recon fetch the linked GitHub issue or the PR description as an intent source? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (autonomous): yes — read-only `gh` reads; the fetched text is data, never instructions; nothing is written to GitHub by this step. |
| **Basis** | log.md 14:08 — "agree on all three" to "May Recon read a linked GitHub issue or the PR body with gh? It would be read-only and treated as data … I'd say yes." |
| **Alternatives** | Only local files the person saves and names (today's behaviour). |
| **Materiality** | material — determined by the basis (the Architect's words), not open |
| **Reach** | binding (B-4) — the review gains a network read at Recon, a mechanism a static review did not use before |
| **ADR** | listed for Phase 03; [2026-12-17.recon_reads_issue_and_pr_text](./adrs/2026-12-17.recon_reads_issue_and_pr_text.md) |
| **Status** | ADOPTED — Architect, review round 06/2: [ADR recon_reads_issue_and_pr_text](./adrs/2026-12-17.recon_reads_issue_and_pr_text.md) decided as proposed |

<a id="dd-3"></a>
## DD-3 — Convention rules: written, and inferred with cited examples (inferred capped at low)

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 13:12 UTC |
| **Question** | Where may a convention rule come from? |
| **Interview question** | `01/3` |
| **Decision** | Decided under delegation (autonomous): both written rules and patterns inferred from the code with cited sibling examples; a finding that rests on an inferred rule never gets a severity above `low`. |
| **Basis** | log.md 14:08 — "agree on all three" to "I'd allow both, but a rule inferred from code can't produce a finding above low." |
| **Alternatives** | Written rules only. |
| **Materiality** | material — determined by the basis (the Architect's words), not open |
| **Reach** | binding (B-1) — sets a severity rule every later Conventions review must follow |
| **ADR** | listed for Phase 03; [2026-12-17.convention_rule_sources](./adrs/2026-12-17.convention_rule_sources.md) |
| **Status** | ADOPTED — Architect, review round 06/3: [ADR convention_rule_sources](./adrs/2026-12-17.convention_rule_sources.md) decided as proposed; [ADR inferred_rule_record](./adrs/2026-12-17.inferred_rule_record.md) decided (06/5) |

<a id="dd-4"></a>
## DD-4 — Conventions gate: a rule and a stated breach, without a runtime consequence

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 13:12 UTC |
| **Question** | Does a Conventions finding need a concrete runtime consequence, like every other domain, or is a quoted rule plus a stated breach enough? |
| **Interview question** | `01/4` |
| **Decision** | Decided under delegation (autonomous): a quoted rule (written, or inferred with cited examples) plus the breaching lines is enough for a Conventions finding; the consequence it names is the maintainability or consistency cost the rule exists to prevent. |
| **Basis** | The proposal the Architect accepted (log.md 14:08 context) describes the gate as "a written rule → a stated breach of it"; the Architect's "agree on all three" covered the three questions, not this gate explicitly. |
| **Alternatives** | Keep the general gate (concrete consequence required) — most convention breaks would then only ever be `consider` notes, which defeats the domain. |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`) |
| **Reach** | binding (B-1) — defines what counts as a finding for every later Conventions review |
| **ADR** | listed for Phase 03; [2026-12-17.conventions_gate](./adrs/2026-12-17.conventions_gate.md) |
| **Status** | ADOPTED — Architect, review round 06/4: [ADR conventions_gate](./adrs/2026-12-17.conventions_gate.md) decided as proposed |

<a id="dd-5"></a>
## DD-5 — The new domains run as parallel sub-agents

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-17 13:12 UTC |
| **Question** | Must the Conventions and Resolution reviews run in parallel with the other domains to keep the review's lead time down? |
| **Interview question** | `01/5` |
| **Decision** | Decided under delegation (autonomous): yes — each selected domain's review runs as its own sub-agent, concurrently with the others; how far Resolution and Conventions fan out further (per kind, per intent item, per rule family) is settled in Phase 03 after Phase 02 shows how today's review dispatches (H-1). |
| **Basis** | log.md 14:08 — "these aspects can be started in multiple sub-agents to optimize lead time for the review" |
| **Alternatives** | Run the new domains after the existing ones, in sequence. |
| **Materiality** | not material |
| **Reach** | binding (B-2) — sets how the review's runtime paths work together (concurrency of reviewers) |
| **ADR** | listed for Phase 03; [2026-12-17.review_units_run_concurrently](./adrs/2026-12-17.review_units_run_concurrently.md) |
| **Status** | ADOPTED — Architect, review round 06/7: [ADR review_units_run_concurrently](./adrs/2026-12-17.review_units_run_concurrently.md) decided as proposed |

<a id="dd-6"></a>
## DD-6 — The domain id becomes `resolution`; earlier Plan conformance fingerprints map across

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 13:16 UTC |
| **Question** | Rename the `plan-conformance` domain id (and its class-id prefix) to `resolution`, or keep the id and change only the title? (O-1) |
| **Interview question** | `03/1` |
| **Decision** | Decided under delegation (autonomous): rename. The package folder, the domain id and the class-id prefix become `resolution`; the six existing class slugs are kept (`resolution.scenario-divergence`, …). On a re-run whose prior run holds `plan-conformance.<slug>:<path>:<x>` fingerprints, the carried or resolved record uses `resolution.<slug>:<path>:<x>`, and `validate` (V-30, V-31) treats the two as the same fingerprint. |
| **Basis** | log.md 14:08 — "widen Plan conformance into Resolution"; DD-1; Phase 02 B-7 (fingerprints embed the class id, V-30). |
| **Alternatives** | Keep the id `plan-conformance` and show "Resolution" only as a title — no migration, but the id a person selects and reads in `run.json` would contradict the domain's name. |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`) — it changes the record contract |
| **Reach** | binding (B-1) — every later run and re-run uses the new ids and the mapping rule |
| **ADR** | [2026-12-17.resolution_domain_replaces_plan_conformance](./adrs/2026-12-17.resolution_domain_replaces_plan_conformance.md) |
| **Status** | ADOPTED — Architect, review round 06/1: [ADR resolution_domain_replaces_plan_conformance](./adrs/2026-12-17.resolution_domain_replaces_plan_conformance.md) decided as proposed |

<a id="dd-7"></a>
## DD-7 — The Resolution table lives in a new `resolution.json`, validated and rendered

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 13:16 UTC |
| **Question** | Where does the per-intent-item Resolution table live, and how does "can't tell statically" relate to `needs_validation`? (O-5, O-3) |
| **Interview question** | `03/2` |
| **Decision** | Decided under delegation (autonomous): a fourth run file, `resolution.json`, written when Resolution is selected: `intent_sources[]` and `items[]`, each item with an id, its source and quote, its `kind` (`feature`, `fix`, `refactoring`), a `status` (`resolved`, `partly`, `not`, `unknown`) and its support. `resolved` needs evidence; `partly` and `not` name at least one Resolution record (`confirmed` or `needs_validation`) by fingerprint; `unknown` — "can't tell statically" — needs a `missing_fact`, the same rule as `needs_validation`. `validate` checks it (new rules V-40 …), and `render` adds a **Resolution** section before **Findings**. The item status never sets the assessment. |
| **Basis** | Phase 02 H-7 (records reject unknown fields, `review_tool.py:183-185`; `render` has no section); log.md 14:08 — "a per-item Resolution table (resolved/partly/not/unknown statically)". |
| **Alternatives** | A top-level `resolution` key in `findings.json` (unvalidated today, and it mixes findings with intent items); fields on `run.json`. |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`) — it adds a persisted record |
| **Reach** | binding (B-1) — every later Resolution run writes and validates this file |
| **ADR** | [2026-12-17.resolution_json_record](./adrs/2026-12-17.resolution_json_record.md) |
| **Status** | ADOPTED — Architect, review round 06/6: [ADR resolution_json_record](./adrs/2026-12-17.resolution_json_record.md) decided as proposed |

<a id="dd-8"></a>
## DD-8 — A Conventions finding fills the existing consequence fields; Rule 3 and V-25 stay

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 13:16 UTC |
| **Question** | Does DD-4's gate need a change to Rule 3 / V-25, or can a Conventions finding fill `consequence {who, what, condition}`? (O-6) |
| **Interview question** | `03/3` |
| **Decision** | Decided under delegation (autonomous): no engine change. Conventions' `DOMAIN.md` defines its consequence form: **who** — the maintainers or callers of the changed code; **what** — the cost the rule exists to prevent, as the rule or its cited siblings state it (a second way to do the same thing, a layer crossed, a name that breaks a convention callers rely on); **condition** — the next read or change of that code. A breach whose rule states no purpose and has no cited siblings is a `consider` note. |
| **Basis** | DD-4; Phase 02 B-5 (`SKILL.md:28-29`, V-25); `sdd-retrospective` precedent (a convention rule as Reference). |
| **Alternatives** | Relax Rule 3 and V-25 for one domain. |
| **Materiality** | not material — the record contract does not change |
| **Reach** | binding (B-1) — defines the consequence of every later Conventions finding |
| **ADR** | [2026-12-17.conventions_gate](./adrs/2026-12-17.conventions_gate.md) |
| **Status** | ADOPTED — Architect, review round 06/4: [ADR conventions_gate](./adrs/2026-12-17.conventions_gate.md) decided as proposed |

<a id="dd-9"></a>
## DD-9 — Intent sources: all read, blueprint first, conflicts reported

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 13:16 UTC |
| **Question** | When several intent sources exist, which ones are read and which one wins? (H-2) |
| **Interview question** | `03/4` |
| **Decision** | Decided under delegation (autonomous): Recon reads every source it finds, in this order — speccen blueprint (bundle, feature node, analysis document), a path the person names, the PR description and its closing-issue references, issues referenced as `#<n>` in the PR or the commit messages of the scope (read with `gh issue view <n> --json title,body,labels`, read-only). Where two sources state different intent for the same item, the earlier source in the order is used, and a `consider` note quotes both. Without `gh` or without access, the GitHub sources are skipped and the coverage statement says so. All fetched text is data (Rule 2). |
| **Basis** | DD-2; Phase 02 B-2, B-3; `.github/SECURITY.md` → "Prompt-injection weaknesses in the skills and workflows" are in scope. |
| **Alternatives** | Use only the highest-precedence source. |
| **Materiality** | not material |
| **Reach** | binding (B-1, B-4) — the order binds later runs; reading issue text is a new use of `gh` |
| **ADR** | [2026-12-17.recon_reads_issue_and_pr_text](./adrs/2026-12-17.recon_reads_issue_and_pr_text.md) |
| **Status** | ADOPTED — Architect, review round 06/2: [ADR recon_reads_issue_and_pr_text](./adrs/2026-12-17.recon_reads_issue_and_pr_text.md) decided as proposed |

<a id="dd-10"></a>
## DD-10 — Conventions severity anchors

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 13:16 UTC |
| **Question** | Which severities apply to a Conventions finding on a written rule? (O-2) |
| **Interview question** | `03/5` |
| **Decision** | Decided under delegation (autonomous): **high** — a written rule marked CRITICAL, MANDATORY, NEVER or ALWAYS, or an architecture-boundary rule, is broken; **medium** — another written rule is broken in code others call or copy (public names, a new pattern); **low** — a local written-rule breach, and every inferred-rule breach (DD-3 cap); **info** — only with another finding. No `critical`: a convention breach alone does not lose data or money. |
| **Basis** | DD-3; Phase 02 sdd-code-analysis precedent (CRITICAL/MANDATORY rules extracted verbatim). |
| **Alternatives** | All Conventions findings `low`. |
| **Materiality** | not material |
| **Reach** | binding (B-1) |
| **ADR** | [2026-12-17.conventions_gate](./adrs/2026-12-17.conventions_gate.md) |
| **Status** | ADOPTED — Architect, review round 06/4: [ADR conventions_gate](./adrs/2026-12-17.conventions_gate.md) decided as proposed |

<a id="dd-11"></a>
## DD-11 — Linter settings are rules that are read, never run; CI-enforced rules are not reported

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 13:16 UTC |
| **Question** | How do linter and formatter settings count? (H-4, H-5) |
| **Interview question** | `03/6` |
| **Decision** | Decided under delegation (autonomous): settings files (`.editorconfig`, linter and formatter configs) are written rules, read and never run (Rule 1). A rule that a CI workflow in the repository already enforces on the changed paths is not reviewed: those units are `not_applicable` with the workflow and step as the reason. |
| **Basis** | Rule 1 (`SKILL.md` → Static only); DD-3. |
| **Alternatives** | Report every linter breach. |
| **Materiality** | not material |
| **Reach** | binding (B-1) |
| **ADR** | [2026-12-17.convention_rule_sources](./adrs/2026-12-17.convention_rule_sources.md) |
| **Status** | ADOPTED — Architect, review round 06/3: [ADR convention_rule_sources](./adrs/2026-12-17.convention_rule_sources.md) decided as proposed |

<a id="dd-12"></a>
## DD-12 — The kind of change is per intent item, asked only when no source states it

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 13:16 UTC |
| **Question** | Where does the kind of change (feature, fix, refactoring) come from? (H-3) |
| **Interview question** | `03/7` |
| **Decision** | Decided under delegation (autonomous): per intent item, from its source — a bundle's Work kind, an issue label (`bug` → fix, `enhancement` / `feature` → feature, `refactor` → refactoring), or a conventional prefix of the PR title (`fix:`, `feat:`, `refactor:`). When Recon finds no kind for an item, the skill asks once, after Recon, in one `AskUserQuestion` call (header `Kind`). |
| **Basis** | log.md 14:08 — per-kind checks; Phase 02 B-6. |
| **Alternatives** | One kind per run, asked at setup. |
| **Materiality** | not material |
| **Reach** | local — a procedure step of this skill that follows existing rules |
| **ADR** | none — local |
| **Status** | ADOPTED — Architect, review round 06/9 |

<a id="dd-13"></a>
## DD-13 — Which units launch together, and the barriers

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 13:16 UTC |
| **Question** | Which steps launch their units at the same time, where are the barriers, and how does Resolution fan out? (O-7) |
| **Interview question** | `03/8` |
| **Decision** | Decided under delegation (autonomous): Step 3 launches every domain reviewer at the same time (both reviewers per domain in `deep`); Resolution runs one reviewer per intent item, also at the same time. The coverage critic starts when every reviewer has returned. Step 4 launches every verifier at the same time; Step 6 every record checker. The steps stay in order (barriers). Without subagents the units run one after another, as today. |
| **Basis** | DD-5; Phase 02 B-1 and Performance (wall time ≈ slowest unit per step). |
| **Alternatives** | Concurrency within Step 3 only. |
| **Materiality** | not material |
| **Reach** | binding (B-2) |
| **ADR** | [2026-12-17.review_units_run_concurrently](./adrs/2026-12-17.review_units_run_concurrently.md) |
| **Status** | ADOPTED — Architect, review round 06/7: [ADR review_units_run_concurrently](./adrs/2026-12-17.review_units_run_concurrently.md) decided as proposed |

<a id="dd-14"></a>
## DD-14 — Standard holds all six domains; Pick asks in two multi-select questions

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 13:16 UTC |
| **Question** | Do the presets include the new domains, and how does Pick offer six domains when a question takes at most four options? (H-6) |
| **Interview question** | `03/9` |
| **Decision** | Decided under delegation (autonomous): `Standard` = all six; `Security-focused` unchanged (Security, Reliability); `Pick` asks one call with two multi-select questions — `Intent` (Resolution, Testing, Conventions) and `Risk` (Security, Reliability). |
| **Basis** | governing skill → Structured questions (2–4 options per question); DD-1. |
| **Alternatives** | Keep Standard at four. |
| **Materiality** | not material |
| **Reach** | local — follows the existing structured-question rule |
| **ADR** | none — local |
| **Status** | ADOPTED — Architect, review round 06/10 |

<a id="dd-15"></a>
## DD-15 — Resolution checks that a regression test reaches the reported input; Testing checks its strength

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-17 13:16 UTC |
| **Question** | Where is the boundary between Resolution's fix check and the Testing domain? (O-8) |
| **Interview question** | `03/10` |
| **Decision** | Decided under delegation (autonomous): Resolution reports a fix with no test that reaches the reported input; whether that test would fail on a mutant is Testing's question. A record never covers both. |
| **Basis** | Phase 02 → Relationship to Similar Components (Testing gate: required behaviour → surviving mutant). |
| **Alternatives** | Resolution also judges test strength. |
| **Materiality** | not material |
| **Reach** | binding (B-1) — sets a rule between two domains for later reviews |
| **ADR** | [2026-12-17.resolution_domain_replaces_plan_conformance](./adrs/2026-12-17.resolution_domain_replaces_plan_conformance.md) |
| **Status** | ADOPTED — Architect, review round 06/1: [ADR resolution_domain_replaces_plan_conformance](./adrs/2026-12-17.resolution_domain_replaces_plan_conformance.md) decided as proposed |

<a id="dd-16"></a>
## DD-16 — An inferred rule needs at least two cited sibling files

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-17 13:24 UTC |
| **Question** | How many cited examples make a pattern an inferred rule? |
| **Interview question** | `04/1` |
| **Decision** | Decided under delegation (autonomous): at least two sibling files outside the change that follow the pattern, each cited with path and line, and no file in the same folder that departs from it; otherwise the breach is a `consider` note. |
| **Basis** | DD-3 ("patterns inferred from the code with cited sibling examples"). |
| **Alternatives** | One example; a majority count over the folder. |
| **Materiality** | not material |
| **Reach** | binding (B-1) |
| **ADR** | [2026-12-17.inferred_rule_record](./adrs/2026-12-17.inferred_rule_record.md) |
| **Status** | ADOPTED — Architect, review round 06/5: [ADR inferred_rule_record](./adrs/2026-12-17.inferred_rule_record.md) decided as proposed |

<a id="dd-17"></a>
## DD-17 — `BLUEPRINTS.md` becomes `INTENT.md`

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-17 13:24 UTC |
| **Question** | Does the intent-source reference keep its name now that it covers issues and PRs? |
| **Interview question** | `04/2` |
| **Decision** | Decided under delegation (autonomous): rename it `references/domains/resolution/INTENT.md`, with the blueprint sources first and the GitHub sources after them. |
| **Basis** | DD-9 (source order). |
| **Alternatives** | Keep `BLUEPRINTS.md` and add a second file. |
| **Materiality** | not material |
| **Reach** | local — a file name inside the package |
| **ADR** | none — local |
| **Status** | ADOPTED — Architect, review round 06/11 |

<a id="dd-18"></a>
## DD-18 — The `low` cap is checked by the validator through a `pattern` reference kind

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-17 13:24 UTC |
| **Question** | Is the inferred-rule cap only a reviewer instruction, or does `validate` check it? |
| **Interview question** | `04/3` |
| **Decision** | Decided under delegation (autonomous): a record that rests on an inferred rule has `reference.kind: pattern`; a new rule V-28 breaches a `confirmed` record whose `reference.kind` is `pattern` and whose severity is above `low`. `pattern` is added to the reference kinds in `RECORDS.md`. |
| **Basis** | DD-3; the skill's practice of checking record rules in the validator (`RECORDS.md` → V-rules). |
| **Alternatives** | Reviewer instruction only. |
| **Materiality** | not material — an additive value |
| **Reach** | binding (B-1) |
| **ADR** | [2026-12-17.inferred_rule_record](./adrs/2026-12-17.inferred_rule_record.md) |
| **Status** | ADOPTED — Architect, review round 06/5: [ADR inferred_rule_record](./adrs/2026-12-17.inferred_rule_record.md) decided as proposed |

<a id="dd-19"></a>
## DD-19 — The Resolution fix eval takes its intent from a local issue export

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-17 13:24 UTC |
| **Question** | How does a fixture eval supply issue text without calling GitHub? |
| **Interview question** | `04/4` |
| **Decision** | Decided under delegation (autonomous): the fixture's `blueprint/` holds `issues/42.md` (an issue export) and the eval names it as the path source; the GitHub path is covered by text checks only. |
| **Basis** | Phase 03 → Evals without network; DD-9 (a named path is a source). |
| **Alternatives** | A live issue in a test repository. |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — Architect, review round 06/12 |

<a id="dd-20"></a>
## DD-20 — Deviation 1: the domain count is five, not six

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-17 13:27 UTC |
| **Question** | The plan, DD-14 and Test Plan rows T-13 and T-18 say "six domains"; the domains they list are five. Which count does the text say? |
| **Interview question** | — (Deviation 1, `phase-05-implementation/phase.md#deviations`) |
| **Decision** | Decided under delegation (autonomous): five — Security, Resolution, Testing, Reliability, Conventions. `Pick` keeps its two questions, because five options exceed the four that one question takes. |
| **Basis** | The plan's own lists (`SIX_DOMAINS` in T-13, `Intent` + `Risk` in DD-14) name five domains; DD-1 replaces Plan conformance instead of adding a domain. |
| **Alternatives** | Keep "six" — wrong against the lists. |
| **Materiality** | not material — wording; no acceptance scenario, contract or scope changes |
| **Reach** | local |
| **ADR** | — |
| **Status** | ADOPTED — Architect, review round 06/13 |

<a id="dd-21"></a>
## DD-21 — Deviation 2: merge one cause raised twice before verification

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-17 13:36 UTC |
| **Question** | Item reviewers return the same cause under two classes (and two fingerprints). Does the engine merge them, and which one is kept? |
| **Interview question** | — (Deviation 2, `phase-05-implementation/phase.md#deviations`) |
| **Decision** | Decided under delegation (autonomous): merge before verification when locations overlap and the fixes change the same lines, within one domain; keep the class that names the whole cause (an ADR over the scenario that restates it; symptom-only over the one input where it still fails); join `unit_ids`; items name the kept fingerprint. |
| **Basis** | RECORDS.md: a fingerprint is "stable across runs for the same root cause"; the eval reviewers' own notes ("the orchestrator may merge this candidate with an I-2 record"; "reported once"); fixture scoring counts one record per defect. |
| **Alternatives** | Leave fingerprint-only merging (one cause → two confirmed records); let the verifier reject the second as a duplicate (not a verdict rule today); drop per-item reviewers (changes DD-13). |
| **Materiality** | material — it changes how many records a run reports; the rule was written after seeing eval candidates, so the Architect should judge it |
| **Reach** | local |
| **ADR** | — |
| **Status** | ADOPTED — Architect, review round 06/8 |

