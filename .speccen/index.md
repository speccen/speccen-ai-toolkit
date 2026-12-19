---
type: Index
---

# speccen-ai-toolkit — Durable Store

## Timeline
- [Timeline](./timeline.md) — features & refactorings, oldest-first

## Features
- [Use cheaper subagent to work](./features/2026-11-05.use_cheaper_subagent_to_work/node.md) — active
- [Set allowed budget for autonomous phases](./features/2026-11-12.set_allowed_budget_for_autonomous_phases/node.md) — active
- [Questions to the Architect: [number | text] subjects, never a bare label](./features/2026-11-13.questions_to_the_architect_number_text_subjects_never_a_bare_label/node.md) — active
- [Use narrow verifier for phase checks](./features/2026-11-15.use_narrow_verifier_for_phase_checks/node.md) — active
- [Rename audit skills](./features/2026-11-18.rename_audit_skills/node.md) — active
- [code-review-rigor](./features/2026-12-01.code_review_rigor/node.md) — active
- [ossie export for data store ontology](./features/2026-12-13.ossie_export_for_data_store_ontology/node.md) — active
- [code layer of the system ontology](./features/2026-12-13.code_layer_of_the_system_ontology/node.md) — active
- [service contract and navigation for the component ontology view](./features/2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/node.md) — active
- [design language for the component ontology view](./features/2026-12-14.design_language_for_the_component_ontology_view/node.md) — active
- [service contract sidebar and consumer highlighting for the component ontology view](./features/2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view/node.md) — active
- [add a fourth test level tests none](./features/2026-12-17.add_a_fourth_test_level_tests_none/node.md) — active
- [code-review conventions and resolution domains](./features/2026-12-17.code_review_conventions_and_resolution_domains/node.md) — active
- [run modes](./features/2026-12-19.run_modes/node.md) — active
- [Chesterton fence and dependency policy](./features/2026-12-19.chesterton_fence_and_dependency_policy/node.md) — active
- [Factory mode](./features/2026-12-19.factory_mode/node.md) — active

