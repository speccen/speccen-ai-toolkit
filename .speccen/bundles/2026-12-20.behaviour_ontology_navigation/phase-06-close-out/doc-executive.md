---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: People can read the behaviour ontology and move between its four layers
---

# behaviour-ontology-navigation — Business Outcome Brief (seed)

Intent: [Phase 04 executive seed](../phase-04-specification/doc-executive.md). Delivered as intended.

## Capability Delivered
- A person reads the behaviour of an operation and moves to the components, tables and state rules that drive it.
- The four views of the system ontology work as one connected whole. A test follows every link of the sample.

## Risk Delta
- Risk closed: people misread or skip the behaviour layer because it shows machine ids and has no links.
- Risk closed: state changes that trigger behaviour stay hidden.
- Risk accepted: the components and data-store views do not link back to the behaviour view.
- Risk accepted: the domain view links to behaviour only when the domain layer is written after the behaviour layer.

## What It Unblocks
- Reviews of business behaviour with people who do not read code.
- The business capability layer, which can link to every element by a stable anchor.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
