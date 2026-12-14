---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: Role styles, ClientApi and Generic, coloured boxes, cylinder tables, a role legend and a coloured minimap implemented; T-1 – T-10 green; 93 tests pass
---

<a id="phase-top"></a>
# Design language for the component ontology view — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

### Project Conventions Re-Confirmation (Phase 05)

#### `.claude/`
**Re-Read:** — the folder does not exist; there is no `CLAUDE.md`.

#### `.github/SECURITY.md`
**Re-Read:** ✓  
**CRITICAL/MANDATORY Rules Impacting This Implementation:**
- "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests." — not affected by this change.

**Other Rules Impacting This Implementation:**
- In scope: "Prompt-injection weaknesses in the skills and workflows" — a taxonomy colour becomes page content; DD-13 validates it (T-2) and the view sets it only through style properties.

#### `.github/workflows/arch-ontology.yml`
**Re-Read:** ✓  
**Other Rules Impacting This Implementation:**
- Tests run with `python -I -m unittest discover -s tests/arch-ontology`; every viewer `.js` must pass `node --check`.

#### `skills/arch/arch-ontology-components/SKILL.md` (the skill's own rules)
**Re-Read:** ✓  
**Rules Impacting This Implementation:**
- Rule 6: "never hard-wire IDesign's role names in a report or a decision."
- Rule 7: "No file has a timestamp, so unchanged code gives identical files. Never edit generated files by hand." — the sample is regenerated with `make_sample.py`, never edited.
- Standard library only; no install.

Plan confirmed by the delegate — 2026-12-14. Begin with plan Phase 1 (safety net, seams, failing tests), then work through Phases 2–5 without stopping.

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-14

