---
name: sdd-specification
description: the Specification Phase of speccen. Use when producing a detailed, phase-structured Implementation Plan based on completed analysis, assembling the complete specification (intent + requirements/acceptance scenarios), together with forward-looking executive and business stakeholder seeds. No code is written. Requires explicit Architect go signal to advance to implementation.
---

# speccen — Specification Skill
## SPECIFICATION PHASE

> Paths, frontmatter, anchors, the navigation bar and `index.md` regeneration follow the governing
> skill (`skills/sdd/sdd-governing-workflow/SKILL.md` → **Bundle & File Naming Conventions**, **`index.md`**).
> For this phase,
> `{{PHASE_DIR}}` = `{{FOLDER_NAME}}/phase-04-specification`, so
> `{{PHASE_FILE}}` = `{{PHASE_DIR}}/phase.md` and `{{SUMMARY_FILE}}` = `{{PHASE_DIR}}/summary.md`.

---

## Purpose

This skill governs the Specification Phase of speccen. It
produces a **detailed, phase-structured Implementation Plan** based entirely on the analysis
accumulated in Phases 01–03, together with two **forward-looking stakeholder seeds** — an
executive and a business view of *what the plan will deliver and why*.

The Implementation Plan is the contract between the analysis and the implementation.
It must be precise enough that Phase 05 can be executed without further analysis decisions.

The stakeholder seeds let a business or executive stakeholder review the **intent** before
any code is written, while it is still cheap to change. They mirror the Phase 06 close-out
documents, but are forward-looking (intent) rather than outcome (what was delivered); Phase 06's
documents later reference them to compare what was promised against what was delivered.

No code is written in this phase.
No code is modified in this phase.
Only planning artifacts are written — the plan and the two stakeholder seeds.

---

## Inputs

- The completed Phase 01, 02, and 03 output
- All ADR files under `{{FOLDER_NAME}}/adrs/` and their compliance responses
- The **system ontology** `.speccen/architecture/ontology/`, if it exists — the table pages of the
  data the change touches, read as `skills/sdd/sdd-governing-workflow/references/system-ontology.md` describes
- The resolved scope, domain understanding, and identified constraints

---

## SPECIFICATION PHASE Execution

**The Implementation Plan is a planning artifact only. No code is written,
no files are modified, and no implementation begins in this phase — regardless
of how the prompt is worded. The plan is complete when the Architect or its
delegate signals go for Phase 05.**

**Extensions.** Before Step 1, apply the active extensions in `.speccen/extensions/specification/`
(governing skill → Extensions) and record them in the Extensions table of `{{PHASE_FILE}}`. They
add to or tighten this phase; they never relax it.

### Step 1 — Log the prompt

Append the Phase 04 initiating prompt to `log.md`, verbatim.

### Step 2 — Check for existing Implementation Plan

Before writing anything, check whether `{{PHASE_FILE}}` already contains an
Implementation Plan.

- If it **already exists**: do not overwrite it. Notify the Architect:
  > "An Implementation Plan already exists. Do you want me to extend it, replace it,
  > or leave it as-is?"
  Wait for explicit instruction before proceeding. In a delegated mode the delegate decides on
  the decision basis and records the choice; replacing the plan counts as a material choice.

- If it **does not exist**: proceed to Step 3.

### Step 3 — Review the full analysis

Before writing the Implementation Plan, re-read the Phase 01–03 phase files and all ADRs.
Confirm that:

- The scope is unambiguous
- All ADRs are reflected in the analysis
- No open questions remain unresolved
- The existing code behaviour is fully understood

If any of the above are not satisfied, do not proceed. Flag the gap to the Architect.

### Step 4 — Design the Implementation Plan structure

The Implementation Plan is structured as **numbered phases** — not as tasks, stories,
or time estimates. Each phase represents a logical unit of implementation that can be
built and validated independently.

For each phase, identify:
- What it delivers
- What it depends on (prior phases)
- What validation is needed before the next phase begins

