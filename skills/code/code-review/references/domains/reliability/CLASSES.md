# Reliability — check classes

**Applies when:** Recon seeds Reliability ledger units, and when a reviewer or verifier names a class. The ids are stable: a ledger unit and a record refer to a class only by its id.

| id | name | what to check | source |
|---|---|---|---|
| `reliability.swallowed-error` | Swallowed error | An exception or error result is caught and replaced by a value that looks valid, or dropped, so the caller and the operator cannot see the failure. A narrow catch of an expected, documented case is not this class. | rubric `reliability.md` → Error handling |
| `reliability.missing-timeout` | Missing timeout | An outbound call on a request or worker path can wait without limit for a slow dependency. | rubric `reliability.md` → Timeouts |
| `reliability.retry-unsafe` | Unsafe retry | A retry repeats a non-idempotent effect, retries without bound, or retries without backoff against a shared dependency. | rubric `reliability.md` → Retries & backoff; Data integrity (idempotency) |
| `reliability.partial-write` | Partial write | Two or more writes that must succeed together are not in one transaction, or a failure between them leaves a state no reader expects. | rubric `reliability.md` → Data integrity |
| `reliability.resource-leak` | Resource leak | A connection, file, lock or worker is not released on the error path. | rubric `reliability.md` → Resource cleanup |
| `reliability.restart-state-loss` | State lost on restart | Work or state kept only in memory or on local disk is lost, or done twice, when the process restarts or a second instance runs. | rubric `reliability.md` → Health & lifecycle; Single points of failure |
| `reliability.degradation-missing` | No degradation path | A failure of a non-critical dependency fails or hangs a critical path that could continue. | rubric `reliability.md` → Graceful degradation |
