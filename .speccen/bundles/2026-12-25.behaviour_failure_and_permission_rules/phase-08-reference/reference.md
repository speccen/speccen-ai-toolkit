---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Technical reference of the failure and permission rules in the behaviour layer, with their limits
---

# Behaviour failure and permission rules — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

> This is the reduced view. [reference.html](./reference.html) is the full, authoritative reference, with the diagrams.

The behaviour layer now shows what a caller does when a call fails, and who can call an operation.

## At a glance

The behaviour layer of the system ontology says how components call each other. It is made from the C# source.

Before this change, the layer did not say what happens when a call fails, or who can call an operation. Now it finds two more kinds of rule: `failure` and `permission`.

It also gives a person a list of places to examine: a fault that nobody looks at, and an operation without an authorization attribute next to operations that have one.

An ignored fault, in the sample:

```text
on CateringManager.Repeat
call CateringAccess.Save
  on fault:
    ignore
```

A role test, in the sample:

```text
on CateringManager.ChangeMenu
require user.Role == "Planner" else NotAuthorized
```

## Where the change lives

> Diagram (in the full page): L1 context. The architect runs the skills. The behaviour layer reads the C# code and the components layer, and writes pages for people and agents.

## The parts

> Diagram (in the full page): L2 and L3 parts. The scanner finds facts, the model joins them to call records and makes rules, the shared writer makes the texts, and the renderer makes the pages.

## One run

The sample has `CateringManager.Repeat`. It saves an order and does not look at the result.

> Diagram (in the full page): L4 run. From one line of C# to a rule and a line under Needs attention.

## The argument: when is a fault ignored?

A wrong "ignored" accuses correct code. That is worse than a missing rule. So the scan decides only for a short list of forms, and names all other uses.

> Diagram (in the full page): Argument. Three uses of the same call: only the first is certain, so only the first gives the word ignore.

## The rules

| Code | Rule | DSL |
|---|---|---|
| The call is a statement of its own, or after `_ =` | `failure`, `ignore`, and one line | `on fault:` `ignore` |
| `return await Save();`, or `if (r.IsFault) return r.Fault;` | `failure`, `return` | `return fault` |
| `if (r.IsFault) return OrderFault.Closed;` or `throw new X();` | `failure`, `translate` | the value or the exception |
| A `catch` with only log calls | `failure` on an exception, `ignore` | `on exception X:` `ignore` |
| A `catch` that ends with `throw;` or `throw new X();` | `return` or `translate` | the exception |
| A `catch` that calls a component | `sequence`, as before | as before |
| `[Authorize]` | `permission` | `require user.IsAuthenticated else NotAuthorized` |
| `[Authorize(Roles = "A,B")]` | `permission` | a test of the two roles |
| `[Authorize(Policy = "P")]` | `permission` | a gap: the source does not explain the policy |
| `[AllowAnonymous]` | `permission` | `allow Anyone -> <operation>` |

A result type holds a fault when its declaration has a member such as `IsFault`, `IsSuccess` or `Error`. It also holds a fault when the code tests such a member on it.

## Interfaces

There is no service contract: this is a toolkit of scripts. The person runs `/speccen:arch-ontology-components-behaviour`; the command is `inspect_behaviour.py <source> --name <codebase>`.

| Component interface | What it gives |
|---|---|
| `scan_behaviour.py`: `use`, `does`, `access` in the facts | what the method does with a result, what a `catch` does, the attributes |
| `behaviour.json`: kinds `failure` and `permission`, two counts | the record for other tools; the format name did not change |

## Decisions, and why

The status is the status at the end of the run. **No decision here is settled:** the Architect decides in the review round.

| Decision | Status | Why | Rejected |
|---|---|---|---|
| DD-2: which types hold a fault | DELEGATED, material; ADR pending | works for project types and for library types that the code tests | a list of library names; each type with `Result` in its name |
| DD-3: which handling gives a rule | DELEGATED, material; ADR pending | a closed list does not guess | follow the value through the method |
| DD-4: what an attribute says | DELEGATED, material; ADR pending | roles are in the source, a policy is not | a text for a policy |
| DD-8: the number of arguments selects the overload | DELEGATED | the scan does not know the type of each argument | compare the types |
| DD-9: each implementation is counted by itself | DELEGATED | a second class must not hide an open operation | compare only inside one class |
| DD-10: three limits are documented, not repaired | DELEGATED | one is older than this change; two are MEDIUM | a larger change without a decision of the Architect |

## Deviations

There is one. Four expectations of older tests changed. One of them is stricter now: a call with `this.` must be in the text. The others follow from the larger sample and the new kinds.

## Tests and reviews

All 11 planned tests pass. Each test was red before the code that it tests. The full suite of the ontology has 227 tests. One fails, and it also fails without this change: `test_layout_sizes_per_level`.

| Review | Result | What followed |
|---|---|---|
| 1 | 3 HIGH, 4 MEDIUM, 2 LOW | one repair: overloads, second implementations |
| 2 | APPROVED: nothing high in scope; 1 HIGH, 1 MEDIUM and 1 LOW in older code | two limits in the skill; no repair |

## Known limits

The toolkit reads C# as text. It is not a compiler. Compare a rule with the code before you call something a defect.

- **F-1.2:** the scan reads only the last overload of a caller, so an ignored fault in an earlier one is missing without a line.
- **F-2.1:** `[Authorize] public Task Read()` on one line hides the method: it is no operation and has no rule.
- **F-1.4:** the attributes of a controller give no rule and no line.
- **F-1.5:** "ignores it and continues" is about the `catch` only; code after the `try` can still report the failure.
- **F-1.6:** when overloads of one operation have different attributes, the sentence names only the operation; the DSL text has a gap.
- **F-1.7:** one parameter type written in two ways, such as `string?` and `string`, can list a protected operation as open.
- **F-2.2:** an open operation that a class inherits is not listed.
- **F-1.8:** `x ? default : await Save()` is read as an ignored result.
- **F-1.9:** a field name that ends with "log", such as `backlog`, is read as a log; a rethrow inside an outer `try` is described as returned.
- **F-2.3:** a call to a contract with two implementations that are not registered gives no line in this layer.
- **P02-1:** the domain scanner still misses calls that start with `this.`.
- **P05-1:** the calls in an own method that is called with `this.` are on no chain.
- Authorization in endpoint set-up code, a gateway or the configuration is not visible in the attributes.

## References

- Specification: what this change had to do (`specification.html`).
- Test register: each test and its runs (`test-register.md`).
- The skill: `skills/arch/arch-ontology-components-behaviour/SKILL.md`, section "What it cannot see".
- The rule format: `skills/arch/rule-model.md` and `skills/arch/rule-dsl.md`.
