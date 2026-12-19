---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: speccen protects recorded decisions and lets the team approve dependencies in advance
---

# Chesterton fence and dependency policy — Business Outcome Brief (intent, seed)

## Capability To Be Delivered
- speccen records why a decision stands before any work goes against that decision.
- A team approves, in advance and in one file, which new dependencies the AI delegate may add.

## Risk Delta (expected)
- Risk this is expected to close: a recorded decision is removed by later work, and nobody states why it existed.
- Risk this is expected to close: a new, unapproved package enters the code during a delegated run.
- Risk being accepted: the delegate reads the policy from text; no script checks a package against the policy.
- Risk kept low: as generated, the policy allows no new dependency, so nothing changes until the team sets rules.

## What It Will Unblock
- The software factory mode (issue #63) builds on these rules to run without a stop.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
