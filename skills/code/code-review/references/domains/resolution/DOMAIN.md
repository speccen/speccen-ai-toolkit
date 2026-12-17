# Domain: Resolution

**Applies when:** Recon selects the Resolution domain. Read it, and [INTENT.md](INTENT.md), before you review or verify a Resolution unit.

The Resolution domain asks: **does the change do what its intent says — deliver the feature, fix
the reported issue, or reach the goal of the refactoring — and does it respect the decisions
(ADRs) and the approved deviations?**

Seed material: `sdd-retrospective` → Functional requirements and Deviations & scope; the speccen
governing skill → Phase 04 requirements (`R-<n>`, `SHALL`, `WHEN`/`THEN`) and the Deviation
Protocol.

## When it applies

- An intent source exists for the change ([INTENT.md](INTENT.md) says where to look). With no
  intent source, record every Resolution unit `not_applicable` with the reason "no intent source".
- Every unit whose changed code implements, or should implement, an intent item, a scenario or an
  ADR consequence.
- One reviewer reviews one intent item at a time, and returns the item's status with its support.

The checks depend on the kind of the intent item.

### Feature

Each acceptance item holds on its stated input. Classes: `resolution.scenario-divergence`,
`resolution.missing-requirement`, `resolution.item-unaddressed`, and for the whole change
`resolution.adr-violation`, `resolution.unrecorded-deviation`, `resolution.scope-creep`,
`resolution.unapproved-dependency`.

### Fix

The reported failure no longer happens **on the reported input**, the change removes the cause
and not only one symptom of it, and a test reaches the reported input. Classes:
`resolution.fix-ineffective`, `resolution.fix-symptom-only`, `resolution.fix-unpinned`,
`resolution.item-unaddressed`.

### Refactoring

The behaviour stays the same on every path the change touches, and the stated goal of the
restructuring is reached (the duplication removed, the dependency cut, the module split).
Classes: `resolution.refactor-behaviour-change`, `resolution.refactor-goal-missed`.

### Boundary with Testing

Resolution asks only whether **a** test reaches the reported input of a fix
(`resolution.fix-unpinned`). Whether that test would catch the failure — its assertions, its
mutants — belongs to the Testing domain. Never report the same gap in both.

## Gate

A Resolution finding names all four:

1. **The reference** — the intent item, requirement, scenario or ADR, quoted with its id and
   source.
2. **Where** — the changed lines that implement it, or the place where it should be implemented.
3. **The concrete result** — the observed behaviour on a **stated input** that differs from the
   reference ("`create_order(…, 0)` stores an order; R-1 says it raises `ValueError`"), and who
   relies on the reference.
4. **The evidence** — the code path for that input, quoted.

A difference in naming, structure or style that changes no behaviour is not a finding. A
difference that an approved deviation or a later ADR records is not a finding. A behaviour the
intent does not mention is not a divergence; at most it is a `consider` note about scope.

## Item status

Each intent item ends with one status in `resolution.json` ([RECORDS.md](../../RECORDS.md)):

- `resolved` — the code does what the item says; quote the evidence.
- `partly` — part of the item holds and part does not; name the Resolution record that shows the
  part that does not.
- `not` — the item does not hold; name the Resolution record that shows it.
- `unknown` — the decisive fact is outside the source; state the missing fact.

An item is `partly` or `not` only through a `confirmed` or `needs_validation` record of this
domain. Without such a record, the item is `resolved` or `unknown`.

## Severity anchors

Only `confirmed` records get a severity. It follows what breaks for whoever relies on the
reference.

- **critical** — the code does the opposite of a requirement on a main path, with data or money
  at stake, or it breaks an ADR that protects data (for example, it removes rows that the ADR
  keeps).
- **high** — a requirement or acceptance scenario fails on a stated, ordinary input, or a
  required behaviour is missing entirely; a fix that does not fix on the reported input; a
  refactoring that changes behaviour on a main path.
- **medium** — a scenario fails only on an edge or error input that the intent names; a fix that
  removes one symptom while the cause still fails on another path.
- **low** — a requirement holds, but a detail the intent states (a message, an event payload
  field) differs and a consumer can work around it; a fix with no test that reaches the reported
  input; a refactoring goal only partly reached.
- **info** — a divergence that only matters together with another finding.

## Needs validation

Use `needs_validation` when the decisive fact is outside the source:

- the requirement depends on configuration or deployment (a feature flag, a scheduler);
- the intent refers to a document or system that the review cannot read;
- the reported failure depends on data or an environment that the issue does not show;
- an approved deviation is mentioned but its record is not in the repository.

## Smallest fix

Quote the intent item, state the behaviour it requires on the stated input, and name the
narrowest code change that makes the scenario pass, with the test that proves it. For a fix,
name the cause the change must remove. If the code is right and the intent is out of date, say
so: the fix is a recorded deviation, a new ADR or an updated issue, which the person decides —
never edit the intent to match the code.

## Anti-patterns

1. Reporting a recorded, approved deviation as a divergence.
2. Reporting renamed parameters or restructured code that changes no behaviour.
3. Reading intent from a requirement that no source states.
4. Using a stale plan when a later ADR or deviation supersedes it — read the whole intent.
5. Reporting a missing feature that the intent puts in a later phase or out of scope.
6. Treating the absence of an intent source as a finding.
7. Judging the strength of a fix's test — that belongs to Testing.
8. Marking an item `not` or `partly` without a record that shows it.
9. Raising one cause under two classes (an ADR violation and the scenario that restates it, a
   fix that is both ineffective and symptom-only): name the class that covers the whole cause.
