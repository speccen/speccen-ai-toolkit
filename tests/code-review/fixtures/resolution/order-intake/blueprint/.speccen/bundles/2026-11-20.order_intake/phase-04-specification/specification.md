---
type: Specification
phase: "04 — Specification"
status: COMPLETE
description: Order intake — create, cancel and delete orders
---

# Order intake

## Requirements & acceptance scenarios

### Requirement R-1: Quantity is at least one
The system SHALL reject an order whose quantity is less than 1.

#### Scenario: Zero quantity
- WHEN `create_order(customer_id, product_code, 0)` is called
- THEN it raises `ValueError` and stores nothing

### Requirement R-2: Order created event
The system SHALL publish the event `order.created` with the order id after it stores a new order.

#### Scenario: Event after insert
- WHEN `create_order` stores an order
- THEN the bus receives `order.created` with the new order id

### Requirement R-3: Cancel and delete keep the row
The system SHALL cancel an order by setting its status to `cancelled`, and SHALL delete an order by setting its status to `deleted` (ADR 2026-11-20.soft_delete_orders).

#### Scenario: Delete
- WHEN `delete_order(order_id)` is called
- THEN the order row still exists with status `deleted`
