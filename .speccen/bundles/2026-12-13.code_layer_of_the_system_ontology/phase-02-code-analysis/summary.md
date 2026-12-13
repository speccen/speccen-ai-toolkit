---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: The code layer can follow the data-store pattern, but the ontology index is single-layer; extraction method, index, secrets and a viewer go to Phase 03
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** orientation on the arch skills and the ontology wiring; the layer pattern;
the index seam (with its flow); the data the layer joins to; EF Core and DI facts to confirm;
conventions; test conventions; peers.

**Outcome:** the code layer fits the data-store layer's pattern, but `build_index` rebuilds the
ontology index with data stores only, its intro says "nothing here is inferred", and the store's
System ontology line counts data stores; the extraction method must avoid a new dependency
(Roslyn needs a NuGet package; CI has no .NET SDK) → [full detail](./phase.md#outcome)

**Delegated decisions:** none in this phase.

**Open items carried forward:** O-1 – O-7, O-9 – O-11 to Phase 03 (O-11: the Architect's request
for a browsable view); O-8 to Phase 04 → [detail](./phase.md#open-items)

**Evolution-gap doc:** generated → [doc-evolution-gap.md](./doc-evolution-gap.md) (rule-triggered:
missing seam — the ontology index holds one layer)

## Delegate gate check

Self-check: done — 3 corrections (three line citations corrected before the verifier ran)

| item | result | evidence | verified |
|---|---|---|---|
| 1. Extensions | pass | none exist | n/a — bundle-internal |
| 2. Architecture overview | pass | the layer pipeline diagram | confirmed (run 1) |
| 3. Behaviour, all paths | pass | `build_index` paths; `arch-data-probe` code reading | confirmed (run 1) |
| 4. ASCII flow diagram | pass | `build_index` diagram (skip / add / write) | confirmed (run 1) |
| 5. Data model | pass | join keys to `schema.json` and `ossie.json`; EF Core sources; cardinalities | confirmed (run 1) |
| 6. `.claude/`, `.github/` scanned | pass | `.claude/` absent; `SECURITY.md`; CI workflow | confirmed (run 1) |
| 7. Conventions table | pass | [conventions](./phase.md#conventions) | confirmed (run 1) |
| 8. Patterns | pass | stdlib, deterministic, JSON source + pages, leak check | confirmed (run 1) |
| 9. Performance | pass | static scan O(files × size); selective reading | n/a — bundle-internal |
| 10. Similar components | pass | data-store skill, data probe, Ossie export | n/a — bundle-internal |
| 11. Known issues verbatim | pass | `INDEX_INTRO`; `system-ontology.md:13` | confirmed (run 1) |
| 12. Executive summary | pass | [outcome](./phase.md#outcome) | n/a — bundle-internal |
| 13. Evolution-gap determination | pass | generated, indicator 2, three evidence lines | confirmed (run 1) |
| 14. Summary and index | pass | this file; [index](../index.md) | n/a — bundle-internal |
| 15. No blocking open question | pass | every open item names Phase 03 or 04 | n/a — bundle-internal |
| noticed-1 | CI runs `node --check` without a `setup-node` step; it relies on the runner's Node | not relevant, because this phase changes no CI; a new viewer would rely on the same runner Node, noted for Phase 04 | K-7 | — |

Claims
- K-1 (row 4) · `build_index` writes a "Data stores" section only → confirmed
- K-2 (row 11) · "nothing here is inferred" at `ontology_files.py:339` → confirmed
- K-3 (row 11) · `system-ontology.md:13` one layer → confirmed
- K-4 (row 13) · the store line counts data-store folders → slip — at `durable-store.md:149–150` (the phrase wraps); citation corrected
- K-5 (row 3) · `arch-data-probe/SKILL.md:40–42, 83–84` → confirmed
- K-6 (row 8) · leak check at `inspect_datastore.py:679–684` → confirmed
- K-7 (row 6) · CI: no .NET SDK; stdlib unittest → confirmed
- K-8 (row 5) · the two standing decisions are active → confirmed
- K-9 (row 2) · no `.cs` file in the repository → confirmed
- K-10 (row 8) · data-store rule 7 → confirmed
