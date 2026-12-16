---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: The map sidebar lists every component's service; any method can be traced; a click on a component shows its consumers
---

# Service contract sidebar and consumer highlighting for the component ontology view — Business Process & Experience (intent, seed)

## Capability
- The sidebar lists the service methods of every component, grouped by role.
- The architect can trace any method, not only a Manager operation.
- A click on a component box shows the components that call it.

## Business Process (end to end, intended)
- The architect runs the component skill on a codebase. The skill writes the map.
- The architect opens the map in a browser.
- The architect reads the sidebar: each role, each component, and each method of the component.
- The architect types a method name in the search box. The sidebar keeps the components that match and marks the method.
- The architect clicks a method. The map marks the methods, components, tables and APIs that the method reaches.
- The architect clicks a component box. The map marks the components that call that component, and dims the rest.

## Where It Will Surface (UI/UX)
- The component map page (`view.html`): the sidebar, the trace, and the marks on a box click.
- The data file (`components.json`): a trace for every method, for scripts.
- No other surface changes. The Markdown pages stay the same.

## What Will Change For The User
- Before: the sidebar shows only Manager operations. Other components show only a method count.
- After: the sidebar shows every method of every component. The sidebar has no separate Operations list.
- Before: a click on a component box shows its details only.
- After: a click on a component box also marks the components that call it.

## Not Included
- A click on a table or an external API box does not mark its users.
- The map does not mark the components that a component calls (only its callers).
- The map does not mark callers further up the chain (only direct callers).
- The Markdown pages do not get a trace for every method.