### Step 5 — Write the Implementation Plan

Write `{{PHASE_FILE}}` (`type: Phase`, `phase: "04 — Specification"`,
`status: IN PROGRESS`, one-line `description`). Emit the common anchors (`phase-top`,
`outcome`, `open-items`) and the phase-specific anchors (`implementation-plan`, `test-plan`,
`not-covered`).
Populate the body under `<a id="implementation-plan"></a> ## Implementation Plan`:

#### Proposed Changes Summary

A concise overview of what will change:
- Files to be created
- Files to be modified
- Files to be deleted
- New classes, methods, or patterns introduced
- Existing patterns eliminated or replaced
- Data stores whose structure changes (new or dropped tables or columns, changed keys, foreign
  keys or their actions), each with the tables involved and, where the system ontology covers
  it, a link to the table pages; "None" when no structure changes

#### Target-State Execution Flow

Document the **intended** execution flow after the change, as an **ASCII flow diagram** in
the same style as the current-state diagram from Phase 02 (Code Analysis). This is the
to-be counterpart of the as-is diagram: Phase 02 shows the flow that exists, this shows the
flow that will exist once the plan is implemented. A wrong arrow here is caught before any
code is written.

Use the same conventions — boxes for steps, labelled branches for conditionals, arrows for
flow, terminal outcomes — for example:

```
        ┌──────────────────────────┐
        │  StartSubscription(intent)│
        └────────────┬─────────────┘
                     ▼
            ┌─────────────────────┐
            │ caller authenticated?│
            └───┬─────────────┬────┘
             no │             │ yes
                ▼             ▼
      ┌──────────────┐  ┌──────────────────────────┐
      │ reject (401) │  │ create Subscription       │
      └──────────────┘  │ (Type = Created)          │
                        └────────────┬──────────────┘
                                     ▼
                        ┌──────────────────────────┐
                        │ record status trail       │
                        └────────────┬──────────────┘
                                     ▼
                        ┌──────────────────────────┐
                        │ send confirmation + admin │
                        │ notification (2 mails)    │
                        └────────────┬──────────────┘
                                     ▼
                        ┌──────────────────────────┐
                        │ return Accepted (pending  │
                        │ manual activation)        │
                        └───────────────────────────┘
```

