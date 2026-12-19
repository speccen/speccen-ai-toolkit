---
id: 2026-12-19.run_modes
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-19T09:35:19Z
updated: 2026-12-19T09:35:19Z
date: 2026-12-19T09:35:19Z
touches: [governing-workflow, configuration, gate-test, interview, retrospective, code-review, readme]
produced: []
specification: ./specification.html
tests: ./test-register.md
---

# run modes

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | One word per run replaces `mode` + `stops`: `interactive` (was gated), `guided` (Phase 01 left by its gate test), `supervised` (was autonomous + ask), `autonomous` (was autonomous + proceed); `--mode` on `speccen:start`; config version 6 with a top-level `repairs:` block (`gate`, `tests`, `retrospective`) and no per-phase `mode`/`stops`/`fixes`; a version-6 upgrade that rewrites the project file and maps older bundle and local files when read (`v5-stops`); delegated-mode references renamed; `decisions.md` |
| **Outcome** | 13 planned tests green at level light; all suites and the guardrail check pass (lock 247 → 256); 1 local deviation decided under delegation |
| **Decided** | pending — review round: 10 binding ADRs, 16 delegated decisions, graduation proposal G-1 … G-14 |
| **Touches** | governing-workflow, configuration, gate-test, interview, retrospective, code-review, readme |
| **Origin bundle** | bundles/2026-12-19.run_modes (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
