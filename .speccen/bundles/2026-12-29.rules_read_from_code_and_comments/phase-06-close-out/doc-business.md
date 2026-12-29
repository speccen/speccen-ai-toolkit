---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: A reader finds a business rule with normal words and opens the code that proves it
---

# Rules read from code and comments — Business Process & Experience (seed)

Intent: [the Phase 04 seed](../phase-04-specification/doc-business.md). The result is as intended, with the limits below.

## Capability
- A reader finds a business rule with normal words.
- A reader opens the line of code that proves the rule.
- A team sees where code and comments disagree, with one conclusion for each place.

## Business Process (end to end)
- An architect chooses a subject, for example the lock of a document.
- An agent reads the code and the comments, and writes the rules and the differences.
- A script finds each proof and makes the pages. It writes nothing when a proof is gone.
- The architect decides which differences are bugs.
- The agent creates an issue only after a clear go for a list that the architect saw.

## Where It Surfaces (UI/UX)
- A page for the rules of each codebase, with the differences first.
- The search of the start page.
- A list of all differences on the start page, with a filter. Probable bugs come first.

## What Changes for the User
- Before: one rule for each place in the code, found by its technical name.
- After: one sentence for each rule, found by normal words.

## Not Included
- The toolkit does not run the application, and does not repair the code or the comments.
- The script checks that the text of a proof is there. It does not check that the agent understood the code.
- A proof can stay found after the code changed, for example when a limit of 10 becomes 100.
