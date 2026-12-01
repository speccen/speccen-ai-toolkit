---
type: Phase
phase: "05 — Implementation"
status: IN PROGRESS
description: Order intake implementation
---

# Order intake — Implementation

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-11-21

|     | Info |
| --- | --- |
| **Planned** | `create_order(customer_id, sku, quantity)` |
| **Actual** | The parameter is named `product_code`, as in the catalogue service. |
| **Reason** | The catalogue API calls it `product_code`; the plan used an old name. |
| **Impact** | None on behaviour. |
| **Purpose preserved?** | Yes |
| **Decision** | APPROVED — the Architect, 2026-11-21 |