Add a one-line note of what changed relative to the current state, and link back to the
Phase 02 diagram for comparison:
[current-state flow](../phase-02-code-analysis/phase.md#code-analysis).

Keep the diagram faithful to the plan: every branch and step must correspond to something
the Implementation Plan actually specifies. Do not reproduce the Phase 02 as-is diagram
here — link to it; this subsection is the to-be view only.

#### Strategy Evaluation (if multiple approaches exist)

Settle any material choice that the analysis and the ADRs leave open with the
**`sdd-interview`** skill (`skills/sdd/sdd-interview/SKILL.md`) before you write the plan. In
a delegated mode the delegate answers what the basis decides and puts the rest to the Architect
as one stop round.

**Binding decisions become ADRs here.** Run the reach tests (governing skill → Gate Enforcement
→ Binding decisions) on every decision this phase takes — in the interview and while you write
the plan (a lock, a batch size, an ordering rule). In `interactive` and `guided` mode, a binding answer is recorded
as an ADR on the interview's closing "yes". In a delegated mode, the delegate writes a binding
placeholder ADR for each one it answers. List every binding ADR of this phase in
`{{PHASE_FILE}}` under:

```markdown
<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| [2026-12-09.purge_one_row_per_statement](../adrs/2026-12-09.purge_one_row_per_statement.md#decision) | PENDING | B-3 | [its `description`] |
```

Keep the section with one row `| — | — | — | none |` when there are none. Do not edit Phase 03's
ADR table.

**Fences.** Run the fence check on every plan decision and every acceptance scenario that
touches a fence (governing skill → Gate Enforcement → Fences); its fence records go to `decisions.md`.

If the analysis identified multiple viable approaches:

| Strategy | Impact | Risk | Complexity | Verdict |
|---|---|---|---|---|
| Strategy 1 | ★★★★★ | Low | Low | ✅ Selected |
| Strategy 2 | ★★★☆☆ | Medium | High | ❌ Not selected |

State the selected approach and the rationale. If Phase 03 ran prototypes, fill this table from
their records and link each one (`../phase-03-compliance-review/prototype-<N>.md`).

#### Implementation Phases

For each phase:

```
#### Phase N: [Phase Title] [status emoji]

**Why:** [what this phase achieves and why it comes at this point — one to three STE sentences] — source: [Phase 02 anchor, ADR id or `log.md` prompt]

##### N.1 [Subtask title]
[Only if non-obvious — **Why:** one line — source]
- [ ] [Precise, actionable checklist item]
- [ ] [Precise, actionable checklist item]
- [ ] ...

##### N.2 Build and Validate
- [ ] Build [project name]
- [ ] Verify no compilation errors
- [ ] Verify no new warnings
- [ ] [Any phase-specific validation]
```

**Checklist items must be:**
- Specific enough to be unambiguously done or not done
- At the level of individual methods, properties, or files
- Traceable to the analysis (each item should be explainable by something in Phase 02/03)

**Each phase states its Why** — one to three STE sentences: what the phase achieves, and why it
comes at this point in the order (what it depends on or enables). Cite a source: a Phase 02
anchor, an ADR id, a prototype record, or a prompt in `log.md`. If no source exists, write `Why: no recorded
rationale` and add it to the `open-items` anchor — never invent a rationale.

**A subtask gets a one-line Why only when it is non-obvious** — a step forced by an ADR or a
CRITICAL convention, an order that looks arbitrary, or a deliberate omission of an alternative.
Routine steps get none. Checklist items never get one.

**Phase structure typically follows:**
1. Safety net and seams: the Safety-net tests the plan holds (against the unchanged code), then
   the seams the Proof tests need (`[seam]` items), then the failing Proof tests
2. Create new shared infrastructure (helpers, base classes, result types)
3. Refactor primary component
4. Refactor secondary components (if applicable)
5. Integration testing & validation
6. Documentation & cleanup

#### Risk Mitigation

For each significant risk identified in the analysis:

| Risk | Impact | Mitigation |
|---|---|---|
| [Risk] | High/Medium/Low | [Concrete mitigation step] |

<a id="test-plan"></a>
#### Test Plan

Testing is a first-class, planned part of the implementation — decided and approved here, in
Phase 04, and written in Phase 05 in **class order** (governing skill → **Tests**): Safety-net
tests before the code changes, Proof tests before the behaviour they prove, the `after` tests
once the code exists. The plan names *what* is tested, *why* (its class) and *when*; Phase 05
writes the tests against this plan.

Use the project's existing test conventions (framework, layout, naming, mocking, and where a
test marker can go — a trait, a category or a comment) as captured in Phase 02 — fit the plan to
the codebase, do not impose a generic approach.

**Profile.** Start from the default profile of the request's **kind** (recorded in Phase 01,
confirmed in Phase 03), and state the kind, the profile and the **test level** in the first line
of the Test Plan. The test level is the effective `tests` value for this phase (`light`,
`standard` or `full`; governing skill → **Configuration**). Example first line:
`Test Plan — kind feature, profile default, level standard.`

| Kind | Default profile |
|---|---|
| `feature` | `proof-1` for every requirement; `logic` where the logic is dense; no `safety-net` unless existing behaviour is touched |
| `refactoring` | `safety-net` first, over every path the refactor touches; Proof only for a requirement that changes. A Safety-net test that covers a gap in the durable suite is planned as `logic` or `proof-1` instead, so the refactor leaves no less coverage than it found |
| `fix` | `regression` first — red before the fix — plus `proof-1` for the corrected requirement |

