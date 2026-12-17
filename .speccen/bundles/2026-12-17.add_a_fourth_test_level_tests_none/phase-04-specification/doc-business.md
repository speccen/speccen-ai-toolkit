---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: A bundle can choose test level none at the start; the plan records why, and the existing suite still runs
---

# add a fourth test level tests none — Business Process & Experience (intent, seed)

## Capability
- A development team can choose "no new tests" for one bundle.

## Business Process (end to end, intended)
1. The Architect starts a bundle and selects the test level `none`.
2. The Specification Phase writes the plan. The test plan gives the reason for no tests.
3. The Implementation Phase changes the code. The phase runs the existing test suite.
4. The accept step checks each acceptance scenario with evidence.
5. The close-out keeps the test register with the reason.
6. An optional review compares the delivered change with the reason.

## Where It Will Surface (UI/UX)
- The start question "Tests" in the AI assistant shows a fourth option, `none`.
- The project configuration file shows `none` as a value of `tests`.
- There is no other user interface.

## What Will Change For The User
- Before: every requirement needs a test, also for a one-line change.
- After: the Architect can choose `none` and give a reason. The workflow writes no new tests.

## Not Included
- No other phase becomes lighter.
- A refactoring cannot use level `none`.
- The default test level does not change.
