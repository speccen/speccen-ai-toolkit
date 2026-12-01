---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: Intent — a reviewer selects review areas, gets checked findings and a coverage statement, sets the assessment, and files issues only after a confirmation
---

# code-review-rigor — Business Process & Experience (intent, seed)

## Capability
- A reviewer selects the review areas at the start of each review.
- The review gives only findings that a second agent checked.
- The review states what it covered and what it did not cover.

## Business Process (end to end, intended)
1. The reviewer starts `/speccen:code-review` on a branch, a pull request or local changes.
2. The skill asks for the name, the scope, the review areas and the depth. It asks only for what the reviewer did not give.
3. The skill maps the changed code and the plan or specification that the change must follow.
4. One agent per review area looks for problems. A different agent checks each problem.
5. The skill writes the records and a report. A tool checks the records before the report is written.
6. The reviewer reads the report and sets the assessment.
7. The reviewer can create GitHub issues or one pull-request comment. Nothing goes to GitHub without the reviewer's confirmation.

## Where It Will Surface (UI/UX)
- The Claude Code or Copilot CLI terminal: the setup questions and the confirmations.
- The report file `review.md` in `.speccen/reviews/<id>/run-<time>/`.
- GitHub: issues and one pull-request comment, only after a confirmation.

## What Will Change For The User
- Before: one checklist pass, unchecked findings, and an assessment that the AI wrote.
- After: checked findings with a severity only when the harm is shown, open questions marked as "needs validation", and an assessment that the reviewer sets.
- Before: the reviewer could not see what the review skipped. After: the report lists each skipped area and the reason.

## Not Included
- Conventions, code quality, architecture, performance, contracts, dependencies, observability, CI/CD and documentation reviews. These come in a later stage.
- Inline pull-request comments.
- Running the project's code during a review.
