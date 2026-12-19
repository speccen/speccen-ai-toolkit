---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: speccen now lists how a system's data may change state — including rules that never show from outside — for agents, reviews and data questions
---

# Components domain — Business Process & Experience (seed)

## Capability
- speccen lists the state rules of a .NET system, for example: "An order goes from Draft to Submitted. The system refuses the change when the order is not a draft."
- The list includes rules that do not show from outside: values set on every save, soft deletes, and filters that hide rows.
- Intent (Phase 04 seed): delivered as planned.

## Business Process (end to end)
1. A person maps the components of a codebase with `arch-ontology-components`.
2. The person runs `arch-ontology-components-domain` on the same codebase.
3. The skill reads the code and the database structure and writes the rules.
4. The agent proposes a plain sentence for each rule. The person confirms the rules that are right.
5. Code review, analysis phases and the data probe read the rules.

## Where It Surfaces (UI/UX)
- No user interface. The output is files in the repository: a summary, one page per record type, and one page for people with a state diagram per record type.
- Code review reads the pages for the record types that a change touches.
- The data probe reads them for the tables in a question.

## What Changes for the User
- Before: a person reads many files to find how an order can change, or why rows do not appear.
- After: the person or the agent opens one page per record type. The page shows each rule and the file and line that enforce it.

## Not Included
- The rules that control which component calls which. These come in the next feature, `arch-ontology-components-behaviour`.
- Database triggers.
- Values that the system takes from more than one call away.
- The contents of lookup tables. The page names the table but does not read it.
