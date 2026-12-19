---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: Run modes implemented in six plan phases; 13 of 13 planned tests green; all suites and the guardrail check pass; one local deviation
---

<a id="phase-top"></a>
# run modes — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

### Project Conventions Re-Confirmation (Phase 05)

#### `.claude/`
**Re-Read:** ✓ — empty; no `CLAUDE.md` or `AGENTS.md` at the root.

#### `.github/SECURITY.md`
**Re-Read:** ✓  
**CRITICAL/MANDATORY Rules Impacting This Implementation:** none verbatim apply to skill text; the in-scope class "Instructions or commands that could cause an assistant to run unintended or destructive actions" applies to the new `--mode` parameter — it widens nothing: `factory` and unknown values are refused, and a resume cannot switch the mode.  
**Other Rules Impacting This Implementation:**
- Durable store: the standing fix-budget decisions keep their rule under `repairs.gate` (range 1–10, default 5, invalid 1).
- Lesson `readme_restates_config_template`: the README block is replaced from the template programmatically and pinned by T-13.
- The guardrail lock changes only by `--update`, after a review of every removed sentence (Phase 6).

**Plan confirmed by the delegate** — 2026-12-19 (autonomous; `phase-04-specification/phase.md#implementation-plan`).

<a id="implementation-summary"></a>
## Implementation Summary

| Plan phase | Commit | What changed |
|---|---|---|
| 1 — Failing text tests | 8e6a7ca | `tests/sdd-implementation/test_run_modes.py`, T-1 … T-13, all red on an assertion |
| 2 — Governing skill and references | cdbd4cf | `git mv` to `delegated-execution.md`; Configuration (four modes, top-level `mode` and `repairs`, fail-safe, Files written before version 6), Session Start (Step 0 `6`, Mode question, `--mode`, resume), gates, Delegated Execution, Invariants; `configuration.md` (keys, modes, templates v6), `config-upgrade.md` (Upgrading to version 6), `bundle-creation.md`, `extensions.md`, `subagent-execution.md`, `adr-scribing.md` |
| 3 — Phase skills | e9f02e2 | six `references/delegated.md` (`git mv`); Mode behaviour in six skills; `guided` paragraph in Phase 01; interview, retrospective, reference, reconcile, remove-bundle, arch-data-probe |
| 4 — The decisions file | e9f02e2 | `decisions.md` / `type: Decisions` everywhere, with the older-bundle fallback; code-review `INTENT.md` row |
| 5 — Start command and docs | cd7f856 | `commands/start.md` (`--mode`), README (modes, delegated modes, template copy, setups), ARCHITECTURE, plugin keywords; `test_skill_text.py` pinned wording (DD-14) |
| 6 — Lock and validation | fa4af5e | `scripts/guardrails.lock` regenerated (247 → 256 sentences) after reviewing all 34 removed sentences: 29 reworded to the new mode words or `repairs`, 4 removed with the per-phase / `stops` / `fixes` rows, 1 deliberate rule change ("The upgrade never changes an effective setting." → "Only the version-6 upgrade rewrites values, and it keeps the run's behaviour; every other upgrade only adds keys."); no CORE rule moved to a reference; ARCHITECTURE "used by gated phases" corrected |

Validation at fa4af5e: `tests/sdd-implementation` OK (53 tests), `tests/code-review` OK, `tests/arch-ontology` OK, `python3 scripts/check_guardrails.py` → `ok`; leftover scan — hits only in migration text (see Deviation 1) and in the version-1 history example of `config-upgrade.md`.

Red-first note: before the committed red run, T-6, T-7 and T-12 were red for a wrong reason (a missing file raised an error; a test bug in the fenced-block lookup). They were rewritten to fail on an assertion, then committed and run red (8e6a7ca).

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-19

|     | Info |
| --- | --- |
| **Planned** | 6.2 leftover scan: `stops: …` / `fixes:` hits "only the version-6 upgrade text in `config-upgrade.md`". |
| **Actual** | Step 0 of the governing skill also names `stops: proceed` and `fixes: 5`, in its example of the one-line upgrade report (`SKILL.md` Step 0). |
| **Reason** | Step 0 is where the upgrade is announced; its example shows the agent what the line must say. It is migration text, like `config-upgrade.md`. |
| **Impact** | None on the remaining plan; the scan's purpose (no live old setting) holds. |
| **Purpose preserved?** | Yes — Phase 6's Why (the lock and the final text are consistent) still holds. |
| **Reach** | local |
| **Decision** | APPROVED (delegated) — the hit is migration text; [DD-16](../delegated-decisions.md#dd-16) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | 8e6a7ca | assertion: `mode` row lists `gated` · `autonomous` |
| T-2 | red-first | red | 8e6a7ca | assertion: `stops` row still present |
| T-3 | red-first | red | 8e6a7ca | assertion: Mode question has no `interactive` option |
| T-4 | red-first | red | 8e6a7ca | assertion: argument-hint has no `--mode` |
| T-5 | red-first | red | 8e6a7ca | assertion: no `guided` paragraph in Mode behaviour |
| T-6 | red-first | red | 8e6a7ca | assertion: delegated-execution.md is missing |
| T-7 | red-first | red | 8e6a7ca | assertion: delegated-execution.md is missing |
| T-8 | red-first | red | 8e6a7ca | assertion: no heading Upgrading to version 6 |
| T-9 | red-first | red | 8e6a7ca | assertion: no heading Files written before version 6 |
| T-10 | red-first | red | 8e6a7ca | assertion: `gated` hits in README, skills, plugin files |
| T-11 | red-first | red | 8e6a7ca | assertion: delegated-execution.md not a file |
| T-12 | red-first | red | 8e6a7ca | assertion: delegated-execution.md is missing |
| T-13 | red-first | red | 8e6a7ca | assertion: README example has per-phase `mode:` |
| T-1 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |
| T-2 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |
| T-3 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |
| T-4 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |
| T-5 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |
| T-6 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |
| T-7 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |
| T-8 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |
| T-9 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |
| T-10 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |
| T-11 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |
| T-12 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |
| T-13 | green | pass | fa4af5e | `python3 -I -m unittest discover -s tests/sdd-implementation -p test_run_modes.py` — Ran 13, OK |

At level `light` no mutant check is required (governing skill → Tests).

<a id="open-items"></a>
## Open Items

- `tests/sdd-implementation` is not in CI ([DD-15](../delegated-decisions.md#dd-15)).
- Graduation candidate: the version-6 rule change to the config upgrade ("only the version-6 upgrade rewrites values") — a project-wide rule; the standing fix-budget entries name `fixes` and may need superseding entries naming `repairs.gate`.

<a id="outcome"></a>
## Outcome

The four run modes, `--mode`, config version 6 with `repairs:`, the migration and the `decisions.md` rename are in place across the skills, the start command and the docs; 13 of 13 planned tests pass, and every suite and the guardrail check pass.
