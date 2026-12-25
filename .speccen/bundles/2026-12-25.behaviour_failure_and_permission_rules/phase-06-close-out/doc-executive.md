---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: The toolkit shows which failures nobody handles and which operations have no authorization
---


# Behaviour failure and permission rules — Business Outcome Brief (seed)

The intent is in the [Phase 04 seed](../phase-04-specification/doc-executive.md).

## Capability Delivered
- The toolkit reads C# code and says what each operation does when a call fails.
- It says who can call an operation, when the code has an authorization attribute.
- It lists two facts for a person: a failure that nobody looks at, and an operation without authorization.

## Risk Delta
- Risk closed: a lost save was not visible in the ontology.
- Risk closed: code with one common writing style (`this.`) gave no behaviour rules and no message.
- Risk accepted: the toolkit reads code as text. It misses some forms. The skill lists these forms.

## What It Unblocks
- Sequence diagrams that also show the failure paths.
- A comparison of the rules in the code with the rules that the business wants.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