|     | Info |
| --- | --- |
| **Planned** | Plan 1.4: "T-1 and the 83 existing tests pass; T-2 – T-10 fail red." |
| **Actual** | After the seam edit, `DocumentTests.test_documents_and_sample` (an earlier bundle's T-14) failed until plan 5.2, and after plan Phase 3 also `ContractTests.test_documents_and_sample`. |
| **Reason** | The committed sample `view.html` inlines the viewer source and the sample `components.json` reflects the default taxonomy, so any viewer or taxonomy change makes the committed sample stale until `make_sample.py` runs (plan 5.2). |
| **Impact** | None on the remaining plan: 5.2 rebuilds the sample; both tests pass at `f2c902b`. |
| **Purpose preserved?** | Yes — Phase 1's Why (pin the layout, see every Proof test red for the right reason) holds. |
| **Reach** | local — the order of steps inside this bundle |
| **Decision** | APPROVED (delegated) — expected effect of a planned step; resolved by plan 5.2 ([DD-21](../delegated-decisions.md#dd-21)) |

graduation-candidate: any change to a viewer or to the default taxonomy makes the committed components sample stale until `make_sample.py` runs — a lesson for later ontology work.

### Deviation 2 — 2026-12-14

|     | Info |
| --- | --- |
| **Planned** | Plan 4.2: `draw.js` calls `Layout.look` for each node (the plan does not say how `data` reaches `Draw.render`); plan 4.3: the minimap fills each rectangle that has a fill. |
| **Actual** | `Draw.render(svg, graph, sizes, placed, onNode, data)` takes the model as a sixth argument (the test writer's T-5/T-6 call shape); the minimap keeps the accent colour for the selected box instead of its fill. |
| **Reason** | The plan left the route of `data` open; the selected box must stay visible in the minimap as before. |
| **Impact** | None; T-5, T-6, T-8 pass. |
| **Purpose preserved?** | Yes — Phase 4's Why holds. |
| **Reach** | local — inside the viewer |
| **Decision** | APPROVED (delegated) — implementation detail within the plan ([DD-22](../delegated-decisions.md#dd-22)) |

### Deviation 3 — 2026-12-14

|     | Info |
| --- | --- |
| **Planned** | Plan 2.1: `HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")`, matched with the pattern. |
| **Actual** | `HEX = re.compile(r"#[0-9A-Fa-f]{6}")` with `HEX.fullmatch`. |
| **Reason** | In Python `$` also matches before a trailing newline, so `"#FFC000\n"` passed the planned pattern; `fullmatch` accepts exactly seven characters, which is what DD-13 decides. |
| **Impact** | Stricter validation; T-2 passes. |
| **Purpose preserved?** | Yes — Phase 2's Why (the style is safe before anything uses it) is served better. |
| **Reach** | local — implements DD-13 as decided |
| **Decision** | APPROVED (delegated) — closes a gap in the planned pattern ([DD-23](../delegated-decisions.md#dd-23)) |

### Iteration 2 — 2026-12-14 (the Architect overrides DD-12)

|     | Info |
| --- | --- |
| **Trigger** | The Architect, log.md 14:35: "a single should not be rendered as a database resource, but rather as a rectangle like outher component/resources;" |
| **Change** | Tables are rectangles in `#4472C4`: `cylinder` and the `path` branch removed from `layout.js` and `draw.js`; `.shape`, `.swatch.cylinder` CSS removed; `.node.table rect` uses `var(--role-fill)`; `SKILL.md` updated; sample rebuilt. T-6, T-7, T-10 follow the amended R-5 ([Phase 04 iteration 2](../phase-04-specification/phase.md#iteration-2)). |
| **Validation** | T-6, T-7 red on the iteration-1 code, then the full suite green (93); `node --check` passes; headless render: blue rectangles, legend box swatch |
| **Decision** | the Architect's ([DD-12](../delegated-decisions.md#dd-12) OVERRIDDEN) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | safety-net | pass | 614f2de | `unittest discover -k test_layout_is_unchanged` OK on the unchanged code (before the seams) |
| T-2 | red-first | red | b02f4ba | assertion: 7 subtests `ValueError not raised`; CLI `0 != 2` |
| T-3 | red-first | red | b02f4ba | assertion: `None is not an instance of dict` (no role_styles) |
| T-4 | red-first | red | b02f4ba | assertion: role list differs (`['Client', …] != ['ClientApi', …]`) |
| T-5 | red-first | red | b02f4ba | assertion: `None != '#000000'` (ink stub) |
| T-6 | red-first | red | b02f4ba | assertion: `{'fill': None, 'shape': 'box'} != {… '#4472C4', 'cylinder'}` |
| T-7 | red-first | red | b02f4ba | assertion: `[] != [{'label': 'ClientApi', …}]` |
| T-8 | red-first | red | b02f4ba | assertion: `None != '#FFC000'` (minimap rect) |
| T-9 | red-first | red | b02f4ba | assertion: `view.html has no id="role-legend"` |
| T-10 | red-first | red | b02f4ba | assertion: `SKILL.md does not name style` |
| T-1 | green | pass | f2c902b | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 93 tests, OK |
| T-2 | green | pass | f2c902b | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 93 tests, OK |
| T-3 | green | pass | f2c902b | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 93 tests, OK |
| T-4 | green | pass | f2c902b | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 93 tests, OK |
| T-5 | green | pass | f2c902b | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 93 tests, OK |
| T-6 | green | pass | f2c902b | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 93 tests, OK |
| T-7 | green | pass | f2c902b | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 93 tests, OK |
| T-8 | green | pass | f2c902b | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 93 tests, OK |
| T-9 | green | pass | f2c902b | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 93 tests, OK |
| T-10 | green | pass | f2c902b | `python3 -I -m unittest discover -s tests/arch-ontology`: Ran 93 tests, OK |
| T-6 | red-first | red | 0ec2f50 | iteration 2, rewritten test against the iteration-1 code (`git stash` of the code): `{'fill': '#4472C4', 'shape': 'cylinder'} != {… 'box'}` |
| T-7 | red-first | red | 0ec2f50 | iteration 2, same run: Tables entry `'shape': 'cylinder'` ≠ `'box'` |
| T-6 | green | pass | 17b1877 | iteration 2: `unittest discover -s tests/arch-ontology` OK (93) |
| T-7 | green | pass | 17b1877 | iteration 2: same run |
| T-10 | green | pass | 17b1877 | iteration 2: same run (sample rebuilt) |
| T-1 | green | pass | 17b1877 | iteration 2: layout unchanged |
| T-2 | mutant | killed | dca9e7d | the Architect's request (log.md 14:53): new case `{"fill": "#FFC000\n"}`; with the planned `^…$` + `match` restored temporarily, the subtest fails; restored to `fullmatch`, it passes |
| T-2 | green | pass | dca9e7d | full suite: 93 tests OK |

<a id="implementation-summary"></a>
## Implementation Summary

| Plan phase | Commit | Result |
|---|---|---|
| 1 — Safety net, seams, failing tests | `b02f4ba` | T-1 pinned and passing on the unchanged code; seams in `layout.js`, `minimap.js`; T-2 – T-10 red for the right reason |
| 2 — Validation and model key | `f2c902b` | `STYLE_KEYS`, `HEX` (fullmatch, Deviation 3), style check in `load_taxonomy`, `role_styles` in `build` |
| 3 — Default taxonomy | `f2c902b` | `ClientApi` first, `Generic` last, seven fills, `may_call` per DD-10/DD-11; assertions at test lines 92 and 260 (DD-19) |
| 4 — View | `f2c902b` | `ink`, `look`, `legend`, `cylinder` in `layout.js`; styled groups and cylinder paths in `draw.js`; minimap fills; Roles legend; CSS rules |
| 5 — Documents and sample | `f2c902b` | `SKILL.md` (view, `role_styles`, taxonomy `style`, default colours), `README.md`; sample rebuilt |

Validation: 93 tests pass; `node --check` passes for both viewers; headless render of the sample `view.html` (scratchpad `view.png`): coloured boxes with readable text, blue cylinder tables, the Roles legend (7 roles + Tables), coloured minimap, no JavaScript error. `scripts/check_guardrails.py` reports 4 problems in the governing skill's ontology guardrails, which are the same on the unchanged code (`git stash` run) and outside this change.

<a id="outcome"></a>
## Outcome

The component view now speaks the Architect's design language: role colours from a validated taxonomy `style`, cylinder tables, a Roles legend and a coloured minimap. Every planned test is green at level light, and the layout is unchanged (T-1).

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-6 | [O-6 \| Pre-existing guardrail failures] `scripts/check_guardrails.py` reports 4 removed ontology guardrails on `main` too | outside this bundle — for the Architect |
