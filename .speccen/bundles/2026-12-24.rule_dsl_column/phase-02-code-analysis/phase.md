---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: Both rule layers generate the STE explanation in one place after all facts are known, so the DSL text fits there; conditions are C# or SQL text of a small set of forms; two tests pin whole rule records and one pins the row markup
---

<a id="phase-top"></a>
# Rule DSL column — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="code-analysis"></a>
## Code Analysis

### Architecture Overview

`skills/arch/rule_model.py` (99 lines) defines the format, the families, the kinds, the ids and the validation. Both rule
layers load it by path and build every record with `make_rule`:

| Layer | Model | Entry script | View | Output |
|---|---|---|---|---|
| domain (state family) | `domain_model.py` | `inspect_domain.py` | `render_domain_view.py` | `domain.json`, `summary.md`, `entities/*.md`, `view.html` |
| behaviour (integration family) | `behaviour_model.py` | `inspect_behaviour.py` | `render_behaviour_view.py` (loads the domain view for style and helpers) | `behaviour.json`, `summary.md`, `operations/*.md`, `view.html` |

The behaviour layer reads `domain.json`. The four example folders are built by `make_sample.py`; each one uses the builder
of the layers below it. Tests compare the committed samples byte for byte.

### Behavioural Analysis

```
 facts (scanner) + components.json + schema.json
                 │
                 ▼
        build(): add rules by kind ──► make_rule(kind, subject, where, text)
                 │
                 ▼
        for every rule: explanation = explain(rule)      ◄── the one place for a generated text
                 │
                 ▼
        proposals? ──yes──► statement (inferred)
                 │
                 ▼
        certified? ──yes──► provenance certified
                 │
        ┌────────┴──────────┬──────────────────┐
        ▼                   ▼                  ▼
   summary.md        entity / operation     view.html
                          pages
```

- `explain()` has one branch for each kind and uses only the facts of the record.
- In the domain layer the certification comes after `explain()`, in the behaviour layer before it. A generated text that
  does not name the provenance is not affected.

### Data Model — the facts of each kind (O-1)

