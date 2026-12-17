---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: Code reviews now also check the team's conventions and whether a change does what its ticket asks
---

# code-review conventions and resolution domains — Business Outcome Brief (seed)

Intent: [Phase 04 seed](../phase-04-specification/doc-executive.md).

## Capability Delivered
- The speccen code review checks two more things: the team's coding conventions, and whether a change resolves its ticket.
- The review reads the speccen plan, the pull request text and the linked issues. It gives one status per ticket item.
- Intended "all six domains" → Deviation 1 → delivered: all five domains. The count was a slip; the scope is the same.

## Risk Delta
- Risk closed: a change merges that does not fix the reported issue, or fixes only one path of it. In the fix eval the review found the one-path fix (high).
- Risk closed: code drifts from the team's written rules without a recorded finding. In the conventions eval the review found 3 of 3 rule breaks.
- Risk accepted: rules that only the code shows give low findings only.
- Risk accepted: issue and pull request text is untrusted input. The review treats it as data and only reads it.
- Risk open: 7 decisions that bind later reviews wait for the Architect (PENDING ADRs).

## What It Unblocks
- One review that covers security, reliability, tests, conventions and intent.
- A shorter review time: the review agents of one step run at the same time.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
