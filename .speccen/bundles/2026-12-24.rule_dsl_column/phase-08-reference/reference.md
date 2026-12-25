---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: "Technical reference of the rule DSL column: a formal text next to the STE sentence of each business rule, with its limits"
---

# Rule DSL column — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

> This is the reduced view. [reference.html](./reference.html) is the full, authoritative reference, with the diagrams.

Each business rule of the system ontology now has a formal text next to its plain sentence. When the toolkit is not sure, the rule says why it has no formal text.

**Facts:** 46 planned tests, all pass; 184 mutants, all killed; 38 / 40 example rules with a DSL text; 7 reviews; the last: approved, with open findings; commit range of code and tests a3074a8..072ed15.

**Not yet true for all code:** six less usual or rare forms give a wrong text. The decisions are not reviewed. See Known limits.

Specification: [specification.html](../phase-04-specification/specification.html)

## At a glance

The system ontology holds each business rule as a record. Before this change, a record had a sentence in Simplified Technical English (STE) and the condition as the programmer wrote it.

Now each generated rule also has a second, formal text: the **DSL text**. A script can check it. When the facts do not give one certain text, the rule has a reason instead. The record keys are `dsl` and `dsl_gap`.

*STE sentence (existed)*

```text
`BookingManager.Book` calls `BillingManager.Invoice` only when `price > 0` is true.
```

*DSL text (new)*

```text
on BookingManager.Book
when price > 0
call BillingManager.Invoice
```

Conditions and values are CEL (Common Expression Language), a public standard. Only the statements are our own.

The promise is: a DSL text is never wrong. **The promise does not hold for six less usual or rare forms of C#.** [Known limits](#what-is-wrong-missing-or-slow) shows each one.

## Where the change lives

*Diagram (drawn in reference.html):* L1 context. The Architect runs the rule skills. The skills read the C# codebase and the data store facts, and write ontology files that the Architect and agents read.

L1. The skills read the same sources as before. The new part is the output: each rule now has a formal text, or a reason why it has none.

## The parts

*Diagram (drawn in reference.html):* L2 parts. Four shared modules and the grammar file in skills/arch. The domain skill and the behaviour skill load them. The data store skill and the Ossie export are not touched.

L2. Both rule skills write one language, because both load the same writer and checker. The data store layer and the Ossie export are out of scope.

| Part | Task | Size (lines with text) |
|---|---|---|
| `rule_dsl.py` | The checker. It accepts or refuses a DSL text. It has its own parser for a part of CEL. | 585 |
| `rule_dsl_text.py` | The writer. It makes the text of a rule from its facts, or gives the reason. | 1189 |
| `csharp_path.py` | The reader of C# statements. It gives the conditions, loops and exits on the path to a statement. | 788 |
| `rule_model.py` | The rule model. It now has 17 kinds in 3 families. | changed |
| `rule-dsl.md` | The reference of the grammar, the conversion, the limits and the examples. | new |

## From C# or SQL to two columns

*Diagram (drawn in reference.html):* L3 components. C# source and SQL text go through the scanners, the path reader, the models, the writer and the checker into a record with two texts, shown as two columns.

L3. The accent line is the call path to the second column. The STE sentence comes from `explain()` in each model, as before.

Both layers call `rule_dsl_text.text` next to the place where they make the STE sentence. The writer converts the conditions and checks its own result. The scanners give it facts that a record does not hold, such as the path to a statement.

The additive record keys `earlier`, `shared_with`, `falls_through`, `filter` and `chained` keep a text exact. No rule id changes.

A rule that the code holds at more than one place gets one text only when the places agree. `merge` does this. If they do not agree, the rule has a gap.

## One rule, from source line to DSL text

The rule is real: `gate:BookingManager.Book->BillingManager.Invoice#2425a422` of the example codebase.

*examples/components-ontology/src/Managers/BookingManager.cs, lines 34 and 47 to 51*

```text
        if (request.Quantity > 10) throw new ArgumentException("at most 10 seats per booking");   // line 34
        ...
        if (price > 0)                                                                             // line 47
        {
            // A Manager calling another Manager: IDesign does not allow it; the ontology flags it.
            await _billing.Invoice(booking.Id);
        }
```

