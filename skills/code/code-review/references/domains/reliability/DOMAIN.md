# Domain: Reliability

**Applies when:** Recon selects the Reliability domain. Read it before you review or verify a Reliability unit.

The Reliability domain asks one question of a change: **when something goes wrong — a slow or
failing dependency, a retry, a restart, bad input — does the changed code keep its data intact
and its failures visible?** It is distinct from Performance (is it fast, does it scale).

Seed material: `skills/audit/audit-dimension-analysis/references/reliability.md` (its evidence
checklist), re-cut for a change review and bound to the gate below.

## When it applies

- The change touches an outbound call (HTTP, database, queue, file system, subprocess), error
  handling, a retry or loop around a dependency, a multi-step write, a resource that must be
  released, startup or shutdown, a lock, a cache, or state that must survive a restart.
- It does **not** apply to a unit with no failure path (documentation, a constant, a pure
  formatting function). Record such a unit `not_applicable` with that fact as the reason.

## Gate

A Reliability finding names all four:

1. **The failure mode** — the concrete event: "the rates service does not answer", "the process
   stops between the debit and the credit", "the upstream returns 500".
2. **Where** — the changed lines that meet that event.
3. **The concrete result, and who it hits** — lost or half-written data, a hang, a crash, a
   wrong value delivered as if it were right, an error nobody can see. Name the person or system
   that receives it.
4. **The evidence** — the code path from the failure to the result, quoted.

"No retry", "no timeout" or "catches `Exception`" alone is **not** a finding. It becomes one only
when the result in point 3 follows on a stated path. Without a result, record a `consider` note.

## Severity anchors

Only `confirmed` records get a severity. The severity never exceeds the result shown.

- **critical** — permanent loss or corruption of business data on a common failure, with no
  detection: money moved out of one account and never into the other.
- **high** — a common dependency failure takes down or hangs a request path for every user, or
  a wrong value (a price, a balance) is delivered as correct.
- **medium** — the result is real but limited: one feature degrades, a resource leaks only on an
  uncommon error path, recovery needs a manual step that is documented.
- **low** — the failure is visible and recoverable but noisy or slow to diagnose.
- **info** — a confirmed weakness that only matters as a step in a larger failure.

The high/medium test: does the failure reach a user-facing result or durable data on a normal
path, or only on an unusual one?

## Needs validation

Use `needs_validation`, with no severity, when the decisive fact lies outside the source:

- a timeout, retry or circuit breaker set in deployment configuration, a service mesh or a client
  library default that the repository does not pin;
- whether the database runs in autocommit mode in the deployed configuration;
- whether a supervisor restarts the process and replays work;
- the real call frequency of a path (once at startup or on every request).

State the exact missing fact and a validation plan: a configuration value an owner can read, or
a bounded local check an owner can run.

## Smallest fix

Name the invariant first ("the debit and the credit commit together, or neither does"), then the
narrowest change at the last point that controls it: one transaction around the writes, a
timeout argument on the call, catching only the expected exception and re-raising the rest. Add
the regression test that fails on today's code.

## Anti-patterns

1. Reporting a missing best practice (retries, circuit breakers, health checks) with no failure
   path to a result.
2. Flagging a narrow, documented catch (`FileNotFoundError` for an optional file) as a swallowed
   error.
3. Flagging a bounded, idempotent retry with backoff as unsafe.
4. Guessing deployment timeouts or transaction settings instead of `needs_validation`.
5. Treating a slow path as a reliability defect — that is Performance.
6. Calling a result "data loss" when the data is recomputed or the write is idempotent.
