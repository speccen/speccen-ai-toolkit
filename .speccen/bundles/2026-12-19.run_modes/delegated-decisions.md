---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# run modes — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — In `guided`, the closing "yes" and the passed gate test start Phase 02

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 09:08 UTC |
| **Question** | In `guided`, does Phase 01 still end with "Is this where we stand?", and do its "yes" and the passed gate test start Phase 02 without a separate go? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (autonomous): yes. `guided` keeps the whole Phase 01 interview, its closing question included — the Architect is present for it. The "yes" confirms the understanding; once the gate test passes, Phase 02 starts with no separate go signal. "not yet" keeps the interview going, as in `interactive`. |
| **Basis** | log.md 10:05 — "in gated, runninh phase 01 and 02 without stopping"; "but phase 01 should hold a interview round to clarify the task, requirement, specification, ..." |
| **Alternatives** | Drop the closing question in `guided`, so the last interview answer is followed directly by the gate test. |
| **Materiality** | `MATERIAL — unconfirmed` (taken under `stops: proceed`) — it sets the 01 → 02 gate of a mode (the phase structure); the basis supports both readings |
| **Reach** | binding (B-1) — every later `guided` run follows this rule for leaving Phase 01 |
| **ADR** | listed for Phase 03; [2026-12-19.guided_exit_from_phase_01](./adrs/2026-12-19.guided_exit_from_phase_01.md) |
| **Status** | ADOPTED — Architect, review round 06/1: [ADR guided_exit_from_phase_01](./adrs/2026-12-19.guided_exit_from_phase_01.md) decided as proposed |

<a id="dd-2"></a>
## DD-2 — In `guided`, the AI runs the Phase 01 gate test

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 09:08 UTC |
| **Question** | In `guided`, does the AI run the Phase 01 gate test and write it under `## Delegate gate check`, stopping for the Architect if a repair within `repairs.gate` does not pass it? |
| **Interview question** | `01/3` |
| **Decision** | Decided under delegation (autonomous): yes. The Phase 01 gate test runs as in a delegated mode — the Quality Criteria item by item with evidence, the self-check, no verifier (Phase 01 has no code evidence) — and is written under the same heading. A failure is repaired within `repairs.gate`; if it still fails, the run stops and asks the Architect, who is present in `guided`. |
| **Basis** | brief §2.1 — "In `guided`, the gate test replaces the go signal at 01 → 02." |
| **Alternatives** | A lighter check for `guided` with its own heading; or no check, the closing "yes" alone. |
| **Materiality** | not material — the brief decides that the gate test replaces the go signal; the heading and the repair budget follow existing rules |
| **Reach** | binding (B-1) — every later `guided` run leaves Phase 01 this way |
| **ADR** | listed for Phase 03; [2026-12-19.guided_phase_01_gate_test](./adrs/2026-12-19.guided_phase_01_gate_test.md) |
| **Status** | ADOPTED — Architect, review round 06/2: [ADR guided_phase_01_gate_test](./adrs/2026-12-19.guided_phase_01_gate_test.md) decided as proposed |

<a id="dd-3"></a>
## DD-3 — `--mode` applies only at bundle creation

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 09:08 UTC |
| **Question** | Does `--mode` apply only when a bundle is created, so a different `--mode` on resume is reported in one line and ignored? |
| **Interview question** | `01/4` |
| **Decision** | Decided under delegation (autonomous): yes. `--mode` answers the Mode question at bundle creation and is written to the bundle's `speccen-config.yaml`, like a Mode answer. On resume, a `--mode` equal to the bundle's mode is accepted silently; a different one is reported in one line and ignored — changing a running bundle's mode stays the Architect's edit of the config file. |
| **Basis** | log.md 10:05 — "4: one per flow/run"; brief §2.1 — "The mode is chosen at session start and kept for the whole bundle." |
| **Alternatives** | `--mode` on resume switches the bundle's mode. |
| **Materiality** | material — determined by the basis (one mode per run), not open |
| **Reach** | binding (B-1) — a public parameter of `speccen:start` that later runs and bots rely on |
| **ADR** | listed for Phase 03; [2026-12-19.mode_parameter_at_bundle_creation](./adrs/2026-12-19.mode_parameter_at_bundle_creation.md) |
| **Status** | ADOPTED — Architect, review round 06/3: [ADR mode_parameter_at_bundle_creation](./adrs/2026-12-19.mode_parameter_at_bundle_creation.md) decided as proposed |

