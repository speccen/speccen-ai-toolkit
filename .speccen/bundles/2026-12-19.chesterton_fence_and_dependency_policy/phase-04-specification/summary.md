---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Six-phase plan with 16 requirements and 17 text tests at level light; specification and intent seeds frozen
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** interview round 1 (04/1 … 04/6 → DD-17 … DD-22); Implementation Plan with six phases; Test Plan (17 tests, level `light`); appendix of planned text; specification assembled; two intent seeds.

**Outcome:** rules resident in `SKILL.md` (`### Fences`, `## Dependency policy`), procedures in `references/fence-check.md` and `references/dependency-policy.md`, each named phase pointing to them → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** 4, pending 4 → [table](./phase.md#adrs-raised)

**Open items carried forward:** the delegate evaluates the policy from text (Not covered); 20 binding placeholders and six `MATERIAL — unconfirmed` answers for the review round → [detail](./phase.md#open-items)

**Delegated decisions:** 22 → [decisions.md](../decisions.md) (6 in this phase).

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 3 corrections (README appendix labels `R-1`/`R-2` renamed `RM-1`/`RM-2` to avoid the requirement ids; the README copy test is `test_readme_template_copy`, not a class `TemplateCopyTest` — the risk table and Phase 5.3 name a test that exists under that method; Phase 04 summary rewritten after the pause).

| item | result | evidence | verified |
|---|---|---|---|
| Extensions table complete | pass | [phase.md#extensions](./phase.md#extensions) — no extensions | n/a — bundle-internal |
| Proposed changes summary lists every file with its change type | pass | [Proposed Changes Summary](./phase.md#implementation-plan): 3 created, 14 modified, 0 deleted | n/a — bundle-internal |
| Target-state ASCII diagram, linked to Phase 02 | pass | Target-State Execution Flow, link `../phase-02-code-analysis/phase.md#code-analysis` | n/a — bundle-internal |
| Strategy evaluation present | pass | [strategy](./phase.md#strategy) — three strategies, one selected | n/a — bundle-internal |
| Phases numbered and sequenced | pass | Phases 1–6, each with its dependencies in its Why | n/a — bundle-internal |
| Checklist items specific and traceable; anchors exist in the code | pass | each item names a file, section and appendix label; plan anchors K-1 … K-14 | confirmed (run 1) |
| Each phase ends with Build and Validate | pass | 1.2, 2.6, 3.5, 4.3, 5.3, 6.2 | n/a — bundle-internal |
| Every phase states a Why with a source | pass | Phases 1–6 cite lessons, DDs, P02 findings or the brief; subtask 2.5 Why is non-obvious (K-15) | confirmed (run 1) |
| Risk table populated | pass | 8 risks | n/a — bundle-internal |
| Test Plan exact table, behaviours, Not covered, coverage intent | pass | [test-plan](./phase.md#test-plan), [not-covered](./phase.md#not-covered) | n/a — bundle-internal |
| Every row one class; every R has a proof row | pass | R-1 … R-16 each traced by T-1 … T-16; T-17 → R-3; no proof-2/3, no safety-net | n/a — bundle-internal |
| Seams | n/a | text tests need no seam: a missing file or text fails on an assertion | n/a — bundle-internal |
| `test_register.py plan` exits 0 | pass | log.md 11:58: `ok`, exit 0 | n/a — bundle-internal |
| Seeds written, `expandable: true`, STE, no TCO figures | pass | [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md); short active sentences; Scope Note keeps TCO out | n/a — bundle-internal |
| Deviations protocol stated | pass | Deviations Protocol | n/a — bundle-internal |
| Specification assembled, STE, layered; `.md` projection | pass | both files generated from one source: sections + 16 requirements | n/a — bundle-internal |
| Requirements section covers error and edge behaviour | pass | scenarios for refusal, unchecked rule, no stated reason, pending vs decided, crossing without a choice | n/a — bundle-internal |
| Diagrams render | pass | both SVGs parse as XML; the HTML has no unclosed tag (log.md 11:58) | n/a — bundle-internal |
| Binding decisions of this phase have ADRs, listed | pass | [adrs-raised](./phase.md#adrs-raised): DD-17, DD-18, DD-19, DD-21; DD-20, DD-22 local | n/a — bundle-internal |
| Traceability (below) | pass | every brief item and every ADR → requirement → scenario → test | n/a — bundle-internal |
| Material choices | pass | none of 04/1 … 04/6 is material; no dependency, contract or data-model choice open | n/a — bundle-internal |
| Fences (by hand) | pass | [phase.md#interview](./phase.md#interview), last paragraph: two more touches, none crosses | n/a — bundle-internal |
| index.md lists every file | pass | regenerated after this summary | n/a — bundle-internal |
| No parked "later" question | pass | none | n/a — bundle-internal |
| noticed-1 | `### Material decisions` is at SKILL.md:445, before `### Binding decisions` (453) | not relevant, because G-3 goes after Binding decisions, which K-1 confirms | K-1 | — |

**Traceability**

| Source | Requirement | Scenario | Tests |
|---|---|---|---|
| brief §2.1; DD-16 | R-1 | a newer ADR without a recorded relation; a pending ADR against a decided one | T-1 |
| brief §2.2; DD-1 | R-2 | a superseded decision | T-2 |
| brief §2.2; DD-6, DD-8 | R-3 | an interactive bundle; no stated reason | T-3, T-17 |
| DD-10 | R-4 | an unsure case | T-4 |
| brief §2.2 table | R-5 | a delegated crossing with a compliant answer | T-5 |
| brief §2.2; DD-5, DD-7 | R-6 | an override of a bundle ADR | T-6 |
| brief §2.2; DD-15 | R-7 | a fence question | T-7 |
| brief §2.2 "Where it is checked"; DD-19 | R-8 | a contradicting graduation candidate | T-8 |
| brief §2.2 gate; DD-14 | R-9 | a crossing without a choice | T-9 |
| brief §2.3; DD-2, DD-9 | R-10 | a project already at version 6 | T-10 |
| brief §2.3; DD-3, DD-4, DD-12, DD-13 | R-11 | the generated policy; an unchecked rule | T-11 |
| brief §2.3; P02-8 | R-12 | an allowed dependency | T-12 |
| brief §2.2–§2.3; DD-17, DD-18 | R-13 | a dependency in an interactive run | T-13 |
| brief §2.2 "never bypasses"; DD-21 | R-14 | the delegate meets a fence | T-14 |
| DD-11 | R-15 | the guardrail check | T-15 |
| DD-20; lesson readme_restates_config_template | R-16 | the README copy | T-16 |

Claims
- K-1 (row 6, 2.2) · `skills/sdd/sdd-governing-workflow/SKILL.md`: `### Binding decisions` at line 453 and `## Configuration` at line 516, no `##`/`###` heading between · `grep -nE '^#{2,3} ' <file> \| sed -n '/453/,/516/p'` · as stated → confirmed
- K-2 (row 6, 2.3) · same file: `### Reading and ownership` at 616 is followed by `## Extensions` at 637 · `grep -nE '^#{2,3} '` · as stated → confirmed
- K-3 (row 6, 2.5) · same file line 952 is `   - in a delegated mode, \`decisions.md\`;` and line 1004 holds "sets aside an extension requirement, waives a test, sets the test level to `none`," · `sed -n` · both → confirmed
- K-4 (row 6, 2.4) · same file line 77 `├── decisions.md … # type: Decisions — OPTIONAL; written in a delegated mode` and line 807 `\| [decisions](./decisions.md) \| Decisions \| Decisions taken under delegation — review, adopt or override \|` · `sed -n` · both → confirmed
- K-5 (row 6, 3.3) · `references/delegated-execution.md`: line 58 starts "Nothing else is a basis."; line 92 holds "the seven common failures"; line 309 is `description: Decisions taken under delegation — review, adopt or override` · `sed -n` · all three → confirmed
- K-6 (row 6, 3.4/5.1) · the line `# Hard stops (new dependency, conflicting ADRs, irreversible action, failed gate or tests) always halt.` is `references/configuration.md:90` and `README.md:311` · `grep -nF` · both → confirmed
- K-7 (row 6, 4.1) · `skills/sdd/sdd-compliance-review/SKILL.md:76` is `#### Enforce project-level (Tier-2) ADRs, and detect overrides` · `sed -n 76p` · present → confirmed
- K-8 (row 6, 4.1) · `skills/sdd/sdd-specification/SKILL.md:175` starts "**Binding decisions become ADRs here.**" · `sed -n 175p` · present → confirmed
- K-9 (row 6, 4.1) · `skills/sdd/sdd-implementation/SKILL.md:331` is `### Step 5 — Deviation Protocol` · `sed -n 331p` · present → confirmed
- K-10 (row 6, 4.2) · `skills/sdd/sdd-implementation/references/delegated.md:15` holds "A new dependency, a build error you cannot resolve and a" · `sed -n 15p` · present → confirmed
- K-11 (row 6, 4.1) · `skills/sdd/sdd-close-out/SKILL.md:253` is "**Resolve graduation by two paths:**" · `sed -n 253p` · present → confirmed
- K-12 (row 6, 4.1) · `skills/sdd/sdd-retrospective/SKILL.md:140` is "**Delegation (only if the bundle ran in a delegated mode)**" · `sed -n 140p` · present → confirmed
- K-13 (row 6, 4.1) · `skills/sdd/sdd-code-analysis/SKILL.md:59` holds "(and must not be proposed away blindly — Chesterton's Fence)" · `sed -n 59p` · present → confirmed
- K-14 (row 6, 5.2) · `ARCHITECTURE.md:55` holds "durable-store layout" in the governing-workflow block's list of references · `sed -n 53,56p` · present → confirmed
- K-15 (row 8, 2.5) · `tests/sdd-implementation/test_skill_text.py:184` asserts "waives a test, sets the test level to `none`," in the Invariants; `tests/sdd-implementation/test_run_modes.py:251` is `def test_readme_template_copy` · `sed -n` each · both → slip — line 184 (corrected)
