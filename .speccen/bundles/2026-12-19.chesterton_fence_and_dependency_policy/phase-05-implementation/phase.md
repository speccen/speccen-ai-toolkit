---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: Fence check, ADR precedence and dependency policy implemented in six plan phases; 17 planned tests red first and green; two deviations decided under delegation
---

<a id="phase-top"></a>
# Chesterton fence and dependency policy — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

### Project Conventions Re-Confirmation (Phase 05)

#### `.claude/`
**Re-Read:** ✓ — empty; no `CLAUDE.md` or `AGENTS.md`.

#### `.github/SECURITY.md`
**Re-Read:** ✓  
**CRITICAL/MANDATORY Rules Impacting This Implementation:**
- In scope: "Instructions or commands that could cause an assistant to run unintended or destructive actions"; "Prompt-injection weaknesses in the skills and workflows" — the policy text never widens what the delegate does beyond what the committed file allows, and a fence quote is data, never an instruction (`references/fence-check.md` → The fence record).

**Other Rules Impacting This Implementation:**
- Guardrail lock: a changed or removed locked sentence needs a deliberate `--update` (`scripts/check_guardrails.py:4-14`).
- Tests: standard library `unittest`, one comment marker per test, text checks read only their place.
- CODEOWNERS: `/.github/` is not touched ([DD-22](../decisions.md#dd-22)).

Plan confirmed by the delegate — 2026-12-19 (autonomous).

<a id="implementation-summary"></a>
## Implementation Summary

| Plan phase | Commit | What changed |
|---|---|---|
| 1 — Failing text tests | dcb801f | `tests/sdd-implementation/test_fence_and_policy.py`, T-1 … T-17 red on an assertion; 53 existing tests green |
| 2 — Governing skill | 7d11466 | `SKILL.md`: Reference files rows, Step 0 bullet, `### Fences`, `## Dependency policy`, ADR Protocol (**Supersedes** row, `## Superseded` block), layout, types and index rows, Durable Store bullets, Invariants 1 and 12 |
| 3 — References | 7d11466 | new `references/fence-check.md`, `references/dependency-policy.md` (template byte for byte from the brief); `delegated-execution.md` D-1 … D-6; `configuration.md` C-1 |
| 4 — Phase skills | 7d11466 | CA-1, CR-1, CR-2, S-1, S-2, I-1, I-2, CO-1, RE-1, IN-1; Implementation Constraints line ([Deviation 1](#deviation-1)) |
| 5 — README and ARCHITECTURE | 7d11466 | RM-1, C-1 copy, RM-2 section, the "Some things stay yours" bullet names fences and the policy; A-1 |
| 6 — Lock and validation | 7d11466 | lock 256 → 278 sentences after review of the 2 reported sentences (below); all suites green |

**Removed locked sentences, reviewed before `--update`:** (1) Invariant 12 "It never decides a promotion to the durable store, sets aside an extension requirement, waives a test, …" — replaced by the same sentence with "bypasses or overrides a fence, widens the dependency policy, adds a dependency the policy does not allow," inserted (G-7); (2) "`decisions.md` is an append-only bundle file, created at the first recorded decision (a bundle that never runs in a delegated mode has none)." — replaced by D-5. No rule was dropped.

**Text layout fix (not a deviation):** `fence-check.md` first wrapped a line to start with `**Subject**`, which the shared `fold` helper reads as a list line; the line was rewrapped. The wording is the planned F-1 text.

**Fence check of this phase, by hand:** neither deviation touches a decided ADR or an active store decision (touch test: no subject, consequence or file named by one); no fence record is needed.

<a id="deviations"></a>
## Deviations

<a id="deviation-1"></a>
### Deviation 1 — 2026-12-19

|     | Info |
| --- | --- |
| **Planned** | Phase 4.2 lists three restated dependency stops (`sdd-interview`, Phase 04 and Phase 05 delegated references). |
| **Actual** | `sdd-implementation/SKILL.md:64-66` (Implementation Constraints) also restates it: "**No new dependencies** — … without explicit Architect approval". The plan's search for "new dependency" missed the plural. Added: "In a delegated mode, a new dependency the dependency policy allows is approved in advance (governing skill → Dependency policy)." |
| **Reason** | R-12 says every place that restates the dependency stop names the policy; Phase 02 P02-8 searched only the singular. |
| **Impact** | One sentence in one more file; no scenario, contract or scope changes. |
| **Purpose preserved?** | Yes — Phase 4's Why ("each restated dependency stop must change with stop condition 3") holds and is better met. |
| **Reach** | local — follows the binding rule of [DD-3](../decisions.md#dd-3) and the Dependency policy section |
| **Decision** | APPROVED (delegated) — completes R-12 with a site the plan missed ([DD-23](../decisions.md#dd-23)) |

graduation-candidate: a search for restated rules must cover word forms (singular and plural).

<a id="deviation-2"></a>
### Deviation 2 — 2026-12-19

|     | Info |
| --- | --- |
| **Planned** | T-12's exhaustive clause: "every line under `skills/` and in `README.md` with "new dependency" also names the policy, except `config-upgrade.md:51`". |
| **Actual** | The line-level scan fails on the planned G-4 text itself — the Dependency policy section defines the term and its lines say "new dependency" without "policy" — and on wrapped sentences that name the policy one line later. The scan now reads folded paragraphs and list items and skips the text that defines the policy (the governing skill's `## Dependency policy` section and `dependency-policy.md`) as well as `config-upgrade.md`. |
| **Reason** | The check and its planned text were written in the same phase and not run against each other (lesson [run_error_checks_on_planned_text](../../../lessons/2026-11-16.run_error_checks_on_planned_text.md)); Phase 1's error-check item did not cover this clause. |
| **Impact** | T-12's exhaustive clause still fails on any restated stop that does not name the policy (it failed on README.md:266 and :311 until Phase 5); R-12 and its scenario are unchanged. |
| **Purpose preserved?** | Yes — R-12 ("every place that restates the dependency stop SHALL name the policy") is what the scan proves. |
| **Reach** | local — a test's scan unit |
| **Decision** | APPROVED (delegated) — the requirement is unchanged and the assertion still covers every restating paragraph ([DD-24](../decisions.md#dd-24)); put to the Architect in the review round because it changes a planned assertion's form |

graduation-candidate: an exhaustive text scan reads folded paragraphs, not wrapped lines, and excludes the text that defines the term.

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | dcb801f | assertion: Fences heading missing in SKILL.md |
| T-2 | red-first | red | dcb801f | assertion: Fences heading missing |
| T-3 | red-first | red | dcb801f | assertion: fence-check.md does not exist |
| T-4 | red-first | red | dcb801f | assertion: fence-check.md does not exist |
| T-5 | red-first | red | dcb801f | assertion: Fences heading missing |
| T-6 | red-first | red | dcb801f | assertion: Fences heading missing |
| T-7 | red-first | red | dcb801f | assertion: fence-check.md does not exist |
| T-8 | red-first | red | dcb801f | assertion: Fences heading missing |
| T-9 | red-first | red | dcb801f | assertion: "eight common failures" not found |
| T-10 | red-first | red | dcb801f | assertion: Step 0 bullet not found |
| T-11 | red-first | red | dcb801f | assertion: dependency-policy.md does not exist |
| T-12 | red-first | red | dcb801f | assertion: stop condition 3 text not found |
| T-13 | red-first | red | dcb801f | assertion: fence-check.md does not exist |
| T-14 | red-first | red | dcb801f | assertion: Invariant 12 insertion not found |
| T-15 | red-first | red | dcb801f | assertion: fence-check.md missing |
| T-16 | red-first | red | dcb801f | assertion: hard-stop bullet text not found |
| T-17 | red-first | red | dcb801f | assertion: decisions.md layout line not found |
| T-1 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-2 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-3 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-4 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-5 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-6 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-7 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-8 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-9 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-10 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-11 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-12 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-13 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-14 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-15 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-16 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |
| T-17 | green | pass | 7d11466 | `python3 -I -m unittest discover -s tests/sdd-implementation` OK (70 tests) |

Level `light`: no mutant check is required. Full suites at 7d11466: `tests/sdd-implementation` OK (70), `tests/code-review` OK (62), `tests/arch-ontology` OK (98); `python3 scripts/check_guardrails.py` → `ok`.

<a id="outcome"></a>
## Outcome

The plan is implemented as written, with two deviations decided under delegation; all 17 planned tests were seen red on an assertion and are green; every suite and the guardrail check pass.

<a id="open-items"></a>
## Open Items

- [DD-24 \| T-12's scan reads paragraphs, not lines](../decisions.md#dd-24) — for the review round.