<a id="dd-4"></a>
## DD-4 — `repairs.retrospective` is added now, `factory`-only

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 09:08 UTC |
| **Question** | Is `repairs.retrospective` added in this bundle, although only `factory` (#63) reads it? |
| **Interview question** | `01/8` |
| **Decision** | Decided under delegation (autonomous): yes. The key is part of the v6 `repairs:` block, documented as `factory`-only; no mode reads it until #63. |
| **Basis** | brief §2.2 — the config block lists `retrospective: 2   # 0–5  — factory only, see part 3`. |
| **Alternatives** | Add the key in #63 together with `factory`, needing a v7 config upgrade. |
| **Materiality** | not material — determined by the brief |
| **Reach** | binding (B-1) — a config key later projects and #63 rely on |
| **ADR** | listed for Phase 03; [2026-12-19.repairs_retrospective_key_added_now](./adrs/2026-12-19.repairs_retrospective_key_added_now.md) |
| **Status** | ADOPTED — Architect, review round 06/4: [ADR repairs_retrospective_key_added_now](./adrs/2026-12-19.repairs_retrospective_key_added_now.md) decided as proposed |

<a id="dd-5"></a>
## DD-5 — The v6 upgrade rewrites the project file; bundle and local files are mapped when read

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 09:15 UTC |
| **Question** | Does the migration rewrite bundle and local config files, or map them when read? |
| **Interview question** | `03/1` |
| **Decision** | Decided under delegation (autonomous): Session Start Step 0 rewrites the **project** file to v6 (its existing write, now allowed to change values for this upgrade only). Bundle and local files are **never rewritten**: their v5 values are mapped when read, and each mapping is reported once per session in one line. |
| **Basis** | Convention: `SKILL.md:581-583` — the bundle file is written once, then changed only by the Architect's hand, or by the AI when the Architect asks for that exact change; a local file never on the AI's initiative (Phase 02, K-4 confirmed). Brief §2.3 — "The same mapping applies to bundle files and local files when a bundle is resumed." |
| **Alternatives** | Rewrite bundle and local files at resume (breaks the ownership rule). |
| **Materiality** | material — determined by the basis (ownership convention + brief), not open |
| **Reach** | binding (B-1) — every later upgrade and resume follows this rule for config files |
| **ADR** | [2026-12-19.v6_upgrade_rewrites_project_file_only](./adrs/2026-12-19.v6_upgrade_rewrites_project_file_only.md) |
| **Status** | ADOPTED — Architect, review round 06/5: [ADR v6_upgrade_rewrites_project_file_only](./adrs/2026-12-19.v6_upgrade_rewrites_project_file_only.md) decided as proposed |

<a id="dd-6"></a>
## DD-6 — Bundle files carry `version: 6`; v5 bundle files are mapped with the project's kept v5 `stops`

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 09:15 UTC |
| **Question** | How does a reader tell a v5 bundle config file from a v6 one, and map it correctly? |
| **Interview question** | `03/2` |
| **Decision** | Decided under delegation (autonomous): from v6 on, a bundle `speccen-config.yaml` is written with `version: 6`. A bundle file without `version` is a v5 file and is mapped with the brief's table. Because a v5 bundle's effective `stops` usually came from the project file, the v6 upgrade keeps the project's old top-level `stops` as `v5-stops:` (with a comment: read only for bundle files written before version 6) instead of dropping it; per-phase `stops` that differed are reported and dropped (one mode per run). |
| **Basis** | Brief §2.3 — map the *effective* value, "including when `stops` is missing anywhere"; Phase 02 Data Model — bundle files carry no `version` (K-7 confirmed); the project file's `stops` is removed by v6 (brief §2.2), so without a kept value a v5 bundle's effective value cannot be computed. |
| **Alternatives** | (a) Treat every unversioned `mode: autonomous` as `supervised` (changes behaviour for bundles that ran with `proceed`, like 12 of 13 here). (b) Ask at resume (not possible for bots in #63). |
| **Materiality** | `MATERIAL — unconfirmed` (taken under `stops: proceed`) — a new key in the project file and a resolution rule; the basis requires the effective mapping but not the mechanism |
| **Reach** | binding (B-1) — every resumed pre-v6 bundle and every later upgrade relies on it |
| **ADR** | [2026-12-19.v5_bundle_files_mapped_with_kept_stops](./adrs/2026-12-19.v5_bundle_files_mapped_with_kept_stops.md) |
| **Status** | ADOPTED — Architect, review round 06/6: [ADR v5_bundle_files_mapped_with_kept_stops](./adrs/2026-12-19.v5_bundle_files_mapped_with_kept_stops.md) decided as proposed |

<a id="dd-7"></a>
## DD-7 — The rename covers mode values only; descriptive "gated workflow" text stays

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 09:15 UTC |
| **Question** | Does renaming `gated` reach the audit and code skills and the plugin metadata? |
| **Interview question** | `03/3` |
| **Decision** | Decided under delegation (autonomous): every place `gated` names the **mode value** becomes `interactive` — including the interview skill's "Outside a bundle … `gated` only" (becomes `interactive` only). Text that describes a skill's own fixed gates ("a gated workflow" in `audit-maturity` and `code-documentation`, "phase-gated", "evidence-gated") and other meanings (gate test, Gate Enforcement) keep their words. Plugin keywords replace `gated` with `interactive` and add `guided`, `supervised`. |
| **Basis** | Log 10:05 — "yes, interactive and guided" (the mode rename); Phase 02 → Relationship to Similar Components (the uses separate by meaning). |
| **Alternatives** | Rename every "gated" (changes descriptions that are not about the mode); rename only inside skills/sdd. |
| **Materiality** | not material — wording; no contract, scenario or behaviour changes |
| **Reach** | local — a wording scope inside this change |
| **ADR** | none — local decision |
| **Status** | ADOPTED — Architect, review round 06/11 |

<a id="dd-8"></a>
## DD-8 — The per-phase setup "you own the specification and the accept" is dropped

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 09:15 UTC |
| **Question** | Is losing the README setup "the delegate analyses; you own the specification and the accept" accepted, with no replacement mechanism? |
| **Interview question** | `03/4` |
| **Decision** | Decided under delegation (autonomous): yes. Per-phase `mode` is removed, so that setup has no equivalent; the README drops it and the "Fully autonomous" example becomes `mode: autonomous` with `prototypes: 2`. No narrower mechanism is added. |
| **Basis** | Log 10:05 — "we do no longer need per phase mode overrides, I think"; "4: one per flow/run". |
| **Alternatives** | Keep a per-phase `gate:` key for 04/05 only; add a mode for it. |
| **Materiality** | material — determined by the basis, not open |
| **Reach** | binding (B-5) — users can no longer own only the specification and the accept in a delegated run |
| **ADR** | [2026-12-19.per_phase_setup_dropped](./adrs/2026-12-19.per_phase_setup_dropped.md) |
| **Status** | ADOPTED — Architect, review round 06/7: [ADR per_phase_setup_dropped](./adrs/2026-12-19.per_phase_setup_dropped.md) decided as proposed |

<a id="dd-9"></a>
## DD-9 — `repairs.tests` replaces the retry count only; the Phase 03 cap stays two

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 09:15 UTC |
| **Question** | Does `repairs.tests` also cover the Phase 03 iteration cap that shares its sentence? |
| **Interview question** | `03/5` |
| **Decision** | Decided under delegation (autonomous): no. `repairs.tests` replaces "retried at most twice" only; the Phase 03 loop stays capped at two iterations, written as its own sentence. |
| **Basis** | Brief §2.2 — the `repairs:` block comments `tests` as "reverts and retries of a still-red planned test (was hard-coded 2)". |
| **Alternatives** | One budget for both. |
| **Materiality** | not material — determined by the brief |
| **Reach** | local — the cap keeps today's value |
| **ADR** | none — local decision |
| **Status** | ADOPTED — Architect, review round 06/12 |

<a id="dd-10"></a>
## DD-10 — Invalid `repairs` values count as the lowest: gate 1, tests 1, retrospective 0

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 09:15 UTC |
| **Question** | What does an invalid `repairs.gate`, `repairs.tests` or `repairs.retrospective` count as? |
| **Interview question** | `03/6` |
| **Decision** | Decided under delegation (autonomous): the lowest value of its range — `gate` 1 (as `fixes` today), `tests` 1, `retrospective` 0 — so a doubt means fewer automatic repairs, never more. Defaults: 5, 2, 2. A missing key means its default. |
| **Basis** | Standing ADR `2026-11-11.fix_budget_ceiling_10` ("an invalid value counts as 1"); `2026-11-12.fix_budget_default_5`; fail-safe principle `SKILL.md:557` (every doubt resolves to the safer setting); brief §2.2 ranges and defaults. |
| **Alternatives** | Invalid counts as the default. |
| **Materiality** | not material — follows the standing ADR's pattern and the fail-safe |
| **Reach** | binding (B-1) — config readers and later bundles follow it |
| **ADR** | [2026-12-19.invalid_repairs_values_count_lowest](./adrs/2026-12-19.invalid_repairs_values_count_lowest.md) |
| **Status** | ADOPTED — Architect, review round 06/8: [ADR invalid_repairs_values_count_lowest](./adrs/2026-12-19.invalid_repairs_values_count_lowest.md) decided as proposed |

<a id="dd-11"></a>
## DD-11 — Delegated-mode references are renamed: `delegated-execution.md`, `references/delegated.md`

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 09:15 UTC |
| **Question** | Are `references/autonomous-execution.md` and each phase's `references/autonomous.md` renamed, now that `autonomous` names one of three delegated modes? |
| **Interview question** | `03/7` |
| **Decision** | Decided under delegation (autonomous): yes — `delegated-execution.md` and `references/delegated.md`, since they apply to `supervised`, `autonomous` and later `factory`. Links, the guardrail lock and the tests' path constants move with them. |
| **Basis** | Brief §2.1 — names "delegated mode" as the collective term for `supervised`, `autonomous` and (later) `factory`. |
| **Alternatives** | Keep the file names (a file named for one mode governs three). |
| **Materiality** | not material — file names, no behaviour |
| **Reach** | binding (B-1) — every skill and test links these paths |
| **ADR** | [2026-12-19.delegated_reference_files_renamed](./adrs/2026-12-19.delegated_reference_files_renamed.md) |
| **Status** | ADOPTED — Architect, review round 06/9: [ADR delegated_reference_files_renamed](./adrs/2026-12-19.delegated_reference_files_renamed.md) decided as proposed |

<a id="dd-12"></a>
## DD-12 — The decisions file's type becomes `Decisions`

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 09:20 UTC |
| **Question** | Does the renamed decisions file also change its frontmatter `type` to `Decisions`? |
| **Interview question** | `04/1` |
| **Decision** | Decided under delegation (autonomous): yes — `type: Decisions`, description "Decisions taken under delegation — review, adopt or override"; the `index.md` row reads `Decisions`. An older bundle's `DelegatedDecisions` file is read as is. |
| **Basis** | Brief §2.4 — the file "has to cover the Architect's decisions as well as the delegate's"; DD-11 (names follow the collective term). |
| **Alternatives** | Keep `type: DelegatedDecisions` with the new file name. |
| **Materiality** | not material — a record type, no behaviour |
| **Reach** | binding (B-1) — the index generator and later skills read the type |
| **ADR** | [2026-12-19.decisions_file_type_renamed](./adrs/2026-12-19.decisions_file_type_renamed.md) |
| **Status** | ADOPTED — Architect, review round 06/10: [ADR decisions_file_type_renamed](./adrs/2026-12-19.decisions_file_type_renamed.md) decided as proposed |

<a id="dd-13"></a>
## DD-13 — New text tests go in `tests/sdd-implementation/test_run_modes.py`

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 09:20 UTC |
| **Question** | Do the new text tests go next to the existing skill-text tests? |
| **Interview question** | `04/2` |
| **Decision** | Decided under delegation (autonomous): yes — a new module `test_run_modes.py` in `tests/sdd-implementation/`, reusing the helpers' style of `test_skill_text.py`. |
| **Basis** | Phase 02 → Test conventions (skill-text proof tests live in `tests/sdd-implementation/test_skill_text.py`). |
| **Alternatives** | A new folder `tests/sdd-governing/`. |
| **Materiality** | not material |
| **Reach** | local — test placement |
| **ADR** | none — local decision |
| **Status** | ADOPTED — Architect, review round 06/13 |

<a id="dd-14"></a>
## DD-14 — Earlier Proof tests that pin the old wording follow the new wording

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 09:20 UTC |
| **Question** | Are the earlier bundles' Proof tests that pin the old wording updated, keeping their strength? |
| **Interview question** | `04/3` |
| **Decision** | Decided under delegation (autonomous): yes — path constants and pinned sentences in `test_skill_text.py` change to the new names and words; each assertion keeps what it asserts (same sentence, same place, new words). No assertion is removed or loosened. |
| **Basis** | Brief §2.1 – §2.4 change that text; Invariant 10 forbids weakening an assertion to make a test pass, not following a changed requirement; Phase 02 → Test conventions (the pinning tests). |
| **Alternatives** | Leave them failing (blocks the accept); delete them (weakens coverage). |
| **Materiality** | not material — the requirement change comes from the brief |
| **Reach** | local — the tests' own text |
| **ADR** | none — local decision |
| **Status** | ADOPTED — Architect, review round 06/14 |

<a id="dd-15"></a>
## DD-15 — No CI workflow for `tests/sdd-implementation` in this bundle

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 09:20 UTC |
| **Question** | Is a CI workflow for `tests/sdd-implementation` added in this bundle? |
| **Interview question** | `04/4` |
| **Decision** | Decided under delegation (autonomous): no — out of the brief's scope; recorded as not covered and in the open items. The suite runs locally in Phase 05. |
| **Basis** | Brief §3 (scope); Phase 02 → Test conventions (CI runs only `tests/code-review`, `tests/arch-ontology` and the guardrail check). |
| **Alternatives** | Add a workflow now. |
| **Materiality** | not material |
| **Reach** | local — reported, nothing built |
| **ADR** | none — local decision |
| **Status** | ADOPTED — Architect, review round 06/15 |

<a id="dd-16"></a>
## DD-16 — Deviation 1: Step 0's upgrade example keeps the old keys

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-19 09:32 UTC |
| **Question** | The 6.2 leftover scan expected old keys only in `config-upgrade.md`; Step 0's example of the upgrade line also names them. Keep it? |
| **Interview question** | — (Deviation 1) |
| **Decision** | Decided under delegation (autonomous): APPROVED — keep the example; it is migration text that shows what the one-line upgrade report says. |
| **Basis** | Plan Phase 6 **Why** (the final text is consistent); brief §2.3 ("one line per rewrite"). |
| **Alternatives** | Remove the example and point to `config-upgrade.md`. |
| **Materiality** | not material — changes no scenario, contract or scope |
| **Reach** | local — wording of an example |
| **ADR** | none — local decision |
| **Status** | ADOPTED — Architect, review round 06/16 |
