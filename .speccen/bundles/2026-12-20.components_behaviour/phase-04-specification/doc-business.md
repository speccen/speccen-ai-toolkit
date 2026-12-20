---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: One page per operation explains its steps, the business rules that trigger or stop each step, and the invariants in play
---

# arch-ontology-components-behaviour — Business Process & Experience (intent, seed)

## Capability
- A person or an AI agent can open one page per operation and read how the operation behaves.
- The page shows when a step happens, when the operation stops, which component it chooses, what it undoes on failure, and what values it passes on.

## Business Process (end to end, intended)
- A person runs the skill on a codebase that already has a components inventory.
- The skill reads the code as text. It does not build or run the code.
- The skill writes one page per operation and one summary.
- An agent reads the summary, then only the pages of the operations it works on.
- A person reads the rules and certifies the rules that are correct. A certified rule keeps its certified mark on the next run.

## Where It Will Surface (UI/UX)
- No new screen in a product. The output is files in the repository:
  - one Markdown page per operation, for agents;
  - one HTML page for people, at the full width of the window.
- Code reviews and data probes read the operation pages.

## What Will Change For The User
- Before: to know why an order is not sent to review, a person reads several classes.
- After: the operation page says "`OrderManager.Place` calls `ReviewAccess.Flag` only when `order.Total > 1000` is true", with the file and the line.

## Not Included
- The business capability layer. It comes in a later feature.
- Languages other than C#.
- Rules that only configuration or a database trigger controls.
