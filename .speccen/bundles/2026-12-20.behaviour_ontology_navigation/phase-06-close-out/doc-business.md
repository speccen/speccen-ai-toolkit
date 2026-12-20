---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: A person reads an operation's behaviour in plain terms and follows it to the parts of the system it uses
---

# behaviour-ontology-navigation — Business Process & Experience (seed)

Intent: [Phase 04 business seed](../phase-04-specification/doc-business.md). Delivered as intended, with one change: a table links only when the database holds it.

## Capability
- Read how one business operation behaves: the business sentences first, then the state changes, then one line per rule.
- See which state each step changes, for example "sets the booking status to cancelled".
- Follow any name to the view that explains it: a component, a model, a table or a state rule.

## Business Process (end to end)
- Open the behaviour view of a codebase.
- Find the operation in the operation index, or with the browser's find.
- Read the card: business sentences, state changes, rules, entry checks, steps, rules in play.
- Select the call chain, a component or a model to open the components view at that element.
- Select a table to open the data-store view at that table.
- Select a state rule to open the domain view at that rule.
- From a domain rule, select an operation to go back to its behaviour.

## Where It Surfaces (UI/UX)
- `behaviour/<codebase>/view.html` and `domain/<codebase>/view.html`, static pages in a browser.
- The Markdown pages of both layers.

## What Changes for the User
- Before: one long paragraph per operation, machine ids as labels, no links out, no state changes.
- After: labels with a colour per kind and a legend, links to every related view, state changes on the steps, an operation index.

## Not Included
- A live search box: the static views stay without scripts.
- Links from the components and data-store views back to the behaviour view.
- Any change to the rules that the scanners find.
