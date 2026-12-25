---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: CHANGES REQUESTED
description: Iteration 1 — 3 high, 4 medium, 4 low; the order at a stop, calls that disappear, and a value with a quote
---

<a id="phase-top"></a>
# Operation sequence diagrams — Retrospective, iteration 1

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-25

## Assessment

**CHANGES REQUESTED**: 0 critical, 3 high, 4 medium, 4 low.

The diagram is correct for most of the 65 realistic operations I ran. That covers `if`/`else if`/`else`, early exits, `switch` sections, nested `try`, `using`, Lazy fields, primary constructors, partial classes, several event handlers and given components.

There are three blocking problems:
- A configuration value can now be written in a case that the old version refused.
- A `return await …` is drawn before the call it waits for.
- Some calls disappear, and the page can then say that the operation has no call.

All examples are invented C#, run through the three commands. None of the cases was seen in a real codebase. The sample ontology has no stop with `await` in its value, so its diagrams do not show F-1.2.

## Findings

<a id="f-1-1"></a>
#### F-1.1 — A configuration value with a quote is written; the version before refused it

| | |
|---|---|
| **Severity** | HIGH |
| **Scope** | in. It is a regression |
| **Reference** | R-7 ("no file holds the value in any of its forms"); DD-5; FR-2; `2026-12-13.configuration_values_never_recorded` |
| **File** | `skills/arch/config_values.py:20` (`variants`); the output check in `inspect_behaviour.py`, `write_layer` |

**Evidence.** `appsettings.json` has a value that contains a `"`. The code has the same value in a verbatim text, where C# writes the quote as `""`:

```csharp
if (order.Code == @"ab""cd-12345-zz") return;      // invented value: ab"cd-12345-zz
```

- **Version a8fd4fb, same input:** exit code 4, `behaviour.json would contain a configuration value; nothing was written`.
- **HEAD:** exit code 0. The text is in `behaviour.json`, `summary.md`, `view.html` and `operations/KeyManager.Keys.md`: ``returns early when `order.Code == @"ab""cd-12345-zz"` is true``.
- "Needs attention" on the same page says "the value itself is not written".

**Cause.** `variants` knows the backslash forms, but not the `""` form. The old check stopped because another form of the same value was in the output, probably the text in the rule DSL. The new code replaces that form, so the check finds nothing, and the `""` form stays.

**Harm.** A password or key is readable in files that are meant to be committed, next to a sentence that says it is not there. The case is rare: the value needs a quote and a verbatim text. For a leak, that does not lower the severity.

**Recommendation.** Add the form with `"` doubled, also inside JSON, to both the replacement and the check. Use one shared function for both, so that they cannot differ.

<a id="f-1-2"></a>
#### F-1.2 — A stop is drawn before the call that its own `return` or `throw` makes

| | |
|---|---|
| **Severity** | HIGH |
| **Scope** | in |
| **Reference** | R-1 ("in the order of the code"); R-3; DD-3 |
| **File** | `scan_flow.py:75-90` (sort key), `scan_flow.py:151-185` (`_stops`) |

**Evidence.** Calls are sorted by their closing bracket. A stop is sorted by the offset of the word `return` or `throw`, which comes before the calls in its expression.

```csharp
if (!on) return await _orders.Exists(id);
await _mail.Send(id);
```

Rows in the SVG, from top to bottom:

```
!on | reject | yes | The operation stops | returns await _orders.Exists(id)
only when !on | Exists | gate
Send
```

The same happens in these forms:
- a block `{ return await _orders.Find(id); }`
- `return Map(await _orders.Get<Order>(id));`
- `throw new BadOrderException(await _orders.Get<Order>(id));`
- `else { return await … }`
- `catch { return await … }`
- `return await Load(id);`, where the own method and all its steps come after the stop

