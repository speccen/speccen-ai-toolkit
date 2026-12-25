---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: One place in each layer generates the STE text, so the DSL text fits there; three state kinds need an additive statement; method calls and missing values are decisions for Phase 03
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** the rule model, both rule layers with their pages and views, the four example builders and the tests were read; every rule of the sample and of both fixtures was listed with its facts.

**Outcome:** the change fits the structure; the conversion of conditions is the difficult part → [full detail](./phase.md#outcome)

**Open items carried forward:** O-3 to O-7 (Phase 03) → [detail](./phase.md#open-items)

**Evolution-gap doc:** not generated — no structural evolution-blocker found; the feature slots into the current architecture

**Delegated decisions:** none in this phase

## Delegate gate check

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions table complete | pass | no extensions folder | n/a — bundle-internal |
| 2 | Architecture overview with position | pass | phase.md → Architecture Overview; K-1, K-2 | confirmed (run 1) |
| 3 | Behaviour with all paths, ASCII diagram | pass | phase.md → Behavioural Analysis | confirmed (run 1) |
| 4 | Data model with facts for each kind | pass | phase.md → Data Model; K-3, K-4 | confirmed (run 1) |
| 5 | Convention folders scanned; table created | pass | phase.md#conventions: `.github/SECURITY.md` | n/a — bundle-internal |
| 6 | Patterns identified | pass | phase.md → Coding Patterns & Style | n/a — bundle-internal |
| 7 | Performance analysed | pass | phase.md → Performance Characteristics | n/a — bundle-internal |
| 8 | Test conventions and pins | pass | phase.md → Known Issues; K-6, K-7 | confirmed (run 1) |
| 9 | Evolution gap determined | pass | not generated: no indicator fires | n/a — bundle-internal |
| 10 | Similar components compared | pass | K-8 | confirmed (run 1) |
| 11 | Known issues captured | pass | K-5 | confirmed (run 1) |
| 12 | No blocking open question | pass | O-3 to O-7 are decisions for Phase 03 | n/a — bundle-internal |
| 13 | Summary written, index current | pass | this file | n/a — bundle-internal |
| noticed-1 | the two explainers have different signatures | not relevant, because the DSL writer is called next to them and does not use their parameters | phase.md → Behavioural Analysis | — |
| noticed-2 | a new key on a rule record makes T-1 and T-2 of the navigation bundle fail | already recorded | phase.md → Known Issues | — |

**Claims**

- K-1 (row 2) · `explain(` is called for rules in exactly one place of each model file · `grep -nE 'explain\(r' skills/arch/arch-ontology-components-*/scripts/*_model.py | grep -v 'def '` · 2 lines: domain_model.py and behaviour_model.py → confirmed (run 1)
- K-2 (row 4) · `RM.make_rule(` is the only way both models build a record · `grep -rn 'make_rule(' skills/arch/arch-ontology-components-*/scripts | wc -l` · 2 → confirmed (run 1)
- K-3 (row 4) · a guard of kind `guard`, `if`, `else` or `case` exists in the domain scanner · read `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` near lines 125–165 · the four kinds are the only ones → confirmed (run 1)
- K-4 (row 4) · `protects` is sorted by name · `grep -n 'protects=' skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py` · every value is `sorted({…})` → confirmed (run 1)
- K-5 (row 11) · no `TODO`, `FIXME` or `HACK` in the rule code · `grep -rnE 'TODO|FIXME|HACK' skills/arch/*.py skills/arch/arch-ontology-components-domain/scripts skills/arch/arch-ontology-components-behaviour/scripts --include=*.py` · no output → confirmed (run 1)
- K-6 (row 8) · T-1 and T-2 compare whole rule records · read `behaviour_snapshot` and `domain_snapshot` in `tests/arch-ontology/test_ontology_navigation.py` · both return the full `rules` list → confirmed (run 1)
- K-7 (row 8) · the row markup is pinned · `grep -n '<tr id=' tests/arch-ontology/test_domain_ontology.py` · one line, `<tr id="r=side-effect:Booking.BookedAt@default"><td><code>` → confirmed (run 1)
- K-8 (row 10) · `ontology_index.py`, `ontology_links.py` and `rule_model.py` are the only Python files directly in `skills/arch/` · `ls skills/arch/*.py` · 3 files → confirmed (run 1)
