---
type: Summary
phase: "08 — Reference"
status: COMPLETE
phase_file: ./phase.md
description: Technical reference with six diagrams, the reasons, the eight reviews and the known limits; a reduced markdown form
---

# Phase 08 Summary — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Reference:** [reference.html](./reference.html) — full, authoritative (reduced view: [reference.md](./reference.md))

**Covers:** context, parts, components and one run (L1 to L4), two argument diagrams, the DSL with examples, the interfaces, seven decisions with their alternatives, five deviations, eight reviews, and the known limits.

**Open items carried forward:** the older defects O-1 to O-14, planned as a separate change → [pull request description](../pr-description.md)

## Delegate gate check

Self-check: done — 2 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/reference/` → [phase](./phase.md#extensions) | n/a — self-check |
| 2 | Scope was decided before the scan | pass | [DD-52](../decisions.md#dd-52) | n/a — bundle-internal |
| 3 | Self-contained, STE, sources from the whole bundle | pass | no external address and no script in [reference.html](./reference.html); no prose sentence over 25 words; it uses all phases | self-check by script |
| 4 | Layered by depth | pass | the page goes from "At a glance" over L1 to L4 to the argument, the DSL, the decisions and the limits | n/a — self-check |
| 5 | C4 descent L1 to L4 | pass | four diagrams; L4 is the real rule `gate:BookingManager.Book->BillingManager.Invoice#2425a422` | the rule and lines 34 and 47 were found in the examples |
| 6 | Delta-highlighting and an argument diagram | pass | the accent colour shows what changed; two argument diagrams | screenshots |
| 7 | Every diagram renders | pass | 6 SVG drawings parse as XML and were looked at in a browser, in light and dark; two corrections: a box in L4, and the example of F-7.2 | screenshots |
| 8 | The why is on the page | pass | 7 decisions with rejected alternatives and a verdict; the page says where a reason is its own reading | n/a — self-check |
| 9 | Decisions are shown with their status | pass | `DELEGATED` and `PENDING` at each one; the page says that no decision is settled | n/a — self-check |
| 10 | Service contracts and component APIs | pass | the page says that there is no service contract, and lists the functions | n/a — self-check |
| 11 | `reference.md` is a projection of the HTML | pass | made from the HTML; it says so at its top | n/a — self-check |
| 12 | Facts | pass | 9 of 9 example texts are in the example files; 23 of 23 and 15 of 17 rules by the checker; sizes 585, 1189 and 788; 6 wrong forms and 7 reviews as in the retrospective | self-check by script |
| 13 | Feature folder, node and timeline | pass | [node](../../../features/2026-12-24.rule_dsl_column/node.md): copies, the `reference` edge, the cross-links and the timeline row | n/a — bundle-internal |
| 14 | No code changed | pass | `git diff 072ed15 -- skills tests examples` is empty | n/a — self-check |

## Self-check — after the review round

The gate check above is of the end of the factory run. The page now shows the decided ADRs, the adopted decisions, eight reviews, 54 tests and 257 mutants. The code is that of 0d55847. No diagram changed.
