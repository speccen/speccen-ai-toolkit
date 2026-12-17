---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: Small changes can go through speccen without new tests; tests stay the default
---

# add a fourth test level tests none — Business Outcome Brief (intent, seed)

## Capability To Be Delivered
- A team can run a very small change through speccen and write no new tests.
- The team must give the reason. Tests stay the default for all other work.

## Risk Delta (expected)
- Risk this is expected to close: teams skip speccen for small work because the test rules cost too much.
- Risk being accepted: a small change at level `none` gets no new tests. The existing test suite still runs. A review finds a change that is larger than its reason.
- Risk kept low: only the Architect can choose level `none`. A refactoring cannot use it.

## What It Will Unblock
- speccen becomes usable for every size of change, so the record of decisions stays complete.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
