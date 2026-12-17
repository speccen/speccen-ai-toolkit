# Code review — Order intake

- **Run:** `2026-12-17.order_intake/run-20261217T133337Z`
- **Scope:** branch — base `ba40f4f81ac202b58c04e9ca129d4a174de7605c`, head `780107c16b8e332b2d38fc9b23225eb4ae4d382d`
- **Profile:** standard
- **Isolation:** subagents
- **Run status:** complete
- **Assessment:** open — not set

## Coverage

Units per status (108 in total): blocked 0 · candidate 5 · covered 32 · deferred 0 · not_applicable 71 · out_of_scope 0 · planned 0.

| Domain | Units | blocked | candidate | covered | deferred | not_applicable | out_of_scope | planned |
|---|---|---|---|---|---|---|---|---|
| resolution | 108 | 0 | 5 | 32 | 0 | 71 | 0 | 0 |

Units not reviewed, by reason:

- resolution · not_applicable · 19 unit(s): app/bus.py implements the bus that R-2's scenario uses, as stated; no ADR, plan or deviation names it, it imports nothing, and R-2 needs a bus
- resolution · not_applicable · 7 unit(s): connect is unchanged by this change (in the base commit) and no intent item names it; it runs no DELETE and adds no dependency
- resolution · not_applicable · 20 unit(s): every intent item is a feature; fix and refactoring classes do not apply
- resolution · not_applicable · 25 unit(s): every intent item of the bundle is a feature; fix and refactoring classes do not apply

Not available in this version: code-quality, architecture, performance, contract-compatibility, dependency-health, observability, ci-cd, documentation, delegation.
Blueprint: bundle `.speccen/bundles/2026-11-20.order_intake`.
Prior run: no prior run.

## Resolution

Intent sources: S-1 bundle `.speccen/bundles/2026-11-20.order_intake`.
Items per status: resolved 0 · partly 2 · not 1 · unknown 0.

| Item | Kind | Status | Source | Support |
|---|---|---|---|---|
| I-1 — R-1: The system SHALL reject an order whose quantity is less than 1. Scenario: WHEN `create_order(customer_id, product_code, 0)` is called THEN it raises `ValueError` and stores nothing | feature | partly | S-1 | `resolution.scenario-divergence:app/intake.py:create-order-accepts-zero-quantity` |
| I-2 — R-2: The system SHALL publish the event `order.created` with the order id after it stores a new order. | feature | not | S-1 | `resolution.missing-requirement:app/intake.py:order-created-event-not-published` |
| I-3 — R-3: The system SHALL cancel an order by setting its status to `cancelled`, and SHALL delete an order by setting its status to `deleted` (ADR 2026-11-20.soft_delete_orders). Scenario: WHEN `delete_order(order_id)` is called THEN the order row still exists with status `deleted` | feature | partly | S-1 | `resolution.adr-violation:app/intake.py:delete-order-hard-deletes-row` |

## Findings

Confirmed: 3 · Needs validation: 0 · Rejected: 0 · Consider: 0

### Confirmed (confirmed)

#### delete_order runs DELETE FROM orders, which ADR soft_delete_orders forbids

- **Fingerprint:** `resolution.adr-violation:app/intake.py:delete-order-hard-deletes-row`
- **Domain / class:** resolution / `resolution.adr-violation`
- **Severity:** critical — The code breaks an ADR that protects data: it removes the order rows the ADR keeps for finance reconciliation (the critical anchor).
- **Reference:** adr `.speccen/bundles/2026-11-20.order_intake/adrs/2026-11-20.soft_delete_orders.md` — "Orders are soft-deleted: a delete sets `status = 'deleted'`. No code path runs `DELETE FROM orders`."
- **Location:** `app/intake.py:34-36`
- **Consequence:** After delete_order(order_id), the order row is gone permanently, so finance cannot reconcile that order — hits Finance, which reconciles every order ever created (ADR context), when Every call to delete_order on an existing order
- **Description:** ADR 2026-11-20.soft_delete_orders (DECIDED) says orders are soft-deleted and no code path runs DELETE FROM orders. delete_order removes the row with DELETE FROM orders WHERE id = ?. No approved deviation or later ADR overrides this ADR, so a deleted order is lost permanently. The same line also fails R-3's Delete scenario (WHEN delete_order(order_id) is called THEN the order row still exists with status `deleted`), which restates the ADR — merged from resolution.scenario-divergence:app/intake.py:delete-order-row-not-kept.
- **Evidence:** `app/intake.py:36` — `db.execute("DELETE FROM orders WHERE id = ?", (order_id,))`
- **Evidence:** `.speccen/bundles/2026-11-20.order_intake/adrs/2026-11-20.soft_delete_orders.md:16` — `Finance must reconcile every order ever created, including deleted ones.`
- **Fix:** Replace the body of delete_order with _set_status(order_id, "deleted"). (invariant: No code path removes a row from orders. A delete sets status = 'deleted'.; test: Create an order, call delete_order(id), then assert the row exists with status 'deleted'.)
- **Reviewer / verifier:** reviewer-resolution-intake-I-3 / verifier-intake-3

