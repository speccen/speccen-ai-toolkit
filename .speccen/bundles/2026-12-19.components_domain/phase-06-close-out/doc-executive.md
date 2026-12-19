---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: speccen records the state rules of a .NET system, so agents and people can answer questions about how its data changes
---

# Components domain — Business Outcome Brief (seed)

## Capability Delivered
- speccen records the state rules of a .NET system: the states a record can have, how it moves between them, and what the system does on every save or read.
- Each rule shows its source: read from the code, inferred, or confirmed by the architect.
- Intent (Phase 04 seed): delivered as planned.

## Risk Delta
- Risk closed: hidden rules. A filter that hides rows or a save that changes data on its own is now visible on one page.
- Risk accepted: the skill reads source text without a compiler. Some rules can be missing. The skill page lists which kinds.
- Risk accepted: when a database table holds the list of states, the skill marks the list as incomplete. The skill does not read table data.

## What It Unblocks
- The next rule layer: the rules that control how components work together.
- The business capability layer, built on recorded rules.
- Faster answers to "why do I not see this data?" questions, through the data probe.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
