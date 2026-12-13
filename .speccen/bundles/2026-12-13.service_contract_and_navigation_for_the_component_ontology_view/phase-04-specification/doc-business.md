---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: Architects and agents will see each component's service contract with full signatures, and will move around the component view with detail levels and an overview map
---

# service contract and navigation for the component ontology view — Business Process & Experience (intent, seed)

## Capability
- Each component shows its service contract: the methods its callers can use, with the parameters and the return type.
- The component view has three detail levels: Names, Contract and Signatures.
- The component view has an overview map, like the data-store view.

## Business Process (end to end, intended)
- The person runs the components skill on a .NET codebase.
- The skill reads every interface and records each method with its full signature.
- The skill writes the contract into `components.json`, the component pages and the view.
- The person opens the view and selects a detail level.
- The person clicks or drags in the overview map to move to a part of the diagram.
- The person clicks a component and reads its service contract in the side panel.
- An agent reads the component page to find what a component offers.

## Where It Will Surface (UI/UX)
- `view.html`: a level switch in the header, an overview map in the corner, a zoom percentage, a sidebar button.
- The side panel: a "Service contract" section for a component, and the signature for an operation.
- `components/<Name>.md`: a "Service contract" section. `summary.md`: a contract count per component.

## What Will Change For The User
- Before: `Task Cancel(long bookingId)` showed as "takes none, returns none". After: the view shows the full signature.
- Before: Engines and data-access components showed no methods. After: each shows its contract.
- Before: the person had only zoom and pan. After: the person has detail levels, an overview map and the keys `+`, `-` and `0`.

## Not Included
- Moving boxes by hand and a "Reset layout" button.
- Languages other than C#.
- A change to which components own business operations.
