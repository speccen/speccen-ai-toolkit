# Domain: Testing

**Applies when:** Recon selects the Testing domain. Read it before you review or verify a Testing unit.

The Testing domain asks: **would the tests in this change fail if the changed code were wrong?**
It is not about test count or coverage percentage. A test that cannot fail proves nothing.

Seed material: the governing skill → Tests (test classes, "a unit test is Proof only when it
asserts observable behaviour and mocks nothing the project owns", the mutant rule);
`sdd-retrospective` → Test adequacy; `skills/audit/audit-dimension-analysis/references/testing.md`.

## When it applies

- The change adds or changes behaviour that a requirement, an acceptance scenario, a documented
  contract (a docstring, a README rule, an API description) or a bundle Test Plan asks for, or it
  adds or changes tests.
- The **required behaviour** must come from one of those sources, quoted. Code that no source
  asks for has no required behaviour: a missing test for it is not a finding. Record the unit
  `not_applicable` with that fact.

## Gate

A Testing finding names all four:

1. **The required behaviour** — quoted from its source (requirement id, scenario, doc line).
2. **Where** — the code that implements it, and the test that should prove it (or its absence).
3. **The concrete result** — the **surviving mutant**: the smallest wrong change to the code
   that every test still passes ("remove the `min()` cap: all tests stay green"). Name who is hit
   when that wrong code ships.
4. **The evidence** — the test lines that cannot fail on that mutant, or the search that shows no
   test reaches the behaviour.

A style remark about tests ("use parametrised tests", "rename this test") is not a finding. A
missing test for code that no source requires is a `consider` note at most.

## Severity anchors

Only `confirmed` records get a severity. The severity follows the harm of the surviving mutant.

- **critical** — a mutant that breaks money, security or data integrity survives every test.
- **high** — a mutant that breaks a stated requirement or acceptance scenario survives every
  test.
- **medium** — a mutant on an error path, an edge case or a side effect the source names
  survives; the main path is proven.
- **low** — a test is weaker than it should be (an incomplete assertion), but the behaviour is
  still proven by another test.
- **info** — a test quality note that matters only together with another finding.

## Needs validation

Use `needs_validation` when the decisive fact is outside the source:

- the tests run in a pipeline or a test suite the repository does not hold;
- the requirement lives in a document the review cannot read;
- whether a test is excluded from CI by configuration outside the repository.

Never run the tests to decide. State the missing fact and how an owner checks it.

## Smallest fix

Name the behaviour the new or changed test must prove, the assertion that kills the surviving
mutant, and where the test goes, following the project's test conventions. Never propose to
weaken a requirement to match the code.

## Anti-patterns

1. Counting tests or citing a coverage percentage as evidence.
2. Reporting a missing test for behaviour that no source requires.
3. Calling a mock of an external system (HTTP, clock, file system of another service) a mock of
   the project's own code.
4. Asking for tests that assert implementation internals rather than observable behaviour.
5. Running tests to decide a verdict — the review is static.
6. Reporting the same missing behaviour once per test file instead of once per behaviour.
