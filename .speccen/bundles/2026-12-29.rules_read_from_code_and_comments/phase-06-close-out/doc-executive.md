---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: The rules of an old system in plain English, with a proof for each rule
---

# Rules read from code and comments — Business Outcome Brief (seed)

Intent: [the Phase 04 seed](../phase-04-specification/doc-executive.md). The capability is delivered as intended.

## Capability Delivered
- The toolkit writes the business rules of an old system in plain English, each with a proof in the code.
- The toolkit lists the places where the code does something else than its comments promise.

## Risk Delta
- Risk closed in part: a team replaces an old system and forgets a rule that nobody wrote down. Only the subjects that were read are covered.
- Risk closed in part: a text about the system is wrong after the next change. The script finds a proof that is gone, but not each change.
- Risk accepted: an agent can understand code wrongly. Each rule has a proof, so a person can check it.
- Not known: the quality of the reading on a real system. Only an invented application was used.

## What It Unblocks
- A list of probable bugs that a team can decide about.
- A system map and a dictionary of the data, which use the same proof.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