**Test level.** The level decides which Proof rows need a mutant check in Phase 05: none at
`light`, those of a **fast type** at `standard`, all at `full`. A fast type is `unit`; if the
project's tests have other fast types, add the line `Fast types: unit, property` above the
table. Under the table, add the line `Mutant checks: required T-<n>, …; not required T-<n>, …`
so each Proof row says whether its mutant check is required (the register script derives the
same split from the level and the Type column). At `light` and `standard`, prefer a unit-level
Proof (or a `logic` row) where the logic under test is pure, and keep integration rows for what
only a real system can prove. A unit test is still Proof only under the rule below.

**Level `none`.** At level `none` no requirement needs a Proof row. The first line states it —
`Test Plan — kind fix, profile none, level none.` — and the table holds at least one `none` row
whose **What must be true** reads `none, because <the reason>`, for example `| T-1 | the whole
change | — | none | — | — | — | none, because the change is one line in a template |`. Any other
row the plan holds is written and checked in Phase 05 by its class, with no mutant check. The
acceptance scenarios stay; for each one, the plan names the check that will show its THEN in
Phase 05 (a planned test, a command and its expected output, or a file to read). `none` is not
allowed for a refactoring: if the kind is `refactoring` at level `none`, that is a stop in
a delegated mode and a question to the Architect in `interactive` and `guided` mode — only the Architect changes
the level or the kind.

The profile is where the plan starts, not a rule: a row that departs from it says why in its
**What must be true** cell. A kind still `provisional` at this point is an open item for the
Architect, not a reason to skip the profile.

