---
type: Summary
phase: "04 — Specification"
status: COMPLETE
phase_file: ./phase.md
description: Plan approved under delegation — 7 plan phases, 18 requirements, 30 proof-1 tests (4 fixture evals, bar ≥ 2 of 3 found, 0 false confirmed); specification assembled and rendered
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:**
- a 7-phase Implementation Plan;
- a Test Plan of 30 `proof-1` rows over 18 requirements (`test_register.py plan`: `ok`);
- one interview of two rounds (04/1 – 04/7, DD-28 – DD-34);
- plan approval under delegation (DD-35).

**Outcome:** the engine adapted from Cloudflare, built in 7 phases. Unit tests prove the scripts
and the skill text, and fixture evals prove each domain → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**Open items carried forward:** → [detail](./phase.md#open-items)

| # | Item | Note |
|---|---|---|
| DD-29 | [DD-29 \| Is the fixture bar "≥ 2 of 3 found, 0 false confirmed"?] | MATERIAL — unconfirmed; review round |
| RA-1 | [RA-1 \| Users lose the Conventions and Code-quality checks until stage 3] | residual risk |
| RA-2 | [RA-2 \| The evals are orchestrated by a session that knew the planted defects] | residual risk |

**Delegated decisions:** 8 in this phase (`DD-28` – `DD-35`), 35 in total, 8 of them
`MATERIAL — unconfirmed` → [delegated-decisions.md](../delegated-decisions.md)

<a id="delegate-gate-check"></a>
## Delegate gate check

Verifier run 1: 8 confirmed, 0 slip, 0 wrong, 2 noticed. Self-check: done — 1 correction (T-17 gained the `[number | text]` subject rule for the finding
pick list, so the standing ADR `2026-11-15.labels_travel_inside_subjects` has a test)

### Traceability

| Source | Scenario(s) | Tests | Result |
|---|---|---|---|
| Architect 05:38 UTC: "it should be cleaned and extended" | R-13 (cleaned); R-1 – R-12 (extended) | T-23; T-1 – T-22 | pass |
| Architect 05:38 UTC: "multiple domains for code review should/could be selected at start" | R-1 "A run with all fields in the arguments" | T-1, T-2 | pass |
| Architect 05:40 UTC: "this is the level we should be working towards" | R-2, R-3, R-4, R-6, R-9 (ledger, verdicts, integrity, independent verification, re-runs) | T-3 – T-8, T-10, T-11, T-14, T-15, T-30 | pass |
| Architect 05:41 UTC: "... but for each domain we identify, not just security" | R-7, R-12 | T-12, T-19 – T-22 | pass |
| Approach answer 11:46: "the engine, four domains and the cleanup fixes" | R-7, R-8, R-12, R-13 | T-12, T-13, T-19 – T-23 | pass |
| Standing ADR `2026-11-05.code_search_agent` | R-16 | T-27 | pass |
| Standing ADR `2026-11-15.labels_travel_inside_subjects` | R-10 (finding pick list subjects) | T-17 | pass |
| Bundle ADRs | none exist | — | n/a |

Every requirement R-1 – R-18 has at least one `proof-1` row (`test_register.py plan` → `ok`). No
`proof-2`, `proof-3` or `safety-net` rows exist, so no witness and no Retire when condition is
needed. Every requirement cites a source: a DD, a Phase 02 finding, or the handoff, as in
[specification.md](./specification.md#requirements--acceptance-scenarios) "Source:". Every
plan phase's **Why** cites a source ([phase.md#implementation-plan](./phase.md#implementation-plan)).

### Quality criteria

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions table | pass | no `.speccen/extensions/`; [phase.md#extensions](./phase.md#extensions) | n/a — bundle-internal |
| 2 | Proposed changes list every affected file | pass | Proposed Changes Summary: Create / Modify / Delete | confirmed (run 1) |
| 3 | Target-state ASCII flow, linking Phase 02 | pass | Target-State Execution Flow | n/a — bundle-internal |
| 4 | Strategy evaluation | pass | Strategy Evaluation table | n/a — bundle-internal |
| 5 | Phases numbered and sequenced | pass | Phases 1–7 | n/a — bundle-internal |
| 6 | Checklist items specific and traceable | pass | each item names a file, a subcommand or a test | confirmed (run 1) |
| 7 | Each phase ends with Build and Validate | pass | 1.3, 2.4, 3.3, 4.3, 5.4, 6.2, 7.3 | n/a — bundle-internal |
| 8 | Each phase states a Why with a source | pass | every phase "**Why:** … — source: …" | n/a — bundle-internal |
| 9 | Risk table | pass | Risk Mitigation, 7 rows | n/a — bundle-internal |
| 10 | Test Plan table, behaviours, Not covered, coverage intent | pass | [phase.md#test-plan](./phase.md#test-plan), [#not-covered](./phase.md#not-covered) | n/a — bundle-internal |
| 11 | One class per row; every R has a proof row; witnesses; Retire when | pass | 30 rows, all `proof-1`; traceability above | n/a — bundle-internal |
| 12 | Seams are `[seam]` items in the first phase | pass | 1.1: three `[seam]` items | n/a — bundle-internal |
| 13 | `test_register.py plan` exits 0 | pass | output `ok` | confirmed (run 1) |
| 14 | Seeds written, `expandable: true` | pass | [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md) | n/a — bundle-internal |
| 15 | Seeds in STE | pass | short active sentences, one term per meaning ("review area", "finding", "record") | n/a — bundle-internal |
| 16 | No TCO figures | pass | executive seed: "out of scope" | n/a — bundle-internal |
| 17 | Deviations protocol stated | pass | Deviations Protocol | n/a — bundle-internal |
| 18 | `specification.html` assembled, with `specification.md` as its projection | pass | both files are built from one source (`spec_data`) in a single pass | n/a — bundle-internal |
| 19 | Requirements & scenarios cover errors and edges | pass | R-2 – R-4, R-9, R-10, R-15 have error scenarios | n/a — bundle-internal |
| 20 | Diagrams verified to render | pass | 3 inline SVGs parsed by `xml.etree`; page rendered in headless Edge, all 3 draw; 2 label overlaps fixed and re-rendered | n/a — bundle-internal |
| 21 | Summary links the plan, the specification and the seeds | pass | this file | n/a — bundle-internal |
| 22 | `index.md` lists every file this phase wrote | pass | [index.md](../index.md) → Phase 04 | n/a — bundle-internal |
| 23 | `gated`: STATE | n/a | phase is `autonomous` | n/a — bundle-internal |
| 24 | `autonomous`: gate check with evidence | pass | this section | n/a — bundle-internal |
| 25 | Material choices: none left open without a decision | pass | DD-29 `MATERIAL — unconfirmed` (stops: proceed) | n/a — bundle-internal |
| 26 | Plan and Test Plan approved; no test waived | pass | [DD-35](../delegated-decisions.md#dd-35) | n/a — bundle-internal |
| noticed-1 | upstream `skills/security-audit/` holds more than the 11 files (SKILL.md, HUNTING.md, RECONNAISSANCE.md, VALIDATION-AND-REPORTING.md, the schema, the validators and their tests) | not relevant: those are the runtime files that DD-9 deliberately does not copy (Phase 02 → Relationship table) | K-7 | — |
| noticed-2 | ARCHITECTURE: "stays Markdown only" is line 327; the `reviews/` tree line is 238 | not relevant: K-2 claimed content, not lines; plan 6.1 names the sections | K-2 | — |

**Claims**

- K-1 (row 2) · the README code-skills row for `code-review` says "against `ANALYSIS` documents", and the `reviews/` tree line reads "KEPT · code-review reports" · `grep -n 'code-review/\` | Code Review\|reviews/       #' README.md` · two hits: line 70 and line 647 → confirmed
- K-2 (row 2) · ARCHITECTURE's code-skills section says "`code-review` stays Markdown only", and its store tree has a `reviews/` line · `grep -n 'stays Markdown only\|reviews/       KEPT' ARCHITECTURE.md` · two hits → confirmed
- K-3 (row 6) · `sdd-retrospective` Step 6 is the GitHub Issues step, with `gh issue create` · `grep -n '### Step 6\|gh issue create' skills/sdd/sdd-retrospective/SKILL.md` · "### Step 6 — GitHub Issues (optional)" followed by `gh issue create` on line 275 → confirmed
- K-4 (row 6) · `agents/speccen-worker.md` has a `description:` line and a "Never" list · `grep -n '^description:\|\*\*Never' agents/speccen-worker.md` · both present → confirmed
- K-5 (row 2) · `skills/code/code-review/` holds only `SKILL.md`; neither `tests/` nor `.github/workflows/code-review.yml` exists · `ls -A skills/code/code-review; ls tests .github/workflows/code-review.yml` · `SKILL.md`; both missing → confirmed
- K-6 (row 13) · the Test Plan passes the register check · `python skills/sdd/sdd-implementation/scripts/test_register.py plan .speccen/bundles/2026-12-01.code_review_rigor` · prints `ok`, exit 0 → confirmed
- K-7 (row 6) · upstream holds the 11 files the plan copies · `git -C <CF> ls-tree --name-only c1c8a8c skills/security-audit/ | grep -cE '/(ATTACK-CLASSES|AI-AND-LLM|CLIENT-SIDE|CLOUD-AND-DEPLOYMENT|DATA-ISOLATION-AND-LIFECYCLE|DESKTOP-MOBILE-AND-LOCAL-IPC|MEMORY-SAFETY-AND-BINARY|PROTOCOLS-RPC-AND-MESSAGING|RESOURCE-EXHAUSTION-AND-AVAILABILITY|SUPPLY-CHAIN-AND-RELEASE|WEB-PROTOCOL-AND-AUTH)\.md$'` · 11 → confirmed
- K-8 (row 6) · the guardrail check passes at HEAD, before any change · `python scripts/check_guardrails.py` · last line `ok` → confirmed
