---
type: Extension
status: active
owner: team-leads
since: 2026-10-27
why: Integration tests against a shared database passed while the change broke a clean one.
---

# Testing — running the required tests

## What

- Run the integration tests against Testcontainers, never against a shared database.
- Record the container image of every integration run.

## How

- In Step 3.3 — Failing Proof tests and Step 4.2 — Run every planned test: start the
  integration tests' database with Testcontainers.
- In the `test-runs` table, write the container image in the Evidence cell of every
  integration run.
- Add to the Quality Criteria: no integration run used a shared database.
