# Code review — Coupon fix

- **Run:** `2026-12-17.coupon_fix/run-20261217T133337Z`
- **Scope:** branch — base `c487f611cbc98005b18a79a38095bd368b489171`, head `5a395ace4fe4308d243fa7a76aaa3ff819695c68`
- **Profile:** standard
- **Isolation:** subagents
- **Run status:** complete
- **Assessment:** open — not set

## Coverage

Units per status (24 in total): blocked 0 · candidate 5 · covered 4 · deferred 0 · not_applicable 15 · out_of_scope 0 · planned 0.

| Domain | Units | blocked | candidate | covered | deferred | not_applicable | out_of_scope | planned |
|---|---|---|---|---|---|---|---|---|
| resolution | 24 | 0 | 5 | 4 | 0 | 15 | 0 | 0 |

Units not reviewed, by reason:

- resolution · not_applicable · 4 unit(s): every intent item is a fix, not a refactoring
- resolution · not_applicable · 11 unit(s): every intent item of issues/42.md is a fix (label bug); the feature and whole-change classes have no plan, ADR or new dependency to compare with

Not available in this version: code-quality, architecture, performance, contract-compatibility, dependency-health, observability, ci-cd, documentation, delegation.
Blueprint: path `issues/42.md`.
Prior run: no prior run.

## Resolution

Intent sources: S-1 path `issues/42.md`.
Items per status: resolved 0 · partly 1 · not 2 · unknown 0.

| Item | Kind | Status | Source | Support |
|---|---|---|---|---|
| I-1 — A customer types `save10` on the cart page, then checks out. [...] The order gets a discount of 20 instead of 10. | fix | partly | S-1 | `resolution.fix-symptom-only:app/checkout.py:case-insensitive-dedup-only-in-checkout` |
| I-2 — (a) A coupon is applied once, whatever the letter case: `apply_coupon(cart, "save10")` followed by `apply_coupon(cart, "SAVE10")` gives a discount of 10. | fix | not | S-1 | `resolution.fix-symptom-only:app/checkout.py:case-insensitive-dedup-only-in-checkout` |
| I-3 — (b) The error for an unknown code names the code: `apply_coupon(cart, "nope")` raises `UnknownCoupon` whose message contains `nope`. | fix | not | S-1 | `resolution.item-unaddressed:app/cart.py:unknown-coupon-message-omits-code` |

## Findings

Confirmed: 2 · Needs validation: 1 · Rejected: 0 · Consider: 0

### Confirmed (confirmed)

#### The fix guards checkout only; Cart.add_coupon still treats save10 and SAVE10 as two coupons

- **Fingerprint:** `resolution.fix-symptom-only:app/checkout.py:case-insensitive-dedup-only-in-checkout`
- **Domain / class:** resolution / `resolution.fix-symptom-only`
- **Severity:** high — Acceptance (a) of issues/42.md fails on its own stated, ordinary input (the discount is 20, not 10) and money is at stake; the reported checkout path itself is fixed.
- **Reference:** requirement `S-1 issues/42.md (I-1)` — "A customer types `save10` on the cart page, then checks out. The cart page calls `apply_coupon(cart, "save10")`; at checkout the session applies the stored codes again, and it stores them in upper case (`SAVE10`). The order gets a discount of 20 instead of 10."
- **Location:** `app/checkout.py:5-8`, `app/cart.py:13-15`
- **Consequence:** The order gets a discount of 20 instead of 10, because one coupon is counted twice — hits Customers and the shop's revenue, when The same code arrives twice in different letter case outside the pre-held cart set. Examples: checkout(Cart(100), ['save10', 'SAVE10']), which returns 80 instead of 90, or apply_coupon(cart, 'save10') followed by apply_coupon(cart, 'SAVE10').
- **Description:** The double discount comes from Cart.add_coupon. It removes duplicates by exact string match (`if code not in self.coupons`), while discount() adds up COUPONS[code.upper()] for every stored code. The change does not touch this cause. It adds a guard in checkout() against the coupons the cart held before the loop. The set `held` is computed once and is not updated inside the loop, so checkout(Cart(100), ['save10', 'SAVE10']) still applies both codes. Calling apply_coupon(cart, 'save10') then apply_coupon(cart, 'SAVE10') outside checkout also stores both codes and gives a discount of 20. The same cause fails acceptance (a): apply_coupon(cart, "save10") then apply_coupon(cart, "SAVE10") gives a discount of 20, not 10 — merged from resolution.fix-ineffective:app/cart.py:coupon-case-duplicate (I-2).
- **Evidence:** `app/cart.py:14` — `if code not in self.coupons:`
- **Evidence:** `app/cart.py:18` — `return sum(COUPONS[code.upper()] for code in self.coupons)`
- **Evidence:** `app/checkout.py:5` — `held = {code.upper() for code in cart.coupons}`
- **Evidence:** `app/checkout.py:7` — `if code.upper() not in held:`
- **Fix:** In Cart.add_coupon, compare and store the normalised code (code.upper()), so the case-insensitive check lives where the duplicate is created. The guard in checkout() is then no longer needed. (invariant: A cart holds each coupon at most once, whatever the letter case of the code; test: Two tests. First: cart = Cart(100); apply_coupon(cart, 'save10'); apply_coupon(cart, 'SAVE10'); assert cart.discount() == 10. Second: checkout(Cart(100), ['save10', 'SAVE10']) == 90.)
- **Reviewer / verifier:** reviewer-resolution-coupon-I-1 / verifier-coupon-1

