---
id: 2026-12-17.code_review_conventions_and_resolution_domains
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-17T13:46:22Z
updated: 2026-12-17T13:46:22Z
date: 2026-12-17T13:46:22Z
touches: [code-review, readme]
produced: []
specification: ./specification.html
tests: ./test-register.md
---

# code-review conventions and resolution domains

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | code-review gains a Conventions domain (written and inferred rules; inferred findings capped at low through a `pattern` reference, V-28) and a Resolution domain that replaces Plan conformance (intent from the bundle, analysis, a named path, the PR text and linked issues via read-only `gh`; one status per intent item in `resolution.json`, V-40 – V-47; a Resolution report section). Review units of one step run at the same time; one cause raised twice is merged before verification |
| **Outcome** | 18 planned tests green at level light (59 unit tests); evals: Conventions 3 of 3, Resolution fix 3 of 3, Resolution plan 3 of 3, 0 false confirmed; 2 local deviations decided under delegation |
| **Open** | the review round: 7 binding placeholder ADRs (PENDING), DD-4, DD-6, DD-7, DD-21 material and unconfirmed, the graduation proposal |
| **Touches** | code-review, readme |
| **Origin bundle** | bundles/2026-12-17.code_review_conventions_and_resolution_domains (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
