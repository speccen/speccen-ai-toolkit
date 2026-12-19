---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: Factory fits as a third delegated mode with one overlay; nine locked guardrail sentences and two part-1 tests state today's refusal; nothing branches, pushes or opens a PR yet
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** Architecture, behaviour (session start and delegated run, with every waiting point), data model, patterns and test conventions, performance (context cost), peers, commentary; conventions confirmed (`.claude/` empty, `.github/`); durable store read as prior art and fences; the brief's paths mapped (O-11).

**Outcome:** Every waiting point lives in a different place, and the delegated modes are enumerated in 23 lines in 16 files; factory fits as a third delegated mode with one factory reference and a pointer per phase → [full detail](./phase.md#outcome)

**Open items carried forward:** [P02-1 \| Where the factory rules live](./phase.md#p02-1); [P02-2 \| Is factory a delegated mode?](./phase.md#p02-2); [P02-3 \| The finished / unfinished record](./phase.md#p02-3); [P02-4 \| Retrospective findings need an id and a scope mark](./phase.md#p02-4); [P02-5 \| Phase 08's two waits](./phase.md#p02-5); [P02-6 \| The brief is untrusted text](./phase.md#p02-6); [P02-7 \| Branch, push and draft PR are new actions](./phase.md#p02-7); [P02-8 \| The Retrospective's subagent fallback runs inline](./phase.md#p02-8) (all Phase 03); [P02-9 \| Two part-1 tests and nine locked sentences change](./phase.md#p02-9) (Phase 04 / 05); from Phase 01: O-2 … O-10 (Phase 03), O-12 (Phase 04) → [detail](./phase.md#open-items)

**Evolution-gap doc:** not generated — no structural evolution-blocker found; factory slots into the delegated-mode architecture (a mode overlay, as `guided` and `autonomous` did). The refusal of `factory` is a deliberate placeholder for this feature (active decision `2026-12-19.repairs_retrospective_key_added_now`: "unused until #63"), not a blockage.

**Delegated decisions:** 0 in this phase (4 in total) → [decisions.md](../decisions.md)

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 8 corrections (line citations corrected after re-opening the files: `delegated-execution.md:366`, `sdd-retrospective/SKILL.md:320`, `:28-29`, `:162-236`, `:266-298`, `test_run_modes.py:104`, `SKILL.md:620-624`).

| item | result | evidence | verified |
|---|---|---|---|
| Extensions table complete | pass | no `.speccen/extensions/`; [phase.md#extensions](./phase.md#extensions) | n/a — bundle-internal |
| Architecture overview | pass | [Architecture Overview](./phase.md#code-analysis): entry, orchestrator, delegated rules, overlays, enumeration (K-1, K-2), phase map (K-10) | confirmed (run 1) |
| Behavioural analysis, all paths | pass | Behavioural Analysis: two ASCII flows with each waiting point; stops 1–8; end of run; 05 accept; 04 re-entry (K-13); 07, 08 (K-3, K-9); 06 and no push/PR (K-4) | confirmed (run 1) |
| ASCII flow diagram matches real branches | pass | the session-start diagram follows `SKILL.md:269-385` (Step 0 two checks, Step 1 questions, path confirmation, new/resume, resume branches) | confirmed (run 1) |
| Data model with types and cardinalities | pass | Data Model table; `STATE.md` has no finished field, `BLOCKED` unused (K-11) | confirmed (run 1) |
| `.claude/`, `.github/` scanned | pass | Project Conventions Confirmation | n/a — bundle-internal |
| Conventions table | pass | [phase.md#conventions](./phase.md#conventions) | n/a — bundle-internal |
| Coding patterns, practices | pass | Coding Patterns & Style; locked sentences (K-5) | confirmed (run 1) |
| Test conventions | pass | suites and counts (K-6), CI coverage (K-7), part-1 tests asserting the refusal (K-8) | confirmed (run 1) |
| Performance | pass | Performance Characteristics (context cost; 07 runs up to `1 + repairs.retrospective` times) | n/a — bundle-internal |
| Similar components | pass | Relationship to Similar Components (guided, autonomous, overlays, store) | n/a — bundle-internal |
| Known issues verbatim | pass | Known Issues & Code Commentary | n/a — bundle-internal |
| Executive Summary under `outcome` | pass | [phase.md#outcome](./phase.md#outcome) | n/a — bundle-internal |
| Evolution-gap determination | pass | not generated, reason above | n/a — bundle-internal |
| No blocking open question | pass | Open Items: "No open item blocks Phase 03" | n/a — bundle-internal |
| Summary written, links back | pass | this file | n/a — bundle-internal |
| index.md lists this phase's files | pass | [index.md](../index.md) | n/a — bundle-internal |
| noticed-1 | K-5: line 131's `repairs.retrospective` row also says "read by no mode until then"; line 171 does not | not relevant to a conclusion — both sentences change with factory; recorded for the Phase 04 lock update | `scripts/guardrails.lock:131, :171` | — |
| noticed-2 | K-3: the five-row finding table is at about `sdd-retrospective/SKILL.md:196-202`; no table in Step 4 has an id or scope column | not relevant — inside the cited range; strengthens P02-4 | `sdd-retrospective/SKILL.md:196-202` | — |
| Self-check 1–8 | pass | quotes: no Architect statement after log.md 14:26; references re-opened (8 corrections); index current; no interview this phase; subjects on every item; reach: no DD this phase; fences: no decision this phase | n/a — bundle-internal |

Claims

- K-1 (row 2) · `commands/start.md` has no `--brief` · `grep -c -- '--brief' commands/start.md` · `0` → confirmed
- K-2 (row 2) · 23 lines in 16 files under `skills/sdd` enumerate the delegated modes as `supervised`/`autonomous` · `grep -rn "supervised\` or \`autonomous\`\|(\`supervised\`, \`autonomous\`)\|\`supervised\` and \`autonomous\`\|\`supervised\` / \`autonomous\`" skills/sdd \| wc -l` and the same with `-l` · `23` lines, `16` files → confirmed
- K-3 (row 3) · a Retrospective finding has no id and no in-scope / out-of-scope mark · `grep -n -i "in-scope\|out-of-scope\|in scope\|out of scope" skills/sdd/sdd-retrospective/SKILL.md`; the finding table at `:162-236` has rows File, Description, Evidence, Recommendation, Reference only · no hit; those five rows → confirmed
- K-4 (row 3) · no skill under `skills/sdd` creates a branch, pushes or opens a PR · `grep -rn -i "git push\|gh pr\|git checkout -b\|git switch -c\|pull request" skills/sdd` · only `sdd-code-analysis/SKILL.md:174` ("pull request templates") → confirmed
- K-5 (row 8) · `scripts/guardrails.lock` lines 33, 48, 52, 104, 118, 131 (CORE) and 171, 258, 275 (REF) hold the sentences quoted under Coding Patterns · `sed -n '33p;48p;52p;104p;118p;131p;171p;258p;275p' scripts/guardrails.lock` · the nine quoted sentences, with those tiers → confirmed
- K-6 (row 9) · suites pass with 70 / 62 / 98 tests; guardrail check `ok` · `python3 -I -m unittest discover -s tests/<suite>` for `sdd-implementation`, `code-review`, `arch-ontology`; `python3 scripts/check_guardrails.py` · `Ran 70` / `Ran 62` / `Ran 98`, `OK`; `ok` → confirmed
- K-7 (row 9) · no workflow runs `tests/sdd-implementation` · `grep -rn "sdd-implementation" .github/workflows` · no hit → confirmed
- K-8 (row 9) · `tests/sdd-implementation/test_run_modes.py:95` asserts "`factory` or an unknown value: say so in one line, then ask"; `:104` asserts the hint "--mode interactive\|guided\|supervised\|autonomous" · `sed -n '95p;104p' tests/sdd-implementation/test_run_modes.py` · both strings → confirmed
- K-9 (row 3) · Phase 08 Step 2 asks the Architect the scope and waits · `sed -n '179,190p' skills/sdd/sdd-reference/SKILL.md` · "Ask the Architect" and "Wait for the response before proceeding." → confirmed
- K-10 (row 2) · the phase map makes 07 and 08 request-only · `sed -n '116,119p' skills/sdd/sdd-governing-workflow/SKILL.md` · "Each is entered only on an explicit Architect request — the same in both modes — never automatically" → confirmed
- K-11 (row 5) · no skill sets Phase Status `BLOCKED` · `grep -rn "BLOCKED" skills/sdd` · only the frontmatter value list (`SKILL.md` Frontmatter) → confirmed
- K-12 (row 3) · "What stays with the Architect" item 4 is starting the optional passes · `sed -n '30,44p' skills/sdd/sdd-governing-workflow/references/delegated-execution.md` · "4. starts the optional passes (Phases 07 and 08)" → confirmed
- K-13 (row 3) · Phase 04 Step 2 never overwrites a plan; replacing it is material in a delegated mode · `sed -n '63,74p' skills/sdd/sdd-specification/SKILL.md` · "replacing the plan counts as a material choice" → confirmed
