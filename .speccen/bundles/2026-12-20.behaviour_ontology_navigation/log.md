---
type: Log
---

# Workflow History

## 2026-12-20

- **20:25 — REFERENCE** — reference and specifications put back in their reading column (reference 1120px / 70ch; specifications 920px / 72ch, also the 2026-12-20.components_behaviour specification); the ontology views stay full width
- **20:25 — REFERENCE** — you are now generating ALL HTML docs at full width, that is not what I asked you to do. It was only for the ontology view docs;
- **20:14 — REFERENCE** — reference written (six diagrams verified), copied into the durable store; pass complete
- **20:11 — REFERENCE** — scope answers: The change (Recommended); Full descent (Recommended); Read the code (Recommended)
- **20:10 — REFERENCE** — do reference phase now
- **(after close-out) — CLOSE-OUT** — create branch, generate commit message, commit, push, pr, approve+merge, wait for the version to bump and pull
- **20:01 — CLOSE-OUT (review round)** — approve
- **20:01 — CLOSE-OUT (review round)** — round put to the Architect: R/1–R/6 the six binding ADRs as proposed; R/7 DD-10 adopt; R/8 DD-8 adopt; R/9 DD-1…DD-7, DD-9, DD-11…DD-18 adopt; R/10 G-1…G-6 promote; R/11 G-7 promote; R/12 G-8 promote; R/13 G-9 keep local
- **13:07 — CLOSE-OUT** — core workflow complete; outcome seeds written; feature node, specification and test register graduated; graduation proposal G-1 … G-9 pending · mode: autonomous (bundle config)
- **13:06 — IMPLEMENTATION → CLOSE-OUT** — delegate gate check passed ([summary](./phase-05-implementation/summary.md#delegate-gate-check)) · mode: autonomous (bundle config)
- **13:05 — IMPLEMENTATION subagent** — gate-check verifier (Phase 05, run 1) · model: session model (verifier rule)
- **13:04 — IMPLEMENTATION** — run resumed after the usage limit reset (no Architect prompt)
- **09:30 — SPECIFICATION → IMPLEMENTATION** — delegate gate check passed ([summary](./phase-04-specification/summary.md#delegate-gate-check)) · mode: autonomous (bundle config)
- **09:30 — SPECIFICATION subagent** — gate-check verifier (Phase 04, run 1) · model: session model (verifier rule)
- **09:25 — COMPLIANCE & REVIEW → SPECIFICATION** — delegate gate check passed ([summary](./phase-03-compliance-review/summary.md#delegate-gate-check)) · mode: autonomous (bundle config)
- **09:24 — COMPLIANCE & REVIEW subagent** — gate-check verifier (Phase 03, run 1) · model: session model (verifier rule)
- **09:22 — CODE ANALYSIS → COMPLIANCE & REVIEW** — delegate gate check passed ([summary](./phase-02-code-analysis/summary.md#delegate-gate-check)) · mode: autonomous (bundle config)
- **09:21 — CODE ANALYSIS subagent** — gate-check verifier (Phase 02, run 1) · model: session model (verifier rule)
- **09:19 — CODE ANALYSIS** — continue
- **09:17 — CODE ANALYSIS** — send again
- **09:10 — FEATURE ANALYSIS → CODE ANALYSIS** — delegate gate check passed ([summary](./phase-01-feature-analysis/summary.md#delegate-gate-check)) · mode: autonomous (bundle config)
- **09:06 — FEATURE ANALYSIS** — yes
- **09:04 — FEATURE ANALYSIS** — session start answers: prefix 2026-12-20; kind refactoring; mode autonomous; tests none → refused (`none` is not allowed for a refactoring), asked again: light
- **09:03 — FEATURE ANALYSIS** — continue the work
- **09:03 — FEATURE ANALYSIS** — request, as given to `/speccen:start` from the analysis report ([files/analysis-report.md](./files/analysis-report.md)): behaviour-ontology-navigation — make the behaviour ontology readable and navigable for a human: (1) anchors in the domain view per entity, lifecycle and rule, with back-links to operations; (2) a link scheme from the behaviour view and operation pages to the components view (#o=, #c=, #m=), the data-store view (#t=) and the domain anchors, plus rule badge ↔ rule row links; (3) state changes on steps — join the domain transition and reaction rules to steps by method; (4) readability — business sentence first, human labels with ids in tooltips, colour and legend per kind, file:line folded, rejects at the operation's entry, grouped database defaults, in-play invariants and constraints shown in the view, a search box. Design choice: link to the components view's #o= trace rather than embed a chain diagram. Builds on bundle 2026-12-20.components_behaviour (PR #70).
- **(earlier session) — before the bundle** — a human should be able to navigate around
- **(earlier session) — before the bundle** — the generated HTML for the behaviour ontology is lacking human readability, links to the other ontology parts, eg. from the biz operations mentioned to components ontology, and even to the components domain, cause a behaviour is triggered by domain state changes anyway; analyze and report to me;
