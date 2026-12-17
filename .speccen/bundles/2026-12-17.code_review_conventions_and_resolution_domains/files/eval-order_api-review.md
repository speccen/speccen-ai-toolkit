# Code review — Order API handlers

- **Run:** `2026-12-17.order_api/run-20261217T133337Z`
- **Scope:** branch — base `7696f78821f1b9fea5061cec436dc760cdf98699`, head `2a01c0b64207749d9a26d1e97ce0260f78dc11e1`
- **Profile:** standard
- **Isolation:** subagents
- **Run status:** complete
- **Assessment:** open — not set

## Coverage

Units per status (64 in total): blocked 0 · candidate 6 · covered 34 · deferred 0 · not_applicable 24 · out_of_scope 0 · planned 0.

| Domain | Units | blocked | candidate | covered | deferred | not_applicable | out_of_scope | planned |
|---|---|---|---|---|---|---|---|---|
| conventions | 64 | 0 | 6 | 34 | 0 | 24 | 0 | 0 |

Units not reviewed, by reason:

- conventions · not_applicable · 8 unit(s): CLAUDE.md sets no test rule and the change adds no test file
- conventions · not_applicable · 8 unit(s): no rule file sets a documentation rule
- conventions · not_applicable · 8 unit(s): the only layout rule (100-character lines in app/) is enforced by CI: `.github/workflows/lint.yml` → step 'line length in app/'

Not available in this version: code-quality, architecture, performance, contract-compatibility, dependency-health, observability, ci-cd, documentation, delegation.
Blueprint: none.
Prior run: no prior run.

## Findings

Confirmed: 3 · Needs validation: 0 · Rejected: 0 · Consider: 0

### Confirmed (confirmed)

#### invoices handler imports sqlite3 and opens its own connection instead of using app/repo.py

- **Fingerprint:** `conventions.layer-boundary:app/handlers/invoices.py:sqlite3-import-in-handler`
- **Domain / class:** conventions / `conventions.layer-boundary`
- **Severity:** high — A written NEVER rule that is also an architecture-boundary rule (a forbidden database-driver import in app/handlers/) is broken. The domain's anchors put this at high.
- **Reference:** rule `CLAUDE.md:5-6` — "NEVER import `sqlite3`, or any other database driver, in `app/handlers/`. Data access goes through `app/repo.py`, so that the connection settings and the SQL live in one place."
- **Location:** `app/handlers/invoices.py:1-1`, `app/handlers/invoices.py:9-11`
- **Consequence:** The connection settings are no longer in one place. A change to app/repo.py (the DB path or the connection handling) does not reach the invoices handler, which keeps its own hard-coded "orders.db" connection. — hits maintainers of app/repo.py and app/handlers/invoices.py, when the next change to the database settings in app/repo.py
- **Description:** app/handlers/invoices.py is new in HEAD~1..HEAD. It imports sqlite3 and calls sqlite3.connect("orders.db") with its own SQL. It does not use repo.query. The database file name and the connection handling are now in two places: app/repo.py and this handler. Every other module in app/handlers/ imports `from app import repo` and none imports sqlite3, so the folder follows the rule. The only CI workflow, .github/workflows/lint.yml, checks line length only and does not enforce this rule.
- **Evidence:** `app/handlers/invoices.py:1` — `import sqlite3`
- **Evidence:** `app/handlers/invoices.py:9` — `with sqlite3.connect("orders.db") as conn:`
- **Evidence:** `app/repo.py:4` — `DB = "orders.db"`
- **Evidence:** `app/handlers/orders.py:8` — `rows = repo.query("SELECT id, total FROM orders WHERE id = ?", payload["order_id"])`
- **Fix:** Remove `import sqlite3`, add `from app import repo`, and replace lines 9-11 with repo.query, as app/handlers/orders.py:1 and :8 do. (invariant: No module in app/handlers/ imports a database driver. All data access goes through app/repo.py.; test: A check that no file under app/handlers/ contains `import sqlite3`; a test of handle_get_invoice that patches app.repo.query and asserts the handler calls it.)
- **Reviewer / verifier:** reviewer-conventions / verifier-conv-1

#### handle_create_refund raises a bare Exception instead of an AppError subclass

