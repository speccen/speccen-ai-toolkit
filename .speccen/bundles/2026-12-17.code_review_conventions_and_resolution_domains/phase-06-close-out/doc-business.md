---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: A reviewer gets a per-item ticket table — resolved, partly, not, or unknown — and convention findings that quote the rule
---

# code-review conventions and resolution domains — Business Process & Experience (seed)

Intent: [Phase 04 seed](../phase-04-specification/doc-business.md).

## Capability
- A reviewer can see, for each item of a ticket, whether the change resolves it.
- A reviewer can see where a change breaks a team rule, with the rule quoted. A rule found only in the code is cited with two example files.

## Business Process (end to end)
- The reviewer starts `/speccen:code-review` on a branch, a pull request, paths or a commit range.
- The reviewer selects the domains. `Standard` selects all five. `Pick` asks two questions: `Intent` and `Risk`.
- The review reads the intent: the speccen plan, the analysis, a named file, the pull request text and the linked issues. It only reads from GitHub.
- When an item does not state its kind (feature, fix or refactoring), the review asks once.
- The review agents of each step run at the same time. One agent reviews each ticket item.
- When two agents report the same cause, the review keeps one finding (Deviation 2).
- An independent agent checks each finding. A second agent checks each record.
- The reviewer reads the report and sets the assessment. The tool never sets it.

## Where It Surfaces (UI/UX)
- The terminal questions at the start of the review.
- `review.md`: a new `Resolution` section with one row per ticket item, and findings in the new Conventions domain.
- Optional GitHub issues and a pull request comment, only after the reviewer confirms.

## What Changes for the User
- Before: the review checked a change against a speccen plan only, and not against team rules.
- After: the review also uses the ticket text and gives one status per ticket item.
- After: a finding on a team rule quotes the rule. A rule found only in the code gives a low finding at most.
- After: the review takes less time when the host can run agents at the same time.

## Not Included
- The domains that are not available yet (for example Architecture and Performance).
- Running linters, builds or tests. The review stays static.
- Writing to GitHub without the reviewer's confirmation.
