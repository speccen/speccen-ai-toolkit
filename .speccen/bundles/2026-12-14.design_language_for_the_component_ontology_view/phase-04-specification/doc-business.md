---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: Architects will see component roles as colours, tables as cylinders, and a legend that explains both
---

# Design language for the component ontology view — Business Process & Experience (intent, seed)

## Capability
- A reader sees the role of a component from its colour. Today the reader must find the column title.
- A reader sees stored data as cylinders, apart from the components.
- A reader decodes the colours with a legend on the page.

## Business Process (end to end, intended)
- The architect keeps the role colours in the taxonomy file. The default file holds the legend colours.
- The architect runs the component skill on a codebase.
- The skill checks each colour. A colour in the wrong form stops the run with a clear message.
- The skill writes the map. The architect opens the map in a browser.
- The architect reads the roles by colour. The architect uses the legend and the minimap to find a part of the map.

## Where It Will Surface (UI/UX)
- The component map page (`view.html`): coloured boxes, cylinder tables, a Roles legend in the sidebar, a coloured minimap.
- The taxonomy file: an optional colour per role.
- No other surface changes.

## What Will Change For The User
- Before: every component box is white or dark grey. Only the column title shows the role.
- After: every box has the colour of its role, and the text stays readable on that colour.
- Before: controllers show as Client.
- After: controllers show as Client API. Two new roles exist: Client API and Generic.

## Not Included
- The data-store map keeps its own schema colours.
- No separate colours for the dark theme. The same colour shows in both themes.
- No rule finds Generic components automatically. The architect or the agent assigns them.
