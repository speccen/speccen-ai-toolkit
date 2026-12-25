# Rule DSL: a second column for every business rule

Every business rule in the system ontology gets a formal text next to its Simplified Technical English
(STE) sentence. The readers are architects and agents. This is step 1 of a larger plan. Build only this step.

## Why

A rule stores its condition as raw C# or SQL text. Two rules cannot be compared, checked or searched by a
script. A formal text with one meaning makes this possible.

## What to deliver

1. **Rule model.** Add five kinds to `speccen.ontology.rules/1`, additively. The total is then 17.

   | Family | Kind | A rule of this kind says |
   |---|---|---|
   | integration | `failure` | what occurs when a call fails: the fault is returned, ignored, translated or retried |
   | integration | `transaction` | which changes succeed or fail together, or that they do not |
   | integration | `permission` | who can call an operation, or which layer can call which layer |
   | calculation (new family) | `limit` | a value must stay in a limit; the rule only checks |
   | calculation (new family) | `correction` | the rule changes a value or a choice to make it valid |

   Give each new kind an id pattern, a meaning in `rule-model.md` and an STE template. Existing ids do not change.
2. **DSL text.** A new optional rule key `dsl`, generated from the facts of the rule, as `explanation` is.
   When a rule cannot be written in the DSL without a guess, `dsl` is absent and the rule says why. Never
   guess and never drop the rule silently. The conversion of a C# or SQL condition to CEL is part of this.
3. **Grammar and checker.** One reference document for the grammar, and one shared parser that accepts or
   refuses a DSL text with a clear message. Every generated `dsl` text must pass the checker.
4. **Rule card.** The domain view and the behaviour view show each rule with two columns: STE on the left,
   DSL on the right. The entity pages, the operation pages and the summaries show the DSL text too. On a
   narrow screen the columns go below each other. The view stays readable in light and dark.
5. **Example pages.** Regenerate all the example ontology pages with their `make_sample.py`:
   `examples/data-store-ontology`, `examples/components-ontology`, `examples/components-domain-ontology` and
   `examples/components-behaviour-ontology`. The samples must show the DSL column. A page of a layer
   that this change does not touch must stay the same; report any other difference. Update `examples/README.md`.
6. **Documentation.** The two skills, `rule-model.md`, `README.md` and `ARCHITECTURE.md` where they name the kinds
   or the rule format.

## Decisions already taken by the Architect

- Two columns: STE and DSL. STE stays the text for people who do not read the DSL.
- Conditions and values are standard CEL (Common Expression Language). Only the statements are our own.
- `lookup` follows DMN: the lines are read from top to bottom and the first one that fits is used.
- The DSL will hold recovered rules (what the code does) and intended rules (what a person wants), kept apart.
  This step writes recovered rules only. Do not block the other.
- The five kinds and the family above.

## The grammar

One statement on each line. An indented line belongs to the line above it. `[ ]` is optional.

```
on Component.Operation(args)              what starts the rule: an operation or a message
every Role.operation [except names]:      the rule applies to all of them
when condition [:]                        the rest applies only if this is true
require condition [else outcome]          this must be true
route [value]                             then lines `case: statement` and `other: statement`; the first true case is used
let name = value                          calculate a value
lookup name by value                      then lines `< 60: result`; the last line is `other: result`
call [name =] Component.Operation(args)   call another component
in order:                                 the order of these lines is part of the rule
for each x in list [where c] [order by v]:
poll call every time until condition
wait time
in background:                            the caller does not wait
on fault [names]: / on exception [types]: / on success: / always:
retry n wait time [step time]
atomic: / not atomic:
lock name else outcome:
allow A -> B / deny A -> B
set Entity.property = value
publish Message(args)
do action(args)                           a named action of the domain
log text
unknown: apply | skip | stop | use value  what occurs when an input value is missing
```

An outcome is the name of a fault, `throw X`, `return x`, `ignore`, `skip` or `stop`.

Conventions:

1. A fault or an exception stops the operation and goes to the caller. Write only what is different.
2. `require` with `else` ends the operation. Without `else` it reports a violation and the rule continues.
3. `when` without a colon is permitted only at the top, and applies to the whole rule. Later it needs a colon and a block.
4. One trigger for each rule. Sending a message and handling it are two rules.
5. Order has a meaning only inside `in order:`. A call that needs the result of another call still comes after it.
6. Each function and action needs a definition. The language does not know what it does.
7. A condition only reads values. A call to a component is always a `call` statement.
8. A missing value gives an error, not false. `unknown:` says what occurs then. To test for a value, write `x != null`.
9. One number type for each quantity. CEL can compare whole and decimal numbers but cannot add them together.

CEL has no range `a <= x <= b`: the official parser accepts it, so our checker must refuse it. CEL has no
days in a duration: 31 days is `duration("744h")`. The state kinds (lifecycle, transition, invariant, side-effect, visibility,
state-dependent, reaction) were not tested with this grammar. If one does not fit, extend the grammar additively and record
the decision.

Example, for the condition `order.Total > 1000` that guards a call:

