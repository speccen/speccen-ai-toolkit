---
type: Reference
kind: rule-dsl
description: The rule DSL of the system ontology — the statements, the conditions in CEL, how a text is made from C# or SQL, and what a text does not say
---

# The rule DSL

A rule in the system ontology has two texts. The first is Simplified Technical English, for all people.
The second is the rule DSL. It says the same formally, so that a person or a script can compare, check
and search rules. The key `dsl` of a rule holds this text ([`rule-model.md`](rule-model.md)).

- `rule_dsl.py` is the parser. It accepts or refuses a text, and each message names the line.
- `rule_dsl_text.py` makes the text from the facts of a rule. It never guesses: a form that it does not know gives a
  gap. The scanner reads C# as text and is not a compiler, so a text can still be wrong. The rule names its place in the
  code. Compare the text with that code before an important decision.
- `csharp_path.py` reads which conditions a C# method has around and before a statement.

To check a text file, a `domain.json` or a `behaviour.json`:

```
python rule_dsl.py <file>
```

## Statements

Each line has one statement. An indented line belongs to the line above it. Use spaces, not tabs. A
comment starts with `//`. In this table, `[ ]` is optional.

The first line is one of these. A rule has only one.

| Statement | Meaning |
|---|---|
| `on Component.Operation[(args)]` | what starts the rule: an operation, a message, or a change of an entity (`on Order.insert`, `update`, `delete`, `save`) |
| `every Role.operation [except names]:` | the rule applies to all of them |
| `states Entity.property: value, value [held in table]` | the known states of a property; the table holds the full list |
| `show Entity where condition` | a query gives only the rows for which the condition is true |
| `index name covers Entity where condition` | the index holds only these rows; it does not hide the other rows |
| `allow A -> B`, `deny A -> B` | A can call B, or cannot |

The other lines:

| Statement | Meaning |
|---|---|
| `when condition` | the full rule applies only if this is true; permitted only directly after the first line |
| `when condition:` | the lines below apply only if this is true |
| `require condition [else outcome]` | this must be true; with an outcome, the operation ends there |
| `route [value]` | choose a line: `case: statement`, and `other: statement`; the first case that is true is used |
| `let name = value` | calculate a value |
| `lookup name by value` | choose a value from lines such as `< 60: "low"`; the first line that fits is used, and `other:` is the last line |
| `call [name =] Component.Operation[(args)]` | call a component; the name holds the result |
| `in order:` | the order of the lines below is part of the rule |
| `for each x in list [where condition] [order by value]:` | do the lines below for each item |
| `poll call every time until condition` | call again until the condition is true |
| `wait time` | wait |
| `in background:` | the caller does not wait for the lines below |
| `on fault [names]:`, `on exception [types]:` | what occurs when a call returns a fault or throws an exception |
| `on success:`, `always:` | what occurs after a call without an error, and after each call |
| `retry n wait time [step time]` | call again, n times at most; each wait is one step longer |
| `atomic:`, `not atomic:` | the lines below succeed or fail together, or they do not |
| `lock name else outcome:` | only one caller at a time |
| `set Entity.property = value` | change a value |
| `publish Message[(args)]` | send a message |
| `do action[(args)]` | a named action |
| `log text` | write a line to the log |
| `depends on Entity.property[: values]` | the operation acts differently for these values |
| `unknown: apply`, `skip`, `stop`, `use value` | what occurs when a value is missing; for a check of the database: when the result of the check is unknown |

An outcome is the name of a fault, `throw X`, `return x`, `ignore`, `skip` or `stop`. An outcome can also be a
statement: `throw`, `return`, `skip`, `stop`, `ignore`.

## Rules for writing

1. A fault or an exception stops the operation and goes to the caller. Write only what is different.
2. `require` with `else` ends the operation. Without `else`, it reports a problem and the rule continues.
3. A rule has one first line. To send a message and to handle it are two rules.
4. The order of the lines has a meaning only in `in order:`. A call that needs the result of another call
   comes after it.
5. A condition only reads values. Write a call to a component as a `call` statement.
6. A handler below a call belongs to that call. A handler at the level of the calls belongs to all the calls
   above it. In a handler, `throw` without a name throws the same exception again. A handler without
   `throw` stops the exception.
7. In `every`, in `index` and in a value that the database calculates, a name without a prefix is a property or a
   column of the entity. In the rule of a validator, a name that the request does not have is a member of the validator.
