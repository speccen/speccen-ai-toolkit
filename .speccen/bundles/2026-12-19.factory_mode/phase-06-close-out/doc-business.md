---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: A team can start a full speccen run from an issue with no person present and review the result as one draft pull request
---

# Factory mode — Business Process & Experience (seed)

Intent: [Phase 04 business seed](../phase-04-specification/doc-business.md). Delivered as intended; no change to the process.

## Capability
- A person or a bot can start a full speccen run from an issue. The run does not wait for anybody.
- Every choice the run makes is recorded. The Architect accepts or changes each choice later.

## Business Process (end to end)
- Start: `speccen:start --mode factory --brief <issue>`.
- Check: if an input is missing, the run stops at once, writes nothing, and names the input.
- Work: the run analyses, decides, plans, builds and tests the change on its own branch.
- Review: an independent review checks the change. A serious defect that the change caused goes back into the plan, a limited number of times.
- Close: the run writes the close-out documents and the reference.
- Hand-over: the run opens one draft pull request. The description lists the decisions, the open questions and the review results.
- Later: the Architect reviews the pull request and answers the open decisions in a normal session.

## Where It Surfaces (UI/UX)
- The start command, typed by a person or sent by a bot.
- A draft pull request on the code host.
- The bundle files in the repository.

## What Changes for the User
- Before: a delegated run can stop and wait. After: a factory run never waits; it finishes, or it ends with a clear reason.
- Before: the review only reports. After: in a factory run, the review can start a fix.

## Not Included
- The bot itself; automatic store maintenance (`sdd-reconcile` stays manual); a cost or time cap per run; merge, deploy and issue filing.
- This change delivers the skill text. No factory run has been executed yet: the first real run is the first test of the text in use.
