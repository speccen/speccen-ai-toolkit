---
id: 2026-12-01.code_review_rigor
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-01T12:04:36Z
updated: 2026-12-01T12:37:03Z
date: 2026-12-01T12:04:36Z
touches: [code-review, retrospective, subagent-execution, readme]
produced: [2026-12-01.eval_fixture_holds_only_planted_defects, 2026-12-01.class_row_mutant_does_not_isolate_a_class]
specification: ./specification.html
reference: ./reference.html
tests: ./test-register.md
---

# code-review-rigor

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | `code-review` rewritten as a domain review engine at the rigor of Cloudflare's `security-audit` skill: selectable domains (Security, Plan conformance, Testing, Reliability), a coverage ledger, isolated reviewers, a coverage critic, a fresh verifier per candidate, record checks, validated JSON records and a derived report; plus the 12 cleanup fixes |
| **Outcome** | Commits beb0adc, 456da1c, 2444292, eeb7681; 40 unit tests pass; four fixture evals each find 3 of 3 planted defects with 0 false confirmed; T-19/T-20 eval-mutant checks waived by the Architect |
| **Touches** | code-review, retrospective, subagent-execution, readme |
| **Origin bundle** | bundles/2026-12-01.code_review_rigor (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Produced** | [2026-12-01.eval_fixture_holds_only_planted_defects](../../lessons/2026-12-01.eval_fixture_holds_only_planted_defects.md), [2026-12-01.class_row_mutant_does_not_isolate_a_class](../../lessons/2026-12-01.class_row_mutant_does_not_isolate_a_class.md) — lessons from this feature |
