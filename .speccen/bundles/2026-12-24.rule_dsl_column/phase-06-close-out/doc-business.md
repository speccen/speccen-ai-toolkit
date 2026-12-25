---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: Read a business rule as a sentence and as a formal text, next to each other
---

# Rule DSL column — Business Process & Experience (seed)

The intent is in the [Phase 04 seed](../phase-04-specification/doc-business.md). The result agrees with it, with one limit: see "Not Included".

## Capability
- A reader sees each business rule in two columns: a plain sentence and a short formal text.
- The formal text has conditions in CEL, an open standard.
- A script can check each formal text.

## Business Process (end to end)
- An architect runs the domain skill or the behaviour skill on a codebase.
- The toolkit finds the rules and writes both texts.
- The architect opens the view and reads the two columns.
- When a rule has no formal text, the view gives the reason.
- An agent reads the same two texts on the pages.

## Where It Surfaces (UI/UX)
- The domain view and the behaviour view of the system ontology.
- The entity pages, the operation pages and the summaries.
- The example pages in the toolkit show the result: 38 of 40 rules have a formal text.

## What Changes for the User
- Before: one sentence, and a condition as the programmer wrote it.
- After: the sentence, and a formal text with one meaning.
- After: a clear reason when the toolkit is not sure.

## Not Included
- The toolkit does not find the five new kinds of rule yet. It only has a format for them.
- The toolkit does not hold rules that a person wants. It holds only rules that the code has.
- There is no diagram of a rule yet.
- The formal text comes from reading the code as text. It can be wrong. Compare it with the code before an important decision.
