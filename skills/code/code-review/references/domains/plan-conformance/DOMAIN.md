# Domain: Plan conformance

**Applies when:** Recon selects the Plan conformance domain. Read it, and [BLUEPRINTS.md](BLUEPRINTS.md), before you review or verify a Plan conformance unit.

The Plan conformance domain asks: **does the changed code do what its blueprint says — the
requirements, the acceptance scenarios, the decisions (ADRs) and the approved deviations?**

Seed material: `sdd-retrospective` → Functional requirements and Deviations & scope; the speccen
governing skill → Phase 04 requirements (`R-<n>`, `SHALL`, `WHEN`/`THEN`) and the Deviation
Protocol.

## When it applies

- A blueprint exists for the change ([BLUEPRINTS.md](BLUEPRINTS.md) says where to look). With no
  blueprint, record every Plan conformance unit `not_applicable` with the reason "no blueprint".
- Every unit whose changed code implements, or should implement, a requirement, a scenario or an
  ADR consequence.

## Gate

A Plan conformance finding names all four:

1. **The reference** — the requirement, scenario or ADR, quoted with its id and path.
2. **Where** — the changed lines that implement it, or the place where it should be implemented.
3. **The concrete result** — the observed behaviour on a **stated input** that differs from the
   reference ("`create_order(…, 0)` stores an order; R-1 says it raises `ValueError`"), and who
   relies on the reference.
4. **The evidence** — the code path for that input, quoted.

A difference in naming, structure or style that changes no behaviour is not a finding. A
difference that an approved deviation or a later ADR records is not a finding. A behaviour the
blueprint does not mention is not a divergence; at most it is a `consider` note about scope.

## Severity anchors

Only `confirmed` records get a severity. It follows what breaks for whoever relies on the
reference.

- **critical** — the code does the opposite of a requirement on a main path, with data or money
  at stake, or it breaks an ADR that protects data (for example, it removes rows that the ADR
  keeps).
- **high** — a requirement or acceptance scenario fails on a stated, ordinary input, or a
  required behaviour is missing entirely.
- **medium** — a scenario fails only on an edge or error input that the blueprint names.
- **low** — a requirement holds, but a detail the blueprint states (a message, an event payload
  field) differs and a consumer can work around it.
- **info** — a divergence that only matters together with another finding.

## Needs validation

Use `needs_validation` when the decisive fact is outside the source:

- the requirement depends on configuration or deployment (a feature flag, a scheduler);
- the blueprint refers to a document or system that the review cannot read;
- an approved deviation is mentioned but its record is not in the repository.

## Smallest fix

Quote the reference, state the behaviour it requires on the stated input, and name the narrowest
code change that makes the scenario pass, with the test that proves it. If the code is right and
the blueprint is out of date, say so: the fix is a recorded deviation or a new ADR, which the
Architect decides — never edit the blueprint to match the code.

## Anti-patterns

1. Reporting a recorded, approved deviation as a divergence.
2. Reporting renamed parameters or restructured code that changes no behaviour.
3. Reading intent from a requirement that the blueprint does not state.
4. Using a stale plan when a later ADR or deviation supersedes it — read the whole blueprint.
5. Reporting a missing feature that the blueprint puts in a later phase or out of scope.
6. Treating the absence of a blueprint as a finding.
