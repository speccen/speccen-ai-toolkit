---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: speccen now maps which code runs each business operation, which data it exchanges and which tables and services it uses
---

# code layer of the system ontology — Business Outcome Brief (seed)

Intent: [Phase 04 seed](../phase-04-specification/doc-executive.md). Delivered as intended, plus the models exchanged between components (the Architect's addition).

## Capability Delivered
- speccen maps a .NET system: its business operations, the components that run them, the data models they exchange, and the tables and external services they use.
- Each link shows its source: read from the code, inferred, or confirmed by the architect.

## Risk Delta
- Risk closed: nobody could see which code, models and data a business operation touches.
- Risk accepted: the map reads source text without a compiler. Some links can be missing or only inferred; the map says which.

## What It Unblocks
- The business capability layer, built on facts instead of name guesses.
- Impact questions such as "which operations use this table?" or "which operations exchange this model?".

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
