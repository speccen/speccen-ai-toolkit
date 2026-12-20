---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: One page per operation now explains how it behaves, which business rules control each step, and which rules and constraints are in play
---

# arch-ontology-components-behaviour — Business Process & Experience (seed)

Intent: [Phase 04 business seed](../phase-04-specification/doc-business.md). Delivered as intended. One refinement: a validation attribute counts as a business rule only on a request that an operation receives (Deviation 4).

## Capability
- A person or an AI agent opens one page per operation and reads how the operation behaves.
- The page shows when a step happens, when the operation stops, which component a condition chooses, what the operation undoes when a step fails, which values it passes on, and which state rules and database constraints are in play.

## Business Process (end to end)
- A person runs the skill on a codebase that has a components inventory. A domain inventory is optional; with it, the pages link to the state rules.
- The skill reads the code as text. It does not build or run the code.
- The skill writes one summary, one page per operation and one HTML page.
- An agent reads the summary, then only the pages of the operations it works on.
- The agent can write one plain sentence per rule. A person certifies the correct rules; a certified rule keeps its mark on the next run.

## Where It Surfaces (UI/UX)
- No product screen. The output is files in the repository:
  - Markdown pages for agents;
  - one HTML page for people, one card per operation, at the full width of the window.
- Code reviews and data probes read the operation pages.

## What Changes for the User
- Before: to know why a booking gets no invoice, a person reads several classes.
- After: the `BookingManager.Book` page says "`BookingManager.Book` calls `BillingManager.Invoice` only when `price > 0` is true", with the file and the line, and the agent's sentence "A free booking gets no invoice."

## Not Included
- The business capability layer. It comes in a later feature.
- Languages other than C#.
- Rules in resilience libraries, middleware or configuration.
