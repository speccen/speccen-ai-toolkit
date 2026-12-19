---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: Intent — start a feature run from an issue, let it finish without questions, and review the result as one draft pull request
---

# Factory mode — Business Process & Experience (intent, seed)

## Capability
- A team can give speccen an issue and get back a complete, reviewed change, with no person present during the run.
- Every choice the run makes is written down, so the Architect can accept or change it later.

## Business Process (end to end, intended)
- A person or a bot starts the run with the issue link: `speccen:start --mode factory --brief <issue>`.
- The run checks its inputs. If an input is missing, it stops at once, writes nothing, and names the missing input.
- The run works on its own branch. It analyses, decides, plans, builds and tests the change.
- An independent review checks the change. A serious defect that the change caused goes back into the plan, and the run builds and reviews again, a limited number of times.
- The run writes the close-out documents and the reference.
- The run opens one draft pull request. The description lists the decisions, the open questions and the review results.
- Later, the Architect reviews the pull request and answers the open decisions in a normal session.

## Where It Will Surface (UI/UX)
- The start command, typed by a person or sent by a bot.
- A draft pull request on the code host.
- The bundle files in the repository.

## What Will Change For The User
- Before: a delegated run can stop and wait for an answer. Nobody answers in a factory.
- After: a run never waits. It finishes, or it ends with a clear reason, and in both cases a draft pull request is ready.
- Before: the review only reports problems. After: in a factory run, the review can start a fix.

## Not Included
- The bot itself, and how it sends the issue or forwards the pull request.
- Automatic store maintenance after merges (`sdd-reconcile` stays manual).
- A cost or time cap per run.
- Merge, deploy and issue filing: a run never does them.
