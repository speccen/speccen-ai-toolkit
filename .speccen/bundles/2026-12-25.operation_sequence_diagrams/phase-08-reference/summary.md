---
type: Summary
phase: "08 — Reference"
status: COMPLETE
phase_file: ./phase.md
description: Technical reference with four diagrams, the decisions with their status, and the known limits
---

<a id="phase-top"></a>
# Operation sequence diagrams — Phase 08 Summary — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Reference:** [reference.html](./reference.html) — full, authoritative (reduced view: [reference.md](./reference.md))

**Covers:** context, parts, one step, the argument, how to read a diagram, configuration values, interfaces, decisions, deviations, tests, reviews and known limits.

## Delegate gate check

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/reference/` | n/a — self-check |
| 2 | Self-contained, STE, layered from L1 to L4 | pass | no external address, no script | n/a — self-check |
| 3 | Delta-highlighting and an argument diagram | pass | the accent colour shows what changed; section 5 | n/a — self-check |
| 4 | Every diagram renders | pass | looked at in a browser, light and dark | screenshots |
| 5 | The why, with rejected alternatives; no decision shown as settled | pass | section "Decisions, and why" | n/a — self-check |
| 6 | Service contracts | pass | the page says that there is none | n/a — self-check |
| 7 | `reference.md` is made from the HTML | pass | by script | n/a — self-check |
| 8 | Feature folder, node and timeline | pass | [node](../../../features/2026-12-25.operation_sequence_diagrams/node.md) | n/a — bundle-internal |