*Diagram (drawn in reference.html):* L4 sequence of one run for the gate at BookingManager.cs line 47, from the scan to the checked DSL text.

L4. Solid lines are calls. Dashed lines are returns. The calls in the accent colour touch code that this change added or changed.

| Step | What it gives |
|---|---|
| Path to the call | `[{line: 47, terms: [[false, "price > 0"]]}]` (not negated) |
| Path to the check at line 34 | empty: the check has its own `reject` rule |
| Record | `condition: price > 0`, file `Managers/BookingManager.cs`, line 47 |
| DSL text | `on BookingManager.Book` / `when price > 0` / `call BillingManager.Invoice` |

The text does not repeat the check of line 34. That check is the rule `reject:BookingManager.Book#7f171a30`:

```text
on BookingManager.Book
require !(request.Quantity > 10) else throw ArgumentException
```

The text also does not show the `try` block at lines 38 to 46. A text does not show an exception that another call throws.

## Why “never guess” needs the path to a statement

The two methods below differ in one word. The toolkit gave these results for them in a test codebase.

*Diagram (drawn in reference.html):* Two methods that differ only in one return. The STE sentences say the same. The DSL text of B has a when line.

A formal text claims the full condition. Without the path to the statement, A and B get the same text, and the text for B is false.

A third form, `if (order.Total > 1000) { if (hold) return; }` before the write, gives no text. The reason is: “The code at line 64 can leave before this statement.” (64 is the line in that test codebase.)

The first version searched the method with text patterns. Review 1 found seven HIGH defects. After that review, `csharp_path.py` reads the statements of the method. A text states a condition only when each step from the start of the method to the statement has a known form.

### Certain forms, not uncertain forms

*Diagram (drawn in reference.html):* A list of bad forms lets an unknown form through to a text. A list of certain forms turns an unknown form into a gap.

The difference is where an unforeseen form goes. A wrong text looks as true as a right one. A gap says that the toolkit does not know.

The writer converts a closed list of C# and SQL forms. The path reader gives a text only for known statement forms. A lambda is certain only for a named list of methods.

The rule is not applied everywhere. `csharp_path.py` finds a list with its own condition from a list of method names such as `Find`, `Take` and `Except`. Some of the known limits are also places where a pattern accepts too much.

## Statements, conditions and gaps

A text has one statement on each line. An indented line belongs to the line above it. The first line says what the rule is about.

| Line | Meaning |
|---|---|
| `on Component.Operation`, `on Entity.insert` | what starts the rule |
| `every Role.operation:` | the rule applies to all of them |
| `states Entity.property: value, value [held in table]` | the known states of a property |
| `show Entity where condition`, `index name covers Entity where condition` | a filter that hides rows; a filtered index |
| `allow A -> B`, `deny A -> B` | which layer can call which layer |
| `when condition`, `require condition else outcome` | a condition; a check that can end the operation |
| `call [name =] Component.Operation[(args)]` | a component call; the name holds the result |
| `set Entity.property = value`, `publish Message`, `do action` | a change, a message, a named action |
| `on exception Type:`, `on fault name:`, `always:` | what occurs after a call |
| `route [value]`, `lookup name by value` | choose one line |
| `atomic:`, `not atomic:`, `in order:`, `for each x in list:` | how lines below belong together |
| `unknown: skip` | what occurs when a value is missing |

### Examples from the example pages

*examples/components-domain-ontology/ontology/domain/harbour_events/entities/Invoice.md (from a SQL check)*

```text
every Invoice:
  require organisation_id != null || booking_id != null else stop
```

*examples/components-domain-ontology/ontology/domain/harbour_events/entities/Event.md*

```text
every Event:
  require ends_at > starts_at else stop
```

*examples/components-domain-ontology/ontology/domain/harbour_events/entities/Invoice.md (a database default)*

```text
on Invoice.insert
when !has(Invoice.created_at)
set Invoice.created_at = now()
```

*examples/components-domain-ontology/ontology/domain/harbour_events/entities/Event.md (a state change)*

