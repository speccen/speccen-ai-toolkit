---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: Architects will navigate the component map by what each component offers, and will see who depends on a component
---

# Service contract sidebar and consumer highlighting for the component ontology view — Business Outcome Brief (intent, seed)

## Capability To Be Delivered
- The component map lists the service of every component, not only the Manager operations.
- The architect can trace any method to the tables and external APIs that it reaches.
- A click on a component shows the components that use it.

## Risk Delta (expected)
- Risk this closes: a reader of the map does not see what Engines, Access and Utility components offer. A change to such a component looks safe when it is not.
- Risk this closes: the impact of a change to a component is not visible on the map.
- Risk accepted: the screen wiring has no automatic test. A manual browser check covers it.

## What It Will Unblock
- Impact analysis on the map: "who uses this Engine?" has a direct answer.
- The business capability layer can read a trace for every method from one file.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
