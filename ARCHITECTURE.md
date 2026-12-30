# Architecture

This document maps how speccen is put together — the major parts,
how they fit, and where to look for detail. It is deliberately high-level: it points into the
skill files (`skills/*/*/SKILL.md`) and the design spec rather than restating them. For *how to
run* the workflow, see `README.md`; for the authoritative *rules*, see
`skills/sdd/sdd-governing-workflow/SKILL.md`.

---

## What speccen is

A structured workflow for specification-driven software development and refactoring in which
a **Software Architect is the sole decision authority** and the AI is a disciplined assistant.
Its central principle is **shift review left**: build and agree the *understanding* before any
code is written, because the cost of fixing a wrong assumption in a document is near zero and
the cost of fixing it in shipped code is not.

The AI never self-initiates a phase transition, never modifies code before the implementation
phase, and never refers to itself as the author of any artifact. In `interactive` mode — the
default — every gate waits for an explicit Architect signal (`guided` too, after Phase 01); in a
delegated mode (`supervised`, `autonomous`) the Architect has delegated that decision in advance
(see Configuration below).

---

## The three structural pieces

speccen has three artifacts that work together, each with a different lifespan:

| Piece | What it is | Lifespan |
|---|---|---|
| **The skills** | The workflow itself — nine skill files that govern each phase (plus the audit and code skills below) | The tool |
| **The bundle** | Per-feature working space, produced as the workflow runs | Disposable after merge — removed by `sdd-remove-bundle` |
| **The durable store** | Project-level memory of decisions and lessons | Permanent, outlives the bundle |

The bundle is scaffolding; the durable store is the residue worth keeping. The skills drive
both.

---

## The skills — the workflow

Nine skills under `skills/sdd/`. One governs; six are the core sequential phases; two are optional
passes that run only on request after the core completes.

```
sdd-governing-workflow       Orchestrator + single source of truth for all conventions
                             (bundle layout, frontmatter, anchors, STE-style, ADR protocol,
                             the durable store, invariants). Every other skill references it.
                             Every rule stays resident in SKILL.md; procedures needed only at
                             a specific moment live in its references/ folder and are read at
                             a named trigger: bundle creation, configuration keys and
                             templates, config upgrade, extensions, ADR scribing, STE style,
                             delegated execution, subagent execution, durable-store layout
                             and entries, fence check, dependency policy.

── Core workflow (strictly sequential, each gated — by the Architect or its delegate) ──
sdd-feature-analysis         Understand WHAT is requested. No code access, no solution.
sdd-code-analysis            Understand the existing system deeply. Evidence-based. No code.
sdd-compliance-review        Iterate against Architect ADRs until ready. Enforces standing
                             (project-level) decisions. The gate that protects the specification.
                             Optionally prototypes competing approaches (throwaway worktrees).
sdd-specification            Produce the Implementation Plan (each phase with its why; incl. the Test Plan), assemble
                             the complete specification (intent + requirements/acceptance
                             scenarios), + forward-looking stakeholder seeds. No code.
sdd-implementation           The only phase that modifies code. Writes the tests in class
                             order (Safety-net first, failing Proof tests before the
                             behaviour, mutant check after), executes the plan, regenerates
                             the test register; handles rejection & revert.
sdd-close-out                Cleanup, outcome audience seeds, and graduation of durable
                             knowledge. Completes the CORE workflow.

── Optional post-06 passes (independent, Architect-invoked, read-only, any order or none) ──
sdd-retrospective            Review the implemented code vs plan, conventions, security, and
                             standing ADRs. Produces a Retrospective Report; optional GitHub Issues. In an
                             delegated-mode bundle it also audits the delegate's decisions and gate checks.
sdd-reference                Comprehensive, self-contained technical reference, authored as
                             a depth-layered HTML page (C4 L1-L4, delta-highlighted diagrams)
                             with a reduced Markdown projection. STE. Service
                             Contracts vs Component APIs; SVG + Mermaid diagrams.

── Repo-level operation (not a phase; Architect-invoked on main after a merge) ──
sdd-remove-bundle            Retires the bundle's Safety-net tests and deletes the bundle —
                             rehearsed in a throwaway worktree, applied on the Architect's go.
                             Writes no durable-store entry. (sdd-reconcile, the store
                             maintenance operation, is the other repo-level skill.)

── Shared skill (used by Phases 01, 03 and 04) ──
sdd-interview                Works through open decisions in rounds — a numbered list, each
                             question with a proposed answer. The Architect answers in
                             interactive and guided mode; the delegate answers and records the
                             same questions in a delegated mode, so the decision tree stays traceable. Used in 01,
                             03 and 04, for stops and for the end-of-run review. Inspired by
                             Matt Pocock's grilling.
```

