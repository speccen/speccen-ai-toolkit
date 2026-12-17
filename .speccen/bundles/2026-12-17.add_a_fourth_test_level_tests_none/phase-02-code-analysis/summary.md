---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: The Proof-per-requirement rule sits above the level in 7 text sites and 2 script checks; the existing suite is never run explicitly; the guardrail check fails on main
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** every site that states or enforces the test rules mapped (governing skill and
references, Phases 04–07, code review, README, ARCHITECTURE, guardrail lock, `test_register.py`
and its 26 tests); the register's flow drawn; conventions confirmed (`.github/`, durable store).

**Outcome:** the rule "every requirement has a Proof test" sits above the test level — in seven
text sites and two script checks — so no level can lift it today; the change is additive, plus two
new elements: an explicit existing-suite run and an evidence-based autonomous accept →
[full detail](./phase.md#outcome)

**Open items carried forward:** O-1 guardrail lock and the four pre-existing failures · O-2 how
to enforce "not for refactoring" · O-3 the shape of a test-free Test Plan · O-4 the version-5
upgrade lines · O-5 a CI job for `tests/sdd-implementation` — all Phase 03 →
[detail](./phase.md#open-items)

**Evolution-gap doc:** not generated — no structural evolution-blocker found; the level slots into
the existing key, register and recording form (the per-row `none, because …`).

**Delegated decisions:** none in this phase.

**Extensions applied:** none

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 3 corrections (citation `sdd-specification/SKILL.md:333-334` → `:329-330`; `sdd-implementation/SKILL.md:240-248` → `:244`; data-model cardinalities replaced by counted values)

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions: every file in `.speccen/extensions/code-analysis/` is in the table | pass | [phase.md#extensions](./phase.md#extensions) — the folder does not exist | n/a — bundle-internal |
| 2 | Architecture overview with position in the system | pass | [phase.md](./phase.md) → Architecture Overview, 13-row table | confirmed (run 1) |
| 3 | Full behavioural analysis with all execution paths | pass | → Behavioural Analysis: level resolution, the four register checks, what Phase 05 runs, the autonomous accept | confirmed (run 1) |
| 4 | Primary flow as an ASCII diagram matching real branches | pass | → the `sync --final` diagram: STATE.md, phase-04 file, level, empty plan, no proof, `none` skip, mutant, write, exit | confirmed (run 1) |
| 5 | Data model with types, properties and cardinalities | pass | → Data Model, 7 structures, cardinalities counted from `.speccen/features/` | n/a — bundle-internal |
| 6 | `.claude/` and `.github/` scanned, all `.md` read | pass | → Project Conventions Confirmation: `.claude/` absent; `SECURITY.md`, `CODEOWNERS`, workflows | not on list — low risk |
| 7 | Conventions confirmation table | pass | [phase.md#conventions](./phase.md#conventions) | not on list — low risk |
| 8 | Coding patterns and project practices identified | pass | → Coding Patterns & Style: single source, fail-safe, additive upgrade, recorded reasons, delegation limits; test conventions | confirmed (run 1) |
| 9 | Performance characteristics with complexity | pass | → Performance Characteristics | n/a — bundle-internal |
| 10 | Comparison with similar components | pass | → Relationship to Similar Components: `none` row, `light` (version 4), `fixes`/`stops` | n/a — bundle-internal |
| 11 | Known issues and code commentary verbatim | pass | → Known Issues: the failing guardrail check; the TODO search; `test_register.py:161` | confirmed (run 1) |
| 12 | Executive Summary under `outcome` | pass | [phase.md#outcome](./phase.md#outcome) | n/a — bundle-internal |
| 13 | Evolution-gap determination recorded | pass | this summary — not generated, with reason | n/a — bundle-internal |
| 14 | `summary.md` written, links back | pass | this file | n/a — bundle-internal |
| 15 | `index.md` lists every file this phase wrote | pass | [index.md](../index.md) → Phase 02 | n/a — bundle-internal |
| 16 | `gated`: STATE `AWAITING ARCHITECT REVIEW` | n/a | `mode: autonomous` (bundle config) | n/a — bundle-internal |
| 17 | `autonomous`: gate check written with evidence | pass | this section | n/a — bundle-internal |
| 18 | No blocking open question (autonomous check) | pass | [phase.md#open-items](./phase.md#open-items) O-1 – O-5 all settle in Phase 03; none blocks it | n/a — bundle-internal |
| 19 | Test conventions captured, incl. CI coverage | pass | → Test conventions | confirmed (run 1) |
| noticed-1 | `README.md:307` describes `light` as "red-first and green for every Proof and Regression test"; the Tests option at `SKILL.md:311` says "for every test" | not relevant, because the option label is the short form of the same rule and neither text is changed by this observation; Phase 04 keeps both in step when it edits them | `README.md:307`, `SKILL.md:311` | — |

Claims

- K-1 (row 11) · the guardrail check fails at base with 4 problems, one CORE · `python3 scripts/check_guardrails.py` · "4 problem(s)", one "FAIL removed CORE guardrail" → confirmed
- K-2 (rows 3, 4) · the `no proof` divergence · `grep -n "no proof" …/test_register.py` · `:324-328` → confirmed
- K-3 (rows 3, 4) · an empty plan returns only `[plan | no Test Plan table]` · `sed -n 291,295p …/test_register.py` → confirmed
- K-4 (rows 2, 4) · `LEVELS` = light, standard, full; invalid → full · `grep` · `:50`, `:188` → confirmed
- K-5 (row 3) · no script reads the request kind · `grep -n -i kind …/test_register.py` · none → confirmed
- K-6 (row 19) · no workflow runs `tests/sdd-implementation` · `grep -rn sdd-implementation .github/workflows` · none → confirmed
- K-7 (row 19) · 26 tests pass · `python3 -I -m unittest discover -s tests/sdd-implementation` · "Ran 26 tests", OK → confirmed
- K-8 (row 3) · no Phase 05 step names the existing suite · `grep -n -i suite …/sdd-implementation/SKILL.md`; `:244` · none; "Run all of them — Safety-net, Proof, Logic and Regression." → confirmed
- K-9 (row 3) · the autonomous accept needs a passing planned test per scenario · `grep` in `references/autonomous.md` · one match ≈ `:29` → confirmed
- K-10 (row 3) · the Tests question offers three options · `sed -n 305,314p …/SKILL.md` → confirmed
- K-11 (row 8) · the upgrade never changes a comment · `grep -n "not a comment" …/config-upgrade.md` · one match → confirmed
- K-12 (row 2) · `testing.missing-proof` cites the rule · `CLASSES.md:7` → confirmed
- K-13 (row 2) · the retrospective finding · `grep` in `sdd-retrospective/SKILL.md` · ≈ `:124` → confirmed
- K-14 (row 19) · the README template copy at `version: 4` · `grep` in `README.md` · 3 matches in `:286-312` → confirmed
