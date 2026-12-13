---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: An architect maps a .NET system's operations to the data and services they use, and confirms the links
---

# code layer of the system ontology — Business Process & Experience (intent, seed)

## Capability
- See, for each business operation, which components run it and which tables and external services it uses.
- Use your own component taxonomy, or the default one (managers, engines, resource access).

## Business Process (end to end, intended)
1. The architect runs `/speccen:arch-ontology-code` on a .NET solution.
2. speccen reads the source, classifies the components and writes the map.
3. The agent proposes roles for components that no rule matches. The architect can keep or change them.
4. The architect confirms links in `certified.json`. A new run keeps the confirmations.

## Where It Will Surface (UI/UX)
- A browsable page, `view.html`, per codebase: columns by role, click an operation to follow it to its tables and services.
- Markdown pages per component, for agents.
- The ontology index lists data stores and codebases.

## What Will Change For The User
- Before: the ontology showed tables only.
- After: it also shows which operations use which tables and services, and how sure each link is.

## Not Included
- The business capability layer (a later feature).
- Other languages and data-access libraries.
- Running or building the system.