The core flow is linear and gated; its skip-warnings are strict. The two optional passes are
*not* in the chain — they are entered only on explicit request after Phase 06, neither gating
the other. See the Phase-to-Skill Map and Gate Enforcement in the governing skill.

---

## The bundle — disposable per-feature working space

Each feature's run produces a **bundle**: one folder holding the analysis as many small
markdown files rather than one growing document. The core insight is selective loading — not
everyone needs all the information all the time — so each phase gets a full `phase.md` and a
compact `summary.md`, and a resuming reader loads only `STATE.md` plus the current summary.

```
.speccen/bundles/<id>/      one bundle — id e.g. 2026-10-18.pump_safety_rule_engine
├── STATE.md                live workflow state (current phase, pending action)
├── log.md                  every user prompt, verbatim, newest-first
├── index.md                regenerable listing
├── decisions.md            delegated modes: the delegate's decision record
├── test-register.md        from Phase 05: every planned test, its class and its runs (regenerated)
├── speccen-config.yaml     this bundle's overrides of the project configuration (+ optional local override, uncommitted)
├── files/                  supporting files for this request (an empty .gitkeep keeps it in git)
├── phase-01-…/ … phase-08-…/   phase.md + summary.md (+ phase-specific docs)
└── adrs/                   one file per Architecture Decision Record (feature-local, Tier-1)
```

Bundles have a fixed home under `.speccen/bundles/` — speccen derives the location
from the id composed at session start; the Architect never names a path.

The bundle layout is **OKF-shaped but not OKF-conformant** — it borrows the Open Knowledge
Format's shape (frontmatter, per-concept files, relative links, a regenerable index) without
claiming conformance, because it is single-feature throwaway state, not a shared knowledge
base. Detail: "The analysis bundle" and "Format lineage" in `README.md`, and the Bundle &
File Naming Conventions in the governing skill.

### Audience documents — the why, for three readers

At two moments the workflow emits **audience-targeted seed documents** (terse, STE-styled,
never shared verbatim — expansion seeds for a later redaction pass):

- **Phase 02** — an optional, evidence-gated *evolution-gap* brief: what the current system
  lacks relative to the spec, to defend budget on the concrete feature (never generic
  "modernization").
- **Phase 04** — forward-looking *intent*: executive + business views of what the plan will
  deliver.
- **Phase 06** — *outcome*: executive + business + technical views of what was
  delivered, referencing the Phase 04 intent.

Detail: "Audience documents" in `README.md`.

---

## Configuration — the workflow mode

Small YAML files at two levels set how the workflow runs: the **project** defaults in
`.speccen/speccen-config.yaml`, and each **bundle**'s overrides in its own
`speccen-config.yaml`. At each level a personal `speccen-config.local.yaml`, never committed, lets
one person differ without changing what the team committed. They are **inputs from the
Architect**, not documents: no frontmatter, no navigation bar, and the AI only reads them — except
that at each session start it adds to the project file any key a newer template introduced, with
the value that means what its absence meant, and bumps its `version`; the one upgrade to version 6
rewrites `mode` + `stops` into one mode and `fixes` into `repairs:`, keeping the run's behaviour. The project file is
configuration, not a store entry.

- **Five modes, one per run.** `interactive` — every phase ends at an Architect gate; the
  default. `guided` — as `interactive`, but Phase 01 is left by its gate test. `supervised` — the
  Architect's delegate takes the Architect's decisions and advances once each phase's gate test
  passes, and stops on every open material decision. `autonomous` — as `supervised`, but it takes
  its own proposal on such a decision and records it for review. `factory` — a delegated mode that
  runs 01 to 08 with no wait, started only by `--mode factory --brief`, and ends with a draft pull
  request. The mode is chosen at session
  start (or with `--mode`) and kept for the whole bundle; there is no per-phase mode.