```
on OrderManager.Place
when order.Total > 1000
call ReviewAccess.Flag(order)
```

## Limits

- Python standard library only. No new dependency, also not for tests. The checker is our own and covers the
  part of CEL that the rules need. A form it does not support is refused with a message, never accepted without a check.
- The table below holds the verdicts of the official CEL parser (`cel-expr-python` 0.1.4, parse only), recorded
  outside this repository. Use it as a test fixture. `official` is its verdict. `ours` is what a throwaway prototype
  accepted. Our checker must never accept a text that the official parser refuses, and must refuse the ranges. The single-quoted string was a
  gap of the prototype; support it or refuse it with a clear message.
- Changes to the formats are additive. A file without `dsl` stays valid.
- Configuration values are never recorded or shown.
- Existing colours keep their meaning.

## Not in this step

New detection in the scanners for the five kinds; the flow diagram; the code graph; rules on the component map;
intended rules; the components scanner that refuses a codebase with configuration values.

## Fixture: CEL verdicts

```json
{"text": "total > 1000", "official": true, "ours": true}
{"text": "total >= 0 && total <= 500", "official": true, "ours": true}
{"text": "status == Submitted || status == Draft", "official": true, "ours": true}
{"text": "!closed", "official": true, "ours": true}
{"text": "!(closed && archived)", "official": true, "ours": true}
{"text": "seats.size() > 0", "official": true, "ours": true}
{"text": "lines.all(l, l.quantity > 0)", "official": true, "ours": true}
{"text": "lines.exists(l, l.price == 0)", "official": true, "ours": true}
{"text": "lines.filter(l, l.price > 10).size() <= 5", "official": true, "ours": true}
{"text": "lines.map(l, l.price)", "official": true, "ours": true}
{"text": "status in [Draft, Submitted]", "official": true, "ours": true}
{"text": "booking != null", "official": true, "ours": true}
{"text": "booking.holder.name == \"x\"", "official": true, "ours": true}
{"text": "has(booking.holder)", "official": true, "ours": true}
{"text": "isMember ? 10 : 20", "official": true, "ours": true}
{"text": "a ? b : c ? 1 : 2", "official": true, "ours": true}
{"text": "total * 2 + 1 > limit", "official": true, "ours": true}
{"text": "-total < 0", "official": true, "ours": true}
{"text": "age > duration(\"30m\")", "official": true, "ours": true}
{"text": "name.startsWith(\"HB-\")", "official": true, "ours": true}
{"text": "name.matches(\"^[A-Z]+$\")", "official": true, "ours": true}
{"text": "lines[0].price > 1", "official": true, "ours": true}
{"text": "total % 2 == 0", "official": true, "ours": true}
{"text": "\"a\" + \"b\" == name", "official": true, "ours": true}
{"text": "1.5 < total", "official": true, "ours": true}
{"text": "total > 1e3", "official": true, "ours": true}
{"text": "{\"a\": 1}[\"a\"] == 1", "official": true, "ours": true}
{"text": "x == true", "official": true, "ours": true}
{"text": "name == 'single'", "official": true, "ours": false}
{"text": "a && b || c && d", "official": true, "ours": true}
{"text": "((total))", "official": true, "ours": true}
{"text": "[1, 2, 3].exists(i, i == total)", "official": true, "ours": true}
{"text": "0 <= total <= 500", "official": true, "ours": false}
{"text": "limit.min <= total <= limit.max", "official": true, "ours": false}
{"text": "lines.all(l, 1 <= l.quantity <= 9)", "official": true, "ours": false}
{"text": "total > 5 and closed", "official": false, "ours": false}
{"text": "closed or archived", "official": false, "ours": false}
{"text": "not closed", "official": false, "ours": false}
{"text": "total => 5", "official": false, "ours": false}
{"text": "total > ", "official": false, "ours": false}
{"text": "(total > 5", "official": false, "ours": false}
{"text": "total > 5)", "official": false, "ours": false}
{"text": "total >> 5", "official": false, "ours": false}
{"text": "a ?? b", "official": false, "ours": false}
{"text": "a?.b", "official": false, "ours": false}
{"text": "closed ? 1", "official": false, "ours": false}
{"text": "lines.all(l | l.quantity > 0)", "official": false, "ours": false}
{"text": "total = 5", "official": false, "ours": false}
{"text": "status is Draft", "official": false, "ours": false}
{"text": "30 s", "official": false, "ours": false}
{"text": "x => x.price", "official": false, "ours": false}
{"text": "if (closed) 1", "official": false, "ours": false}
{"text": "let > 1", "official": false, "ours": false}
{"text": "import == 2", "official": false, "ours": false}
{"text": "\"open", "official": false, "ours": false}
{"text": "lines[0", "official": false, "ours": false}
{"text": "total > 5;", "official": false, "ours": false}
{"text": "a &&", "official": false, "ours": false}
{"text": "&& a", "official": false, "ours": false}
{"text": "", "official": false, "ours": false}
{"text": "new Order()", "official": false, "ours": false}
{"text": "order!.Status == 1", "official": false, "ours": false}
```
