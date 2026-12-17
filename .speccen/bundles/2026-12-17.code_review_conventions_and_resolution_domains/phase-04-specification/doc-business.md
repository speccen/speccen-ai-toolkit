---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: A reviewer gets a per-ticket table — resolved, partly, not, or unknown — and convention findings that quote the rule
---

# code-review conventions and resolution domains — Business Process & Experience (intent, seed)

## Capability
- A reviewer can see, for each item of a ticket, if the change resolves the item.
- A reviewer can see where a change breaks a written team rule, with the rule quoted.

## Business Process (end to end, intended)
- The reviewer starts `/speccen:code-review` on a branch or a pull request.
- The reviewer selects the domains. The Standard choice selects all six.
- The review reads the speccen plan, the pull request text and the linked issues.
- If an item has no kind (feature, fix or refactoring), the review asks once.
- The review agents of each step run at the same time.
- An independent agent checks each finding.
- The reviewer reads the report and sets the assessment. The tool never sets the assessment.

## Where It Will Surface (UI/UX)
- The terminal questions at the start of the review.
- `review.md`: a new Resolution table, and findings in the new Conventions domain.
- Optional GitHub issues and a pull request comment, only after the reviewer confirms.

## What Will Change For The User
- Before: the review checked a change against a speccen plan only, and not against team rules.
- After: the review also uses the ticket text and gives one status per ticket item.
- After: the review takes less time when the host can run agents at the same time.

## Not Included
- The other domains that are not available yet (for example Architecture and Performance).
- Running linters, builds or tests. The review stays static.
