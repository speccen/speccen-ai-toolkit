---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: A bundle can choose test level none at the start; the plan records why, and the existing tests still run
---

# add a fourth test level tests none — Business Process & Experience (seed)

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

Intent: [Phase 04 seed](../phase-04-specification/doc-business.md) — delivered as intended.

## Capability

- A small change — a template line, a wording fix — can go through the speccen workflow without new tests.
- Tests stay the default: a project or bundle without the setting still tests in full.

## Business Process (end to end)

1. The Architect starts a bundle. The test-level question offers `none`, but not for a refactoring.
2. Phase 04 writes a Test Plan with one `none` row that says why no new test is needed.
3. Phase 05 makes the change and runs the project's existing tests, and records the result.
4. The acceptance rests on evidence: the build, the existing tests, and a named check for each scenario.
5. The retrospective checks that the delivered change is as small as the reason claims.

## Where It Surfaces (UI/UX)

- The session-start question "Tests" in Claude Code, and the `tests:` key in the speccen config files.

## What Changes for the User

- Before: every bundle had to plan and prove a test for each requirement. After: the Architect can choose `none` for a small change.

## Not Included

- No other part of Phases 04–05 is lighter. A refactoring cannot use `none`. The delegate never chooses `none` itself.
