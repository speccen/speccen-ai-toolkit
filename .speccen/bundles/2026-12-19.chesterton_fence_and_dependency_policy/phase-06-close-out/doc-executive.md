---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: speccen now protects recorded decisions and lets the team approve dependencies in advance
---

# Chesterton fence and dependency policy — Business Outcome Brief (seed)

## Capability Delivered
- speccen records why a decision stands before any work goes against that decision.
- A team approves, in advance and in one file, which new dependencies the AI delegate may add.
- Intent ([Phase 04 seed](../phase-04-specification/doc-executive.md)) → delivered as planned.

## Risk Delta
- Risk closed: a recorded decision is removed by later work, and nobody states why it existed.
- Risk closed: a new, unapproved package enters the code during a delegated run.
- Risk accepted: the delegate reads the policy from text; no script checks a package against the policy.
- Risk accepted: 20 decisions wait for the Architect's review round; the delegate proposed each answer.

## What It Unblocks
- The software factory mode (issue #63) builds on these rules to run without a stop.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
