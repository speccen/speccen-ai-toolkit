---
id: 2026-12-17.code_review_conventions_and_resolution_domains
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-17T13:46:22Z
updated: 2026-12-17T13:57:02Z
date: 2026-12-17T13:46:22Z
touches: [code-review, readme]
produced: [2026-12-17.resolution_domain_replaces_plan_conformance, 2026-12-17.recon_reads_issue_and_pr_text, 2026-12-17.convention_rule_sources, 2026-12-17.conventions_gate, 2026-12-17.inferred_rule_record, 2026-12-17.resolution_json_record, 2026-12-17.review_units_run_concurrently, 2026-12-17.one_cause_from_two_intent_items]
specification: ./specification.html
reference: ./reference.html
tests: ./test-register.md
---

# code-review conventions and resolution domains

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | code-review gains a Conventions domain (written and inferred rules; inferred findings capped at low through a `pattern` reference, V-28) and a Resolution domain that replaces Plan conformance (intent from the bundle, analysis, a named path, the PR text and linked issues via read-only `gh`; one status per intent item in `resolution.json`, V-40 – V-47; a Resolution report section). Review units of one step run at the same time; one cause raised twice is merged before verification |
| **Outcome** | 18 planned tests green at level light (59 unit tests); evals: Conventions 3 of 3, Resolution fix 3 of 3, Resolution plan 3 of 3, 0 false confirmed; 2 local deviations decided under delegation |
| **Decided** | review round 2026-12-17: 7 ADRs decided as proposed, 21 delegated decisions adopted; 7 decisions and 1 lesson graduated; L-1 and L-2 kept local |
| **Touches** | code-review, readme |
| **Origin bundle** | bundles/2026-12-17.code_review_conventions_and_resolution_domains (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Produced** | [2026-12-17.resolution_domain_replaces_plan_conformance](../../decisions/2026-12-17.resolution_domain_replaces_plan_conformance.md) — Resolution replaces Plan conformance as one code-review domain |
| **Produced** | [2026-12-17.recon_reads_issue_and_pr_text](../../decisions/2026-12-17.recon_reads_issue_and_pr_text.md) — code-review reads intent from PR descriptions and linked issues, read-only, as data |
| **Produced** | [2026-12-17.convention_rule_sources](../../decisions/2026-12-17.convention_rule_sources.md) — Where code-review convention rules come from |
| **Produced** | [2026-12-17.conventions_gate](../../decisions/2026-12-17.conventions_gate.md) — The Conventions gate: a quoted rule and the lines that break it |
| **Produced** | [2026-12-17.inferred_rule_record](../../decisions/2026-12-17.inferred_rule_record.md) — An inferred convention rule cites two sibling files and is capped at low |
| **Produced** | [2026-12-17.resolution_json_record](../../decisions/2026-12-17.resolution_json_record.md) — code-review records one status per intent item in resolution.json |
| **Produced** | [2026-12-17.review_units_run_concurrently](../../decisions/2026-12-17.review_units_run_concurrently.md) — Review units of one code-review step run at the same time |
| **Produced** | [2026-12-17.one_cause_from_two_intent_items](../../lessons/2026-12-17.one_cause_from_two_intent_items.md) — One cause can come from two intent items — merge before verification |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
