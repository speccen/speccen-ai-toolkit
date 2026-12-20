---
type: Summary
phase: "01 — Feature Analysis"
status: COMPLETE
phase_file: ./phase.md
description: Feature — the behaviour skill inventories gate/route/reject/sequence/derive rules on call chains, anchored on components, linked to domain; 3 binding decisions to Phase 03
---

# Phase 01 Summary — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** request analysed against the Architect's words in the domain bundle and the standing rule-model decisions; one discovery round (01/1–01/5) answered under delegation (autonomous).

**Outcome:** a feature — `arch-ontology-components-behaviour` inventories the five integration kinds along operations' call chains, in the shared rule model, anchored on the components layer and linked to the domain layer → [full detail](./phase.md#outcome)

**Open items carried forward:** → [detail](./phase.md#open-items)

| # | Item | Phase |
|---|---|---|
| O-1 | [O-1 \| Can the text scanner tie a call edge to the condition, guard or try block around it?] | 02 |
| O-2 | [O-2 \| Which sample codebase proves the skill?] | 02 |
| O-3 | [O-3 \| How are event handler chains found, and does the domain layer already name the handlers?] | 02 |
| O-4 | [O-4 \| What is the layout and the page unit of the behaviour layer?] | 03 |
| O-5 | [O-5 \| What is the id form of an integration rule?] | 03 / 04 |
| O-6 | [O-6 \| How far is a `derive` rule traced?] | 03 |
| O-7 | [O-7 \| What exactly does done mean?] | 04 |
| DD-1 | [DD-1 \| Every integration rule is anchored on its operations and call edges] — MATERIAL — unconfirmed, binding | review |
| DD-2 | [DD-2 \| An integration rule that reads a state links to the domain rule by id] — MATERIAL — unconfirmed, binding | review |
| DD-3 | [DD-3 \| Request validation at an operation's entry is `reject`; entity conditions stay `invariant`] — MATERIAL — unconfirmed, binding | review |

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 0 corrections

| Item | Result | Evidence | Verified |
|---|---|---|---|
| Extensions | pass | `.speccen/extensions/` does not exist; [Extensions](./phase.md#extensions) holds the single "No extensions" row | n/a — bundle-internal |
| Request restated in precise terms | pass | [Request Summary](./phase.md#feature-description) — five kinds table, component side, record format | n/a — bundle-internal |
| Domain context documented | pass | [Domain Context](./phase.md#feature-description) | n/a — bundle-internal |
| Scope explicit, including unclear | pass | [Scope](./phase.md#feature-description) — in, out, unclear → O-1…O-7 | n/a — bundle-internal |
| Terminology captured | pass | [Key Concepts & Terminology](./phase.md#feature-description) — 9 terms | n/a — bundle-internal |
| Kind recorded | pass | "**Kind:** feature." | n/a — bundle-internal |
| Facts, hypotheses, open items recorded with target phase | pass | [Hypotheses](./phase.md#hypotheses) H-1…H-8, [Open Questions](./phase.md#open-items) O-1…O-7, each with a phase | n/a — bundle-internal |
| No open question blocks Phase 02 | pass | "None of them blocks Phase 02." — the area (components layer, .NET / EF Core) is settled | n/a — bundle-internal |
| Architect's "yes" (interactive/guided) | n/a | autonomous mode — met by DD-1…DD-5 and their basis | n/a — bundle-internal |
| Open questions listed | pass | O-1…O-7 | n/a — bundle-internal |
| Required anchors | pass | `phase-top`, `extensions`, `feature-description`, `hypotheses`, `open-items`, `interview`, `outcome` in phase.md | n/a — bundle-internal |
| Summary links back | pass | this file links to `./phase.md#outcome` and `#open-items` | n/a — bundle-internal |
| index.md lists every file | pass | regenerated after this summary | n/a — bundle-internal |
| Delegate gate check written | pass | this section | n/a — bundle-internal |
| Reach (self-check 7) | pass | DD-1…DD-5 each have a reach; binding DD-1, DD-2, DD-3 listed under [Binding decisions for Phase 03](./phase.md#binding-decisions-for-phase-03) | n/a — bundle-internal |
| Quotes (self-check 1) | pass | "next is the arch-ontology-components-behaviour" = log.md 08:10; domain quotes match `bundles/2026-12-19.components_domain/log.md` 21:42 lines | n/a — bundle-internal |

No row cites code or repository evidence: no verifier run.