- **Resolution.** `mode` and `repairs` (the gate, test and retrospective repair budgets) come from
  the top-level key in the bundle local, bundle, project local and project files, in that order,
  then the default `interactive`. A file written before version 6 is mapped when read.
- **Model tiers.** Phases with subagent work name a tier — `economy`, `balanced`, `premium` or
  `inherit` — not a model. The project file maps tiers to Claude Code models; each person can remap
  them for their own budget or host. Decision seats stay on the session's model.
- **Subagents.** Decision-free units (searches, 02's evidence reading, 03's prototypes, 06's
  audience drafts, the 07 and 08 passes) run in a `speccen-worker` subagent on their tier's model;
  the delegate's gate-check verifier runs in one on the session's model. The main session is the
  only writer of state.
- **Locks.** A lock in the project file binds the bundle file and every personal file; a lock in
  the bundle file binds only personal files; a lock in a personal file counts for nothing.
- **Fail-safe.** Every doubt resolves to `interactive`: an invalid mode is `interactive` at its
  own level (never skipped to a more permissive one), and an unreadable file makes the whole bundle
  `interactive`.
- **Ownership.** The AI writes the project file once (with the first bundle) and each bundle file
  once (from the session-start Mode question). It never chooses, changes or infers the mode on its
  own (Invariant 11).
- **Audit.** Personal files are invisible to teammates, so each transition entry in the committed
  `log.md` records the run's mode and the file it came from.