```text
on EventAccess.SetStatus
when status == "published"
set Event.StatusCode = "published"
```

*examples/components-domain-ontology/ontology/domain/harbour_events/entities/Event.md*

```text
states Event.StatusCode: "published" held in events.event_status
```

*examples/components-domain-ontology/ontology/domain/harbour_events/entities/Event.md (a filtered index)*

```text
index event_upcoming_idx covers Event where status_code == "published"
```

*examples/components-behaviour-ontology/ontology/behaviour/harbour_events/operations/BookingManager.Book.md (a sequence)*

```text
on BookingManager.Book
call SeatingEngine.Assign
  on exception NoSeatsLeftException:
    call BookingAccess.Cancel
    throw
```

*examples/components-behaviour-ontology/ontology/behaviour/harbour_events/operations/BookingManager.Book.md (from [Range(1, 10)])*

```text
every BookRequest:
  require Quantity >= 1 && Quantity <= 10 else stop
```

*examples/components-behaviour-ontology/ontology/behaviour/harbour_events/operations/BookingManager.Book.md (a derived argument)*

```text
on BookingManager.Book
call price = PricingEngine.Price
call BookingAccess.Create(price: price)
```

### Conditions in CEL

| Permitted | Example |
|---|---|
| compare | `total > 1000`, `status in ["a", "b"]` |
| join | `a && b`, `a \|\| b`, `!a`, `a ? b : c` |
| calculate | `total - paid`, `price * 2` |
| lists | `lines.size()`, `lines.all(l, l.open)`, `lines.exists(l, l.open)` |
| texts | `code.startsWith("HB-")`, `code.matches("^[A-Z]+$")` |
| missing values, times | `closedAt == null`, `has(order.closedAt)`, `duration("744h")` |

The checker reads only the part of CEL that rules need. It refuses all other forms. There is no range: write `total >= 0 && total <= 500`.

For a SQL check, a text ends with `unknown: skip` when a compared column can be missing, because the database then accepts the row. A text from C# has no such line.

### A gap and its reason

Two of the 40 example rules have no text. Both pass the time of `_clock` to a call.

```text
derive:EventManager.ListUpcoming->EventAccess.SessionsAfter.moment
  `_clock.Now(…)` has no certain form in the DSL.

derive:InvoicingEngine.Compose->BillingAccess.CreateInvoice.issuedOn
  `_clock.Today(…)` has no certain form in the DSL.
```

### Run the checker

Run it on a text file with one rule, or on a `domain.json` or `behaviour.json`. The checker needs only the Python standard library.

```text
python skills/arch/rule_dsl.py <file>

# on the two example files
23 rules: 23 with a DSL text, 0 with a reason, 0 wrong
17 rules: 15 with a DSL text, 2 with a reason, 0 wrong

# on a text file with `require 0 <= x <= 5 else stop` in line 2
line 2: '<=' follows another comparison: write two comparisons with &&, or use parentheses
```

Exit codes: 0 when all texts are right, 1 when a text is wrong, 2 for a wrong use.

## Service contracts and component APIs

**There is no business service contract.** This is a set of scripts. No interface is registered as a service, and no external consumer calls one. The boundary for a user is the skill run and the files that it writes.

The layers load the shared modules by path and call the functions below. These are the component API.

| Function | Caller | Purpose |
|---|---|---|
| `rule_dsl_text.text(rule, **facts)` | both models | `{"dsl": …}` or `{"dsl_gap": …}`, never both |
| `rule_dsl_text.merge(have, new, places)` | both models | one result for a rule at two or more places |
| `rule_dsl_text.markdown(rules)`, `fenced(dsl, pad)` | both models (`fenced`: domain) | the texts as a fenced block on a page |
| `rule_dsl_text.explanation(rule)` | both models | the STE sentences of the five new kinds |
| `from_csharp(text, …)`, `from_sql(text)` | inside the writer | a condition as CEL, or `Gap` |
| `rule_dsl.check(text)`, `parse(text)` | the writer, the command line | the problems of a text |
| `csharp_path.Body(src, span).path(offset, …)` | both scanners | conditions and exits before a statement, or a gap |
| `Body.stops`, `Body.settled` | domain scanner | can a loop end early; does one statement always run first |
| `Body.ending(brace)` | behaviour scanner | how a block ends |

