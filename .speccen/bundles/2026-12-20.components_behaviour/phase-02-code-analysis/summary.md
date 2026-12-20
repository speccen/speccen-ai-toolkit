---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: Conditions are visible with existing helpers, call sites are not (one call record per pair); three new readers, one additive element type, a new fixture; DD-6 per-operation explanation
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** all dimensions analysed on the four ontology layers' code, the shared rule model, the readers and the fixtures; `.claude/` (empty) and `.github/` scanned; the Architect's 08:17 input recorded as [DD-6](../decisions.md#dd-6).

**Outcome:** the behaviour skill fits the layer pattern; conditions and throw-guards around any statement are visible with `scan_domain.py`'s `_guards`, but `components.json` keeps one call record per caller–callee pair, so the scanner finds call sites itself ([DD-7](../decisions.md#dd-7)) → [full detail](./phase.md#outcome)

**Open items carried forward:** → [detail](./phase.md#open-items)

| # | Item | Phase |
|---|---|---|
| O-1 | [O-1 \| Can the text scanner tie a call edge to the condition, guard or try block around it?] — conditions yes; `try`/`catch`, early `return`, validators need new readers | 03 |
| O-2 | [O-2 \| Which sample codebase proves the skill?] — a new fixture | 04 |
| O-4 | [O-4 \| What is the layout of the behaviour layer?] — page unit per operation (DD-6) | 03 |
| O-5 | [O-5 \| What is the id form of an integration rule?] | 03 / 04 |
| O-6 | [O-6 \| How far is a `derive` rule traced?] | 03 |
| O-7 | [O-7 \| What exactly does done mean?] | 04 |
| O-8 | [O-8 \| Does the rule model get a `call` element type, as an additive change?] | 03 |
| O-9 | [O-9 \| Which domain and data-store rules count as "in play" for an operation, and with which provenance?] | 03 |
| DD-6 | [DD-6 \| Each operation page explains its behaviour: paths, triggering rules, conditions and constraints, invariants in play] — MATERIAL — unconfirmed, binding | review |

**Evolution-gap doc:** not generated — no structural evolution-blocker found; the feature slots into the current architecture. The one-record-per-pair limit (`component_model.py:409`) is worked around inside the new skill (DD-7) without a contract change, so indicator 3 does not fire; no stub, boundary conflict, scaling wall or recorded prior failure applies.

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 10 corrections (line citations in phase.md corrected before the claims were listed; log timestamps corrected to the clock)

| Item | Result | Evidence | Verified |
|---|---|---|---|
| Extensions | pass | no `.speccen/extensions/`; [Extensions](./phase.md#extensions) holds the single row | n/a — bundle-internal |
| Architecture overview | pass | [Architecture Overview](./phase.md#architecture) — layer diagram, path loading, four-script pattern | confirmed (run 1) |
| Behavioural analysis, all paths | pass | [Behavioural Analysis](./phase.md#behaviour) — per-kind table, call-record facts, handler chains | confirmed (run 1) |
| ASCII flow diagram | pass | entry flow of `inspect_domain.py:94-155`, every exit branch | confirmed (run 1), slip corrected |
| Data model with cardinalities | pass | [Data Model](./phase.md#data-model) — inputs table, element types, "in play" facts | confirmed (run 1) |
| `.claude/` and `.github/` scanned | pass | [Conventions](./phase.md#conventions) | confirmed (run 1) |
| Conventions table | pass | [Conventions](./phase.md#conventions) | n/a — bundle-internal |
| Coding patterns | pass | [Coding Patterns & Style](./phase.md#patterns), test conventions | confirmed (run 1) |
| Performance | pass | [Performance](./phase.md#performance) — O(m²) guards per method, DFS reused | n/a — bundle-internal |
| Similar components | pass | [Relationship to Similar Components](./phase.md#similar) | n/a — bundle-internal |
| Known issues verbatim | pass | [Known Issues](./phase.md#commentary) | confirmed (run 2) |
| Executive Summary | pass | [Executive Summary](./phase.md#outcome) | n/a — bundle-internal |
| Evolution-gap determination | pass | negative recorded above with reason | n/a — bundle-internal |
| Summary links back | pass | this file | n/a — bundle-internal |
| index.md current | pass | regenerated with this summary | n/a — bundle-internal |
| No blocking open question | pass | O-1…O-9: none blocks Phase 03; DD-6 proceeds on a proposal (autonomous) | n/a — bundle-internal |
| Reach (self-check 7) | pass | DD-6 binding listed under [Binding decisions for Phase 03](./phase.md#binding-decisions-for-phase-03); DD-7 local | n/a — bundle-internal |
| Quotes (self-check 1) | pass | 08:17 quote in phase.md and DD-6 matches log.md word for word | n/a — bundle-internal |

Claims

- K-1 (row Behavioural analysis) · one call record per caller→callee pair · `sed -n 405,412p skills/arch/arch-ontology-components/scripts/component_model.py` · `if cid in calls:` at 409 → confirmed (run 1)
- K-2 (row Behavioural analysis) · only public methods start call records · `sed -n 368,376p` same file · `if not m["public"]:` at 371 → confirmed (run 1)
- K-3 (row Behavioural analysis) · `_guards` at `scan_domain.py:140` returns if/else/case/braceless if/throw guards · `sed -n 140,176p` · as described → confirmed (run 1)
- K-4 (row Behavioural analysis) · `_invocations` at `scan_domain.py:225` records receiver, member, args, line · `sed -n 222,235p` · as described → confirmed (run 1)
- K-5 (row Behavioural analysis) · none found: no `try`/`catch`/`finally` reader in `scan_domain.py` or `scan_csharp.py` · `grep -n "catch\|finally"` · KEYWORDS sets only → confirmed (run 1)
- K-6 (row Behavioural analysis) · none found: no FluentValidation reader · `grep -rn "AbstractValidator\|RuleFor" skills/arch | wc -l` · 0 → confirmed (run 1)
- K-7 (row Known issues) · count of integration patterns in the realistic sample, none conditional · `grep -rn "…" examples/components-ontology/src | wc -l` · 3 → run 1: wrong — 3, not 5; citation corrected (fix attempt 1); run 2: confirmed — re-run in the main session gives 3
- K-8 (row Architecture) · integration kinds in `rule_model.py:19-22` · `sed -n 19,23p` · present → confirmed (run 1)
- K-9 (row Data model) · `rule-model.md` governs types have no `call` · `grep -n governs` · no `call` → confirmed (run 1)
- K-10 (row Data model) · data_links have no read/write key · `grep -n "data_links.append" -A4` · no direction key → confirmed (run 1)
- K-11 (row Data model) · handlers per event at `domain_model.py:504-506` · `sed -n 503,507p` · present → confirmed (run 1)
- K-12 (row Conventions) · CI test command at `.github/workflows/arch-ontology.yml:23` · `sed -n 23p` · exact → confirmed (run 1)
- K-13 (row Known issues) · none found: TODO/FIXME/HACK in `skills/arch` Python · `grep … | wc -l` · 0 → confirmed (run 1)
- K-14 (row Known issues) · domain `SKILL.md:231`, `:233` quotes verbatim · `sed -n 229,234p` · verbatim → confirmed (run 1)
- K-15 (row ASCII flow diagram) · config-value check raises Fail(…, 4) · `sed -n 72,80p inspect_domain.py` · present → slip — lines 76-80; citation corrected
- noticed-1 | "For K-1, the condition is at line 409 and `continue` follows at line 410." | not relevant, because the claim cites 409 for the condition, which is correct | K-1 | —
