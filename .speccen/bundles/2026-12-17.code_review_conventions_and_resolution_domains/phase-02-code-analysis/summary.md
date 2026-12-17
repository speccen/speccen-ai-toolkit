---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: Pluggable engine; three gaps to close — unstated concurrency, no home for the Resolution table, and a gate that blocks consequence-free findings
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** Architecture, behaviour (ASCII flow), data model, patterns and test conventions, performance (lead time), similar components, and known issues, for `skills/code/code-review/` and `tests/code-review/`; conventions scanned (`.github/` only, no `.claude/`, `CLAUDE.md` or `AGENTS.md`); baseline 40 tests pass.

**Outcome:** A new domain is a package folder; the validator needs no code change for it. Three gaps remain: the skill never says reviewers, verifiers and record checks run concurrently (H-1 refuted); the Resolution table has no place in the records or the report (H-7); and the general gate turns any finding without a consequence into a `consider` note → [full detail](./phase.md#outcome)

**Open items carried forward:** O-1 – O-3, O-5 – O-8 (Phase 03), O-4 (Phase 04), H-2 – H-6 (Phase 03) → [detail](./phase.md#open-items)

**Delegated decisions:** none new in this phase (5 in total) → [delegated-decisions.md](../delegated-decisions.md)

**Evolution-gap doc:** not generated — no structural evolution-blocker found; the domains slot into the existing package mechanism, and the gaps above are additions to the procedure and the schema, not architectural resistance.

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 4 corrections (3 line citations corrected: Rule 2, Rule 3, the subagent unit table; the "no TODO" statement made exact).

| item | result | evidence | verified |
|---|---|---|---|
| Extensions table complete | pass | no `.speccen/extensions/`; [phase.md#extensions](./phase.md#extensions) | n/a — bundle-internal |
| Architecture overview with position | pass | [phase.md#code-analysis](./phase.md#code-analysis) → Architecture Overview | confirmed (run 1) |
| Behavioural analysis, all paths | pass | Behavioural Analysis, B-1 – B-7 | confirmed (run 1) |
| ASCII flow diagram matches real branches | pass | diagram: subagents yes/no, validate loop, profile quick branch (`REVIEW-AND-VERIFY.md` → Without subagents, Profiles) | n/a — bundle-internal |
| Data model with types and cardinalities | pass | Data Model table | confirmed (run 1) |
| `.claude/` and `.github/` scanned | pass | [phase.md#conventions](./phase.md#conventions) | confirmed (run 1) |
| Conventions Confirmation table | pass | `.github/SECURITY.md`, CODEOWNERS, workflow, observed conventions | n/a — bundle-internal |
| Patterns and practices identified | pass | Coding Patterns & Style | n/a — bundle-internal |
| Performance with complexity estimates | pass | Performance Characteristics (lead time per step) | n/a — bundle-internal |
| Similar components compared | pass | Relationship to Similar Components | n/a — bundle-internal |
| Known issues quoted verbatim | pass | Known Issues & Code Commentary | confirmed (run 1) |
| Executive Summary under `outcome` | pass | [phase.md#outcome](./phase.md#outcome) | n/a — bundle-internal |
| Evolution-gap determination | pass | this summary: not generated, with reason | n/a — bundle-internal |
| Summary links back | pass | links to `#outcome`, `#open-items` | n/a — bundle-internal |
| index.md lists every file | pass | regenerated at transition | n/a — bundle-internal |
| No blocking open question | pass | Open Items: "No open item blocks Phase 03" | n/a — bundle-internal |
| Binding decisions listed for Phase 03 | pass | [phase.md#binding-decisions](./phase.md#binding-decisions) | n/a — bundle-internal |
| noticed-1 | K-10's single match is a checklist question about TODO comments, not a TODO marker itself. | not relevant, because phase.md → Known Issues already states exactly this | `ATTACK-CLASSES.md:114` | — |

Verifier: run 1 — 10 confirmed, 1 slip (corrected), 1 noticed line answered.

Claims

- K-1 (row 3) · the skill's own text never says units run concurrently · `grep -rniE 'parallel|concurren|same time' skills/code/code-review/SKILL.md skills/code/code-review/references/*.md | wc -l` · 0 → confirmed
- K-2 (row 3) · one reviewer per domain, one verifier per candidate, one record checker per record · `skills/code/code-review/references/REVIEW-AND-VERIFY.md:17,54,85` · the three "One …" sentences → confirmed
- K-3 (row 3) · Recon already calls `gh pr view` for PR scope · `skills/code/code-review/references/RECON.md:14` · `gh pr view <n> --json baseRefOid,headRefOid` → confirmed
- K-4 (row 3) · Rule 3 turns a finding without a consequence into a `consider` note · `skills/code/code-review/SKILL.md:28-29` · "Without a concrete consequence it is a `consider` note, never a finding" → confirmed
- K-5 (row 5) · the validator rejects unknown record fields · `skills/code/code-review/scripts/review_tool.py:183-185` · `unknown field` breach V-20 → confirmed
- K-6 (row 2) · a domain is valid iff `references/domains/<d>/CLASSES.md` exists · `skills/code/code-review/scripts/review_tool.py:76-80,106-110` · `domain_classes` returns None without the file; V-3 breach → slip — V-3 breach is at :110; citation corrected to :106-110
- K-7 (row 6) · no `.claude/`, `CLAUDE.md` or `AGENTS.md` at the repo root · `ls -d .claude CLAUDE.md AGENTS.md 2>/dev/null | wc -l` · 0 → confirmed
- K-8 (row 2) · the baseline suite passes · `python3 -I -m unittest discover -s tests/code-review 2>&1 | tail -1` · `OK` (40 tests) → confirmed
- K-9 (row 3) · the T-12 package test loops over exactly four domain ids · `tests/code-review/test_skill_text.py:113` · `("security", "plan-conformance", "testing", "reliability")` → confirmed
- K-10 (row 11) · no TODO/FIXME/HACK outside the Security checklist line · `grep -rnE 'TODO|FIXME|HACK' skills/code/code-review tests/code-review | wc -l` · 1 (`ATTACK-CLASSES.md:114`) → confirmed
- K-11 (row 3) · files outside `.speccen/` naming plan-conformance · `git grep -l -i 'plan.conformance' -- . ':!.speccen' | wc -l` · 10 → confirmed
