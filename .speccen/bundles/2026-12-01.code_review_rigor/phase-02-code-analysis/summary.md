---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: All 12 cleanup findings hold; nothing invokes code-review; Cloudflare class material is copyable with an engine rule, its Node validators are rewritten in Python; no test suite exists for shipped scripts
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:**
- Analysed `skills/code/code-review/SKILL.md` and compared it with `sdd-retrospective`,
  `code-documentation`, the audit rubrics and Cloudflare `security-audit` at `c1c8a8c`.
- Ran the conventions scan: no `CLAUDE.md`, `AGENTS.md` or `.claude/`. Read `.github/` and
  `ARCHITECTURE.md` instead.
- Checked the durable store: the UTF-8 and text-check lessons apply.

**Outcome:** `code-review` is a one-pass checklist with no structure for rigor. All 12 cleanup
findings hold (C-1 – C-12), nothing depends on the skill, and Cloudflare's class material can be
copied. Its runtime machinery and Node validators cannot be copied. → [full detail](./phase.md#outcome)

**Open items carried forward:** → [detail](./phase.md#open-items)

| # | Item | Settles in |
|---|---|---|
| P03-1 | [P03-1 \| How is the Security package copied: verbatim plus an engine adapter rule, or edited copies?] | Phase 03 |
| P03-2 | [P03-2 \| What do the findings.json schema and ledger look like for a static, multi-domain review?] | Phase 03 |
| P03-3 | [P03-3 \| Which checks does the stdlib Python validator rewrite carry?] | Phase 03 |
| P03-4 | [P03-4 \| Where do validator tests and fixture repositories live, and how do they run?] | Phase 03 |
| P03-5 | [P03-5 \| Which agent runs reviewers and verifiers, and what is the fallback without subagents?] | Phase 03 |
| P03-6 | [P03-6 \| How are domain packages built from the rubrics as seed?] | Phase 03 |
| P03-7 | [P03-7 \| How does the fixture harness score a domain?] | Phase 03 (threshold: Phase 04) |
| P03-8 | [P03-8 \| How are issues and PR output generated from findings.json safely?] | Phase 03 |
| P03-9 | [P03-9 \| What replaces .claude/review-config.json?] | Phase 03 |
| P03-10 | [P03-10 \| What is the run layout under .speccen/reviews/<id>/, and which docs change?] | Phase 03 |

**Evolution-gap doc:** not generated. No structural evolution blocker was found. The skill is one
self-contained instruction file with no dependents (K-9), so the engine replaces it without
crossing a boundary. The missing static-execution path for Cloudflare's "bounded local tests" is an
adaptation point (P03-1), not a limitation of the current system.

**Delegated decisions:** none in this phase (8 in total: `DD-1` – `DD-8`) →
[delegated-decisions.md](../delegated-decisions.md)

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 0 corrections · verifier run 1: 15 confirmed, 0 slip, 0 wrong, 2 noticed

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions: every file in `.speccen/extensions/code-analysis/` is in the table | pass | `.speccen/extensions/` does not exist; [phase.md#extensions](./phase.md#extensions) | n/a — bundle-internal |
| 2 | Architecture overview with position in the system | pass | [phase.md#code-analysis](./phase.md#code-analysis) → Architecture Overview | confirmed (run 1) |
| 3 | Full behavioural analysis with all paths | pass | Behavioural Analysis: inputs, outputs, side effects, absences | n/a — bundle-internal |
| 4 | Primary flow as an ASCII diagram matching the real branches | pass | Behavioural Analysis diagram: every branch cites `SKILL.md` lines (folder reuse, ANALYSIS found, issues yes/no, gh authed) | confirmed (run 1) |
| 5 | Data model with types, properties, cardinalities | pass | Data Model: current report, Cloudflare `findings.json` / ledger / metadata, unit cardinality | confirmed (run 1) |
| 6 | `.claude/` and `.github/` scanned; all `.md` files read | pass | No `.claude/`; `.github/SECURITY.md`, `CODEOWNERS`, workflows read | confirmed (run 1) |
| 7 | Project Conventions Confirmation table | pass | [phase.md#conventions](./phase.md#conventions): 5 sources | confirmed (run 1) |
| 8 | Coding patterns and project practices, incl. test conventions | pass | Coding Patterns & Style; Test conventions | confirmed (run 1) |
| 9 | Performance characteristics with complexity estimates | pass | Performance Characteristics | n/a — bundle-internal |
| 10 | Comparison with similar components | pass | Relationship to Similar Components table | confirmed (run 1) |
| 11 | Known issues captured verbatim | pass | Known Issues C-1 – C-12, O-a, O-b | confirmed (run 1) |
| 12 | Executive Summary under `outcome` | pass | [phase.md#outcome](./phase.md#outcome) | n/a — bundle-internal |
| 13 | Evolution-gap determination recorded | pass | this summary → "Evolution-gap doc: not generated" with its reason | n/a — bundle-internal |
| 14 | `summary.md` written and links back | pass | this file | n/a — bundle-internal |
| 15 | `index.md` lists every file this phase wrote | pass | [index.md](../index.md) → Phase 02 | n/a — bundle-internal |
| 16 | `gated`: STATE `AWAITING ARCHITECT REVIEW` | n/a | phase is `autonomous` (bundle config) | n/a — bundle-internal |
| 17 | `autonomous`: gate check written with evidence | pass | this section | n/a — bundle-internal |
| 18 | No blocking open question | pass | [phase.md#open-items](./phase.md#open-items): P03-1 – P03-10 are Phase 03 decisions, none material and open on the basis in a way that blocks Phase 03 | n/a — bundle-internal |
| noticed-1 | K-2's 10 labels include `accessibility`, not one of GitHub's 9 standard defaults | corrected: phase.md C-1 and K-2 now say "10 labels: GitHub's defaults plus `accessibility`" | `gh label list` output | — |
| noticed-2 | K-5: "Folder for storing the Review Report" is on line 266; 264 is the lead-in | not relevant: phase.md C-5 already cites `SKILL.md:264-266` for the lead-in and the item | phase.md C-5 | — |

**Claims**

- K-1 (rows 4, 11) · `code-review` labels and the inline body: `review-finding` and `task` are used, and `--body "<issue body>"` is inline · `grep -n 'review-finding\|`task`\|--body' skills/code/code-review/SKILL.md` · lines 118, 126, 128, 175, 196, 197, 216, 223 → confirmed
- K-2 (row 11) · the repo `speccen/speccen-ai-toolkit` has no label `task` and no label `review-finding` · `gh label list --repo speccen/speccen-ai-toolkit` · neither name present (10 labels: GitHub's defaults plus `accessibility`) → confirmed
- K-3 (row 11) · `sdd-retrospective` has the same inline-body `gh issue create` · `grep -n -- '--body' skills/sdd/sdd-retrospective/SKILL.md` · line 276 holds `--body "..." --label "bug,review-finding"` → confirmed
- K-4 (row 11) · the standalone example shows the built-in `/code-review` · `sed -n 275p skills/code/code-review/SKILL.md` · `/code-review` → confirmed
- K-5 (row 11) · "prompt you for … Folder" vs "never ask for it" · `sed -n '46p;264,266p' skills/code/code-review/SKILL.md` · line 46 holds "never ask for it"; 264–266 list "Folder for storing the Review Report" → confirmed
- K-6 (row 11) · bucket eligibility (line 96) vs severity exclusion (line 236) · `sed -n '96p;236p' skills/code/code-review/SKILL.md` · as quoted in phase.md C-6 → confirmed
- K-7 (row 11) · state-not-authorship (25) vs human-modification checks (326, 430) and stale Phase 06 (8, 282, 494) · `sed -n '8p;25p;282p;326p;430p;494p' skills/code/code-review/SKILL.md` · as quoted in phase.md C-7, C-8 → confirmed
- K-8 (row 10) · `speccen-worker` is limited to units of a speccen phase · `sed -n 1,5p agents/speccen-worker.md` · description contains "a decision-free unit of a speccen phase" and "Use only when a speccen skill launches it with a work order" → confirmed
- K-9 (row 2) · outside `.speccen/bundles/`, only 3 files name `code-review` · `grep -rln "code-review" --exclude-dir=.git --exclude-dir=bundles .` · `ARCHITECTURE.md`, `README.md`, `skills/code/code-review/SKILL.md` → confirmed
- K-10 (row 11) · `review-config` is mentioned only in `code-review/SKILL.md` outside bundles · `grep -rln "review-config" --exclude-dir=.git --exclude-dir=bundles .` · `skills/code/code-review/SKILL.md` only → confirmed
- K-11 (row 6) · no `CLAUDE.md`, `AGENTS.md` or `.claude/` at the repo root · `ls CLAUDE.md AGENTS.md .claude` · all three missing → confirmed
- K-12 (row 8) · 4 tracked Python files outside `.speccen/`, none a test · `git ls-files '*.py' | grep -v '^.speccen'` · `scripts/check_guardrails.py`, `build_scorecard.py`, `compare_scorecards.py`, `test_register.py`; no `unittest`/`pytest` import in any → confirmed
- K-13 (row 5) · Cloudflare at `c1c8a8c` ships 4 `.cjs` files (2 validators, 2 tests) · `git -C <scratchpad>/cf/repo ls-files skills/security-audit | grep -c '\.cjs$'` · 4 → confirmed
- K-14 (row 5) · 12 of Cloudflare's 15 `.md` files under `skills/security-audit/` cite bounded local tests or fixtures · `grep -l -i "bounded local\|local fixture\|local test" <scratchpad>/cf/repo/skills/security-audit/*.md | wc -l` · 12 (of 15) → confirmed
- K-15 (rows 6, 7) · the guardrail CI triggers only on the governing skill and guardrail files · `sed -n 3,9p .github/workflows/guardrails.yml` · paths `skills/sdd/sdd-governing-workflow/**`, `scripts/check_guardrails.py`, `scripts/guardrails.lock` → confirmed
