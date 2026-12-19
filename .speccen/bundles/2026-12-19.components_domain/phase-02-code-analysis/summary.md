---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: Nothing in the ontology sees state today; state in a realistic codebase is a string code whose value set is data and whose value is decided one component up — 7 open items for Phase 03
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** All dimensions analysed for `skills/arch/` (the scanner, the model builder,
the entry script and the index), the realistic sample `harbour_events`, the test fixture, the
readers (`references/system-ontology.md`, `arch-data-probe`, `code-review`) and the places that
name the ontology skills. Conventions confirmed: `.github/`, `ARCHITECTURE.md`, and the
durable store's decisions and lessons.

**Outcome:** Nothing in the ontology toolchain sees state. The scanner drops method bodies after
it collects calls, and EF Core configuration is read only for table mapping. In a realistic
codebase, state is a string code whose value set is data in a lookup table, and the value is
often decided one component up from where it is written. → [full detail](./phase.md#outcome)

**Delegated decisions:** 1 new ([DD-6](../decisions.md#dd-6), local); 6 in the bundle
([decisions](../decisions.md)).

**Open items carried forward:** → [detail](./phase.md#open-items)

| # | Item | Phase |
|---|---|---|
| O-3 | [O-3 \| Where does the shared rule model live, and in what form?] | 03 |
| O-4 | [O-4 \| Is state detection configurable like the taxonomy?] | 03 |
| O-5 | [O-5 \| What exactly does done mean?] | 04 |
| O-6 | [O-6 \| How does a lifecycle represent a state set held as data?] | 03 |
| O-7 | [O-7 \| Does the domain scanner extend `scan_csharp.py` additively or run its own pass?] | 03 |
| O-8 | [O-8 \| How far is a transition value traced across calls?] | 03 |
| O-9 | [O-9 \| Are database triggers in scope?] | 03 |

**Evolution-gap doc:** not generated. No structural evolution blocker was found, and the
feature slots into the current architecture:
- The scanner's parts are reusable, and the formats change additively (`2026-12-14.format_changes_stay_additive`).
- The index needs one more section.
- The skills folder loads new skills without a manifest change.

The state-set-as-data limit (O-6) bounds what the inventory can know. It does not block the
feature, and Phase 03 decides it as a lasting limit.

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 1 correction (claim 3's evidence restated after verifier run 1: the one search hit is a trailing comment at `component_model.py:388`).

| Item | Result | Evidence | Verified |
|---|---|---|---|
| Extensions in the Extensions table | pass | [Extensions](./phase.md#extensions): none, because `.speccen/extensions/code-analysis/` does not exist | n/a — bundle-internal |
| Architecture overview with position in the system | pass | [Architecture Overview](./phase.md#code-analysis): tree of `skills/arch/`, position, the two hard-coded layers in `ontology_index.py:17-18`, the manifest at `plugin.json:28` | confirmed (run 1) — claims 4, 14 |
| Full behavioural analysis with all execution paths | pass | Behavioural Analysis: `main()` branches; what the scanner reads (spans popped at `scan_csharp.py:616-617`, only calls); EF reads limited to table mapping | confirmed (run 2) — claims 1, 2 (run 1), 3 (run 2) |
| Primary execution flow as an ASCII diagram matching real branches | pass | the `inspect_components.py main()` diagram: every exit 2 / exit 4 branch is in `main` / `write_layer` | not on list — low risk |
| Data model with types, properties, cardinalities | pass | Data Model: `components.json` keys, `source` = `"src"`, no timestamp; `schema.json` rule facts; the state table from the sample; counts 17/9/29/25/15 | confirmed (run 1) — claims 6, 7, 8, 9, 10 |
| `.claude/` and `.github/` scanned, all `.md` read | pass | `.claude/` is empty; `.github/SECURITY.md` read; workflows read; `ARCHITECTURE.md` read | n/a — bundle-internal |
| Project Conventions Confirmation table | pass | [Project Conventions Confirmation](./phase.md#conventions) | confirmed (run 1) — claim 15 (`node --check` globs, guardrails `REF` line) |
| Coding patterns and project practices identified | pass | Coding Patterns & Style; test conventions (unittest, 98 tests, fixtures, sample-current test) | confirmed (run 1) — claim 11 |
| Performance analysed with complexity estimates | pass | Performance Characteristics: linear passes; one inversion of `method_chains` | n/a — bundle-internal |
| Comparison with similar components | pass | Relationship to Similar Components: `code-review` reads no ontology | confirmed (run 1) — claim 12 |
| Known issues and code commentary quoted verbatim | pass | Known Issues: no TODO/FIXME/HACK; "What it cannot see" quoted | confirmed (run 1) — claim 12 |
| Executive Summary under `outcome` | pass | [Executive Summary](./phase.md#outcome) | n/a — bundle-internal |
| Evolution-gap determination made and visible | pass | this summary: not generated, with the reason | n/a — bundle-internal |
| Summary written, links back | pass | this file links `#outcome`, `#open-items` | n/a — bundle-internal |
| `index.md` lists every file this phase wrote | pass | [index](../index.md): phase-02 `phase.md`, `summary.md`; `decisions.md` | n/a — bundle-internal |
| No blocking open question | pass | O-3, O-4 and O-6 to O-9 are decisions for Phase 03; O-5 is for Phase 04; none blocks Phase 03. The fixture fact (claim 13) settles O-2 | confirmed (run 1) — claim 13 |
| Every DD has its reach; binding DDs listed for Phase 03 | pass | DD-6 local; [Binding decisions for Phase 03](./phase.md#binding-decisions-for-phase-03): none from this phase | n/a — bundle-internal |
| noticed-1 | The claim 3 and 12 commands fail in zsh without quoted globs | not relevant, because the counts were taken with quoted globs and the conclusions stand | verifier run 1 | — |
| noticed-2 | The fixture's enum default is `BookingStatus.Open` (:36), the sample's `BookingStatus.Pending` (:39) | not relevant, because the phase file cites each with its own file and line | `phase.md` Data Model, Cardinalities | — |
| noticed-3 | `component_model.py:388` is a trailing comment on a `continue`, not a comment-only line | corrected: the Behavioural Analysis now says "a trailing comment on a `continue` statement" | verifier run 2 | — |

Claims (run 1 → results; run 2 re-checked claim 3 only):
1. `scan()` pops the span and uses it only for `_calls` → confirmed (`scan_csharp.py:616-617`)
2. `mask` :60, `_members` :277, `_properties` :392, `_calls` :453, `_ef` :496 → confirmed
3. EF / event construct names in `skills/arch/**/*.py` → run 1 wrong (1 line, not 0) → run 2 confirmed (1 line, trailing comment at `component_model.py:388`)
4. `ontology_index.py:17-18` formats; two section functions → confirmed
5. `component_model.py:708` "## Needs attention" → confirmed
6. sample `components.json`: `source` "src", counts 17/9/29/25/15, no timestamp → confirmed
7. `BookingAccess.cs:38` status write → confirmed
8. `EventManager.cs:26`, `EventAccess.cs:33` → confirmed
9. `make_sample.py:101,103,125` → confirmed
10. `BookingContracts.cs:20,39`; `Entities.cs:12` → confirmed
11. 98 tests OK → confirmed
12. no ontology reference in code-review; no TODO/FIXME/HACK in skills/arch → confirmed
13. fixture: no status write; `BookingStatus` at :36 → confirmed
14. `plugin.json:28` → confirmed
15. guardrails `REF` line; `node --check` globs → confirmed
