---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: The export fits as one more pure projection of schema.json; type mapping, unique names, dangling references, keys, file format and validation go to Phase 03
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** orientation, architecture, the `write_outputs` flow, `regenerate` and the
sample build, the `schema.json` data model against the Ossie `0.3.0.dev0` target, patterns and
test conventions, performance, peers, every place that lists the data store's files;
conventions confirmed (`.github/SECURITY.md`, the CI workflow, the skill's own rules).

**Outcome:** every output except `schema.json` is already a pure projection of it, and the leak
check covers every file before any write; the Ossie export fits as a peer of `render_view.py`.
The code and CI are standard-library only, while Ossie's own validator needs `pyyaml` and
`jsonschema` → [full detail](./phase.md#outcome)

**Delegated decisions:** none in this phase (DD-1 – DD-5 from Phase 01).

**Open items carried forward:** O-1, O-2, O-6 – O-10 to Phase 03; O-4, O-5 to Phase 04; O-3
closed → [detail](./phase.md#open-items)

**Evolution-gap doc:** not generated — no structural evolution-blocker found; the feature slots
into the current architecture (no indicator fires: the projection pattern, the leak check and the
file listings already exist; the naming and type gaps are mapping rules, not a data-model or
contract limitation of the system).

## Delegate gate check

Self-check: done — 4 corrections (three `path:line` citations corrected before the verifier ran; log times aligned with the clock)

| item | result | evidence | verified |
|---|---|---|---|
| 1. Extensions | pass | [Extensions](./phase.md#extensions) — none exist | n/a — bundle-internal |
| 2. Architecture overview | pass | [Architecture Overview](./phase.md#code-analysis) | confirmed (run 1) |
| 3. Behaviour, all paths | pass | `write_outputs`, `regenerate`, sample build | confirmed (run 1) |
| 4. ASCII flow diagram | pass | `write_outputs` diagram: leak branch and write branch (`inspect_datastore.py:664–688`) | confirmed (run 1) |
| 5. Data model with cardinalities | pass | Data Model: 7 facts + target format; sample and fixture counts | confirmed (run 1) |
| 6. `.claude/` and `.github/` scanned | pass | Conventions: `.claude/` absent; `.github/SECURITY.md` | confirmed (run 1) |
| 7. Conventions table | pass | [Project Conventions Confirmation](./phase.md#conventions) | confirmed (run 1) |
| 8. Patterns identified | pass | stdlib only, deterministic, `yaml_str`, pure text builders | confirmed (run 1) |
| 9. Performance | pass | O(tables × columns + FKs); 16 KB split rule | n/a — bundle-internal |
| 10. Similar components | pass | `render_view.py`, `ontology_files.py`, `probe.py` | not on list — low risk |
| 11. Known issues verbatim | pass | no TODO/FIXME/HACK/XXX; `inspect_datastore.py:675` quoted | confirmed (run 1) |
| 12. Executive summary | pass | [Executive Summary](./phase.md#outcome) | n/a — bundle-internal |
| 13. Evolution-gap determination | pass | above: not generated, reason stated | n/a — bundle-internal |
| 14. Summary written and linked | pass | this file | n/a — bundle-internal |
| 15. `index.md` current | pass | [index](../index.md) | n/a — bundle-internal |
| 16. No blocking open question | pass | O-1 – O-10 each name Phase 03 or 04; none needs an answer before Phase 03 | n/a — bundle-internal |
| noticed-1 | K-13: `counts` also holds `primary_keys: 24`, `check_constraints: 7`, `indexes: 4` | not relevant, because the claim named only the counts the analysis uses, and they match | K-13 | — |
| noticed-2 | K-15: `write_outputs` returns the `tables` folder as one entry, printed as `wrote <dir>/ (N pages)` | not relevant, because the analysis says the list "drives the wrote lines", which holds | K-15 | — |

Claims
- K-1 (row 4) · leak check over every file text before any write · `sed -n 664,690p inspect_datastore.py` · `hits` at 676 before writes → confirmed
- K-2 (row 3) · `regenerate` does not write `view.html` · `sed -n 384,396p ontology_files.py` · → confirmed
- K-3 (row 3) · `make_sample.build` does not call `write_outputs` · `sed -n 165,173p make_sample.py` · → confirmed
- K-4 (row 3) · sample test compares file lists and bytes · `sed -n 216,229p test_arch_ontology.py` · → confirmed
- K-5 (row 8) · CI has no `pip install` · `cat .github/workflows/arch-ontology.yml` · → confirmed
- K-6 (row 8) · no `yaml`/`jsonschema` import in the scripts · grep count = 0 · → confirmed
- K-7 (row 8) · `yaml_str` writes a JSON string · `sed -n 51,52p ontology_files.py` · → confirmed
- K-8 (row 5) · references linked only when in `known` · `ontology_files.py:256–260, 326–330` · → confirmed
- K-9 (row 5) · `PG_RELS` excludes extension-owned objects · `inspect_datastore.py:476–481` · → confirmed
- K-10 (row 3) · `remove_stale` deletes only `summary-*.md`, `tables/*.md` · `ontology_files.py:245–253` · → confirmed
- K-11 (row 11) · no TODO/FIXME/HACK/XXX · grep count = 0 · → confirmed
- K-12 (row 6) · only `.github/SECURITY.md`; no `.claude/` · `find` · → confirmed
- K-13 (row 5) · sample counts 24 / 2 / 186 / 34 / 9 / 4 · python one-liner · → confirmed
- K-14 (row 7) · rule 5 verbatim · `grep -n "Facts only" -A2 SKILL.md` · → confirmed
- K-15 (row 3) · `main` prints the list `write_outputs` returns · `inspect_datastore.py:728–733` · → confirmed