### Data, errors, security, dependencies

- Data: two optional keys on a record of `speccen.ontology.rules/1`. A file without them stays valid, and the view shows “—”.
- Errors: a form that the writer does not know is not an error. It gives a gap. A text that the checker refuses also becomes a gap.
- Security: the inspect scripts write nothing when a file would contain a configuration value. They end with exit code 4. That check now also finds values with backslashes or changed white space.
- Dependencies: none new. The modules use the Python standard library only.
- Deployment and monitoring: not applicable. The scripts ship as files of the plugin.

## Key decisions and rejected alternatives

No decision here is settled. A delegate made all of them. All 52 delegated decisions are `DELEGATED`. All 9 ADRs are `PENDING`. The Architect can adopt or override each one.

The records name each alternative. Where a record gives no reason against it, the second column is the reading of this reference.

### A rule has `dsl` or `dsl_gap`

Delegated decision [DD-4](../decisions.md#dd-4): **DELEGATED**, not reviewed (material, unconfirmed). ADR [dsl_or_dsl_gap](../adrs/2026-12-24.dsl_or_dsl_gap.md): **PENDING**.

Proposed: two optional keys. A generated rule has exactly one of the two.

| Alternative that was not taken | Why not (reading of this reference) |
|---|---|
| One key that is an object | Each reader must open the object to find out if there is a text. |
| Only a line in “Needs attention” | The reason is not next to the rule. |

**Verdict:** Required: the brief asks that a rule says why. The shape with two keys is a placement choice.

### Four statements for the state kinds

Delegated decision [DD-5](../decisions.md#dd-5): **DELEGATED**, not reviewed (material, unconfirmed). ADR [statements_for_state_kinds](../adrs/2026-12-24.statements_for_state_kinds.md): **PENDING**.

Proposed: `states`, `show`, `index` and `depends on`. The brief permits an additive extension of the grammar.

| Alternative that was not taken | Why not (reading of this reference) |
|---|---|
| A gap for these three kinds | A lifecycle, a filter and a state-dependent rule would never have a text. |
| `require P in [a, b]` | The record says that this would claim a check that the code does not do. |

**Verdict:** Required to give these kinds a true text. The names and forms of the statements are a choice. A later layer must use them.

### An own checker for a part of CEL

Delegated decision [DD-7](../decisions.md#dd-7): **DELEGATED**, not reviewed (material, unconfirmed). ADR [own_cel_checker](../adrs/2026-12-24.own_cel_checker.md): **PENDING**.

Proposed: an own parser in `rule_dsl.py`. Recorded results of the official parser are a test fixture.

| Alternative that was not taken | Why not (reading of this reference) |
|---|---|
| The official runtime in the tests | The brief permits no new dependency, also not for tests. |
| No check of conditions | A wrong condition could enter a record unseen. |

**Verdict:** Required by the limit on dependencies. The cost is a second parser that needs care. The run records random checks against the official parser outside the repository. The reviews could not repeat them.

### Missing values

Delegated decision [DD-8](../decisions.md#dd-8): **DELEGATED**, not reviewed (material, unconfirmed). ADR [missing_values_in_the_dsl](../adrs/2026-12-24.missing_values_in_the_dsl.md): **PENDING**.

Proposed: a text from a SQL check ends with `unknown: skip` when a column can be missing. A C# text has no such line.

| Alternative that was not taken | Why not (reading of this reference) |
|---|---|
| A `!= null` test in every condition | The text would claim a test that the source does not have. |
| Ignore the difference | A reader would think that the database refuses a row that it accepts. |

**Verdict:** Required for correctness on the SQL side. The C# side is only documented, not solved: read a comparison as C# does.

### The conversion never guesses

Delegated decision [DD-9](../decisions.md#dd-9): **DELEGATED**, not reviewed (material, unconfirmed). ADR [conversion_never_guesses](../adrs/2026-12-24.conversion_never_guesses.md): **PENDING**.

Proposed: a closed list of forms. All other forms give a gap that names the form. Only `!x`, `==` and `!=` are turned around.

| Alternative that was not taken | Why not (reading of this reference) |
|---|---|
| Convert by the most likely meaning | A wrong text looks the same as a right text. |
| Keep the raw text inside the DSL | The checker and a comparison could not read it. |

**Verdict:** Required for correctness. The aim is not fully reached: F-7.1 to F-7.6 give wrong texts.

### Facts that keep a text exact

Delegated decision [DD-13](../decisions.md#dd-13): **DELEGATED**, not reviewed (material, unconfirmed). ADR [facts_that_keep_a_text_exact](../adrs/2026-12-24.facts_that_keep_a_text_exact.md): **PENDING**.

Proposed: additive keys, only where they apply. No id changes. Where the facts still do not hold the full condition, the rule has a gap.

| Alternative that was not taken | Why not (reading of this reference) |
|---|---|
| Leave the facts as they are | A text after an `else if` would miss the earlier conditions. |
| A gap for every gate and catch | The two most common kinds of integration rule would have no text. |

**Verdict:** Required for correctness. The key names and their places in the record are a choice.

### Read the statements of a method

Delegated decision [DD-18](../decisions.md#dd-18): **DELEGATED**, not reviewed (marked not material). No ADR: local.

Proposed: a small parser reads the statements of the method body. A `case` section sees only its own statements.

| Alternative that was not taken | Why not (reading of this reference) |
|---|---|
| Add more forms to the list of exits | The record says that this way failed. |

**Verdict:** Required for correctness. It replaced the approach that gave the first wrong texts. It is a text reader, not a compiler.

## Deviations from the plan

There are five deviations. All have the reach `local`. The delegate approved all of them; the Architect did not review them. The full records are in the [implementation phase](../phase-05-implementation/phase.md#deviations).

| # | Planned | What was done, and why | Decision |
|---|---|---|---|
| 1 | a marker `chained` for `else if` | The text states the full path to a statement. A marker covers one form only. A write after an early `return` would get a false text. | DD-17 |
| 2 | tests T-26 to T-30 | Own searches found more wrong texts. T-31 and T-32 are new, and both layers got stricter facts. More rules have a gap. | DD-33 |
| 3 | a file list without `scan_csharp.py` and `rule_model.py` | A pattern in an attribute lost a space before the writer got it. Both files changed. | DD-40 |
| 4 | a file list without `behaviour_model.py` | The writer also gets the properties of the base classes of a request. T-45 is new. | DD-48 |
| 5 | a file list without `rule-dsl.md` | One more sentence about `depends on` in “What a text does not say”. | DD-51 |

## How it was proven, and what the reviews found

The plan has 46 tests, T-1 to T-46, in `tests/arch-ontology/test_rule_dsl.py`. All 46 pass. The record shows 184 of 184 mutants killed. Review 7 ran all 197 tests of `tests/arch-ontology`: all passed.

Each planned test was red first. Some inputs that came later in a test were not seen red first. The implementation record names them.

### The seven reviews

| Review | High | Medium | Low | Info | What the repair after it did | Tests |
|---|---|---|---|---|---|---|
| 1 | 7 | 8 | 4 | 0 | a reader for C# statements replaced text patterns | T-21 to T-25 |
| 2 | 5 | 4 | 8 | 0 | a text needs a certain object, component and order | T-26 to T-32 |
| 3 | 1 | 3 | 6 | 1 | commas, comments, white space, a closed list for lambdas | T-33 to T-37 |
| 4 | 1 | 2 | 1 | 0 | filtered lists and save hooks | T-38 to T-41 |
| 5 | 1 | 1 | 3 | 1 | an index no longer stops the scan; kept rows | T-42 to T-45 |
| 6 | 1 | 1 | 2 | 1 | a lambda after `=>` no longer stops the scan | T-46 |
| 7 | 0 | 3 | 4 | 0 | no repair: APPROVED | — |

The counts are the findings of each review report. No review found a CRITICAL finding. The full reports are in [the retrospective](../phase-07-retrospective/summary.md).

The Architect did not review the draft pull request yet.

## What is wrong, missing or slow

**A DSL text can be wrong for the six forms below.** They are open. All six are older than the last repair. Review 7 reproduced each one.

| Finding | One-line example | What the text says | Truth in the code |
|---|---|---|---|
| F-7.1 (medium) | `string x = order.Name?.Trim(), y = b ?? throw new InvalidOperationException();` | `require x != null` | `x` can be null; `y` has the check |
| F-7.2 (medium) | `catch (PaymentFailedException) { await _mail.Send(1); await this._orders.Cancel(1); throw; }` | the handler has no cancel | the order is cancelled |
| F-7.3 (medium) | `else try { await _audit.Log(1); } catch (Exception) { order.Total = 1; } await _reviews.Flag(1);` | `ReviewAccess.Flag` is in the `other` branch | the call always occurs |
| F-7.4 (low) | `case 1: var v = a ? default : order.Id; await _mail.Send(v); break;` | `other:` sends the mail | `case 1` sends the mail |
| F-7.5 (low) | `else if (other) await _reviews.Flag(1);` | `other: call ReviewAccess.Flag`, which reads as “all other cases” | only when the variable `other` is true |
| F-7.6 (low) | `} #region rest` (on its own line) before `else { await _shipping.Ship(1); }` | a route without `other` | shipping occurs in the other cases |

Full inputs and places are in [review 7](../phase-07-retrospective/retrospective-7.md). Review 7 also records F-7.7: the tests do not have these inputs.

### What a text does not say

A text is one rule. Another rule of the same operation can stop it before.

- In the behaviour layer, an `if` that only throws or returns has its own `reject` rule. Other texts do not repeat it, also when that rule has no certain form.
- A `reaction` does not repeat the exits of its state change.
- A text does not show a condition inside a method that this method calls, or a loop around the statement.
- It does not show how another method made the list of a loop, or what a called method or lambda changes.
- It does not show an exception that another call throws. In a handler it shows only the component calls and the last `throw`.
- A `route` holds only component calls. It does not show a `throw`, a `return`, a loop or a write of the same branch.
- `depends on` says which values the code compares. It does not say when the comparison runs.
- A validator text has only the `RuleFor` checks. A SQL text comparison follows the collation of the database.

### Missing parts

- No scanner finds the five new kinds: `failure`, `transaction`, `permission`, `limit` and `correction`. The model, the STE sentences and the DSL text are ready. Tests prove them, not the examples.
- The toolkit holds only rules that the code has, not rules that a person wants. There is no diagram of a rule yet.
- Older defects outside this change stay: one input file does not end within 8 s (F-6.2), and some later statements get no rule (F-6.3).

### Speed

| Measure | Result |
|---|---|
| Scan of a large codebase, both layers (last repair) | no error; 7 to 8 % slower than at `a3074a8` |
| 13 large files (review 7) | 1.0 to 2.3 times the time before; the longest scan is 11.3 s (7.5 s before) |

The first figure is for a whole codebase. The second is for single large files. A large or unusual file can cost much more than 8 %.

## References

| Source | What |
|---|---|
| [specification.html](../phase-04-specification/specification.html) | what the change set out to build: 12 requirements and their scenarios |
| [decisions.md](../decisions.md) | 52 delegated decisions and the fence records |
| [adrs/](../adrs/) | 9 ADRs, all pending |
| [phase-05](../phase-05-implementation/phase.md) | what was built, six repairs, deviations, test runs |
| [phase-07](../phase-07-retrospective/summary.md) | seven reviews |
| [phase-06](../phase-06-close-out/summary.md) | audience documents and results |
| [test-register.md](../test-register.md) | the 46 tests and their state |
| `skills/arch/rule-dsl.md`, `rule-model.md` | the grammar, the conversion, the limits and the record format |
| `skills/arch/rule_dsl.py`, `rule_dsl_text.py`, `csharp_path.py` | the checker, the writer, the statement reader |
| `examples/components-domain-ontology/`, `components-behaviour-ontology/` | the example output with two columns |

Commits: base `a3074a8`; the last commit with a change to code or tests is `072ed15`.
