---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: Architects see component roles as colours, tables as blue rectangles and a legend that explains both
---

# Design language for the component ontology view — Business Process & Experience (seed)

## Capability
- A reader sees the role of a component from its colour. Before, the reader had to find the column title. (Intent: [Phase 04 seed](../phase-04-specification/doc-business.md): tables as cylinders → the Architect's review → delivered as blue rectangles.)
- A reader sees stored data as blue rectangles.
- A legend on the page explains the colours.

## Business Process (end to end)
- The architect keeps the role colours in the taxonomy file. The default file holds the legend colours.
- The architect runs the component skill on a codebase.
- The skill checks each colour. A colour in the wrong form stops the run with a clear message and exit code 2.
- The skill writes the map. The architect opens `view.html` in a browser.
- The architect reads the roles by colour, and uses the legend and the minimap to find a part of the map.

## Where It Surfaces (UI/UX)
- The component map page (`view.html`): coloured boxes, blue table boxes, a Roles legend in the sidebar and a coloured minimap.
- The taxonomy file: an optional `style` with a `fill` colour per role.

## What Changes for the User
- Before: every component box was neutral. After: every box has the colour of its role, and the text stays readable.
- Before: controllers showed as Client. After: controllers show as ClientApi.
- A new role, Generic, is available. The architect or the agent assigns it.

## Not Included
- The data-store map keeps its own schema colours.
- The same colour shows in the light and the dark theme.
- No rule finds Generic components automatically.
