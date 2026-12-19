---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: speccen records the state rules of a .NET system — how its data may change — so agents and people can answer questions about them
---

# Components domain — Business Outcome Brief (intent, seed)

## Capability To Be Delivered
- speccen records the state rules of a .NET system: which states a record can have, how it moves between them, and what the system does on every save or read.
- Each rule shows where it comes from: read from the code, inferred, or confirmed by the architect.
- AI agents and speccen skills use the rules. People see them on one page.

## Risk Delta (expected)
- Risk this closes: hidden rules. Examples are a filter that hides rows on every read, or a save that changes data on its own. Nobody sees these rules until they cause a problem.
- Risk accepted: the skill reads source text without a compiler. Some rules can be missing.
- Risk accepted: when a database table holds the list of states, the skill marks the list as incomplete. The skill does not read table data.

## What It Will Unblock
- The next rule layer: the rules that control how components work together.
- The business capability layer, built on recorded rules.
- Faster answers to "why do I not see this data?" questions.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