**Harm.** The reader sees that the operation stops when `!on`, and then sees a call that happens only when `!on`. The two rows contradict each other, and the call looks unreachable. `if (x) return await …` is ordinary C#, so this is certain in normal use.

**Recommendation.** Sort a stop by the end of its statement. `Body.leaves` already gives that offset. Keep the start offset for `covered`.

<a id="f-1-3"></a>
#### F-1.3 — Calls disappear without a sign, and the page can say that there is no call

| | |
|---|---|
| **Severity** | HIGH |
| **Scope** | in for the diagram and its sentence. The gaps in the call reading existed before |
| **Reference** | R-1; R-2 ("not certain"); FR-6 `conversion_never_guesses` |
| **File** | `behaviour_model.py`, `_Flows._call` (`if target is None … return None`); `scan_behaviour.py`, `_sites`; `render_behaviour_view.py`, `_diagram` |

**Evidence.**

| Code | Diagram |
|---|---|
| `await _notify.Notify(id);`, where two classes implement `INotifyEngine` | none. The page says: "The scan found no step for this operation: no component call and no stop." |
| `await Task.WhenAll(ids.Select(_mail.Send));` | none, with the same sentence |
| `await _mail?.Send(id);` as the only call | no step. After another call, only the other call is shown |
| `await this.Check(id); await _orders.Touch(id);`, where `Check` throws and sends a mail | only `Touch` |
| `await Log(id); await _orders.Touch(id);`, where `Log` is in the base class, throws and sends a mail | only `Touch` |

- In the first two cases the sentence on the page is false.
- "Needs attention" has no line for any of these calls.
- The skill names only `this.Helper()` under "What it cannot see". The page itself does not.

**Harm.** A person concludes that an operation does nothing, or that nothing can stop it before `Touch`. `this.` on each call, a base class for managers, and two implementations of one interface are all common.

**Recommendation.**
- When the type of a call has several implementations, draw a step that says that the scan cannot tell which one runs. The type is known at that place.
- Read `this.Method(…)`, `?.` and own methods of a base class in the source. If that is too much for this change, at least name them on the page and in the skill.
- Change the sentence to "The scan found no step". Do not claim that there is no call.

<a id="f-1-4"></a>
#### F-1.4 — The filter of a `catch` is left out, so a narrow case reads as every case

| | |
|---|---|
| **Severity** | MEDIUM |
| **Scope** | in |
| **Reference** | R-2; R-4 |
| **File** | `scan_flow.py:84-87`; `render_sequence.py`, `_caught` |

**Evidence.**

```csharp
catch (HttpRequestException ex) when (ex.StatusCode == HttpStatusCode.NotFound) { }
```

The diagram shows a red box: "HttpRequestException is caught and ignored". The rule on the same page is right: "This applies only when `ex.StatusCode == HttpStatusCode.NotFound` is true."

**Harm.** A deliberate, narrow exception looks like a defect that hides all faults. The link to the rule corrects it, for a reader who follows it.

**Recommendation.** Put the filter in the step and in the box.

<a id="f-1-5"></a>
#### F-1.5 — A stop in a `catch` links to rules of other `catch` clauses

| | |
|---|---|
| **Severity** | MEDIUM |
| **Scope** | in |
| **Reference** | R-4 ("link each step to its rules") |
| **File** | `behaviour_model.py`, `_Flows._stop` (`for x in m["tries"] for c in x["catches"] if c["line"] <= s["line"]`) |

**Evidence.** One `try` has `catch (TimeoutException)`, which sends a mail, and then `catch (Exception)`, which closes and throws. The code has one statement on each line. The stop `throws BadOrderException` gets two rules:

```
sequence:SafeManager.A@catch#1f2ae542   (Exception, right)
sequence:SafeManager.A@catch#c556c36e   (TimeoutException, wrong)
```

With a nested `try`, the stop in the outer `catch` also gets the `failure` and `sequence` rules of the inner one.

