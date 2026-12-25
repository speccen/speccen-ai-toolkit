---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: The complete specification — a sequence diagram for each operation, 8 requirements
---

<a id="phase-top"></a>
# Operation sequence diagrams — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

Assembled from the phase files of this bundle (Phases 01–04). The phase files are the source. The full page is [specification.html](./specification.html).

## What is being built

The behaviour view shows a sequence diagram for each operation. It shows which component does what, in which order, under which condition, and where the operation stops. The scan makes the diagram. It also stops refusing a codebase because a text in the code is the same as a configuration value.

## What already exists

| Part | Today |
|---|---|
| Behaviour scan | knows calls, conditions, early exits and `try` blocks of each method |
| `behaviour.json` | keeps the calls and the exits that have a rule, without conditions |
| `view.html` | shows a call tree and tables |
| The commands | write nothing when an output has a configuration value |

## Decisions and constraints

| Decision | Status | What it says |
|---|---|---|
| `operation_flow_facts` | PENDING | `behaviour.json` gets a new key `flows`; nothing else changes |
| `flow_shows_calls_without_a_record` | PENDING | a call through a lazy field, or inside another class, is a step without a rule |
| `configuration_values_left_out` | PENDING | a value is replaced by a fixed word; the check of the outputs stays |
| `layer_files_have_lf` | PENDING | the commands write LF on each computer |

