---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: An architect maps a .NET system's operations to the components, models, tables and services they use, and confirms the links
---

# code layer of the system ontology — Business Process & Experience (seed)

Intent: [Phase 04 seed](../phase-04-specification/doc-business.md). Intended: operations, components, tables and services. Changed: the Architect renamed the layer to *components* and added the models. Delivered: all of the intent, plus the models.

## Capability
- See, for each business operation, which components run it, which models it takes and returns, and which tables and external services it uses.
- See each model in detail: fields, rules (required, maximum length, ranges), defaults, and the table columns behind it.
- Use your own component taxonomy, or the default one (managers, engines, resource access).

## Business Process (end to end)
1. The architect runs `/speccen:arch-ontology-components` on a .NET solution.
2. speccen reads the source and writes the map. It does not build or run the system.
3. The agent proposes roles for components that no rule matches. The architect keeps or changes them.
4. The architect confirms links in `certified.json`. A new run keeps the confirmations.
5. Agents and people read the map in later work: analysis, impact questions, the business layer.

## Where It Surfaces (UI/UX)
- `view.html` per codebase: columns by role, then tables and services. Click an operation to follow it. Click a model to see its fields.
- Markdown pages per component and per model, for agents.
- The ontology index lists data stores and codebases.

## What Changes for the User
- Before: the ontology showed tables only.
- After: it also shows operations, the models they exchange, and the tables and services they reach, with how sure each link is.

## Not Included
- The business capability layer (a later feature).
- Other languages and data-access libraries.
- Mappings written by hand, Mapster, source-generated mappers, Fluent column names.
