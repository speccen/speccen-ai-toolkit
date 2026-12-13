---
type: Doc
audience: executive
expandable: true
status: COMPLETE
description: The component map will show what each component offers its callers, with full method signatures, and will be as easy to move around as the data map
---

# service contract and navigation for the component ontology view — Business Outcome Brief (intent, seed)

## Capability To Be Delivered
- The component map records what each component offers: every method, its inputs and its result.
- The component view shows this at three levels of detail and has an overview map for navigation.

## Risk Delta (expected)
- Risk this closes: today the map shows "takes none, returns none" for methods that do take inputs. Readers can draw wrong conclusions.
- Risk this closes: today the map does not read interfaces at all. Engines and data-access components show no contract.
- Risk accepted: the contract comes from the source text. Generated code and some rare C# forms can stay missing.

## What It Will Unblock
- The business capability layer can build on recorded contracts instead of method names only.
- Architects can review a large codebase in the view without losing their place.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