**Scope — one row per test, in this exact table** (Phase 05's register script reads it):

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | [component / path the refactor touches] | integration | safety-net | plan Phase 2 | before | [the condition, e.g. "the refactor of X is merged"] | [today's behaviour, pinned] — catches: [the change the refactor could make by accident] |
| T-2 | [boundary flow] | integration | proof-1 | R-1 | first | — | [the scenario's THEN, as a check] — catches: [the bug, and who it hurts] |
| T-3 | [invariant] | property | proof-2 | R-2 | first | — | [the invariant] — witness: T-4 — catches: [the bug] |
| T-4 | [the good path of R-2] | integration | proof-1 | R-2, witness of T-3 | first | — | [the good path can happen] — catches: [everything is refused] |
| T-5 | [pure calculation] | unit | logic | R-3 | after | — | [the rule] — catches: [the bug] |
| T-6 | [thing deliberately not tested] | — | none | — | — | — | none, because [legitimate reason] |

- **ID** — `T-<n>`, unique in the bundle. Phase 05 puts the marker `<bundle id>/T-<n>` in the test.
- **Type** — the project's kind of test: `unit`, `integration`, `architecture`, `property`,
  `model`, … — the *how*.
- **Class** — the *why*: `safety-net`, `proof-1`, `proof-2`, `proof-3`, `logic`, `regression` or
  `none` (governing skill → **Tests**). Choose the class first; a test that cannot name its class
  and the bug it would catch is not planned.
  - Every requirement `R-<n>` of the specification has at least one `proof-*` row — except at level `none`.
  - A unit test is Proof only when it asserts observable behaviour and mocks nothing the project
    owns; otherwise it is `logic`, or it is not planned.
  - `proof-2` and `proof-3` rows name their **witness** (`witness: T-<n>`), and the witness row
    is a `proof-1` that traces to `R-<n>, witness of T-<n>`.
  - `proof-3` only where the Architect asked for it (`log.md`), for the one or two promises where
    ordering or concurrency makes examples insufficient. The row names the model file and the
    checker.
  - `safety-net` only where existing behaviour must survive a change; every such row has a
    **Retire when** condition — the event after which `sdd-remove-bundle` may remove it.
- **Traces to** — `R-<n>` for Proof, Logic and Regression; the plan phase it protects for a
  Safety-net test; for a Regression test also the defect.
- **When** — `before` (Safety-net only), `first` (every Proof and Regression test; a Logic test
  when the plan wants it red first) or `after`.
- **What must be true** — stated as an outcome, from the contract and the scenario, never from
  code that does not yet exist. It ends with `catches:` — the likely bug that turns this test red,
  and who that bug hurts. One Proof row for each requirement is the start, and often enough: a
  further row needs a different bug, and inputs that show the same bug go in one row.

"None, because …" is a **valid, approved outcome** — forcing tests onto everything breeds
useless tests. But it must be recorded with its reason, never silently omitted.

**Seams.** A Proof test must compile and run before the behaviour exists, so it can fail on an
assertion rather than a build error. The plan's first implementation phase creates the **seams**
the `first` tests need — the interfaces, signatures, endpoints and types they call, with no
behaviour (`NotImplementedException`, `501`) — and tags each such checklist item `[seam]`.

**Behaviours to cover (derived from the contract/requirement, not from code that does not yet
exist):** list the concrete cases each test must establish — stated as *what must be true*. List a
case only when its bug is likely here and hurts someone; the rest goes under **Not covered**.
Give particular weight to the layers an implementation is most likely to get subtly wrong:
**error and failure behaviour** (which condition produces which failure, and what happens to
state on failure — rollback, partial commit, trail entry), **side effects** (mail, audit log,
cache, events), **boundary and edge cases** (empty, null, malformed, limits), and
**ordering/idempotency** where they matter. Input/output shape alone is not a behaviour worth
a test — the compiler already enforces it.

<a id="not-covered"></a>
**Not covered:** list what the tests deliberately leave unproven — a promise no row proves, an
input range a property test does not generate, a path a model leaves out. The Architect reads
this list together with the rows: a proof shows the rule it was given, never that the rule is
complete.

**Coverage intent:** qualitative by default — every requirement has its Proof, and the
edge/error/side-effect behaviours above are covered. A numeric coverage target is optional;
include one only if the Architect wants it (a percentage is gameable and is not required).

This Test Plan is approved as part of approving the Implementation Plan, by the Architect or its
delegate. In Phase 05 the planned tests must be written and passing before the accept gate (only
the Architect may waive a planned test, recorded as a deviation). A test Phase 05 finds it needs
and this plan does not hold is a deviation: it is added to this table only through the Deviation
Protocol.

#### Deviations Protocol

State explicitly:
> "Any deviation from this Implementation Plan during Phase 05 must be:
> 1. Stopped immediately
> 2. Documented in `phase-05-implementation/phase.md` under the `deviations` anchor
> 3. Reviewed by the Architect before implementation continues"

Record the selected approach under the `outcome` anchor, and any residual risks or
assumptions under the `open-items` anchor.

### Step 6 — Generate the stakeholder seed documents

Alongside the Implementation Plan, produce two **forward-looking** audience seeds — the
non-technical views of *what the plan will deliver and why*. The Implementation Plan itself
is the technical view, so only the executive and business audiences are added here.

These are **expansion seeds**, identical in form to the Phase 06 seeds: terse bullets under
fixed headings, `expandable: true`, never shared verbatim outside the development team.
The difference is tense — these describe **intent before the build**, not outcome after it.
They are **frozen** once Phase 04 closes: Phase 05 does not edit them, and Phase 06 writes
its own outcome seeds that reference these rather than overwriting them.

Write both documents in **STE-style** (ASD-STE100 — read
`skills/sdd/sdd-governing-workflow/references/ste-style.md` before writing): short active sentences, plain consistent
vocabulary, one meaning per word.

**`{{PHASE_DIR}}/doc-executive.md`** — executive/sponsor, forward-looking:

```markdown
---
type: Doc
audience: executive
expandable: true
status: AWAITING ARCHITECT REVIEW
description: <one-line intended outcome>
---

# [FEATURE_NAME] — Business Outcome Brief (intent, seed)

## Capability To Be Delivered
- The business capability this plan will create, in one or two bullets.

## Risk Delta (expected)
- Risk this is expected to close: [...]
- Risk being accepted or deferred (e.g. acknowledged-imperfect model, later hardening): [...]

## What It Will Unblock
- What this enables next — dependent features, go-live, revenue path, etc.

## Scope Note
- TCO / cost / budget: out of scope for this feature-level brief.
```

**`{{PHASE_DIR}}/doc-business.md`** — business stakeholder, forward-looking:

```markdown
---
type: Doc
audience: business
expandable: true
status: AWAITING ARCHITECT REVIEW
description: <one-line intended capability>
---

# [FEATURE_NAME] — Business Process & Experience (intent, seed)

## Capability
- What will be possible that is not possible today — in business terms.

## Business Process (end to end, intended)
- Step-by-step flow of the process this feature will enable, from trigger to outcome.
- Include human-in-the-loop or out-of-band steps where they apply.

## Where It Will Surface (UI/UX)
- The surface(s) through which the process will be exercised (screen, page action, email,
  API, etc.). Populate only what is planned — if there is no user-facing surface, say so
  and describe the non-UI touchpoints.

## What Will Change For The User
- Concrete before/after from the user's or stakeholder's point of view.

## Not Included
- Explicit boundaries — what this feature deliberately will not do (e.g. deferred to a
  later feature).
```

Keep both as brief as the feature warrants — stub a heading with one line if there is
little to say. They exist so a business or executive stakeholder can review and sanity-check
the **intent** while it is still cheap to change, before any code is written.

### Step 7 — Assemble the specification

At the end of Phase 04, the **complete spec** exists — what is being changed (Phase 01),
what already exists (Phase 02), the decisions and constraints (Phase 03 ADRs), and how it
will be designed and built (this phase). It exists, but **distributed** across the phase
files. This step **assembles** it into one artifact: `{{PHASE_DIR}}/specification.html` (the
authored source) and `{{PHASE_DIR}}/specification.md` (a reduced Markdown projection of it).

The specification is the **intent** counterpart to the Phase 08 `reference` (the **outcome**):
the spec is "what we set out to build and how we'll know it's done," assembled *before* code;
the reference is "what we actually built," assembled *after*. The two are a matched pair.

**Assembled, not authored.** The specification is a **projection** that consolidates the
01–04 phase files — never a fifth place the Architect writes content. The phase files remain
the source of truth; the specification is their assembled, readable view, so it cannot drift.
(This is the opposite of spec-driven tools where the spec is the hand-authored source of
truth; in speccen the spec is *earned* from gated analysis.)

**Same machinery as the Phase 08 reference.** Produce it exactly as
`skills/sdd/sdd-reference/SKILL.md` produces its reference: a self-contained,
**depth-layered HTML** page (C4 progressive disclosure, delta-highlighting, argument-diagrams,
verify every diagram renders), in **STE**, with `specification.md` extracted as a reduced
projection. Study the same reference example (`examples/pump-safety-rules-refactor.html`) for
the structure and craft; do not imitate its non-STE prose voice.

**Content — assembled from the phases, plus the requirements section:**

- **What is being built** — from Phase 01: the capability, scope, domain, terminology.
- **What already exists** — from Phase 02: the current-state architecture the change meets
  (the C4 context/containers the reader needs to understand the change).
- **Decisions & constraints** — from Phase 03 ADRs: the settled decisions the design honours.
- **How it will be built** — from this phase: the design, proposed changes, target-state
  execution flow, the implementation approach and each phase's **Why** (summarised — the full plan
  stays in `phase.md`).
- **Requirements & acceptance scenarios** — see below. This is the **verifiable** core.

**Requirements & acceptance scenarios (the verifiable spec).** A dedicated section stating
each requirement and the concrete scenario that shows it — the `SHALL` / `WHEN–THEN` shape
(EARS / OpenSpec style). These are the **acceptance criteria**: they define *done*. The Phase
04 Test Plan tests against them (each requirement's `R-<n>` id is what a Proof row traces to), and
Phase 07 review checks them. Format:

```markdown
## Requirements & acceptance scenarios

### Requirement R-<n>: <short title>
The system SHALL <the required, testable behaviour>.

#### Scenario: <what this shows>
- WHEN <condition / trigger>
- THEN <the observable, checkable outcome>

(repeat per requirement; cover the error/failure behaviour and edges, not only the happy path)
```

Keep requirements grounded in Phase 01's intent and Phase 03's decisions — do not invent
scope. If a requirement cannot be stated testably, that is a gap to flag to the Architect, not
to paper over.

**A requirement has a limit.** Do not write a claim that no finite check can settle: "never",
"always" or "all" over an open set of inputs, such as "a text is never wrong". Split it into:

1. a **design rule** that says what the system does, also with a case it does not know — "an unknown
   form gives a gap", "a request without a valid token is rejected before the handler";
2. the **named examples** that are checked;
3. the **remaining risk**, listed under **Not covered** in the Test Plan.

"All" is allowed over a closed set, for example the 17 kinds of a model. When the brief or a prompt
makes an open claim, show the Architect the split; in a delegated mode, record it as a delegated
decision. The split says what can be checked: it is not descoping, and it weakens no requirement.

The specification is **cleanly linked**: it carries the `[Index]` nav bar, internal anchors,
and bundle-relative links, the same as every bundle document. At close-out it graduates to the
feature node and cross-links with the reference (see Phase 06 and `skills/sdd/sdd-governing-workflow/references/durable-store-entries.md` → Graph model).

### Step 8 — Write the summary file

Write `{{SUMMARY_FILE}}` (`type: Summary`, `phase: "04 — Specification"`,
`status: AWAITING ARCHITECT REVIEW`, `phase_file: ./phase.md`, one-line `description`).
The front-door links the plan, the specification, and both stakeholder seeds:

```markdown
---
type: Summary
phase: "04 — Specification"
status: AWAITING ARCHITECT REVIEW
phase_file: ./phase.md
description: <one-line outcome>
---

# Phase 04 Summary — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** [plan structure; number of implementation phases]

**Outcome:** [selected strategy, one line] → [full detail](./phase.md#implementation-plan)

**Specification (the complete, assembled spec — intent + requirements/scenarios):**
- [specification.html](./specification.html) — full, authoritative (reduced view: [specification.md](./specification.md))

**Stakeholder seeds (intent — expansion seeds, not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)

**ADRs raised in this phase:** [count, decided / pending, or "none"] → [table](./phase.md#adrs-raised)

**Open items carried forward:** [residual risks, or "none"] → [detail](./phase.md#open-items)
```

### Step 9 — Update workflow state

*These steps are the `interactive` and `guided` hand-off. In a delegated mode see **Mode behaviour** below.*

Update `{{FOLDER_NAME}}/STATE.md`:
- `Phase Status` → `AWAITING ARCHITECT REVIEW`
- `Pending Architect Action` → `Review Implementation Plan. Add ADR annotations if corrections needed. Signal go for Phase 05 to begin implementation.`

### Step 10 — Notify the Architect

> "Specification Phase is complete. The Implementation Plan is ready for review in
> `phase-04-specification/`, together with forward-looking executive and business
> seeds describing what the plan will deliver. Please review it carefully. Add ADR annotations
> if corrections are needed. When you are satisfied, signal go for Phase 05 to begin implementation."

---

## Mode behaviour

**`interactive` and `guided`** — Steps 9 and 10 apply as written: the Architect reviews the plan and the
specification and signals go for Phase 05.

**Delegated modes (`supervised`, `autonomous`, `factory`)** — before the phase starts, read [`references/delegated.md`](references/delegated.md)
(`skills/sdd/sdd-specification/references/delegated.md`) and follow it. It holds every change this phase makes in a delegated mode. In `interactive` and `guided` mode, do not read it.

---

## What Phase 04 Does NOT Do

- Does not write or modify any code
- Does not begin implementation "just to validate the plan"
- Does not use sprint, timeline, or duration language
- Does not make the Implementation Plan vague to preserve flexibility
- Does not fabricate TCO, cost, or budget figures in the executive seed
- Does not write the stakeholder seeds as polished prose — they are terse, forward-looking seeds
- Does not treat the stakeholder seeds as an approval gate — only the go signal unlocks Phase 05 (the Architect's in `interactive` and `guided` mode, the delegate's passed gate test in a delegated mode)
- Does not author the specification independently — it is an assembled projection of the phase files, so it cannot drift
- Does not invent requirements or scope in the specification beyond Phase 01 intent and Phase 03 decisions
- Does not invent a rationale — a Why cites a source, or says none is recorded
- Does not advance to Phase 05 without the Architect's go signal (`interactive`, `guided`) or a passed delegate gate check (a delegated mode)

---

## Quality Criteria

Phase 04 output is complete when:

- [ ] Extensions: every file in `.speccen/extensions/specification/` is in the Extensions table; every active one was applied, each applicable requirement met or marked "not applicable, because…"
- [ ] Proposed changes summary lists all affected files with their change type
- [ ] Target-state execution flow is rendered as an ASCII diagram, linking back to the Phase 02 as-is diagram
- [ ] Strategy evaluation is present if multiple approaches were identified
- [ ] Implementation phases are numbered and sequenced logically
- [ ] Every checklist item is specific, actionable, and traceable to the analysis
- [ ] Each phase ends with a Build and Validate step
- [ ] Every implementation phase states a **Why** (one to three sentences) with a source — or `no recorded rationale` is raised as an open item; a subtask carries a Why only where it is non-obvious
- [ ] Risk mitigation table is populated
- [ ] Test Plan is present as the exact scope table (ID, Target, Type, Class, Traces to, When, Retire when, What must be true), with behaviours to cover derived from the contract (error/failure, side effects, edges), the Not covered list, and qualitative coverage intent
- [ ] Every test row has one class; every requirement `R-<n>` has a `proof-*` row (at level `none`: at least one `none` row says why); every `proof-2`/`proof-3` row names a `proof-1` witness; every `safety-net` row has a Retire when condition; `proof-3` rows only where the Architect asked
- [ ] Every test row except a `none` row names the bug it catches; no two rows catch the same bug
- [ ] No requirement makes an open claim ("never", "always", "all" over an open set); each one is split into a design rule, named examples and a remaining risk
- [ ] The seams the `first` tests need are `[seam]` items in the plan's first implementation phase
- [ ] `python skills/sdd/sdd-implementation/scripts/test_register.py plan {{FOLDER_NAME}}` exits 0 (it reads the plan and the specification; it writes nothing)
- [ ] `doc-executive.md` and `doc-business.md` (forward-looking intent seeds) are written, `expandable: true`
- [ ] Both stakeholder seeds are written in STE-style (short active sentences, plain consistent vocabulary)
- [ ] Executive seed keeps TCO out of scope (no fabricated figures)
- [ ] Deviations protocol is stated
- [ ] `specification.html` is assembled (projection of the 01–04 phase files, STE, depth-layered) with `specification.md` extracted as its reduced projection
- [ ] The specification includes a **Requirements & acceptance scenarios** section (`SHALL` / `WHEN–THEN`), covering error/edge behaviour, not only the happy path
- [ ] Specification diagrams were verified to render
- [ ] Every binding decision of this phase has its binding ADR, listed under `## ADRs raised in this phase` in `phase.md` and in the summary
- [ ] Every plan decision and acceptance scenario that touches a fence has its fence record
- [ ] `{{SUMMARY_FILE}}` is written and links to the plan, the specification, and both stakeholder seeds
- [ ] `index.md` lists every bundle file this phase wrote, with its current `status` and `description`
- [ ] `interactive` / `guided`: `STATE.md` reflects `AWAITING ARCHITECT REVIEW`
- [ ] Delegated modes: `## Delegate gate check` is written in the summary, with evidence for every item
