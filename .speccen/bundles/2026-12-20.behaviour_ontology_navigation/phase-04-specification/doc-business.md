---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: Intent — read an operation's behaviour in plain terms and follow it to the parts of the system it uses
---

# behaviour-ontology-navigation — Business Process & Experience (intent, seed)

## Capability
- Read how one business operation behaves, in short sentences, with the business rules first.
- See which state each step changes, for example "sets the booking status to cancelled".
- Follow any name to the view that explains it: a component, a model, a table or a state rule.

## Business Process (end to end, intended)
- Open the behaviour view of a codebase.
- Find the operation in the operation index, or with the browser's find.
- Read the card: the business sentences, the state changes, one line per rule, the entry checks.
- Select a component, a model or the call chain to open the components view at that element.
- Select a table to open the data-store view at that table.
- Select a state rule to open the domain view at that rule.
- From a domain rule, select an operation to go back to its behaviour.

## Where It Will Surface (UI/UX)
- The behaviour view (`behaviour/<codebase>/view.html`) and the domain view (`domain/<codebase>/view.html`), static pages in a browser.
- The Markdown pages of both layers, for agents and for people who read files.

## What Will Change For The User
- Before: one long paragraph per operation, machine ids as labels, no links out, no state changes.
- After: business sentences first, labels with colours and a legend, links to every related view, state changes on the steps.

## Not Included
- A live search box: the static views stay without scripts.
- Links from the components and data-store views back to the behaviour view.
- Any change to the rules that the scanners find.