## Decisions
- [Searches share the phase's `model` tier — no separate search key](./decisions/2026-11-05.code_search_tier.md) — active
- [Searches run on `speccen-worker`, not on a host's built-in search agent](./decisions/2026-11-05.code_search_agent.md) — active
- [One search unit for code, bundle and store](./decisions/2026-11-05.bundle_store_lookup_unit.md) — active
- [The gate-test self-check has a fifth check: interview structure](./decisions/2026-11-05.self_check_interview_structure.md) — active
- [A gate test makes no progress when a breach comes back or more rows fail — not when fewer rows fail](./decisions/2026-11-11.fix_progress_by_breaches.md) — active
- [The fix budget is at most 10 fix attempts; an invalid value counts as 1](./decisions/2026-11-11.fix_budget_ceiling_10.md) — superseded
- [The fix budget defaults to 5 fix attempts; absence and the upgrade both mean 5](./decisions/2026-11-12.fix_budget_default_5.md) — superseded
- [Labels stay and travel inside a `[number | text]` subject — never a bare label](./decisions/2026-11-15.labels_travel_inside_subjects.md) — active
- [A fix that only repairs how a decision is recorded is not a stop](./decisions/2026-11-15.record_repair_is_not_a_stop.md) — active
- [schema.json stays the source of truth](./decisions/2026-12-13.schema_json_stays_source.md) — active
- [The Ossie export writes core spec 0.3.0.dev0](./decisions/2026-12-13.ossie_version_0_3_0_dev0.md) — active
- [The Ossie export is ossie.json, in JSON, next to schema.json](./decisions/2026-12-13.ossie_file_json_next_to_schema.md) — active
- [Ossie names: `<schema>_<table>`, column name, `<dataset>_<foreign key>`](./decisions/2026-12-13.ossie_names.md) — active
- [Validate the Ossie export with a vendored schema, not a new dependency](./decisions/2026-12-13.ossie_validation_without_dependency.md) — active
- [The component taxonomy is an input; IDesign is only the default](./decisions/2026-12-13.taxonomy_pluggable.md) — active
- [Every ontology role and link carries file:line and a provenance](./decisions/2026-12-13.provenance_on_every_link.md) — active
- [C# facts come from a standard-library text scanner; the agent classifies only the rest](./decisions/2026-12-13.code_layer_stdlib_scanner.md) — active
- [One shared module builds the ontology index from every layer](./decisions/2026-12-13.layer_aware_ontology_index.md) — active
- [The durable store's System ontology line counts every layer](./decisions/2026-12-13.store_line_counts_every_layer.md) — active
- [Configuration values are never recorded — key names only, with a leak check](./decisions/2026-12-13.configuration_values_never_recorded.md) — active
- [The taxonomy is a JSON file of ordered roles and rules](./decisions/2026-12-13.taxonomy_file_format.md) — active
- [Certification and agent proposals live in files a regeneration keeps](./decisions/2026-12-13.certification_file.md) — active
- [The components layer is written to ontology/components/<codebase>/](./decisions/2026-12-13.code_layer_layout.md) — active
- [Every component in the components layer has a service contract](./decisions/2026-12-13.service_contract_for_every_component.md) — active
- [A contract method, an operation and a call carry one signature object](./decisions/2026-12-13.contract_method_record.md) — active
- [Contract and signature keys are added under speccen.ontology.components/1](./decisions/2026-12-13.additive_components_format.md) — active
- [The components viewer's pure layout logic is tested in Node from unittest](./decisions/2026-12-13.view_logic_tested_with_node.md) — active
- [Role colours are an optional style per taxonomy role](./decisions/2026-12-14.role_style_in_taxonomy.md) — active
- [Taxonomy style values are validated exactly](./decisions/2026-12-14.style_values_validated.md) — active
- [A taxonomy without styles still works](./decisions/2026-12-14.style_is_optional.md) — active
- [Changes to components.json and the taxonomy file stay additive](./decisions/2026-12-14.format_changes_stay_additive.md) — active
- [ClientApi is a role before Client for controllers and endpoints](./decisions/2026-12-14.client_api_role.md) — active
- [Generic is a role with no default rule](./decisions/2026-12-14.generic_role.md) — active
- [The design language covers all eight legend items](./decisions/2026-12-14.legend_items_in_the_design_language.md) — active
- [A trace chain for every contract method in components.json](./decisions/2026-12-16.chain_for_every_contract_method.md) — active
- [The chains of every method go under method_chains; chains stays per operation](./decisions/2026-12-16.method_chains_key.md) — active
- [Resolution replaces Plan conformance as one code-review domain](./decisions/2026-12-17.resolution_domain_replaces_plan_conformance.md) — active
- [code-review reads intent from PR descriptions and linked issues, read-only, as data](./decisions/2026-12-17.recon_reads_issue_and_pr_text.md) — active
- [Where code-review convention rules come from](./decisions/2026-12-17.convention_rule_sources.md) — active
- [The Conventions gate: a quoted rule and the lines that break it](./decisions/2026-12-17.conventions_gate.md) — active
- [An inferred convention rule cites two sibling files and is capped at low](./decisions/2026-12-17.inferred_rule_record.md) — active
- [code-review records one status per intent item in resolution.json](./decisions/2026-12-17.resolution_json_record.md) — active
- [Review units of one code-review step run at the same time](./decisions/2026-12-17.review_units_run_concurrently.md) — active
- [In guided mode, Phase 01 keeps its closing question; the "yes" and the gate test start Phase 02](./decisions/2026-12-19.guided_exit_from_phase_01.md) — active
- [In guided mode, the delegated gate test checks Phase 01 in place of the go signal](./decisions/2026-12-19.guided_phase_01_gate_test.md) — active
- [speccen:start --mode applies only when a bundle is created](./decisions/2026-12-19.mode_parameter_at_bundle_creation.md) — active
- [repairs.retrospective exists from version 6, for factory only](./decisions/2026-12-19.repairs_retrospective_key_added_now.md) — active
- [The version-6 upgrade rewrites only the project file; other config files are mapped when read](./decisions/2026-12-19.v6_upgrade_rewrites_project_file_only.md) — active
- [Bundle files carry version: 6; older bundle files are mapped with the project's kept v5-stops](./decisions/2026-12-19.v5_bundle_files_mapped_with_kept_stops.md) — active
- [No per-phase mode: the setup "you own the specification and the accept" is dropped](./decisions/2026-12-19.per_phase_setup_dropped.md) — active
- [An invalid repairs value counts as its lowest: gate 1, tests 1, retrospective 0](./decisions/2026-12-19.invalid_repairs_values_count_lowest.md) — active
- [The delegated-mode references are delegated-execution.md and references/delegated.md](./decisions/2026-12-19.delegated_reference_files_renamed.md) — active
- [The bundle decision record is decisions.md, type Decisions](./decisions/2026-12-19.decisions_file_type_renamed.md) — active
- [The gate repair budget is repairs.gate: 1–10, default 5, an invalid value counts as 1](./decisions/2026-12-19.repairs_gate_budget.md) — active
- [A decision touches a decided ADR when it is about what the ADR decides, names or forbids](./decisions/2026-12-19.decision_touches_adr_test.md) — active
- [Policy order: deny, then allow, then every active rule must pass](./decisions/2026-12-19.dependency_policy_evaluation_order.md) — active
- [The dependency policy file is generated at session start whenever it is missing](./decisions/2026-12-19.dependency_policy_generated_when_missing.md) — active
- [The dependency policy does not raise the config version](./decisions/2026-12-19.dependency_policy_keeps_config_version.md) — active
- [Only the committed project file sets the dependency policy](./decisions/2026-12-19.dependency_policy_set_by_project_file_only.md) — active
- [Fence rules stay in SKILL.md; the fence and policy procedures live in two new references](./decisions/2026-12-19.fence_and_policy_procedures_in_references.md) — active
- [The fence outcomes keep the brief's words; the store keeps its edge names](./decisions/2026-12-19.fence_outcome_names_map_to_store_edges.md) — active
- [A fence question is the fence record with outcome stop, put in the stop round](./decisions/2026-12-19.fence_question_is_a_fence_record.md) — active
- [Fence records are FR-<n> entries in decisions.md, in every mode](./decisions/2026-12-19.fence_records_numbered_fr_in_decisions_file.md) — active
- [Fences are the decided ADRs of the bundle and the active decisions of the durable store](./decisions/2026-12-19.fences_are_decided_adrs_and_active_decisions.md) — active
- [The gate self-check gets an eighth item: fences](./decisions/2026-12-19.gate_self_check_eighth_item_fences.md) — active
- [Close-out runs the fence check on every graduation candidate](./decisions/2026-12-19.graduation_fence_check_blocks_contradicting_promotion.md) — active
- [In interactive and guided, a crossing is an interview question; the AI writes the fence record](./decisions/2026-12-19.interactive_fence_crossing_is_an_interview_question.md) — active
- [Invariants 1 and 12 name the fence record, the policy file and the delegate's limits](./decisions/2026-12-19.invariants_1_and_12_extended.md) — active
- [A new dependency is a package the project did not reference before, added directly](./decisions/2026-12-19.new_dependency_means_new_direct_package.md) — active
- [A newer decided ADR beats an older one only through a recorded bypass or override](./decisions/2026-12-19.newer_adr_wins_only_with_recorded_relation.md) — active
- [In interactive and guided, a dependency question shows the policy's verdict per rule](./decisions/2026-12-19.policy_verdict_shown_as_guidance.md) — active
- [The quoted Why is a durable decision's Why row or a bundle ADR's Context row](./decisions/2026-12-19.quoted_why_comes_from_why_or_context.md) — active
- [An overridden bundle ADR is marked superseded by an appended section, never by an edit](./decisions/2026-12-19.superseded_adr_marked_by_appended_section.md) — active
- [A policy rule the delegate cannot check counts as not met](./decisions/2026-12-19.unchecked_policy_rule_is_not_met.md) — active


## Lessons learned
- [Fix the term list before writing STE seeds](./lessons/2026-11-05.ste_term_list_before_writing.md) — active
- [The README holds a full copy of the config template — change both together](./lessons/2026-11-05.readme_restates_config_template.md) — active
- [A text check reads only the place its plan row names — test it with a move test](./lessons/2026-11-11.text_checks_read_their_place.md) — active
- [Repair every case of a breach type, not only the cases the verifier names](./lessons/2026-11-11.repair_every_case_of_a_breach.md) — active
- [Write decision records and final edits first; lists, render and summary last](./lessons/2026-11-11.write_lists_and_summary_last.md) — active
- [Escape `|` in every table cell, also inside backticks](./lessons/2026-11-15.escape_bar_in_table_cells.md) — active
- [A breach kept on purpose still counts as no progress — take it out of the round](./lessons/2026-11-15.kept_breach_is_no_progress.md) — active
- [A gate stop question proposes the fix budget that follows the answer](./lessons/2026-11-15.stop_question_proposes_fix_budget.md) — active
- [Run a plan's error-case text checks on the planned text before Phase 04 closes](./lessons/2026-11-16.run_error_checks_on_planned_text.md) — active
- [A verifier that re-reads the whole phase finds new detail on every run](./lessons/2026-11-16.full_phase_verifier_finds_new_detail.md) — active
- [The audit scorer fails on Windows without UTF-8 mode, and a fix changes the rubric hash](./lessons/2026-11-18.audit_scorer_needs_utf8_and_fix_changes_hash.md) — active
- [Audit runs on the same day sort by id, so a run named before "baseline" is taken as the earlier run](./lessons/2026-11-18.same_day_audit_runs_sort_by_id.md) — active
- [A fixture for an agent eval holds no defect beyond the planted ones](./lessons/2026-12-01.eval_fixture_holds_only_planted_defects.md) — active
- [A class-row mutant does not isolate a class in an agent review](./lessons/2026-12-01.class_row_mutant_does_not_isolate_a_class.md) — active
- [Validate a third-party format with a vendored, pinned schema; run its real validator once outside the repository](./lessons/2026-12-13.validate_third_party_format_with_vendored_schema.md) — active
- [An example value in a scenario comes from the fixture, not from a derived name](./lessons/2026-12-13.scenario_example_values_come_from_the_fixture.md) — active
- [Build a realistic sample with the skill's own code early: it finds defects a fixture misses](./lessons/2026-12-13.realistic_sample_finds_what_fixtures_miss.md) — active
- [Compare a decision's text with the build before you write it into an ADR](./lessons/2026-12-13.compare_decision_text_with_the_build.md) — active
- [Check a generated sample for empty collections](./lessons/2026-12-13.check_a_generated_sample_for_empty_collections.md) — active
- [A viewer or taxonomy change makes the committed components sample stale](./lessons/2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale.md) — active
- [Validate a value with fullmatch, not with ^…$](./lessons/2026-12-14.validate_a_value_with_fullmatch.md) — active
- [One cause can come from two intent items — merge before verification](./lessons/2026-12-17.one_cause_from_two_intent_items.md) — active
- [A bulk path rename with sed also rewrites a test's negative assertion](./lessons/2026-12-19.bulk_rename_rewrites_negative_assertions.md) — active
- [A gate-check claim must not depend on a shell glob that can match nothing](./lessons/2026-12-19.verifier_claim_without_glob.md) — active
- [Search for a restated rule in every word form](./lessons/2026-12-19.search_restated_rules_in_every_word_form.md) — active
- [An exhaustive text scan reads folded paragraphs and skips the text that defines the term](./lessons/2026-12-19.exhaustive_text_scan_reads_paragraphs.md) — active
- [Do not wrap checked text so that a line starts with `**`](./lessons/2026-12-19.no_line_starts_with_bold_in_checked_text.md) — active


## Notes
