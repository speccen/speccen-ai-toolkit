---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: APPROVED
description: Iteration 2 — approved; both repairs hold; nothing high in scope; one high in older code
---

# Behaviour failure and permission rules — Retrospective, iteration 2

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-25

**Reviewed:** HEAD 3360a58 against eb8aab5. I ran about 90 invented C# cases and the 11 planned tests, which pass. No repository file changed.

| Field | Value |
|---|---|
| Overall Assessment | APPROVED, with one out-of-scope HIGH to document |
| Critical / High / Medium / Low | 0 / 1 (out of scope) / 1 (out of scope) / 1 |

**Key findings:** Both repairs hold, and I found no in-scope CRITICAL or HIGH. One older defect in the components scanner makes the new rules silently miss methods that have an attribute on the same line.

## Status of iteration 1

- **F-1.1: repaired.** These cases give the correct result:
  - optional, `params` (also with zero arguments), named and generic arguments, and commas inside lambdas, generics and comments;
  - a call without arguments, and several overloads that all return a fault;
  - a component without an interface, inherited contracts, partial types, and a base-class implementation of the called component.
  - Overloads with the same argument count and mixed results give "cannot tell".
- **F-1.3: repaired.** Correct with two implementations, inherited contracts, two contracts on one class, generic contracts, attributes on another partial part or on a base method, and overloads.
- **F-1.2:** documented as a limit.

I found no crash on unusual syntax (operators, indexers, finalizers, raw strings, explicit implementations). A method with 300 component calls takes about 5 s.

## Findings by severity

### HIGH

<a id="f-2-1"></a>
#### F-2.1: An attribute without arguments on the same line hides a method

| | |
|---|---|
| **File** | `skills/arch/arch-ontology-components/scripts/scan_csharp.py:51` (`MEMBER`); effect in `behaviour_model.py`, permission loop and `_result_types` |
| **Scope** | `out`: this change does not touch the file |
| **Description** | `MEMBER` reads `[Authorize] public async Task Read(` as the return type `Authorize] public async Task` without modifiers. In a class, the method is then not public and is no operation. In an interface, the return type cannot be read. |
| **Harm** | A person who looks for open operations gets false silence. Plausible in ordinary code, not seen in real code; for security, "not seen" does not lower the severity. |
| **Evidence** | See the three cases below. |
| **Recommendation** | Add the limit to "What it cannot see", and put the scanner repair in the pull request as a separate change. A repair here crosses the FR-2 fence ("`scan_csharp.py` … stay unchanged"). |
| **Reference** | R-4 (attribute "on its method"), R-5, R-1 |

Evidence, each compared with the attribute on its own line:

1. **Class methods:** `Read` and `Edit` have `[Authorize] public async Task …`, and `Cancel` has no attribute. There is no permission rule and no line for `Cancel`. The only trace is "matches no call record" for `Read` and `Edit`. On separate lines, the result is two rules and "2 of 3".
2. **Called contract:** with `[OperationContract] Task<Outcome<Order>> Save(Order order);`, an ignored `Save` gives no rule and no line at all.
3. **Not affected:** attributes with arguments (`[Authorize(Roles = "Clerk")] public …`), and inline `[Authorize]` on a member of the manager's interface or on a type.

### MEDIUM

- <a id="f-2-2"></a>**F-2.2 (`out`):** an open operation that the manager inherits from a base class is not listed, although its contract member is there. The components layer gives it to no component as an operation. I rate it MEDIUM because R-5 speaks of operations, and this layer has never counted such a method as one.

### LOW

- <a id="f-2-3"></a>**F-2.3 (`out`):** with two unregistered implementers of a called contract, the behaviour layer says nothing about the call. `components.json` lists it as `unresolved`.

## Compliance assessment

- **Plan:** aligned. Deviation 1 is recorded, and its changed assertion is stricter than before.
- **ADRs:** all three are honoured in code. They are still PENDING, so they wait for the Architect.
- **Tests:** T-1 to T-11 are present. They assert observable output and trace to requirements.
- **Conventions:** the scripts import the standard library only, and the sample is invented.

## Delegation audit

- **DD-1:** the sample shows the cases, and both defects are under "Needs attention". T-9 confirms that the earlier rule ids and texts are the same. I did not run the full suites.
- **DD-2, DD-3, DD-4:** the code does what they say, also for types outside the source, two handlings of one call, policies, and `AllowAnonymous` over `Authorize`. They are correctly marked "MATERIAL — unconfirmed".
- **DD-5, DD-6:** hold. The `this.` correction is in the behaviour scan only, and the colours are as decided.
- **FR-2:** holds; neither scanner changed. I did not test FR-1, FR-3 and FR-4 one by one; nothing I saw crosses them.
- **Gate-check rows re-checked:** Phase 05 I-1 to I-5 hold. I-1 now runs 11 tests, because T-10 and T-11 came later.

## Recommendations

- **Must fix:** none in scope.
- **Should fix:** document F-2.1 in the behaviour skill and name it in the pull request.
- **Consider:** one sentence for F-2.2 in the same list.

**Recommendation: stop.** No in-scope HIGH or CRITICAL remains, and another repair round is not worth its cost.

**For the main session to decide:** document F-2.1, or ask the Architect for a bypass of FR-2 to repair `MEMBER` now. I recommend documenting it, because a change to `MEMBER` affects every layer.
