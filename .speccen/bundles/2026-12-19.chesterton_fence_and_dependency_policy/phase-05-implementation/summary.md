---
type: Summary
phase: "05 — Implementation"
status: COMPLETE
phase_file: ./phase.md
description: Implemented and accepted under delegation — 17 planned tests red first and green, register clean, all suites and guardrails pass; two deviations decided
---

# Phase 05 Summary — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** plan phases 1–6 → [implementation summary](./phase.md#implementation-summary) (commits dcb801f, 7d11466).

**Outcome:** the fence check, ADR precedence and the dependency policy are in the skills; accepted under delegation by the gate test below → [detail](./phase.md#outcome)

**Tests:** 17 planned tests, all `proof-1` (16 text, 1 integration), each seen red on an assertion and green; level `light` — no mutant check required → [test runs](./phase.md#test-runs), [test-register.md](../test-register.md). Suites: 70 / 62 / 98 OK; guardrails `ok`.

**Deviations:** 2, both approved under delegation — [Deviation 1 \| Implementation Constraints name the policy too](./phase.md#deviation-1), [Deviation 2 \| T-12's scan reads paragraphs, not lines](./phase.md#deviation-2) → [DD-23](../decisions.md#dd-23), [DD-24](../decisions.md#dd-24)

**ADRs raised in this phase:** none → [table](./phase.md#adrs-raised)

**Open items carried forward:** DD-24 for the review round → [detail](./phase.md#open-items)

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 2 corrections (DD-23 and DD-24 **When** rows written with an estimated time, corrected to 12:26 UTC from the commit times; the `fence-check.md` wrap fixed before the green run).

| item | result | evidence | verified |
|---|---|---|---|
| Extensions table complete | pass | [phase.md#extensions](./phase.md#extensions) | n/a — bundle-internal |
| Conventions re-confirmed before implementation | pass | Project Conventions Re-Confirmation (Phase 05); log.md 13:22 | n/a — bundle-internal |
| All plan checklist items ticked | pass | Phase 04 Implementation Phases: 42 items `- [x]`, phases ✅ | n/a — bundle-internal |
| Every deviation documented with a decision, its Why and reach | pass | Deviations 1–2: Decision, Purpose preserved?, Reach rows | n/a — bundle-internal |
| Binding deviations have ADRs | n/a | both deviations local | n/a — bundle-internal |
| Each plan phase ended with build and validate | pass | test runs after phases 1, 3, 4, 5, 6 (log, implementation summary) | n/a — bundle-internal |
| Planned tests written and passing | pass | 17/17 green (K-2); T-12 alone green (K-1) | confirmed (run 1) |
| Safety-net tests | n/a | the plan holds none | n/a — bundle-internal |
| Every `first` test seen red for the right reason | pass | test runs: T-1 … T-17 `red-first \| red` at dcb801f, each on an assertion | n/a — bundle-internal |
| Assertions from the plan; none weakened | pass | assertions copy the appendix text; T-12's scan changed form only through Deviation 2, R-12 unchanged | n/a — bundle-internal |
| `test_register.py sync --final` exits 0 | pass | K-10; level `light` | confirmed (run 1) |
| Every scenario has a passing planned test | pass | traceability (Phase 04 summary): R-1 … R-16 → T-1 … T-17, all green | n/a — bundle-internal |
| No waiver | pass | no `waiver` row | n/a — bundle-internal |
| Delivered behaviour matches the scenarios | pass | new files and sections exist (K-5, K-7, K-9); template equals the brief (K-6); old phrase gone (K-4); constraint line (K-8); guardrails (K-3) | confirmed (run 1) |
| Out-of-scope files untouched | pass | `config-upgrade.md` unchanged (K-11); `.github/` unchanged (K-12) | confirmed (run 1) |
| Fences (self-check 8) | pass | neither deviation touches a fence (phase.md, by hand) | n/a — bundle-internal |
| STATE updated, index current | pass | STATE and index regenerated at the transition | n/a — bundle-internal |
| noticed-1 | byte sizes and line numbers for K-6, K-7 (1301 bytes; headings at 459, 520, 561, next `## Dependency policy` at 682) | not relevant, because they confirm K-6 and K-7 | K-6, K-7 | — |
| noticed-2 | `README.md:296` for K-9; `bad0223` exists for K-11, K-12 | not relevant, because they confirm K-9, K-11, K-12 | K-9, K-11, K-12 | — |

Claims
- K-1 (row 7) · T-12 alone passes · `python3 -I -m unittest discover -s tests/sdd-implementation -p test_fence_and_policy.py -k test_delegate_and_restated_sites` · OK → confirmed
- K-2 (row 7) · the 17 planned tests pass · `python3 -I -m unittest discover -s tests/sdd-implementation -p test_fence_and_policy.py` · Ran 17, OK → confirmed
- K-3 (row 14) · `python3 scripts/check_guardrails.py` prints `ok`, exit 0 · run it · ok → confirmed
- K-4 (row 14) · "seven common failures" occurs nowhere in `skills/` · `grep -rn "seven common failures" skills \| wc -l` · 0 → confirmed
- K-5 (row 14) · `skills/sdd/sdd-governing-workflow/references/fence-check.md` and `dependency-policy.md` exist, each with "**Applies when:**" in its first 6 lines · `head -6` each · both → confirmed
- K-6 (row 14) · the `yaml` block under `## Template` in `dependency-policy.md` equals the `yaml` block after "Draft of the generated file" in the bundle's `files/gh-62-chesterton-fence-and-dependency-policy.md` · a short python comparison · equal → confirmed
- K-7 (row 14) · `skills/sdd/sdd-governing-workflow/SKILL.md` has `### Fences` after `### Binding decisions` and before `## Configuration` · `grep -nE '^#{2,3} (Binding decisions\|Fences\|Configuration)$'` · that order → confirmed
- K-8 (row 14) · `skills/sdd/sdd-implementation/SKILL.md` lines 64–67 hold "In a delegated mode, a new dependency the dependency policy allows is approved in advance" · `sed -n 64,67p` · present → confirmed
- K-9 (row 14) · `README.md` has the heading `### Fences and the dependency policy` · `grep -n` · 1 line → confirmed
- K-10 (row 11) · `python3 skills/sdd/sdd-implementation/scripts/test_register.py sync .speccen/bundles/2026-12-19.chesterton_fence_and_dependency_policy --final` exits 0 · run it · `ok`, exit 0 → confirmed
- K-11 (row 15) · `skills/sdd/sdd-governing-workflow/references/config-upgrade.md` is unchanged since `bad0223` · `git diff --stat bad0223 HEAD -- <file>` · empty → confirmed
- K-12 (row 15) · nothing under `.github/` changed since `bad0223` · `git diff --stat bad0223 HEAD -- .github` · empty → confirmed
