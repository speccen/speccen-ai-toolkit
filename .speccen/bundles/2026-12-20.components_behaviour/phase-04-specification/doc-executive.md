---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: AI agents and people can see how each operation behaves and which business rules control it, without reading the code
---

# arch-ontology-components-behaviour — Business Outcome Brief (intent, seed)

## Capability To Be Delivered
- The system inventory shows how each operation behaves across components.
- For each operation, the inventory shows the business rules that control it, the conditions and the constraints in play.

## Risk Delta (expected)
- Risk this closes: a change breaks a business rule that nobody knew was in the call chain.
- Risk this closes: an agent or a reviewer guesses the behaviour of an operation from part of the code.
- Risk accepted: the skill reads C# text only. It does not see rules in other forms, for example resilience libraries or middleware. The skill lists these limits.

## What It Will Unblock
- The business capability layer, which is built from operations and the rules that drive them.
- Code reviews and data probes that check business rules from facts, not from memory.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
