---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: The map sidebar lists every component's service; any method can be traced; a click on a component shows its consumers
---

# Service contract sidebar and consumer highlighting for the component ontology view — Business Process & Experience (seed)

Intent: [Phase 04 business seed](../phase-04-specification/doc-business.md). Delivered as intended; no deviation changes the process.

## Capability
- The architect sees the service of every component on the map, not only the Manager operations.
- The architect traces any method to the tables and external APIs that it reaches.
- The architect sees which components use a component.

## Business Process (end to end)
- The architect runs the component skill on a codebase. The skill writes the map.
- The architect opens the map in a browser.
- The architect reads the sidebar: each role, each component, each method.
- The architect types a name in the search box. The sidebar keeps the matching components and marks the matching methods.
- The architect clicks a method. The map marks what the method reaches. The panel shows the calls, tables and APIs.
- The architect clicks a component box. The map marks the components that call it and dims the rest.

## Where It Surfaces (UI/UX)
- The component map page (`view.html`): the sidebar, the trace marks, the marks after a box click.
- The data file (`components.json`): a trace for every method, for scripts.
- The Markdown pages do not change.

## What Changes for the User
- Before: the sidebar shows Manager operations, and other components only as a name with a method count.
- After: the sidebar shows every method of every component, in groups the user can close. There is no separate Operations list.
- Before: a click on a box shows its details.
- After: a click on a box also marks the components that call it.

## Not Included
- A click on a table or an API box does not mark its users.
- The map does not mark the components that a component calls.
- The map marks direct callers only, not callers further up.