- **The delegate.** In a delegated mode the agent acts as the Architect's delegate: it takes the
  decision seat, never the Architect's identity or authority records. It decides on a fixed basis
  (ADRs, the Architect's recorded prompts, the conventions, frozen artifacts), proves each phase
  with an evidenced gate test, stops (`supervised`) or records its proposal (`autonomous`) when
  that basis does not decide a material choice, and records what it decides in `decisions.md`. A decision that binds code after the feature (its
  *reach* is `binding`) also gets a pending placeholder ADR, so it surfaces as an ADR in the
  review round instead of dying with the bundle. ADR decisions, durable-store promotions, test
  waivers, phase skips, mode changes and the optional passes stay with the Architect.

The rules live in the governing skill → "Configuration" and "Delegated Execution"; the README →
"Configuration" shows how to use them.

---

## Extensions — project rules per phase

A project adds its own rules to a phase as committed markdown files in
`.speccen/extensions/<phase>/<topic>.md`. They only **add or tighten** — inputs, conventions,
steps, required items, criteria, stop conditions, templates — and never relax a gate, a criterion,
an invariant or the delegate's limits. Each states its *why*; everything it adds is tagged
`[ext: <topic>]`; an applicable requirement is met or marked "not applicable", and only the
Architect can set one aside. Every `phase.md` records them in an **Extensions applied** table.
They are configuration, not store entries. The rules live in the governing skill → "Extensions".

---

## Tests — classified by what they are for

Every planned test has one class, set in the Phase 04 Test Plan: `safety-net` (pins today's
behaviour for a refactor; temporary), `proof-1` – `proof-3` (proves a requirement — by example at
a boundary, by property, or by model checking), `logic` (dense pure logic) or `regression` (one
known defect). The class decides when Phase 05 writes the test — Safety-net before the code
changes, Proof before the behaviour, so it is seen red for the right reason — and how long it
lives. Where the bundle's test level (`tests`: `none`, `light`, `standard`, `full`; at `none` no requirement needs a Proof test) requires it, a Proof test must also kill a mutant of its behaviour. A script regenerates
`test-register.md` from the plan, the recorded runs and the marker `<bundle id>/T-<n>` in the test
code, and reports every divergence; close-out graduates it to the feature node. After the merge,
`sdd-remove-bundle` reads it to retire exactly the Safety-net tests. The rules live in the
governing skill → "Tests".

---

## The durable store — decisions that outlive the bundle

The bundle is disposable, but the **decisions and lessons** it produces are not. They
graduate into a permanent, repo-native store at the repo root:

```
.speccen/
├── index.md       DURABLE · regenerable single root index, grouped by kind
├── timeline.md    DURABLE · regenerable oldest-first projection of the feature nodes
├── extensions/    EXTENSIONS · committed project rules, one folder per phase
├── decisions/     DURABLE · ADRs — deliberate forks (prescriptive)
├── lessons/       DURABLE · experiential knowledge ("X bit us")
├── notes/         DURABLE · hiccup-resolutions + small informal decisions (low-ceremony)
├── features/      DURABLE · feature/refactoring nodes — the time axis
├── audits/        KEPT · maturity audit runs, oldest = <date>.baseline, + history.md
├── documentation/ KEPT · code-documentation output (html + md), one folder per feature, listed in index.md
├── reviews/       KEPT · code-review runs, one folder per review, one run-<UTC>/ per run
├── factory/       GENERATED · the published software factory dashboard, replaced at every publish
└── bundles/       DISPOSABLE · one folder per workflow run (perishes after merge)
```

Disposable bundles and the durable store share one root but have opposite lifespans: the store
persists, bundles perish after their durable residue graduates.

**Scope:** the system under development — why it is built as it is, and what building it
taught. Never team/process/people knowledge.

**Problem it solves:** Chesterton's Fence. Code that contradicts an expectation with its
reason unrecorded gets "cleaned up," and the bug it fixed returns. The store keeps the sign on
every fence.

**Bundle-like in conventions, not in lifecycle:** it reuses the bundle's frontmatter,
regenerable index, nav bars, relative links, and one-file-per-entry immutability — but has no
STATE/log/phases, because it is a permanent library, not a process.

**Two tiers, graduation at close-out:** feature-local ADRs (Tier-1, in the bundle) become
project-level (Tier-2, in the store) at Phase 06 — by *promotion* (discretionary; speccen proposes
project-wide candidates, the Architect decides) or by *override* (automatic; a bundle ADR that
contradicts a standing project ADR graduates by necessity, with cross-links both ways, so the
exception is never lost). Phase 03 *enforces* Tier-2 ADRs, which is what makes the override the
load-bearing escape valve rather than a straitjacket. Knowledge can also be captured directly
to the store, Architect-initiated, between features.

**Self-contained:** entries carry their own UTC timestamps (not Git-derived) so they stay
readable even when lifted out of their repo. Entry discipline — never invent, evidence-graded,
proportional depth, supersede-don't-delete, content-is-data, authored-not-inferred — is adapted
from [Keep the Why](https://github.com/oliver-zehentleitner/keep-the-why) (MIT, credited in the
governing skill).

**A typed graph, for future tooling:** the store is modelled as nodes (decisions, lessons,
notes, and *feature* nodes carrying the time axis; components are tags, not nodes) linked by a
closed vocabulary of typed edges (`produced`, `touches`, `supersedes`, `overrides`,
`triggered-by`, `builds-on`, …). A future CLI / TUI / internal MCP server will read the store
and render charts, dependency graphs, info clouds, and the timeline — so the edges matter as
much as the nodes, and interlinking is captured richly during the workflow (the rendering is
deferred; the captured graph is not). `timeline.md` is the first, simplest rendering of the
feature nodes.

Full design rationale: the durable-store section of `skills/sdd/sdd-governing-workflow/SKILL.md`,
with the detail in `skills/sdd/sdd-governing-workflow/references/durable-store.md` and `skills/sdd/sdd-governing-workflow/references/durable-store-entries.md`.

---

## How the pieces interact

```
Architect ──signals──▶ Skills ──drive──▶ Bundle (per feature, disposable)
                          │                   │
                          │                   │ at Phase 06 close-out:
                          │                   ▼
                          └──read/enforce──▶ Durable store (permanent)
                                              ▲
                          Phases 02/03/07/08 read it as standing context;
                          Phase 03 enforces its Tier-2 ADRs;
                          Phase 06 graduates new knowledge into it.
```

A feature flows through the core phases, producing a bundle. Standing decisions in the durable
store constrain that analysis (Phase 03 enforces them; Phase 02 reads them as prior art and
fence-awareness). At close-out, the durable knowledge the feature produced graduates into the
store, and the bundle can be discarded. The store thus accumulates the project's lasting *why*
across many disposable feature runs.

---

## The maturity audit — a second workflow on the same store

Five more skills under `skills/audit/` (`audit-maturity` … `audit-synthesis`, started with `/speccen:audit`) audit a
codebase's production maturity rather than build a feature. Their output is not a bundle but an
**audit run** at `.speccen/audits/<id>/`, and unlike bundles, runs are kept: they are the time
series. The first run of a codebase is `<date>.baseline`. Each run is stamped (`run.json`:
commit, toolkit version, rubric hash), scored blind, and compared by `compare_scorecards.py`
with the previous run and the baseline (`trend.md`); `.speccen/audits/history.md` is the
scoreboard of all runs. One `.speccen/` belongs to one codebase, so there is one series.

---

## The code skills — documentation and review

Two standalone skills under `skills/code/`, outside the phase chain and independent of each
other: `code-documentation` (two-phase gated technical documentation of an implementation) and
`code-review` (static review of a change in selectable domains — Security, Resolution, Testing,
Reliability, Conventions — with verified, structured findings; its review units run as parallel
subagents; optional GitHub Issues or a PR comment). They predate the bundle, so they keep their own small workflow, but their output
follows the same rules as everything else: a fixed home under `.speccen/` that speccen derives
(`documentation/<id>/`, `reviews/<id>/`), never a folder the user names. `code-documentation`
follows the html + md pattern of the specification and reference phases (an authored `.html`
deliverable with a reduced `.md` projection). `code-review` writes one `run-<YYYYMMDDTHHMMSSZ>/` folder per
run, with `run.json`, `coverage-ledger.json`, `findings.json` and — when Resolution runs —
`resolution.json` (one row per intent item from the bundle, the PR or its issues), which its
script validates, and a report derived from them: `review.html` for people, with a `review.md`
Markdown version next to it.

---

## Reading guide

| To understand… | Read |
|---|---|
| How to install and run speccen | `README.md` |
| The authoritative rules and all conventions | `skills/sdd/sdd-governing-workflow/SKILL.md` |
| A specific phase's behaviour | that phase's `skills/sdd/sdd-*/SKILL.md` |
| The bundle model and its rationale | `README.md` → "The analysis bundle" |
| How to set the workflow mode for a run | `README.md` → "Configuration" |
| How the delegated modes work | `skills/sdd/sdd-governing-workflow/references/delegated-execution.md` |
| How extensions add project rules to a phase | governing skill → "Extensions" |
| How subagents and per-phase models work | `skills/sdd/sdd-governing-workflow/references/subagent-execution.md` |
| The durable store's full design | governing skill → "Durable Store" |
| How phases read the system ontology (`.speccen/architecture/ontology/`) | governing skill → "System Ontology"; `skills/sdd/sdd-governing-workflow/references/system-ontology.md` |
| Reconciling the store after concurrent team merges | `skills/sdd/sdd-reconcile/SKILL.md` |
| Test classes, the test register and retiring Safety-net tests | governing skill → "Tests"; `skills/sdd/sdd-remove-bundle/SKILL.md` |
| The maturity audit and its trend over time | `skills/audit/audit-maturity/SKILL.md` |
| Code documentation and review | `skills/code/code-documentation/SKILL.md`, `skills/code/code-review/SKILL.md` |
| The order of the architecture skills, the next step and the progress (`/speccen:arch-start`) | `skills/arch/arch-governing-workflow/SKILL.md`; `scripts/next_step.py` beside it; `commands/arch-start.md` |
| The rules that all architecture skills share | `skills/arch/shared-rules.md` |
| The data-store layer of the system ontology (early) | `skills/arch/arch-ontology-data-store/SKILL.md` |
| The components layer of the system ontology (early) — taxonomy, operations, call chains, data and API links | `skills/arch/arch-ontology-components/SKILL.md`; default taxonomy `skills/arch/arch-ontology-components/taxonomies/idesign.json` |
| The domain layer of the system ontology (early) — state rules: lifecycles, invariants, side effects, visibility, reactions | `skills/arch/arch-ontology-components-domain/SKILL.md` |
| The behaviour layer of the system ontology (early) — integration rules: gates, routes, rejects, sequences, derived arguments, failures, permissions; one explained page and one generated sequence diagram per operation | `skills/arch/arch-ontology-components-behaviour/SKILL.md` |
| The frontend layer of the system ontology (early) — the units of an Angular app, and which component starts which backend operation; the routes of the controllers | `skills/arch/arch-ontology-frontend/SKILL.md`; `skills/arch/backend_routes.py` |
| The rules layer of the system ontology (early) — rules in plain English that an agent reads from code and comments, and the differences between them | `skills/arch/arch-ontology-rules-reading/SKILL.md` |
| The system map (early) — the parts of the complete system and the relations between them, over all codebases and databases, each with its evidence; written by a person and an agent, checked by a script; with the lineage from each table to the components that use it | `skills/arch/arch-ontology-system-map/SKILL.md` |
| A proof: a file and a text in it, with its line found again at each build; shared, knows nothing about rules | `skills/arch/proof.py` |
| Which layers are out of date: the hashes that each layer stores, and the check that compares them | `skills/arch/ontology_sources.py`; `skills/arch/ontology_status.py` |
| Update of an existing analysis without a person: its settings, its report and the examples for a pipeline | `skills/arch/update_architecture.py`; `skills/arch/architecture_settings.py`; `skills/arch/update-architecture.md` |
| The shared rule model of the domain and behaviour layers | `skills/arch/rule-model.md`; `skills/arch/rule_model.py` |
| The rule DSL — statements, conditions in CEL, the checker, the writer, the path to a C# statement | `skills/arch/rule-dsl.md`; `skills/arch/rule_dsl.py`; `skills/arch/rule_dsl_text.py`; `skills/arch/csharp_path.py` |
| The ontology's index, shared by every layer | `skills/arch/ontology_index.py` |
| The architecture start page for people, over all layers: a dashboard with cards, charts and one search | `skills/arch/render_start_page.py`; design in `skills/arch/start-page/`; Markdown to HTML in `skills/arch/markdown_page.py` |
| Probing a data store for missing data (approved, aggregate-only queries) | `skills/arch/arch-data-probe/SKILL.md`; plan format in `skills/arch/arch-data-probe/references/PLAN.md` |

---

## Design notes behind the governing skill

These reasons were moved out of `sdd-governing-workflow/SKILL.md` so the always-loaded skill holds
instructions only. They explain the conventions; they do not change them.

- **Not strictly OKF.** The bundle layout is inspired by the Open Knowledge Format — markdown
  files with YAML frontmatter, cross-linked with relative links, plus an `index.md` — but it is
  single-feature workflow state, not a cross-org knowledge base, so it adds its own keys freely.
- **Navigation bar at the top.** Bundle files sit two folders deep and `phase.md` can grow long;
  a footer at the bottom of a long analysis is useless for getting back out.
- **Explicit anchors.** Auto-slugged headings break on reword and collide on duplicates.
- **ADRs first in `index.md`.** Phase files capture how an understanding was reached and lose
  value once the feature ships; a decision and its rationale outlive the bundle and often the code.
- **Naming the `AskUserQuestion` tool.** A skill steers only with words, and "present it as a
  form where the host can" is read as optional and drifts to prose; naming the tool and the call
  shape removes the choice.
- **STE only for reader documents.** Analytical writing needs the nuance and hedging STE removes,
  and the log is recorded verbatim. The example `examples/pump-safety-rules-refactor.html` was
  built outside speccen and is not STE; it models structure and diagram craft, not prose voice.
- **Phase-boundary commits** create an automatic checkpoint at each phase boundary for the audit trail.
- **Rules resident, procedures on demand.** The governing skill is in context for a whole run.
  A rule (never / only / always) stays in `SKILL.md`, so a missed reference read can only leave a
  procedure missing, never loosen a guardrail. `scripts/check_guardrails.py` enforces this.

