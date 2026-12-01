---
type: Phase
phase: "08 — Reference"
status: COMPLETE
description: Reference pass working notes — scope, depth descent, diagram verification
---

<a id="phase-top"></a>
# code-review-rigor — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions applied

| Extension | Why | Where it applies | Outcome |
|---|---|---|---|
| — | — | — | No extensions for this phase (`.speccen/extensions/reference/` does not exist) |

## Working notes

- Step 1: the Architect's request is logged verbatim in [log.md](../log.md).
- Step 2: scope agreed (08/1, logged verbatim): `skills/code/code-review` engine + the 4 domain packages + `tests/code-review` (fixture tool, evals); the cleanup fixes get one short section. Content: C4 descent + one runtime run; data model (records, V-rules); the why (decisions, alternatives, deviations); testing, evals, limitations. Source: the committed code + the whole bundle + the durable store.

- Steps 3–7: run as one `speccen-worker` unit (balanced → sonnet, project config). Outputs checked in the main session: both files exist with the metadata block / frontmatter; 6 inline SVGs parse as XML, none holds inline HTML in `<text>`; the only external asset is Google Fonts; no Mermaid.
- Depth descent: L1 context → L2 containers → L3 components → component APIs (no service contract — a skill and a standard-library CLI, stated on the page) → L4 one review run → domains → data model → why → testing → cleanup → limits → sources.
- Diagrams: L1, L2, L3, L4 sequence, record-file links with V-rules, argument diagram (class-row mutant re-routing → T-19/T-20 waiver). Rendered in headless Edge by the worker (dark and light) and again in the main session (top of page): all draw.
- Code vs bundle, re-checked in the main session:
  - [DD-4 | Domain presets] lists "Everything that applies"; Phase 04 does not carry it and `SKILL.md` Step 1 offers Standard, Security-focused, Pick. No deviation records this — noted on the page next to DD-4.
  - [DD-12 | Test runner] names `-t .`; the Test Plan and `.github/workflows/code-review.yml` run without it. No deviation records this — noted on the page next to DD-12.
  - The V-rule numbers V-7 – V-9, V-16 – V-19, V-28, V-29 are unassigned in both `RECORDS.md` and the code (22 rules) — no disagreement; the page says so.

- Step 8: approved by the Architect ("approve", logged verbatim).
- Step 10: `reference.html` and `reference.md` copied into `features/2026-12-01.code_review_rigor/`, bundle links rewritten to `../../bundles/2026-12-01.code_review_rigor/…`; node `reference` edge and Reference row set; reference ↔ specification cross-linked (the store copy of the specification also had its bundle links rewritten — Phase 06 copied them unchanged); `timeline.md` Reference cell set.

<a id="open-items"></a>
## Open items

None.

<a id="outcome"></a>
## Outcome

Reference pass complete; approved by the Architect and copied into the durable store.