| Kind | Facts for a formal text | What is missing |
|---|---|---|
| lifecycle | `states[].value`, `held_as_data` | the type of the property is in `state_properties`, not in the rule |
| transition | writer method, `value`, `guards[]` (`kind` `guard` / `if` / `else` / `case`, `text`, `throws`) | `value` can be `unknown`; an `else` or `case` guard does not name the full condition |
| invariant | `condition` as SQL or C#, `throws` | — |
| side-effect | effect by `@default`, `@computed`, `@concurrency-token` or a save hook; `when`; the source text | the formula of an EF `ValueGeneratedOn…` column |
| visibility | filter lambda (C#) or index filter (SQL) | — |
| state-dependent | component method, `values`, `form` | what the component does for each value |
| reaction | writer, value, `event`, `handlers` | — |
| gate | `condition`, `calls` | the arguments of the call |
| route | `condition`, `branches[]` (`when`, `calls`) | — |
| reject | `condition` with `throws` or `returns`; or `attribute`, `model`, `property`; or `checks` | the type of the property is in the components layer |
| sequence | `catches`, `protects`, `undoes`, `rethrows`; or `always`; or `event`, `handler`, `raised_by` | the order of `protects` (it is sorted by name) |
| derive | `argument`, `parameter`, `source` | — |

### Condition forms (O-2)

| Source | Forms found in the sample and the fixtures |
|---|---|
| C# | comparison (`price > 0`), member with null-forgiving mark (`order!.Status != OrderStatus.Draft`), boolean member (`customer.IsBlocked`), negation (`!(…)`), lambda (`o => !o.IsDeleted`), enum member, `return null` |
| C# from the scanner | `case OrderStatus.Paid`, `else`, `default`, `<expr> == <case value>`, `<expr> matches no case` |
| C# value | local variable, method call on a field (`_clock.Now()`), `DateTimeOffset.UtcNow`, `true` |
| SQL | outer parentheses, `>`, `<>`, `=`, `OR`, `IS NULL`, `IS NOT NULL`, casts (`(status)::text = 'Closed'::text`), `now()`, `false`, `(total - paid)` |
| Attribute | `[Required]`, `[Range(0.01, 100000)]`, `[MaxLength(20)]`, `[EmailAddress]` |
| FluentValidation | `RuleFor(x => x.Quantity).GreaterThan(0)` |

SQL and C# treat a missing value differently from CEL. A check constraint accepts a row when its condition is unknown. A
comparison with `null` is false in C#. In CEL both give an error (brief, convention 8).

### Coding Patterns & Style

- Standard library only; one-file scripts with a docstring that lists the functions; shared modules in `skills/arch/`, loaded by path.
- Pages are lists of lines; `_cell()` escapes `|` in table cells. Views are built from escaped strings, with no JavaScript in these two views.
- Test conventions: `unittest`, one file for each skill in `tests/arch-ontology/`, a `Workspace` helper that runs the real
  scripts on a fixture, the marker `<bundle id>/T-<n>` in a comment above the test. CI: `python -I -m unittest discover -s tests/arch-ontology`.

### Performance Characteristics

Everything is linear in the number of rules, except `ops_reaching`, which scans all chains for each method. A text of a few lines
for each rule adds no measurable cost. The 21 suites run in about 40 seconds in parallel.

### Relationship to Similar Components

`ontology_index.py` and `ontology_links.py` are the other two shared modules in `skills/arch/`. They set the pattern for a new
one: a docstring with the functions, no state, loaded by path by both layers.

### Known Issues & Code Commentary

- No `TODO`, `FIXME` or `HACK` in `skills/arch/*.py` or in the scripts of the two rule skills.
- `test_ontology_navigation.py` T-1 and T-2 compare whole rule records with stored snapshots. A new key in a record makes
  them fail. The same file already strips a later additive key (`strip_state`).
- `test_domain_ontology.py:424` pins the start of a rule row: `<tr id="r=…"><td><code>…</code>`; line 453 pins the column name `Explanation` in the summary.
- On Windows the sample tests fail in a plain checkout, because the scripts write `\r\n` and the SHA-256 of `components.json` then differs. CI runs on Linux. Out of scope; reported in the pull request.

<a id="conventions"></a>
## Project Conventions Confirmation

#### `.github/SECURITY.md`
**Read:** ✓
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."
**Architecture Boundaries:** N/A
**Technology Constraints:** N/A
**Naming Conventions:** calendar-based versions (`YY.MDD.N`)
**Critical Workflows:** private vulnerability reporting
**Hard Constraints:** N/A

There is no `.claude/` folder. The durable store holds the binding decisions for this change:
`fixed_rule_kinds_additive`, `rule_id_and_record_format`, `integration_rule_ids`, `shared_rule_model_module`,
`generated_ste_explanation`, `format_changes_stay_additive`, `configuration_values_never_recorded`,
`code_layer_stdlib_scanner`, `domain_view_rendered_in_python`, `view_links_to_the_owning_layer`.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| O-3 | [O-3 \| How is a rule without a DSL text recorded?] | 03 |
| O-4 | [O-4 \| Where do the parser and the grammar document live?] | 03 |
| O-5 | [O-5 \| How do the state kinds look in the DSL?] | 03 |
| O-6 | [O-6 \| How does a text say what occurs when a value is missing, for SQL and for C#?] | 03 |
| O-7 | [O-7 \| What happens to method calls that CEL does not know?] | 03 |

Closed: O-1 and O-2 (the tables above). H-3 is confirmed. H-1 is refuted in part: `lifecycle`, `visibility` and `state-dependent`
have no fitting statement in the grammar of the brief. H-2 is confirmed for the forms above, except method calls such as `_clock.Now()`.

## Binding decisions for Phase 03

None: this phase took no decision.

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Executive Summary

The change fits the structure: one new shared module, called where `explanation` is generated. The difficult part is the
conversion of conditions, because C#, SQL and CEL treat missing values in different ways. Three state kinds need an additive
statement in the grammar.