**Harm.** The reader opens a rule about another exception from this stop. The code takes every `catch` that starts earlier in the method, not the one around the stop.

**Recommendation.** Use only the innermost `catch` that contains the stop.

<a id="f-1-6"></a>
#### F-1.6 — A component given to an outside object can open an unrelated class

| | |
|---|---|
| **Severity** | MEDIUM |
| **Scope** | in |
| **Reference** | brief, "What to deliver" 1; FR-6. It follows the words of DD-4 |
| **File** | `behaviour_model.py`, `_Flows._given` |

**Evidence.** `registry` has the type `IHealthRegistry`, which is not in the source. An unrelated class `Ledger` has `Register(IOrderAccess orders)`, which calls `Touch`.

```csharp
registry.Register(_orders);
```

The flow shows `other Ledger.Register`, gives `OrderAccess`, and opens `Ledger.Register` with the call `OrderAccess.Touch`. It says nothing about doubt.

**Harm.** The diagram shows a call that the code does not make. It needs the same method name, number of arguments and component type, so it is plausible but not common. DD-4 accepts "exactly one method in the source has that name". It does not consider a receiver whose declared type rules that method out.

**Recommendation.** When the receiver is a field, a parameter or a dependency with a known type, accept only methods of that type. Otherwise say "cannot tell".

<a id="f-1-7"></a>
#### F-1.7 — Local functions and stored lambdas are drawn where they are written, not where they run

| | |
|---|---|
| **Severity** | MEDIUM |
| **Scope** | in |
| **Reference** | R-1 |
| **File** | `scan_flow.py:70-103` |

**Evidence.**

```csharp
void Undo() { mail.Close(); }
await _orders.Touch(1);
Undo();
```

The diagram shows `Close`, then `Touch`. `Close` has the text "the condition is not certain: The code is in a local function." The call `Undo()` has no step. `Func<Task> undo = () => _mail.Send(id);` before a `Touch` gives the same result.

**Harm.** The order is wrong. The note is about the condition and does not say that the order is unknown.

**Recommendation.** Say in the step that the place in the order is not certain, or draw the function at its call.

<a id="f-1-8"></a>
#### F-1.8 — Some repeated calls do not say that they repeat

| | |
|---|---|
| **Severity** | LOW |
| **Scope** | in |
| **Reference** | R-2 |

- In `while (await _orders.Exists(id)) { … }` and `do … while (await _orders.Exists(id))`, the call in the head has no "repeats".
- Calls in `ids.Select(async id => …)`, `ids.ForEach(…)` and `Parallel.ForEachAsync(…)` have none either.

**Harm.** A call for each item looks like one call.

<a id="f-1-9"></a>
#### F-1.9 — A call of an extension method gives no inner steps and no note

| | |
|---|---|
| **Severity** | LOW |
| **Scope** | in |
| **Reference** | R-5 |

`_orders.TouchAll(ids)` is a static extension method in the source that calls `Touch` in a loop. The diagram shows an arrow `TouchAll` to `OrderAccess`, which has no such method, with no inner step. An inherited method of a called component (`_prices.Reset(id)`) also has an empty `opens` without `unsure`. The reader cannot see that steps are missing.

<a id="f-1-10"></a>
#### F-1.10 — Different left-out values become one condition and one rule id

| | |
|---|---|
| **Severity** | LOW |
| **Scope** | in |
| **Reference** | R-7; DD-5 |

One method compares `order.Code` with two different configuration values, each before a `_mail.Send(…)`. After the replacement both conditions have the same text and the same hash. The second call then has no rule. Four different early exits share `reject:OrderManager.Keys#bd07b198`. The cause is that the facts are cleaned before the rule ids are made. No value leaks.

<a id="f-1-11"></a>
#### F-1.11 — `yield break` is shown as "returns break"

| | |
|---|---|
| **Severity** | LOW |
| **Scope** | in for the diagram |
| **Reference** | R-3 |

