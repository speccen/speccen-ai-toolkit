---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Technical reference of the generated sequence diagrams in the behaviour layer, with their limits
---

# Operation sequence diagrams — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

> This is the reduced view. [reference.html](./reference.html) is the full, authoritative reference, with the diagrams.

The behaviour view now shows, for each operation, a sequence diagram that the scan makes from the code.

## At a glance

The behaviour layer of the system ontology says how components call each other. It is made from the C# source.

Before this change, its page `view.html` had lists and tables. Now it also has a sequence diagram for each operation. The scan makes the diagram. Nobody draws it.

The scans also stopped with an error when a text in the code was the same as a configuration value. Now they leave the value out and go on.

The steps of one operation in the sample, as text:

```text
CateringManager.RepeatForSeason
  a check, then a stop                  returns …
  for each order:  CateringAccess.Save   the fault is ignored (red)
  an event                               to its handler
```

## Where the change lives

> Diagram (in the full page): L1 context. The architect runs the skill. The behaviour layer reads the C# code and the components layer. It writes the view with the diagrams.

## The parts

> Diagram (in the full page): L2 and L3 parts. The flow scanner finds the steps of each method. The model joins them to components and rules. The drawing makes SVG.

## One step, from code to picture

> Diagram (in the full page): L4 run. One line of C# becomes a step, gets its component and its rule, and becomes a red arrow.

## The argument: show it, and say what is not certain

A diagram without a call looks complete. The reader then trusts a wrong picture. So a call without a certain target stays in the diagram, with the reason in words.

> Diagram (in the full page): Argument. Three calls. The first has one target and opens. The second has two targets, so nothing opens. The third is run by another method.

## How to read a diagram

| Sign | Meaning |
|---|---|
| a lane | a component |
| an arrow | a call; its rules are next to its name |
| a red arrow and a red box | the code ignores a fault |
| a six-sided box, and an arrow to the right | a check, and the method stops there |
| "no rule" | no rule explains this check |
| blue text above a step | the condition of the step, or why it is not certain |
| "runs …" | a method of the same class, or of a class that gets a component |
| "its steps are above" | the method opened at an earlier place |
| "not in the components layer" | the components layer has no record of this call, so no rule can cover it |

## Configuration values

A value in `appsettings.json` can be a password. No layer can hold one.

- The scan replaces each value by `configuration_value_left_out`, in the facts and in the model.
- It knows a value in each form: as it is, as a C# text, as a verbatim text, as a text with parts, and as HTML.
- "Needs attention" says how many places changed.
- A last check looks at each file before the scan writes it. When a value is still there, the scan writes nothing and ends with code 4.

## Interfaces

There is no service contract: this is a toolkit of scripts. The person runs `/speccen:arch-ontology-components-behaviour`; the command is `inspect_behaviour.py <source> --name <codebase>`.

| Component interface | What it gives |
|---|---|
| `behaviour.json`: key `flows` | for each method: its file, its line and its steps |
| `behaviour.json`: key `flow` on an operation | the flows where the operation starts |
| `config_values.py`: `left_out`, `found`, `note` | the replacement, the check, the line for the list |

## Decisions, and why

The status is the status at the end of the run. **Only FR-1 is settled.** The Architect decides the others in the review round.

| Decision | Status | Why | Rejected |
|---|---|---|---|
| FR-1: an exception to the decision that the behaviour view draws no chain diagram | confirmed by the Architect | the request is newer and clear | a link to the components view only |
| DD-3: the steps are in a new key `flows` | DELEGATED, material; ADR pending | no reader of the format breaks | change the key `steps` |
| DD-4: a call without a record is a step without a rule | DELEGATED, material; ADR pending | the diagram of a large import was empty without it | change the components scanner |
| DD-5: a configuration value is left out | DELEGATED, material; ADR pending | a normal codebase was refused | turn the check off |
| DD-8: LF on each computer | DELEGATED; ADR pending | the hash of a page must not differ between computers | the line end of the computer |
| DD-9: a call without a certain target stays | DELEGATED | a missing call misleads | leave it out |
| DD-13 and DD-17: the class that runs selects the method | DELEGATED | an override runs, and not the version of the base class | open nothing |
| DD-10: a stop comes after the calls in its own statement | DELEGATED | that is the order in which the code runs | the start of the statement |

## Deviations

There are four, all local: a limit for the older step tree, LF for all writers of the ontology, five older tests with a new expectation, and corrections of the setup of two new tests.

## Tests and reviews

All 17 planned tests pass. Each test was red before the code that it tests. The full suite of the ontology has 246 tests, and ran on Windows and with LF. One test fails, and it also fails without this change: `test_layout_sizes_per_level`.

| Review | Result | What followed |
|---|---|---|
| 1 | 3 HIGH, 4 MEDIUM, 4 LOW | repair 1: the order at a stop, the calls that were missing, a value with a quote |
| 2 | 2 HIGH, 2 MEDIUM, 2 LOW | repair 2: the class that runs selects the method |
| 3 | 2 HIGH, 1 MEDIUM, 1 INFO | repair 3: inherited fields, and a table of ordinary forms of code |
| 4 | approved: 1 MEDIUM, 3 LOW, 1 INFO | small repairs |
| 5 | approved: 2 MEDIUM, 3 LOW | small repairs; no review followed them, only the tests and the real codebase |

## Known limits

The toolkit reads C# as text. It is not a compiler. Compare a diagram with the code before you call something a defect.

- An event that the code takes from a list or a mapper is not in a diagram.
- A stop in a `switch` section is not in a diagram.
- The components layer has no record of a call through a lazy field, or on a component that a method gets.
- Two different configuration values in one method give the same text.
- A call on a local variable that holds a component is not in a diagram.
- A call in a raw text is not in a diagram.

## References

- Specification: what this change had to do (`specification.html`).
- Test register: each test and its runs (`test-register.md`).
- The skill: `skills/arch/arch-ontology-components-behaviour/SKILL.md`, section "What it cannot see".
- An example: `examples/components-behaviour-ontology/ontology/behaviour/harbour_events/view.html`.