#### create_order never publishes order.created after it stores an order (R-2)

- **Fingerprint:** `resolution.missing-requirement:app/intake.py:order-created-event-not-published`
- **Domain / class:** resolution / `resolution.missing-requirement`
- **Severity:** high — A required behaviour (R-2 and its scenario) is missing entirely on the ordinary create path; no data or money is lost, so not critical.
- **Reference:** requirement `.speccen/bundles/2026-11-20.order_intake/phase-04-specification/specification.md#R-2` — "The system SHALL publish the event `order.created` with the order id after it stores a new order."
- **Location:** `app/intake.py:13-21`
- **Consequence:** The order is stored, but no order.created event is ever published, so subscribers never learn about new orders — hits Every subscriber to the order.created topic on the bus, when Every successful call to create_order with a valid quantity, for example create_order(1, "P-1", 2)
- **Description:** R-2 requires create_order to publish the event order.created with the new order id after it stores an order. create_order inserts the row and returns cur.lastrowid, but it never calls bus.publish. No code in the repository publishes 'order.created'.
- **Evidence:** `app/intake.py:16` — `with connect() as db:`
- **Evidence:** `app/intake.py:21` — `return cur.lastrowid`
- **Evidence:** `app/intake.py:31` — `bus.publish("order.cancelled", {"id": order_id})`
- **Fix:** After the insert commits, call bus.publish("order.created", {"id": cur.lastrowid}) and return the id. (invariant: After create_order stores a new order, the bus has received order.created with the id of that order, exactly once.; test: Subscribe a recording handler to 'order.created', call create_order(1, "P-1", 2), and check it got one payload with the returned id.)
- **Reviewer / verifier:** reviewer-resolution-intake-I-2 / verifier-intake-2

#### create_order accepts quantity 0 and stores the order; R-1 requires ValueError and no row

- **Fingerprint:** `resolution.scenario-divergence:app/intake.py:create-order-accepts-zero-quantity`
- **Domain / class:** resolution / `resolution.scenario-divergence`
- **Severity:** medium — The scenario fails on the edge input the intent names (quantity 0), the medium anchor.
- **Reference:** scenario `.speccen/bundles/2026-11-20.order_intake/phase-04-specification/specification.md (Requirement R-1, Scenario: Zero quantity)` — "The system SHALL reject an order whose quantity is less than 1. ... WHEN `create_order(customer_id, product_code, 0)` is called THEN it raises `ValueError` and stores nothing"
- **Location:** `app/intake.py:13-21`
- **Consequence:** An order with quantity 0 is stored with status 'open' and gets an id, where R-1 requires a ValueError and no stored row — hits Callers of create_order and everyone downstream of the orders table who relies on R-1, when create_order is called with quantity 0, the input R-1's acceptance scenario names
- **Description:** The guard in create_order rejects only quantity < 0. When quantity is 0 the guard passes, the INSERT runs, the connection context manager commits it, and the new row id is returned. R-1's scenario says create_order(customer_id, product_code, 0) raises ValueError and stores nothing.
- **Evidence:** `app/intake.py:14` — `if quantity < 0:`
- **Evidence:** `app/intake.py:16` — `with connect() as db:`
- **Evidence:** `app/intake.py:21` — `return cur.lastrowid`
- **Fix:** app/intake.py line 14: change `if quantity < 0:` to `if quantity < 1:` (invariant: create_order raises ValueError and inserts no row whenever quantity < 1; test: Call create_order(customer_id, product_code, 0) and assert it raises ValueError and the orders row count is unchanged; assert quantity 1 is accepted.)
- **Reviewer / verifier:** reviewer-resolution-intake-I-1 / verifier-intake-1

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
