---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: An inventory of how a system's data may change state, for agents, reviews and data questions
---

# Components domain — Business Process & Experience (intent, seed)

## Capability
- speccen lists the state rules of a system, for example "An order goes from Draft to Submitted. The system refuses the change when the order is not a draft."
- The list includes rules that do not show from outside: automatic values on save, soft deletes, and filters that hide rows.

## Business Process (end to end, intended)
1. A person maps the components of a codebase with `arch-ontology-components`.
2. The person runs `arch-ontology-components-domain` on the same codebase.
3. The skill reads the code and the database structure and writes the rules.
4. The agent proposes a plain sentence for each rule. The person can confirm rules.
5. Reviews, analyses and data questions read the rules.

## Where It Will Surface (UI/UX)
- No user interface. The output is files in the repository: a summary, one page per record type, and one page for people with a state diagram per record type.
- Code review and the data probe skill read the pages.

## What Will Change For The User
- Before: a person reads many files to find how an order can change, or why rows do not appear.
- After: the person or the agent opens one page per record type.

## Not Included
- The rules that control which component calls which. These come in the next feature.
- Database triggers.
- Values that the system takes from more than one call away.