One standing decision says that the behaviour view draws no chain diagram. The Architect asked for this diagram later. It is an exception for this diagram only ([fence record](../decisions.md#fr-1)).

## How it will be built

1. Tests that fail first.
2. The flow of each method, and its rules.
3. Configuration values and line endings.
4. The diagram, the examples and the documents.

```
        ┌──────────────────────────────────┐
        │ method body, read by the scan    │
        └────────────────┬─────────────────┘
                         ▼
        ┌──────────────────────────────────┐
        │ flow of the method: calls, own   │
        │ methods, stops, caught exceptions│
        │ in the order of the code         │
        └────────────────┬─────────────────┘
                         ▼
          ┌────────────────────────────┐ no    ┌────────────────────────┐
          │ call has a call record?    ├──────►│ certain in another way?│
          └──────────────┬─────────────┘       └──────┬──────────┬──────┘
                     yes ▼                        yes │       no │
        ┌──────────────────────────────────┐          ▼          ▼
        │ step with its rules              │    step without   step that says
        └────────────────┬─────────────────┘    a rule         "not certain"
                         ▼
        ┌──────────────────────────────────┐
        │ values of the configuration are  │
        │ replaced by a fixed word         │
        └────────────────┬─────────────────┘
                         ▼
        ┌──────────────────────────────────┐
        │ SVG for each operation, pages    │
        └────────────────┬─────────────────┘
                         ▼
          ┌────────────────────────────┐ yes
          │ an output still has a value├──────► exit 4, nothing written
          └──────────────┬─────────────┘
                      no ▼
                       write
```

## Requirements & acceptance scenarios

### Requirement R-1: A diagram for each operation
The system SHALL show in `view.html` one sequence diagram for each operation of the layer: a lane for each component that takes part, and each call as an arrow from the caller to the called component, in the order of the code, with the name of the method; the steps inside a called component come after its call; a raised event goes to its handler.

#### Scenario: calls in order
- WHEN an operation calls `Find` of one component, then `Save` of another, and `Save` calls a third component
- THEN the lanes are the four components, and the arrows are `Find`, `Save` and the inner call, in this order

#### Scenario: own method and event
- WHEN the operation calls a method of its own class and raises an event that has a handler
- THEN the own method is a step on the same lane with its calls below it, and the event is an arrow to the handler

#### Scenario: operation without a call
- WHEN an operation calls no component and has no check
- THEN the page says that the scan found no step, and shows no empty diagram

#### Scenario: other forms of a call
- WHEN the code calls a component with `?.`, gives a method of a component to another method, or calls its own method with `this.` or a method of a base class
- THEN each one is a step; the first has the condition that the object is not null, the second says that another method runs it, and the last two have their steps below them

#### Scenario: a base class with a step that a class overrides
- WHEN `OrderManager` calls `Run` of its base class, `Run` calls the virtual method `After`, and `OrderManager` overrides `After`
- THEN the steps of the override are below `Run`, and not the steps of the base version; `base.After()` shows the base version

#### Scenario: an inherited method in an expression
- WHEN a method of a base class is called after `=>`, `??` or `?`
- THEN it is a step; the name in `nameof(…)` and a local function with the same name are no step

#### Scenario: ordinary forms of code
- WHEN a call is in a LINQ query, in a `switch` expression, in a list, in an interpolated text, on a second line, or has type arguments, and when an own method is given as an argument
- THEN each call is a step, in the order of the code; `new Fault(…)`, the pattern `is Fault(…)` and a local function are no step

### Requirement R-2: Conditions and repetition
The system SHALL show the condition of a step when the step does not always happen, and say that a step repeats when it is in a loop.

#### Scenario: condition
- WHEN `if (total > 0) await _mail.Send(id);`, an `else` branch and a `switch` section
- THEN each step shows its condition; the `else` step shows the condition as not true

#### Scenario: loop
- WHEN a call in a `foreach`
- THEN the step says that it repeats, with the head of the loop

#### Scenario: not certain
- WHEN the code does not show the condition
- THEN the step says that the condition is not certain

### Requirement R-3: Stops
The system SHALL show each place where a method stops before its last step: an `if` whose block ends with `return` or `throw`, and a call `<Type>Exception.ThrowIf…(…)`, with the condition, what is returned or thrown, and the name of the method that stops when it is not the operation itself.

#### Scenario: one line and longer block
- WHEN `if (a) return x;`, and a block that writes a log and then throws
- THEN two stops, with `returns x` and `throws <type>`

#### Scenario: no rule
- WHEN a stop that no rule states
- THEN the step says "no rule"

#### Scenario: statement
- WHEN a rule of the stop has a statement
- THEN the step shows the statement, and the condition is in its tooltip

#### Scenario: a call in the statement of the stop
- WHEN `if (a) return await _orders.Find(id);`
- THEN the call comes first, and then the stop

### Requirement R-4: Problems and rules
The system SHALL link each step to its rules on the page; show an ignored fault as a problem in a red colour that no rule kind has; show what happens with a caught exception.

#### Scenario: ignored fault
- WHEN a rule `failure` with `does: ignore` on a call
- THEN the step has a red box "The fault is ignored" and a link to the rule

#### Scenario: caught exception
- WHEN a `catch` block that calls a component and throws again
- THEN the step names the exception, the call in the block shows it as its condition, and the end is a stop

#### Scenario: more than one `catch`, and a filter
- WHEN a `try` has two `catch` clauses, or a clause with `when (…)`
- THEN the step shows the filter, and a stop in a clause has only the rules of that clause

### Requirement R-5: Calls without a call record
The system SHALL show, as a step without a rule, a call through `Lazy<T>.Value` on a component, and the steps of a method of another class that gets a component as an argument, when exactly one method fits; list under "Needs attention" that the components layer has no record of these calls.

#### Scenario: lazy field
- WHEN `_orders.Value.Save(order)` with `Lazy<IOrderAccess>`
- THEN an arrow `Save` to the access component, no rule, no new call record, and one line in the list

#### Scenario: another class
- WHEN `OrderDocument.Import(order, _orders)`, and `Import` calls `Save` on its parameter
- THEN a step `OrderDocument.Import` on the lane of the caller, with the arrow `Save` below it

#### Scenario: more than one method fits
- WHEN two classes have a method `Import` that fits
- THEN the step says that the scan cannot tell which method runs, and shows no inner step

#### Scenario: more than one class has the interface
- WHEN two classes have `INotifyEngine`, and the operation calls `Notify` on it
- THEN an arrow to `INotifyEngine` that says that the scan cannot tell which of 2 classes runs, and no inner step

#### Scenario: the type of the object
- WHEN the code gives a component to a method of an object whose type is outside the source
- THEN the step says that the scan does not find the method; a method with the same name in another class is not shown

#### Scenario: a local function
- WHEN a call is in a local function or in a stored lambda
- THEN the step says that its place in the order is not certain

#### Scenario: a component of a base class
- WHEN `ManagerBase` has the field or the property `Orders`, and `OrderManager` calls `Orders.Touch(id)`, also with `this.` or `base.`
- THEN an arrow `Touch` that says that the components layer has no record of the call

#### Scenario: an abstract class as a dependency
- WHEN the type of a field is an abstract class
- THEN the steps of the only class below it are shown; when more than one class is below it, and one overrides the method, the step names that class and opens nothing

### Requirement R-6: Large and circular operations
The system SHALL show all steps, open each called method at its first place only, and refer to that place when it is called again.

#### Scenario: the same method again
- WHEN one method is called from three places
- THEN its inner steps are in the diagram one time, and the other two calls say that the steps are above

#### Scenario: circle and depth
- WHEN two components call each other, and twenty methods each call the next one two times
- THEN the commands end, and the number of steps in the diagram grows with the number of methods, not with the number of paths

### Requirement R-7: Configuration values are left out
The system SHALL replace each configuration value in the facts of the components, domain and behaviour layers by `configuration_value_left_out`, list the number of places, and write the pages; stop with code 4 and write nothing when an output still holds a value.

#### Scenario: value in the code
- WHEN a value of `appsettings.json` is a text in a condition, with or without a backslash or a line end, and is the name of a source folder
- THEN the three commands end with 0, no file holds the value in any of its forms, and the pages have the fixed word

#### Scenario: value that is still there
- WHEN a value is in a fact that the commands do not replace
- THEN code 4, and no file

#### Scenario: value with a quote
- WHEN a value has a quote or a brace, and the code has it as a verbatim text or as a text with parts
- THEN no file holds the value in any of these forms

### Requirement R-8: Examples, stable ids and line endings
The system SHALL show the diagrams in the example ontology for each operation, keep each earlier rule id, rule text and call record of the examples, and write each file of a layer with LF.

#### Scenario: examples
- WHEN the examples are built
- THEN each operation with a step has a diagram; each link in a diagram has its target; the examples show a condition, a stop, a stop without a rule, an ignored fault, a caught exception, an event, a loop and a call without a record

#### Scenario: stable
- WHEN the examples are compared with the version before this change
- THEN each earlier rule id and rule text is there, and `sites` and the call records have no change beyond the added sample code

#### Scenario: line endings
- WHEN the commands run on Windows
- THEN no file of a layer has a CR character

## Not covered

See the [test plan](./phase.md#not-covered).