`if (id == 0) yield break;` gives a stop with `ends: return` and `value: break`.

## Delegation audit

| Decision | Result against the code |
|---|---|
| DD-1, done criteria | Not fully met: "without a value" fails in F-1.1 |
| DD-2, comparison outside the repository | The record in Phase 05 is in general words. I did not check the comparison itself |
| DD-3, `flows` | The key is additive as decided. The order is wrong in F-1.2 and F-1.7 |
| DD-4, calls without a record | Works for Lazy fields and given components. The rule is too wide in F-1.6 |
| DD-5, values replaced | Broken in F-1.1. The claim that the check still stops a value is not true for that form |
| DD-6, SVG from Python | Holds; no script in the page |
| DD-7, one opening for each method | Holds |
| DD-8, LF | Holds in the writers in the diff |

| Fence | Result |
|---|---|
| FR-1, view links to the owning layer | Bypass is recorded, with a quote from the Architect. The record says openly that the question did not name the older decision. The Architect must confirm it at review |
| FR-2, values never recorded | **[Delegation]** Recorded as `complies`. F-1.1 crosses it. The record is wrong until F-1.1 is corrected |
| FR-3, FR-5, FR-7 | Hold. `scan_csharp.py` has no change, and a call without a record gets no rule |
| FR-4, additive format | Holds for `flows`. Deviation 1 also adds `repeated` to `steps` after 2,000 steps. It is recorded, but DD-3 says that `steps` does not change |
| FR-6, never guess | Weak in F-1.3 (says "no component call") and F-1.6 |

DD-4 and DD-5 are correctly marked `MATERIAL — unconfirmed`, and their ADRs are `PENDING`.

## Test adequacy

- All eight planned tests exist with class and marker, and they pass on this computer (8 tests, 2.6 s). They check the page and the exit code, not the inner functions.
- **T-1 and T-3** have no early `return` that contains a call. They let F-1.2 through.
- **T-7** tests backslashes and line ends, but no value with a quote. It lets F-1.1 through.
- **T-4** has no `catch` with a filter and no `try` with two `catch` clauses. It lets F-1.4 and F-1.5 through.
- **T-1** asserts the sentence "The scan found no step" only for a method that really has no call. No test covers F-1.3.
- **Changed older tests:** the move from exit code 4 to exit code 0 follows the confirmed scope. Each changed test still demands that the value is absent, so they are not weaker. The net was weaker in one form that no test had: F-1.1.
- Mutants were not required at this test level.

## Other checks

- **Page injection:** none found. I put `</title></svg><script>…`, an `<img onerror>` and quotes in conditions, return values, a `switch` label and a loop head. The behaviour view had no raw tag, and all five SVG parts are valid XML.
- **Values:** a token, a password with `&`, `<` and `'`, a user name, a host name, a path with backslashes, a value with `é`, and a folder and namespace name were all left out of files, file names and command output.
- **Near value:** a URL in the code without the last `/` of the configured URL is written, because it is not the same text. The standing decision already allows the host of a literal. This is for information.
- **Commands that do not end:** none found. A method with 800 conditions and a chain of 150 own methods took 9.6 s for the three commands.
- **Documentation:** the skill says "These rules are missing, not wrong". For the diagrams this is not true in F-1.2, F-1.4, F-1.6 and F-1.7. The skill also does not say that stops in a `switch` section are not drawn; only the test plan says so.

## Not checked

- The full `tests/arch-ontology` suite: my run hit its 400 s limit and gave no result. I did not confirm the 237 tests or the one known failure. `tests/code-review` and `tests/software-factory` pass. I did not run `tests/sdd-implementation`.
- The comparison with the page made by hand, and the scan time on the large codebase.
- The diagrams in a browser. I read the SVG as text.
- The domain layer beyond exit codes and the search for values.
- The generated example files, except the behaviour layer of one sample.
- The gate-check tables of Phases 01 to 04, row by row.
