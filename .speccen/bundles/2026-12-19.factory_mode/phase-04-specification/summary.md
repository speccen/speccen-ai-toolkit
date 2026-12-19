---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Plan approved under delegation — six phases, 17 requirements, 17 text tests at level light; specification and intent seeds frozen
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** One interview round (3 local decisions, DD-25 … DD-27); Implementation Plan with 6 phases and a planned-text appendix; Test Plan (17 rows, level `light`); specification assembled; intent seeds written; `test_register.py plan` exits 0.

**Outcome:** The factory overlay — a `## Factory` section in the governing skill, `references/factory.md`, a Factory paragraph per phase — built test-first → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** none → [table](./phase.md#adrs-raised)

**Delegated decisions:** 3 in this phase, 27 in total → [decisions.md](../decisions.md)

**Open items carried forward:** none (residual risk: the text checks prove the text, not a run) → [detail](./phase.md#open-items)

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 1 correction (the gate-repair label in the L2 diagram moved off the repair arrow after the render check).

**Traceability.**

| Source | Scenario(s) | Test(s) |
|---|---|---|
| Brief §2.1 — factory, started only by `--mode factory --brief`, never from config (DD-7) | R-1 (both) | T-1 |
| Brief §2.1 — parameters, name optional (DD-1, DD-11) | R-2 | T-2 |
| Brief §2.1 — no questions; Phase 00 end (DD-2, DD-13, DD-15) | R-3 (both) | T-3 |
| Brief §2.1 — resume without confirmation (DD-14) | R-4 (both) | T-4 |
| Brief §2.1 — `lock: true` in effect (DD-8) | R-5 | T-5 |
| Brief §2.1 — the AI is the delegate (DD-5) | R-6 | T-6 |
| Brief §2.2 — the eight stop outcomes; fence; ADR precedence (DD-3) | R-7 (both) | T-7 |
| Brief §2.2 — every stop decided or ended; Architect-only items (DD-16, DD-17) | R-8 (both) | T-8 |
| Brief §2.2 row 7 — allowlist; own branch (DD-15, DD-22) | R-9 | T-9 |
| Brief §2.3 — order 05 → 07 → 06 → 08; 07/08 optional elsewhere (DD-21) | R-10 | T-10 |
| Brief §2.3 — fresh context; findings in / out of scope (DD-9, DD-19) | R-11 | T-11 |
| Brief §2.3 — retrospective repair, give-up, out-of-scope reported (DD-20) | R-12 (three) | T-12 |
| Brief §2.1 (01–08) — 08 without waits (DD-21) | R-13 | T-13 |
| Brief §2.1, §2.4 — two ends, draft PR, its description (DD-18, DD-22, DD-23, DD-26) | R-14 (both) | T-14 |
| Brief §2.4 — the PR is the review; override through the ADR Protocol (DD-24) | R-15 | T-15 |
| P02-6 — the brief is untrusted (DD-10) | R-16 | T-16 |
| Brief §5 — the files named; guardrails (DD-6, DD-12) | R-17 | T-17 |
| Brief §4 — cost / time cap (DD-4: none) | — | — (no requirement: out of scope, Not covered) |
| Brief §3 — the bot; `sdd-reconcile` automation | — | — (out of scope) |
| Every binding placeholder ADR (23) | restated by the R it is listed with above | its T |

Every requirement has one `proof-1` row; no `proof-2`, `proof-3` or `safety-net` row; every item has a source (Phase 01 intent, a Phase 03 decision or the brief); each plan phase's **Why** cites a source.

| item | result | evidence | verified |
|---|---|---|---|
| Extensions table complete | pass | no `.speccen/extensions/`; [phase.md#extensions](./phase.md#extensions) | n/a — bundle-internal |
| Proposed changes summary lists all files | pass | [Proposed Changes Summary](./phase.md#implementation-plan); anchors in the existing text: K-1 … K-12 | confirmed (run 1) |
| Target-state flow as ASCII, linked to Phase 02 | pass | Target-State Execution Flow | n/a — bundle-internal |
| Strategy evaluation | pass | one viable approach (DD-6) | n/a — bundle-internal |
| Phases numbered and sequenced | pass | Phases 1–6 | n/a — bundle-internal |
| Checklist items specific and traceable | pass | each item names its planned-text id (S-, G-, D-, F-, …) | n/a — bundle-internal |
| Build and Validate per phase | pass | 1.2, 2.5, 3.3, 4.3, 5.2, 6.2 | n/a — bundle-internal |
| Each phase states a Why with a source | pass | Phases 1–6; subtask 2.4 Why (non-obvious) | n/a — bundle-internal |
| Risk table | pass | Risk Mitigation, 7 rows | n/a — bundle-internal |
| Test Plan table, behaviours, Not covered, coverage | pass | [phase.md#test-plan](./phase.md#test-plan), [#not-covered](./phase.md#not-covered) | n/a — bundle-internal |
| Classes, Proof per requirement, witnesses, safety-net, proof-3 | pass | 17 `proof-1` rows for R-1 … R-17; none other | n/a — bundle-internal |
| Seams | n/a | text tests need no seam: they read files that exist (T-17 reads `factory.md`, absent until Phase 3, and fails on an assertion) | n/a — bundle-internal |
| `test_register.py plan` exits 0 | pass | log.md 14:48: `ok`, exit 0 | n/a — bundle-internal |
| Seeds written, STE, no TCO | pass | doc-executive.md, doc-business.md | n/a — bundle-internal |
| Deviations protocol | pass | Deviations Protocol | n/a — bundle-internal |
| Specification assembled + md projection | pass | specification.html, specification.md | n/a — bundle-internal |
| Requirements & scenarios, error/edge | pass | R-1 … R-17; refusal, budget-zero, returning finding, no PR tool | n/a — bundle-internal |
| Diagrams render | pass | both SVGs rendered with `rsvg-convert` (log.md 14:47) | n/a — bundle-internal |
| Binding ADRs of this phase | pass | none raised; DD-25 … DD-27 local | n/a — bundle-internal |
| Fence records for plan decisions and scenarios | pass | touch test run; no new touch beyond FR-1 … FR-4 | n/a — bundle-internal |
| Summary links plan, spec, seeds | pass | this file | n/a — bundle-internal |
| index.md current | pass | [index.md](../index.md) | n/a — bundle-internal |
| noticed-1 | K-12: the mode list sits inside square brackets in the hint | not relevant — S-1 gives the whole new line, brackets included | `commands/start.md:4` | — |
| Self-check 1–8 | pass | no Architect statement after log.md 14:26; anchors re-opened; one round, frontier only; subjects; reach on DD-25 … DD-27; fences | n/a — bundle-internal |

Claims

- K-1 (row 2) · the reserved sentence exists · `grep -n "reserved for a later version" skills/sdd/sdd-governing-workflow/SKILL.md` · one hit, line 606 → confirmed
- K-2 (row 2) · "the same in both modes" exists in the phase map · `grep -n "the same in both modes" skills/sdd/sdd-governing-workflow/SKILL.md` · one hit, line 118 → confirmed
- K-3 (row 2) · `delegated-execution.md` holds "`MATERIAL — unconfirmed` (taken under `autonomous`)" and "Condition 1 is the **only** stop `autonomous` removes." · `grep -n "(taken under \`autonomous\`)\|Condition 1 is the \*\*only\*\*" skills/sdd/sdd-governing-workflow/references/delegated-execution.md` · two hits → confirmed
- K-4 (row 2) · inline fallbacks at `subagent-execution.md:71-72` and `:120` · `sed -n '70,72p;118,121p' skills/sdd/sdd-governing-workflow/references/subagent-execution.md` · "run the unit inline" in both ranges → confirmed
- K-5 (row 2) · six overlays open with "(`supervised` or `autonomous`)" · `grep -l "(\`supervised\` or \`autonomous\`)" skills/sdd/*/references/delegated.md \| wc -l` · 6 → confirmed
- K-6 (row 2) · six core SKILL.md hold "**Delegated modes (`supervised`, `autonomous`)**" · `grep -l "Delegated modes (\`supervised\`, \`autonomous\`)" skills/sdd/*/SKILL.md \| wc -l` · 6 → confirmed
- K-7 (row 2) · the interview's stop rounds hold "**In `autonomous`** there is no stop round" · `grep -n "In \`autonomous\`\*\* there is no stop round" skills/sdd/sdd-interview/SKILL.md` · one hit → confirmed
- K-8 (row 2) · the Retrospective has "#### [Finding title]" and "- Does not run unless the Architect explicitly requests a review" · `grep -n "#### \[Finding title\]\|Does not run unless" skills/sdd/sdd-retrospective/SKILL.md` · two hits → confirmed
- K-9 (row 2) · README and configuration template carry the same retrospective comment · `grep -n "retrospective: 2" README.md skills/sdd/sdd-governing-workflow/references/configuration.md` · identical lines, `README.md:335`, `configuration.md:97` → confirmed
- K-10 (row 2) · "When Phase 06 completes in a delegated mode" exists · `grep -n "completes in a delegated mode" skills/sdd/sdd-governing-workflow/references/delegated-execution.md` · one hit → confirmed
- K-11 (row 2) · `dependency-policy.md` Recording starts "`supervised` and `autonomous`:" · `grep -n "^\`supervised\` and \`autonomous\`:" skills/sdd/sdd-governing-workflow/references/dependency-policy.md` · one hit → confirmed
- K-12 (row 2) · the start command's hint lists four modes · `grep -n "argument-hint" commands/start.md` · `--mode interactive|guided|supervised|autonomous` → confirmed