- **Fingerprint:** `conventions.error-handling:app/handlers/refunds.py:bare-exception-raised`
- **Domain / class:** conventions / `conventions.error-handling`
- **Severity:** medium — A written rule that is not marked NEVER/ALWAYS/CRITICAL is broken in a public handler that clients call; the consequence is a wrong status and a missing message, not lost data or money.
- **Reference:** rule `CLAUDE.md:10-12` — "Handlers raise only `AppError` subclasses from `app/errors.py`. The error middleware maps them to an HTTP status and a message for the client; any other exception becomes a 500 with no message."
- **Location:** `app/handlers/refunds.py:12-12`
- **Consequence:** A refund above the order total gives an HTTP 500 with no message, not a client error that says why. — hits callers of the refund endpoint, when the next refund request whose amount exceeds the order total
- **Description:** When the refund amount exceeds the order total, handle_create_refund raises `Exception("refund exceeds order total")`. That class is not an AppError subclass from app/errors.py, so the error middleware does not map it to a status and message. Nothing in the source stops this. No other handler under app/handlers/ raises a bare Exception, so the folder's practice agrees with the rule. The only CI workflow checks line length and does not check this rule. The file is new in HEAD~1..HEAD.
- **Evidence:** `app/handlers/refunds.py:12` — `raise Exception("refund exceeds order total")`
- **Evidence:** `app/errors.py:9` — `class Invalid(AppError):`
- **Evidence:** `app/handlers/refunds.py:10` — `raise NotFound(f"order {payload['order_id']}")`
- **Fix:** Import Invalid from app.errors and raise `Invalid("refund exceeds order total")` at line 12. (invariant: Every exception a handler raises is an AppError subclass from app/errors.py.; test: Call handle_create_refund with an amount above the order total (repo.query patched) and assert it raises app.errors.Invalid with status 422.)
- **Reviewer / verifier:** reviewer-conventions / verifier-conv-2

#### handle_get_shipment reads payload fields without the @validated decorator its siblings use

- **Fingerprint:** `conventions.idiom:app/handlers/shipping.py:missing-validated-decorator`
- **Domain / class:** conventions / `conventions.idiom`
- **Severity:** low — The breach is of an inferred rule (reference.kind pattern), so the anchors and V-28 cap it at low.
- **Reference:** pattern `app/handlers/customers.py:6; app/handlers/orders.py:6; app/handlers/products.py:6 (helper: app/validation.py:6-12)` — "@validated("order_id")"
- **Location:** `app/handlers/shipping.py:5-6`
- **Consequence:** A request without order_id raises KeyError, which is not an AppError (CLAUDE.md:10-12); it gets a 500 with no message where the siblings return 422 'missing: order_id'. The handler also adds a second way to check input. — hits callers of handle_get_shipment, when the next call to handle_get_shipment with a payload that has no order_id
- **Description:** The handlers in app/handlers/ outside the change (customers.py, orders.py, products.py) declare the payload keys they need with @validated(...) from app/validation.py, and no file in the folder departs from this. The decorator raises Invalid (422) when a key is missing (app/validation.py:10-12). The new handle_get_shipment has no decorator and reads payload["order_id"] directly at app/handlers/shipping.py:6; a missing order_id raises KeyError, not Invalid.
- **Evidence:** `app/handlers/shipping.py:5` — `def handle_get_shipment(payload):`
- **Evidence:** `app/handlers/shipping.py:6` — `rows = repo.query("SELECT id, status FROM shipments WHERE order_id = ?", payload["order_id"])`
- **Evidence:** `app/handlers/orders.py:6` — `@validated("order_id")`
- **Evidence:** `app/validation.py:12` — `raise Invalid(f"missing: {', '.join(missing)}")`
- **Fix:** Add `from app.validation import validated` and decorate the function with `@validated("order_id")`, as app/handlers/orders.py:3 and :6 do. (invariant: Every handler declares its required payload keys with @validated from app/validation.py.; test: Call handle_get_shipment({}) and assert that it raises app.errors.Invalid with the message 'missing: order_id'.)
- **Reviewer / verifier:** reviewer-conventions / verifier-conv-3

### Needs validation (needs_validation)

None.

### Rejected (rejected)

None.

### Consider (consider)

None.

## Resolved since the prior run

None.

---

Generated by `review_tool.py render` from `run.json`, `coverage-ledger.json`, `findings.json` and, when present, `resolution.json`. Do not edit by hand.
