---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: See what happens when a step fails, and who can start an operation
---


# Behaviour failure and permission rules — Business Process & Experience (seed)

The intent is in the [Phase 04 seed](../phase-04-specification/doc-business.md). The result agrees with it.

## Capability
- Each operation page shows what the operation does with a failure of each step.
- Each operation page shows who can use the operation.
- The list "Needs attention" names the places that a person must examine.

## Business Process (end to end)
- An architect runs the behaviour skill on a codebase.
- The toolkit finds the rules and writes a sentence and a formal text for each one.
- The architect opens the view and reads "Needs attention" first.
- The architect opens the code at the given line and decides.

## Where It Surfaces (UI/UX)
- The behaviour view: two new sections, two colours, two counts.
- The operation pages, the summary and the index.

## What Changes for the User
- Before: the ontology did not say what happens with a failure.
- After: a rule says that the operation returns, replaces or ignores the failure.
- After: an operation without authorization is in the list when an operation next to it has authorization.

## Not Included
- A listed item is not always a defect. Another part of the system can protect the operation.
- The attributes of web controllers give no rule.
- The toolkit reads only the last of several methods with one name in a class.
- There is no diagram of a rule yet.
