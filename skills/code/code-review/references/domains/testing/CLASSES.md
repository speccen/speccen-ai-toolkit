# Testing — check classes

**Applies when:** Recon seeds Testing ledger units, and when a reviewer or verifier names a class. The ids are stable: a ledger unit and a record refer to a class only by its id.

| id | name | what to check | source |
|---|---|---|---|
| `testing.missing-proof` | Required behaviour without a proof | A requirement, scenario or documented rule has no test that would fail if the behaviour were wrong. Not at test level `none`: there a bundle requirement needs no test, unless the Test Plan plans one. | governing skill → Tests ("every requirement has a Proof test"); retrospective → Test adequacy |
| `testing.tautological-assertion` | Assertion that cannot fail | A test asserts nothing, compares a value with itself, or computes its expected value with the code under test. | retrospective → Test adequacy ("assertion-free, tautological") |
| `testing.mirrors-implementation` | Assertion copied from the code | The expected value encodes what the code does, not what the source requires, so a wrong rule passes. | retrospective → Test adequacy ("assertions trace to the contract") |
| `testing.mocked-own-code` | Mock of the project's own code | A test that should prove a requirement replaces the project's own types with mocks, so the real collaboration is never checked. | governing skill → Tests ("mocks nothing the project owns") |
| `testing.untested-error-path` | Untested error or edge path | An error, a side effect or an edge case that the source names has no test, while the happy path does. | retrospective → Test adequacy (error/edge/side-effect cases); rubric `testing.md` → Quality |
| `testing.planned-test-missing` | Planned test missing | A test that the bundle's Test Plan lists has no test with its marker, or a test is disabled or skipped. | retrospective → Test adequacy (planned tests); rubric `testing.md` → Quality & stability |
| `testing.not-run` | Test that does not run | A new test is outside the runner's discovery pattern or the CI job's paths, so it never runs. | rubric `testing.md` → CI enforcement |
