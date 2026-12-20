<!-- The analysis report of the behaviour view, delivered before this bundle (2026-12-20). The basis for this request. -->

I looked at the generated `view.html` of the `harbour_events` sample, the Markdown pages, and the components, domain and data-store views. You're right on both counts. A person cannot navigate from the behaviour view: it has five links, all to its own table of contents. And state changes, which trigger much of the behaviour, are almost invisible in it.

## 1. Navigation: the targets exist, the behaviour view doesn't use them

| View | Deep links it accepts | Links out to other layers |
|---|---|---|
| Components (`components/<cb>/view.html`) | `#c=<Component>`, `#o=<Component.Operation>`, `#m=<Model>` | data-store tables |
| Data store (`data-stores/<db>/view.html`) | `#t=<schema.table>` | — |
| Domain (`domain/<cb>/view.html`) | only section anchors (`#lifecycles`, `#transition`, …); no anchor per entity, lifecycle or rule | **none** |
| Behaviour (`behaviour/<cb>/view.html`) | `#op-<Operation>` cards, section anchors | **none** |

What is missing in the behaviour view:
- the operation title is not linked to `components/…/view.html#o=BookingManager.Book`;
- each step's component (`BookingAccess.Cancel`) is not linked to `#c=BookingAccess`;
- request models (`BookRequest`) are not linked to `#m=BookRequest`;
- tables are not linked to `data-stores/…/view.html#t=booking.booking`;
- rule badges do not jump to the rule's row, and the rule rows don't link back to the operations;
- domain rules can't be linked at all, because the domain view has no anchors to link to.

The Markdown pages are better but have gaps too. The operation page links only to its own component page, never to the components it calls. It links to the domain `entities/` folder, not to the entity page. The rules in play are listed as bare ids with no link.

## 2. State changes as triggers: the data is there but not shown

The domain layer already says which method writes which state, and the behaviour steps already reach those methods. Nothing joins the two:
- **`BookingManager.Cancel` and `EventManager.Publish` read as "No integration rule controls it."** Yet one sets `Booking.StatusCode` to cancelled and the other sets `Event.StatusCode` to published. Their whole behaviour is a state transition, and the view shows none of it.
- In `BookingManager.Book`, the compensation step `BookingAccess.Cancel` is a transition, but the step doesn't say so.
- A reaction (state becomes X → event → handler) is drawn only as "publishes `OrderShipped`". It does not say that the state change raised it.
- "Invariants in play" is a single count in the view ("32 rules and constraints in play"). Your 08:17 requirement (conditions, constraints, invariants in play) appears only in the Markdown pages, not in the human view.

Showing the state change on the step where it happens needs no new scanning: the domain layer's transition and reaction rules name the method, and the step names the same method.

## 3. Readability

| # | Problem | Example from the sample |
|---|---|---|
| 1 | The explanation is one long paragraph: every rule's sentence joined together, with the subject repeated | `BookingManager.Book`: about 20 sentences in one block |
| 2 | Machine ids are the labels | badges like `derive:BookingManager.Book->BookingAccess.Create.ticketType`, or `gate:…#2425a422` |
| 3 | All rule kinds look the same | gate, route, reject, sequence and derive share one orange badge; there is no legend |
| 4 | The most readable text is buried | the business sentences ("A free booking gets no invoice.") appear only in the tables at the bottom |
| 5 | Every step carries a `file:line` | correct for agents, noise for people; it could sit in a tooltip or a detail row |
| 6 | Rejects by attribute or validator are on no step | `[Range(1, 10)]` appears only in the paragraph, not where the request enters |
| 7 | Unclear sentences | "Then the 6 later component calls do not happen" names none of them |
| 8 | In-play lists drown in database defaults | 16 of the sample's 23 domain rules are default side effects |
| 9 | No way to find an operation | no search or filter, and no role colours (the components view has both) |

## Recommendation

I'd fix this as one bundle with four parts:
1. **Anchors in the domain view:** one per entity, lifecycle and rule, plus links from domain rules back to their operations in the components and behaviour views.
2. **A link scheme in the behaviour view and pages:**
   - operations to `#o=`, components to `#c=`, models to `#m=`;
   - tables to the data-store view's `#t=`;
   - domain rules to the new domain anchors;
   - rule badges to rule rows, and rows back to operations.
3. **State changes on the steps:** each step that performs a transition or raises a reaction shows it ("sets `Booking.StatusCode` → `cancelled`"). Operations whose behaviour is only a state change then get a real explanation.
4. **Readability:**
   - the business sentence first, then one short line per rule instead of the paragraph;
   - human labels with the id in a tooltip, and a colour and legend per kind;
   - `file:line` folded away;
   - rejects shown at the operation's entry;
   - grouped database defaults in the in-play list, which shows invariants and constraints;
   - a search box.

One design question for you: should the behaviour view link into the components view's `#o=` trace, or embed a small chain diagram of its own? Linking keeps one source and is my recommendation.

Should I start this as a speccen bundle, and in which mode?