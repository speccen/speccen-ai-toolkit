---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: Outcome — a reviewer selects review areas, gets findings that a second agent checked, sees what the review covered, sets the assessment, and files issues only after a confirmation
---

# code-review-rigor — Business Process & Experience (seed)

Intent: [Phase 04 business seed](../phase-04-specification/doc-business.md). The delivered process matches the intent. No step changed.

## Capability
- A reviewer selects the review areas at the start of each review: security, plan conformance, testing and reliability.
- The review gives only findings that a second agent checked.
- The review states what it covered and what it did not cover.

## Business Process (end to end)
1. The reviewer starts `/speccen:code-review` on a branch, a pull request or local changes.
2. The skill asks for the name, the scope, the review areas and the depth. The skill asks only for what the reviewer did not give.
3. The skill maps the changed code and the plan or specification that the change must follow.
4. One agent per review area looks for problems. A different agent checks each problem. A third agent checks each record.
5. The skill writes the records. A tool checks the records. Then the tool writes the report.
6. The reviewer reads the report and sets the assessment.
7. The reviewer can create GitHub issues or one pull-request comment. Nothing goes to GitHub without the reviewer's confirmation.

## Where It Surfaces (UI/UX)
- The Claude Code or Copilot CLI terminal: the setup questions and the confirmations.
- The report file `review.md` in `.speccen/reviews/<id>/run-<time>/`.
- GitHub: issues and one pull-request comment, only after a confirmation.

## What Changes for the User
- Before: one checklist pass, unchecked findings, and an assessment that the AI wrote.
- After: checked findings. A finding has a severity only when the harm is shown. Open questions show as "needs validation". The reviewer sets the assessment.
- Before: the reviewer could not see what the review skipped. After: the report lists each skipped part and the reason.
- Measured on four test repositories: each review found all 3 planted problems and reported no false problem.

## Not Included
- Conventions, code quality, architecture, performance, contracts, dependencies, observability, CI/CD and documentation reviews. These come in a later stage.
- Inline pull-request comments.
- Running the project's code during a review.
