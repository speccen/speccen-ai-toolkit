---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: Architects navigate the component map by what each component offers and see who depends on a component
---

# Service contract sidebar and consumer highlighting for the component ontology view — Business Outcome Brief (seed)

Intent: [Phase 04 executive seed](../phase-04-specification/doc-executive.md). Delivered as intended.

## Capability Delivered
- The component map lists the service of every component and traces any of its methods.
- A click on a component shows the components that depend on it.

## Risk Delta
- Risk closed: a change to an Engine, an Access or a Utility component looked isolated on the map. Its consumers are now visible.
- Risk accepted: the screen wiring has no automatic test. A headless browser check covered it once.
- Risk accepted: three decisions on the click behaviour and the sidebar layout wait for the Architect's review.

## What It Unblocks
- Impact analysis on the map: "who uses this component?" has a direct answer.
- The business capability layer can read a trace for every method from one file.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