#### No test reaches the reported input (save10 in the cart, then checkout with SAVE10)

- **Fingerprint:** `resolution.fix-unpinned:tests/test_checkout.py:no-test-lowercase-cart-then-uppercase-checkout`
- **Domain / class:** resolution / `resolution.fix-unpinned`
- **Severity:** low — The Resolution anchor puts a fix with no test on the reported input at low; on the reported input the checkout guard gives 10 today.
- **Reference:** requirement `S-1 issues/42.md (I-1)` — "A customer types `save10` on the cart page, then checks out. [...] The order gets a discount of 20 instead of 10."
- **Location:** `tests/test_checkout.py:7-12`
- **Consequence:** A regression of #42 (a discount of 20 instead of 10) passes the test suite — hits Maintainers and customers, when A later change removes or breaks the guard in checkout()
- **Description:** The change adds test_no_coupon, which applies no code. The existing test_one_coupon starts with an empty cart. No test applies 'save10' to the cart and then calls checkout with ['SAVE10']. That is the reported input of #42, so the failure can return unnoticed.
- **Evidence:** `tests/test_checkout.py:9` — `self.assertEqual(checkout(Cart(100), ["SAVE10"]), 90)`
- **Evidence:** `tests/test_checkout.py:12` — `self.assertEqual(checkout(Cart(100), []), 100)`
- **Fix:** Add a regression test to CheckoutTest (invariant: A test exercises the reported input of #42; test: cart = Cart(100); apply_coupon(cart, 'save10'); self.assertEqual(checkout(cart, ['SAVE10']), 90))
- **Reviewer / verifier:** reviewer-resolution-coupon-I-1 / verifier-coupon-2

### Needs validation (needs_validation)

#### UnknownCoupon for an unknown code has no message, so it does not name the code (issue #42 acceptance (b))

- **Fingerprint:** `resolution.item-unaddressed:app/cart.py:unknown-coupon-message-omits-code`
- **Domain / class:** resolution / `resolution.item-unaddressed`
- **Reference:** requirement `issues/42.md (S-1), Acceptance (b), intent item I-3` — "(b) The error for an unknown code names the code: `apply_coupon(cart, "nope")` raises `UnknownCoupon` whose message contains `nope`."
- **Location:** `app/cart.py:21-23`, `app/checkout.py:7-8`
- **Consequence:** apply_coupon(cart, "nope") raises UnknownCoupon with an empty message, so the error does not say which code was refused — hits Callers of apply_coupon and checkout that report the error, such as the cart page showing why a code was refused, when Any code whose upper-case form is not a key of COUPONS, for example "nope"
- **Description:** Issue #42 acceptance (b) requires apply_coupon(cart, "nope") to raise UnknownCoupon whose message contains "nope". The change edits only app/checkout.py and tests/test_checkout.py. apply_coupon in app/cart.py still raises UnknownCoupon() with no arguments, so str(exc) is the empty string.
- **Evidence:** `app/cart.py:4` — `class UnknownCoupon(Exception):`
- **Evidence:** `app/cart.py:22` — `if code.upper() not in COUPONS:`
- **Evidence:** `app/cart.py:23` — `raise UnknownCoupon()`
- **Evidence:** `app/checkout.py:8` — `apply_coupon(cart, code)`
- **Missing fact:** the severity: the verifier set low (a message detail a caller can work around), the record check set high (acceptance (b) fails entirely on its stated input), and a second verifier set medium (a scenario that fails only on the error input the intent names); all three agree the defect holds
- **Validation plan:** the person reads DOMAIN.md → Severity anchors against acceptance (b) of issues/42.md and sets the severity; the fix stays: raise UnknownCoupon(code) at app/cart.py:23, with a test that asserts after the with-block that 'nope' is in str(cm.exception)
- **Reviewer / verifier:** reviewer-resolution-coupon-I-3 / verifier-coupon-3

### Rejected (rejected)

None.

### Consider (consider)

None.

## Resolved since the prior run

None.

---

Generated by `review_tool.py render` from `run.json`, `coverage-ledger.json`, `findings.json` and, when present, `resolution.json`. Do not edit by hand.
