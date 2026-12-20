---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: Intent — people can read the behaviour ontology and move between its four layers
---

# behaviour-ontology-navigation — Business Outcome Brief (intent, seed)

## Capability To Be Delivered
- A person can read the behaviour of an operation and move from it to the components, the tables and the state rules that drive it.
- The four views of the system ontology work as one connected whole.

## Risk Delta (expected)
- Risk to close: people misread the behaviour layer, or do not use it, because it shows machine ids and has no links.
- Risk to close: state changes that trigger behaviour stay hidden.
- Risk accepted: the components and data-store views do not link back to the behaviour view in this change.
- Risk accepted: the domain view links to behaviour only when the domain layer is written after the behaviour layer.

## What It Will Unblock
- Reviews of business behaviour with people who do not read code.
- The business capability layer, which needs the layers linked by stable anchors.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