8. `stored` is the row as the database holds it now.
9. Each function and each action needs a definition. The ones that the ontology uses are below.

## Conditions and values

A condition or a value is standard CEL (Common Expression Language, <https://cel.dev>). The parser reads the
part of CEL that rules need, and refuses all other forms.

| Permitted | Example |
|---|---|
| compare | `total > 1000`, `status == OrderStatus.Paid`, `status in ["a", "b"]` |
| join | `a && b`, `a \|\| b`, `!a`, `a ? b : c` |
| calculate | `total - paid`, `price * 2` |
| lists | `lines.size()`, `lines.all(l, l.open)`, `lines.exists(l, l.open)`, `lines.filter(l, l.open)`, `lines.map(l, l.price)` |
| texts | `code.startsWith("HB-")`, `code.endsWith("x")`, `code.matches("^[A-Z]+$")` |
| missing values | `closedAt == null`, `has(order.closedAt)` |
| times | `duration("744h")`; CEL has no days |

These forms are different from other languages:

- There is no range. Write `total >= 0 && total <= 500`, not `0 <= total <= 500`.
- You can compare whole and decimal numbers, but you cannot add them together.
- `size()` of a text counts characters. C# counts some characters, such as emoji, as two.

### Functions and actions

| Name | Meaning |
|---|---|
| `now()` | the time now; in UTC when it comes from `UtcNow` |
| `isEmailAddress(x)` | the test that the validation framework of the code does for an e-mail address |
| `getdate()`, `getutcdate()`, `sysdatetime()`, `sysutcdatetime()`, `sysdatetimeoffset()` | the SQL Server functions for the time now |
| `newid()`, `newsequentialid()`, `gen_random_uuid()` | the database functions for a new unique id |
| `keepRow(Entity)` | an action: the row stays in the table |
| `newValue(Entity.property)` | an action: the database gives the property a new value |

## Missing values

In CEL, a comparison with a missing value is an error. C# and SQL do not agree with each other or with CEL:

- **SQL check:** the result is unknown, and the database accepts the row. The text then ends with
  `unknown: skip`. It does not have this line when no compared column can be missing.
- **SQL filter:** the row is not in the index.
- **C#:** `order.ClosedAt > start` is false for a missing `int?` or `DateTime?`, and `==` with `null` is
  permitted. The text does not show this. Read a comparison from C# as C# does it.
- **Request checks:** most checks accept a missing value. The text shows it: `Name == null || Name.size() <= 20`.

## From code to a text

The names in a text are the names in the code or in the database, also local variables. The conversion parses
the condition and permits only known forms. For all other forms the rule has the key `dsl_gap`, with a
sentence that names the form. A rule has `dsl` or `dsl_gap`, never both.

| Code | DSL |
|---|---|
| `order!.Status is null` | `order.Status == null` |
| `!lines.Any()`, `lines.Any(l => l.Open)`, `lines.All(l => l.Open)`, `lines.Count()` | `!(lines.size() > 0)`, `lines.exists(l, l.Open)`, `lines.all(l, l.Open)`, `lines.size()` |
| `10m`, `1_000L` | `10.0`, `1000` |
| `string.IsNullOrEmpty(x)`, `x.HasValue` | `x == null \|\| x == ""`, `x != null` |
| `status is OrderStatus.Paid or OrderStatus.Closed` | `status == OrderStatus.Paid \|\| status == OrderStatus.Closed` |
| `DateTimeOffset.UtcNow` | `now()` |
| `([Total]>=(0) AND [Total]<=(500))` | `Total >= 0 && Total <= 500` |
| `(status)::text = ANY (ARRAY['a'::text, 'b'::text])`, `status IN ('a','b')` | `status in ["a", "b"]` |
| `a BETWEEN 1 AND 5`, `a <> 1`, `a IS NOT NULL` | `a >= 1 && a <= 5`, `a != 1`, `a != null` |

These forms give a gap: `?.`, `??`, a cast, `new`, `await`, a text with `$"…"`, `Contains`, all other method
calls, `LIKE`, `CASE`, `CURRENT_DATE`, `CURRENT_USER`, and all other database functions.

A guard that ends an operation becomes `require !(…) else …`. The conversion turns around only `!x`, `==` and
`!=`, because the opposite of `a > b` is not always `a <= b`.

**The path to a statement.** `csharp_path.py` reads the statements of the method. A text has the conditions that the
method writes around the statement, and the exits before it. A text exists only when each step from the start of
the method to the statement has a known form.

| Code around or before the statement | DSL |
|---|---|
| `if (a) { … } else if (b) { here }` | `when !a && b` |
| `case Status.Paid: case Status.Sent: here` | `when status == Status.Paid \|\| status == Status.Sent` |
| `if (a) { … return; }`, also with `break` or `continue` in a loop | `when !a` |
| `if (a) throw new NotFound();` | `require !a else throw NotFound` |
| `var x = Find() ?? throw new NotFound();` | `require x != null else throw NotFound` |

These forms give a gap: a `case` with the name of a type, an exit in an inner block, a `default`, a `catch` block, a local function, `goto`, `#if`, a loop
or a list with its own condition, and `? :`, `??`, `?.`, `&&`, `||` or a `switch` expression before the statement. A
`case` gives a gap when an earlier `case … when` can take the same value. A `?? throw` gives a `require` only when the value
before it is one name, call or index with its members: a lambda, a query, a calculation or a second variable gives a gap. A lambda gives a gap when it is not an
argument of a method that is known to run it, because the method then does not show when it runs. The known methods are
`Select`, `SelectMany`, `ForEach`, `ForEachAsync`, `Where`, `Any`, `All`, `Count`, `First`, `FirstOrDefault`, `Single`,
`SingleOrDefault`, `Sum`, `Min`, `Max`, `Average`, `OrderBy`, `OrderByDescending`, `GroupBy`, `ToDictionary`, `Run`, `StartNew`, `Invoke`,
`Execute`, `ExecuteAsync`, `ExecuteInTransaction` and `ExecuteInTransactionAsync`, when the codebase has no own method with
that name and a parameter. A `throw` in the head of a loop, an `if`, a
`switch` or a `using` gives a gap for the code after it, and so does a call of a method with the name `Throw`. A `throw`
in a lambda also gives a gap for the code after it, because the method that gets the lambda can run it.

A loop, or a lambda for each item, has a gap when the method itself decides which items the list has: with a filter
such as `Where`, `Take`, `First` or `Except`, an index, a choice between two lists, a second value for the variable, or
a call such as `Add` or `RemoveAll`. This is also true when that code is in an earlier statement. `Select`, `OrderBy`,
`Include` and `GroupBy` keep each item. A `for` has a text when it counts to a number, or takes each item of a list.

Some kinds have more reasons for a gap:

| Kind | Gap |
|---|---|
| `invariant` | in code: the check throws nothing, or a `catch` of the method can take the exception. In the database: the check is off. In EF Core: the text of the check has more than one part |
| all kinds in the domain layer, for a rule from a method | the method does not show which entity the object is: it can be a request or a view model with the same property |
| all kinds with a condition from C# | the codebase declares its own `HasValue`, `Any()`, `All()`, `Count()`, `StartsWith()` or `EndsWith()`, and the condition uses that name; a text between quotes has more than one line |
| `lifecycle` | none; the text leaves out a state that only an uncertain write or a check that refuses it shows |
| `transition` | the method gives the parameter another value |
| `side-effect`, `visibility` | an `if` around the EF Core configuration, or a configuration of an owned type; a C# default that EF Core calculates one time; in a save hook: a write after the save, on a new object, on rows that do not certainly come one by one from all `Entries()` of the same context, or in a loop that can stop before its last row, or a soft delete that does not always keep the row |
| `state-dependent` | the method also compares the state in a form that the scanner does not read |
| `reaction` | the state change does not always occur before the event, or another change of the state is between them |
| `sequence` | an earlier `catch` of the same `try` can take the exception; a `throw` or a `try` in the `try`; a call in the handler that can use a component and that the record does not hold, also in the form `this._orders.Cancel(…)`; a component in the `try` that the record does not hold; a `try` that does not wait for the call |
| `gate`, `route`, `sequence`, `derive` | the method has its own variable with the name of the component |
| `route` | a branch has a call that can use a component and that the record does not hold; the condition of a branch is only the name `other` or `unknown`, which are words of the DSL |
| `derive` | two operations with one name have different parameters; the value is more than the result of the call, or the name gets another value in the method |
| `reject` | a request check in a `When`, an `Unless`, a `RuleSet` or an `if`; a `throw` that a `catch` of the method can take; `[Range(1, 5)]` on a `decimal` or a `double`, because .NET rounds the value first; a pattern that .NET can stop before the end; `Now`, `Today` or `UtcNow` in a validator; a name in a validator that is also a property of the request |

In a branch and in a handler, these forms also count as a call that can use a component:

- an own method or a delegate without a bracket, such as `Select(Refund)`, also when a variable holds it
- a delegate from a list, such as `undo.Pop()()`
- a property of a component, such as `_unit.Shipping`, when its type is not certainly a plain value
- a member of a base class that is not a method of .NET, such as `Mediator.Send(…)`

Other code does not count, and the rule keeps its text. The text does not show that code:

- a call on a `DbContext`, also of its own method, on a row, or on a transaction of the context
- a call on a usual class of .NET, or on a field or parameter with a type that is not in the codebase
- a property of a component that is a plain value, such as `_pricing.Rate`
- a method that the code adds to an event or removes from it
- in a `try`: each call that does not use a component by its name

**What a text does not say.** A text is one rule. Another rule of the same operation can stop it before:

- In the behaviour layer, an `if` that only throws or returns has its own `reject` rule. The other texts of the
  operation do not repeat it, also when the condition of that rule has no certain form.
- A `reaction` does not repeat the exits of its state change.

A text does not show a condition in a method or a local function that this method calls, a loop around the statement (also when a
`break` stops it for the next items), or how another method made the list of the loop. It does not show what
such a method, or a lambda, changes itself. It does not show an exception that another call throws, and in a handler it shows only the
calls to components and the last `throw`. The text of a validator has only the checks of `RuleFor`. In a pattern, `\w` and `\d`
have the meaning of .NET, with the letters and digits of all languages. `HasValue`, `Any()`, `All()`, `Count()`, `StartsWith()`
and `EndsWith()` have the meaning of .NET too: a type of another library can give them a different one. A name has the value that it has at that
line of the code. In a `route`, `skip` says that the line calls no component.
`depends on` says that the code of the operation compares the property with these values. The comparison can be in a lambda or a
local function, and the text does not show when that code runs.
A `route` holds only the calls of components: it does not show a `throw`, a `return`, a loop or a write of the same branch.
A comparison of two texts in a SQL check follows the collation of the database: SQL Server often reads `'a'` and `'A'` as equal.

## Examples

A gate: one call has a condition.

```text
on OrderManager.Place
when order.Total > 1000
call ReviewAccess.Flag
```

A guard and a state change.

```text
on OrderAccess.Submit
require order.Status == OrderStatus.Draft else throw InvalidOperationException
set Order.Status = OrderStatus.Submitted
```

A check of the database. The database accepts the row when `paid` is missing.

```text
every Order:
  require paid <= total else stop
  unknown: skip
```

A route.

```text
on OrderManager.Fulfil
route order.Status
  OrderStatus.Paid: call ShippingAccess.Ship
  OrderStatus.Draft: call OrderAccess.Cancel
  other: skip
```

A sequence: undo the order when the payment fails, then throw the exception again.

```text
on OrderManager.Place
call PaymentAccess.Charge
  on exception PaymentFailedException:
    call OrderAccess.Cancel
    throw
```

A soft delete.

```text
on Order.delete
set Order.IsDeleted = true
do keepRow(Order)
```

An update that fails when a different user changed the row.

```text
on Order.update
require Order.RowVersion == stored.RowVersion else stop
do newValue(Order.RowVersion)
```

A failure: try again, then return the fault.

```text
on OrderManager.Place
call StockAccess.Check(order.Id)
  on exception TimeoutException:
    retry 3 wait duration("2s") step duration("1s")
  on fault OutOfStock:
    return fault
```

A transaction.

```text
on OrderManager.Place
atomic:
  call OrderAccess.Create
  call StockAccess.Reserve
```

A permission of a caller, and a permission of a layer.

```text
on OrderManager.Approve
require user.Role == "manager" else Forbidden
```

```text
deny Engine -> Manager
```

A limit, and a correction.

```text
on PricingEngine.Quote
when customer.Tier > 1
require discount <= 40
unknown: skip
```

```text
on PricingEngine.Quote
when quantity < 1
set Order.Quantity = 1
```
