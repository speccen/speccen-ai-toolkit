---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: Intent — speccen runs a full feature flow unattended in a software factory and hands the Architect one draft pull request to review
---

# Factory mode — Business Outcome Brief (intent, seed)

## Capability To Be Delivered
- A person or a bot starts one command with an issue. speccen then runs the full flow, from analysis to reference, with nobody at the keyboard.
- The run fixes its own serious review findings before it closes. It ends with one draft pull request that the Architect reviews.

## Risk Delta (expected)
- Risk this is expected to close: a factory run that stops and waits for an answer that nobody gives.
- Risk this is expected to close: code with a serious, self-made defect that reaches review without a fix attempt.
- Risk being accepted: the Architect sees the decisions only after the run. The decisions stay open until the Architect adopts or overrides each one.
- Risk being accepted: this version has no cost or time cap per run. The repair budgets limit the loops; the host or the bot must limit the time.

## What It Will Unblock
- Bot-driven feature work, for example from Orca ADE, on the same gated, recorded process.
- Review by pull request, so the Architect reviews many runs in one familiar place.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
