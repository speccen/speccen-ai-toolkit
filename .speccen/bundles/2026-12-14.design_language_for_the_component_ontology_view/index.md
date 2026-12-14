---
type: Index
---

# Design language for the component ontology view — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-14.client_api_role](./adrs/2026-12-14.client_api_role.md) | 2026-12-14 | DECIDED | How is Client API recognised apart from Client? |
| [2026-12-14.format_changes_stay_additive](./adrs/2026-12-14.format_changes_stay_additive.md) | 2026-12-14 | DECIDED | Must changes to components.json and the taxonomy file stay additive? |
| [2026-12-14.generic_role](./adrs/2026-12-14.generic_role.md) | 2026-12-14 | DECIDED | What does Generic mean, and how is it recognised? |
| [2026-12-14.legend_items_in_the_design_language](./adrs/2026-12-14.legend_items_in_the_design_language.md) | 2026-12-14 | DECIDED | Does the design language cover all eight legend items, including Client API, Generic and Schema? |
| [2026-12-14.role_style_in_taxonomy](./adrs/2026-12-14.role_style_in_taxonomy.md) | 2026-12-14 | DECIDED | Where is the visual encoding defined, and how does it reach the view? |
| [2026-12-14.style_is_optional](./adrs/2026-12-14.style_is_optional.md) | 2026-12-14 | DECIDED | Must a taxonomy without the visual encoding still work? |
| [2026-12-14.style_values_validated](./adrs/2026-12-14.style_values_validated.md) | 2026-12-14 | DECIDED | How are style values from a taxonomy file kept safe? |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [delegated-decisions](./delegated-decisions.md) | DelegatedDecisions | Decisions taken under delegation in autonomous mode — review, adopt or override |
| [test-register](./test-register.md) | TestRegister | 10 planned tests (1 safety-net, 9 proof-1); 0 open divergences |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | The component ontology view adopts the Architect's role colour legend (IDesign-style, eight items) as its design language |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | The component view adopts the Architect's eight-item role legend as its design language; placement, recognition and values open for Phases 02–04 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The view gives every component box one neutral fill and gets only role names from components.json; the taxonomy already accepts an extra key per role, so no structural blocker |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | Component boxes share one neutral fill and components.json carries only role names; nothing resists an additive taxonomy → components.json → view path |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Six open questions answered under delegation (four MATERIAL — unconfirmed); seven binding placeholder ADRs written; standing ADRs complied with; Definition of Ready met |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready met; seven binding placeholder ADRs pending; four answers MATERIAL — unconfirmed for the review round |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Five-phase plan — validated role styles in the taxonomy, an additive role_styles key, ClientApi and Generic roles, coloured boxes, cylinder tables, a role legend and a coloured minimap; 10 tests at level light |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Five-phase plan, 9 requirements, 10 tests at level light; specification assembled and rendered; intent seeds frozen |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | The component map will use the team's own colour language for roles, so architects read it at a glance |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | Architects will see component roles as colours, tables as cylinders, and a legend that explains both |
| [specification](./phase-04-specification/specification.html) | Specification | COMPLETE | Intent specification (HTML) — role colours, cylinders, legend, minimap; 9 requirements |
| [specification.md](./phase-04-specification/specification.md) | Specification | COMPLETE | Intent specification (reduced Markdown projection of specification.html) |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | Role styles, ClientApi and Generic, coloured boxes, cylinder tables, a role legend and a coloured minimap implemented; T-1 – T-10 green; 93 tests pass |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | Implemented and accepted under delegation — role colours, cylinder tables, role legend, coloured minimap; 10 planned tests green (level light), 93 in the suite; 3 local deviations |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Close-out under delegation — three outcome seeds, feature node with specification and test register; 7 binding ADRs and a graduation proposal pending the Architect |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | The component view speaks the role design language; core workflow complete under delegation; review round pending |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | The component map now uses the architects' own colour language for roles |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | Architects see component roles as colours, tables as cylinders, and a legend that explains both |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | Taxonomy role styles, an additive role_styles key, ClientApi and Generic roles, and a coloured component view with cylinder tables, legend and minimap |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Working notes for the technical reference of the role design language in the components view |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Layered technical reference of the role design language in the components view, approved by the Architect |
| [reference.md](./phase-08-reference/reference.md) | Reference | COMPLETE | Reduced Markdown projection of reference.html |
