---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: See how an operation works, step by step
---


# Operation sequence diagrams — Business Process & Experience (seed)

The intent is in the [Phase 04 seed](../phase-04-specification/doc-business.md). The result agrees with it.

## Capability
- Each operation has a diagram of its steps.
- Each step has a link to the rules that apply to it.

## Business Process (end to end)
- An architect runs the behaviour skill on a codebase.
- The toolkit writes the page `view.html`.
- The architect opens the page and selects an operation.
- The architect reads the diagram from top to bottom, and opens a rule when it needs an explanation.

## Where It Surfaces (UI/UX)
- The behaviour view: one diagram in the card of each operation, with a legend.

## What Changes for the User
- Before: a list of calls and tables of rules.
- After: a picture that shows who does what, in which order, and under which condition.
- After: "no rule" at a check that no rule explains.

## Not Included
- An event that the code takes from a list is not in the diagram.
- A step can say that it is not certain. Then read the code at that line.
- The documented process is not next to the generated one.
