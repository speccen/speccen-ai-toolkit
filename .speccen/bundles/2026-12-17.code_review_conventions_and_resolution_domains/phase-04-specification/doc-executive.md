---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: Code reviews will also check the team's conventions and whether a change does what its ticket asks
---

# code-review conventions and resolution domains — Business Outcome Brief (intent, seed)

## Capability To Be Delivered
- The speccen code review checks two more things: the team's coding conventions, and whether a change resolves its ticket.
- The review reads the ticket and the pull request text itself.

## Risk Delta (expected)
- Risk this is expected to close: a change merges that does not fix the reported issue, or fixes only one path of it.
- Risk this is expected to close: code drifts from the team's written rules without a recorded finding.
- Risk being accepted: rules that only the code shows give low-severity findings only.
- Risk being accepted: issue text is untrusted input; the review treats it as data.

## What It Will Unblock
- One review that covers security, reliability, tests, conventions and intent.
- A shorter review time, because the review agents of one step run at the same time.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
