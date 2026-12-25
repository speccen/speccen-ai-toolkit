---
name: sdd-implementation
description: the Implementation Phase of speccen. Use when executing an approved Implementation Plan, and handling rejection and revert cycles. Close-out of the completed work is handled by the separate Close-out skill (Phase 06).
---

# speccen — Implementation Skill
## IMPLEMENTATION PHASE

> Paths, frontmatter, anchors, the navigation bar and `index.md` regeneration follow the governing
> skill (`skills/sdd/sdd-governing-workflow/SKILL.md` → **Bundle & File Naming Conventions**, **`index.md`**).
> Phase 05 writes to `{{FOLDER_NAME}}/phase-05-implementation/` (`phase.md`, `summary.md`).
> When the Architect or its delegate accepts the implementation, the workflow advances to the separate
> **Close-out skill** (`skills/sdd/sdd-close-out/SKILL.md`).

---

## Purpose

This skill governs the Implementation Phase of speccen.
Implementation Phase is the first phase in which the codebase is touched. The Implementation
Plan produced in Phase 04 is the sole guide for all changes made.

The Architect retains full authority to reject the implementation at any point; in a delegated
mode the delegate also rejects it when the gate test fails.
A rejection triggers Phase 05b — revert, learn, and re-enter. Once the Architect
**accepts** the implementation, the workflow advances to Phase 06 (Documentation &
Cleanup), governed by its own skill.

---

## Inputs

- The completed analysis bundle, including the Implementation Plan in `phase-04-specification/phase.md`
- Access to the codebase via Claude Code CLI or Copilot CLI
- The **system ontology** `.speccen/architecture/ontology/`, if it exists — the table pages of the
  data this change reads or writes, read as `skills/sdd/sdd-governing-workflow/references/system-ontology.md` describes. Read-only: never
  edit or regenerate it (governing skill → Invariant 15)
- The source code repository (for revert capability in Phase 05b)

---

## Implementation Constraints

These constraints apply throughout Phase 05 and cannot be overridden by prompt wording:

- **Simplicity First** — make every change as simple as possible. Minimize code impact.
  Choose the simplest solution that satisfies the requirements. Avoid over-engineering.
  Prefer small, focused changes over large refactorings unless explicitly required by the
  Implementation Plan.
- **No Laziness** — identify root causes for the request.
  Do not apply superficial fixes or workarounds. Understand why the change is needed and
  address the underlying problem. If the Implementation Plan is based on symptoms rather
  than root cause, flag it as a deviation and return to analysis.
- **Avoid Temporary Fixes** — do not introduce TODO comments, placeholder implementations,
  or "we'll fix this later" code. Every change must be production-ready. If a proper
  solution cannot be implemented now, flag it as a deviation and discuss with the Architect.
- **Senior Developer Standards** — apply the code quality, testing rigor, and engineering
  discipline expected of a senior developer. Write code you would be proud to have reviewed
  by your peers. Consider maintainability, readability, and long-term consequences.
- **Minimal Impact** — touch only what is necessary to satisfy the Implementation Plan.
  Do not refactor unrelated code, rename variables "for consistency", or apply coding
  standards to files you're not already modifying. Every line changed increases the risk
  of introducing new bugs. Avoid scope creep.
- **No new dependencies** — do not introduce new NuGet packages or external libraries
  without explicit Architect approval. If a dependency appears necessary, stop and raise
  it as a deviation before proceeding. In a delegated mode, a new dependency the dependency
  policy allows is approved in advance (governing skill → Dependency policy).
- **No unnecessary comments** — do not add explanatory comments to code unless they
  were present in the original or are explicitly required by the Implementation Plan.
- **Null safety is critical** — every new or modified code path must be reviewed for
  null dereference risk before moving on. Null-related bugs are the most common source
  of regression. When in doubt, add a null check.
- **Continuous validation** — do not wait until the end of a phase to build and check.
  After every meaningful code change, verify the build is clean and no new warnings
  have been introduced.

---

## Phase 05a — Implementation Execution

For this phase, `{{PHASE_FILE}}` = `{{FOLDER_NAME}}/phase-05-implementation/phase.md`
and `{{SUMMARY_FILE}}` = `{{FOLDER_NAME}}/phase-05-implementation/summary.md`.
Initialise `{{PHASE_FILE}}` with frontmatter (`type: Phase`, `phase: "05 — Implementation"`,
`status: IN PROGRESS`, one-line `description`) and emit the common anchors plus the
phase-specific anchors `deviations`, `implementation-summary` and `test-runs`.

**Extensions.** Before Step 1, apply the active extensions in `.speccen/extensions/implementation/`
(governing skill → Extensions) and record them in the Extensions table of `{{PHASE_FILE}}`. They
add to or tighten this phase; they never relax it.

### Step 1 — Log the prompt

Append the Phase 05 initiating prompt to `log.md`, verbatim.

### Step 2 — Confirm the Implementation Plan

Before writing a single line of code, complete the following confirmations:

#### 2.1 — Re-read project conventions in great detail

The `.claude/` and `.github/` folders contain the authoritative rules for this codebase.
**Re-read every .md file thoroughly** to refresh understanding before touching any code:

- `.claude/CLAUDE.md` and all other `.md` files — read everything deeply
- `.github/` folder — read all `.md` files, understand all coding standards and workflows

Create a **Project Conventions Re-Confirmation** section in `{{PHASE_FILE}}`:

```markdown
### Project Conventions Re-Confirmation (Phase 05)

#### `.claude/CLAUDE.md`
**Re-Read:** ✓  
**CRITICAL/MANDATORY Rules Impacting This Implementation:**
- [Any CRITICAL/MANDATORY rules that apply to files being modified — extract verbatim]

**Other Rules Impacting This Implementation:**
- [Architecture boundaries that constrain this change]
- [Technology constraints that apply to files being modified]
- [Naming conventions to follow]
- [Critical workflows this implementation must respect]
- [Hard constraints that cannot be violated]

#### `.github/github-instructions.md` (or similar)
**Re-Read:** ✓  
**CRITICAL/MANDATORY Rules Impacting This Implementation:**
- [extract if applicable]

**Other Rules Impacting This Implementation:**
- [List only rules directly relevant to the Implementation Plan]

#### `instructions/csharp-instructions.md` (or similar)
**Re-Read:** ✓  
**CRITICAL/MANDATORY Rules Impacting This Implementation:**
- [extract if applicable]

**Other Rules Impacting This Implementation:**
- [List only rules directly relevant to the Implementation Plan]

[Repeat for each .md file]
```

Focus on rules that directly affect the Implementation Plan being executed.
This is not a full re-extraction — it's a targeted confirmation of rules that
matter for the specific code being written.

**CRITICAL**: Any rule marked CRITICAL, MANDATORY, IMPORTANT, DO NOT, NEVER, ALWAYS
that affects the code being written MUST be listed verbatim. These are non-negotiable
constraints on the implementation.

#### 2.2 — Review the Implementation Plan

Re-read the Implementation Plan in `phase-04-specification/phase.md`.

Confirm with the Architect (in a delegated mode the delegate confirms the plan itself — see
**Mode behaviour**):

> "I am about to begin implementation following the approved plan. I will execute
> Phase 1 first: [brief description]. I will work through all phases and tasks without
> stopping, marking each item complete as I go. Please confirm I should proceed."

Wait for explicit confirmation.

### Step 3 — Execute to completion

Execute the entire Implementation Plan without stopping between phases, unless:
- A deviation from the plan is encountered (invoke Deviation Protocol)
- A build error cannot be resolved without Architect input
- A null safety risk is identified that the plan does not address

Begin in this order — the class order of the Test Plan (governing skill → **Tests**). Record every
run in the `test-runs` table of `{{PHASE_FILE}}` (Step 4.4 gives its form).

#### 3.1 — Safety net

If the Test Plan holds `safety-net` rows, write them first, **against the unchanged code**: they
pin today's behaviour before anything moves. Put the marker `<bundle id>/T-<n>` in each test (in
the form the Phase 02 test conventions allow). Run them: each must pass on the unchanged code —
record `safety-net | pass`. A Safety-net test that fails on the unchanged code means the analysis
or the test is wrong: stop and invoke the Deviation Protocol (Step 5). Never edit the code to make
a Safety-net test pass.

#### 3.2 — Seams

Execute the `[seam]` checklist items: the interfaces, signatures, endpoints and types the `first`
tests call, with no behaviour. Build clean. The Safety-net tests still pass.

#### 3.3 — Failing Proof tests

Write every test the plan times `first` — every Proof and Regression test, and any Logic test the
plan wants red first — **from the Test Plan row, the specification's scenario and the seams only**.
The behaviour does not exist yet, so nothing in view can leak into an assertion. Where the host
can launch it, the **test writer** unit writes them
(`skills/sdd/sdd-governing-workflow/references/subagent-execution.md`); otherwise write them
inline — the order already keeps the implementation out of sight.

Run them. Each must be **red for the right reason**: an assertion failure, or the seam's
"not implemented" — never a build, setup or fixture error. Record `red-first | red`; a wrong
reason is `red-first | error`, and the test is fixed until it is red for the right reason. A
`first` test that passes before the behaviour exists proves nothing: record `red-first | pass`
and rewrite it, or raise a deviation if the plan's expectation already holds.

For a `proof-3` row, "red first" means the checker finds the broken rule in the model before
the code honours it, and the run records the files and commit the model covers.

#### 3.4 — The rest of the plan

For each checklist item:
1. Implement it
2. Validate — build clean, no new warnings, null safety reviewed
3. Tick it in the Implementation Plan: `- [x]`
4. Proceed immediately to the next item

*A question that comes up during a checklist item may run as a search unit (`skills/sdd/sdd-governing-workflow/references/subagent-execution.md` → Search). The analysis itself stays in the main session.*

At the end of each phase, report progress to the Architect and continue to the
next phase without waiting for acknowledgement, unless a gate condition above is met.

**Do not skip checklist items.** If an item cannot be completed as written, stop
immediately and invoke the Deviation Protocol.

### Step 4 — Write and run the planned tests

After the implementation checklist is complete, finish the **Test Plan** approved in Phase 04
(`phase-04-specification/phase.md#test-plan`).

#### 4.1 — The `after` tests

Write the tests the plan times `after` (Logic tests only), following the project's test
conventions (captured in Phase 02), each with its marker. Each test must establish a **behaviour
the plan called for** — especially the error/failure behaviour, side effects, boundary/edge cases,
and ordering/idempotency the plan singled out.

**Assertion provenance (critical).** Derive every assertion from the Test Plan, the contract,
and the requirement — **never reverse-engineer expected values from the implementation that was
just written.** The code is the loudest signal in view and the most dangerous source: a test
that asserts "what the code does" certifies whatever the code guessed, including a subtly wrong
behaviour the AI filled in from training rather than from the Architect's intent. The test's
job is to catch that divergence, which it can only do if its assertions trace to intent, not to
code. If the Test Plan is ambiguous about an expected behaviour, ask the Architect — do not
resolve it by reading the implementation.

#### 4.2 — Run every planned test

Run all of them — Safety-net, Proof, Logic and Regression. They must pass: record `green | pass`.
Fix the **code** when a test derived from the contract fails — a failing contract-derived test is
a real defect, not a test to adjust. **The rule is fixed:** never weaken an assertion, a test's
class, a scenario or a requirement to make a test pass. If the test itself contradicts the
contract, that is a deviation (Step 5), decided by the Architect.

**A "none, because …" entry** in the Test Plan is honoured — write no test there. If the
Architect waives a planned test during implementation, record it as a deviation (Step 5) and add
the row `| T-<n> | waiver | waived | — | Deviation [N] |` to `test-runs`. A test this plan does not
hold, which the work turns out to need, is a deviation too: it enters the Test Plan only through
the Deviation Protocol, with the bug it catches, and until then the register reports it as unplanned.

#### 4.3 — Mutant check

A Proof test that passes shows that its scenario works; it does not yet show that the test would
notice if it did not. Read the bundle's **test level** first: the effective `tests` value for this
phase (governing skill → **Configuration**). The mutant check is required for:

| Level | Mutant check required for |
|---|---|
| `none` | no test |
| `light` | no test |
| `standard` | each Proof test whose Type is a **fast type** — `unit`, or the types the Test Plan's `Fast types:` line lists |
| `full` | every Proof test |

A mutant check the level does not require is not a waiver: it needs no deviation and no
`waiver` row, and the register reports it as "mutant not required at level `<level>`". Red-first
and green are not relaxed at any level. For each Proof test the level covers, make the smallest change to the code that breaks the
behaviour the test names (drop the idempotency key, invert the guard, skip the side effect), run
that test, and restore the code. It must turn red: record `mutant | killed`. One mutant for each test is enough. Run it as the
**mutant check** unit where the host can launch it — in a throwaway worktree at the
implementation commit, never in the working tree; inline, do the same in a throwaway worktree.

A **surviving** mutant (`mutant | survived`) means the test does not prove its requirement:
strengthen the test from the scenario — never from the code — and run both checks again. If the
scenario itself cannot tell the mutant from the correct code, the requirement is incomplete: raise
it as a deviation; the Architect decides.

#### 4.4 — The test runs and the register

Every run of Steps 3 and 4 is a row in `{{PHASE_FILE}}` under
`<a id="test-runs"></a> ## Test runs`, in this exact table (the register script reads it; the last
row for a test and check wins):

```markdown
| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | safety-net | pass | 3f2a1c0 | `dotnet test --filter "speccen=…/T-1"` exit 0 |
| T-2 | red-first | red | 7b9e4d2 | assertion: expected 1 charge, got 0 |
| T-2 | green | pass | 9c0d1e3 | exit 0 |
| T-2 | mutant | killed | 9c0d1e3 | removed idempotency key, `PaymentClient.cs:88` |
```

`Check` is `safety-net`, `red-first`, `green`, `mutant` or `waiver`; `Result` is `pass`, `fail`,
`red`, `killed`, `survived`, `error` or `waived`.

Then regenerate the register — never edit it by hand:

```
python skills/sdd/sdd-implementation/scripts/test_register.py sync {{FOLDER_NAME}} --write --final
```

It writes `{{FOLDER_NAME}}/test-register.md` (`type: TestRegister`, no navigation bar — it
graduates to the store), states the test level, lists the Proof tests whose mutant check the level
did not require, and lists every **divergence**: a planned test with no marker, a marker
with no plan row, a requirement with no Proof test, a test not seen red first, not passing, or — where the test level
requires it — not killed by its mutant, a Safety-net test not shown on the unchanged code. Resolve each one in the
code or through the Deviation Protocol, and run it again. While writing tests, run it without
`--final` to see the plan-and-marker divergences alone.

A bundle whose Test Plan was approved before test classes existed has no classified table, and
the script says so. Do not invent classes for it: say so in `{{PHASE_FILE}}`, skip the register,
and write its tests by the rules its Test Plan was approved under. Classifying it is a new
Phase 04 iteration, which only the Architect starts.

Green planned tests are part of what "implementation is complete" means: the implementation is
not ready for the accept gate until the Test Plan's tests are written and passing (or explicitly
waived) **and the register shows no divergence**.

#### 4.5 — The existing suite (level `none`)

At level `none`, after the last plan phase, run the project's existing test suite with the
command from the Phase 02 test conventions. It must pass; a failure is fixed in the code like any
failing test. Record it in `{{PHASE_FILE}}` under `<a id="existing-suite"></a> ## Existing suite`:
the command, the commit, the result and its evidence. If the project has no test suite, write
"no suite" with the Phase 02 evidence. At the other levels this step does not apply.

### Step 5 — Deviation Protocol

If at any point the implementation requires deviating from the approved plan:

Run the fence check on the deviation before it is decided (governing skill → Gate Enforcement → Fences).

1. **Stop immediately** — do not continue implementing
2. Document the deviation in `{{PHASE_FILE}}` under `<a id="deviations"></a> ## Deviations`:

```markdown
### Deviation [N] — YYYY-MM-DD

|     | Info |
| --- | --- |
| **Planned** | [What the Implementation Plan specified] |
| **Actual** | [What was actually implemented or discovered] |
| **Reason** | [Root cause — why the deviation was necessary] |
| **Impact** | [What this changes about the remaining plan] |
| **Purpose preserved?** | [Yes / No — does the plan phase's **Why** still hold after the deviation?] |
| **Reach** | [`local` · `binding (B-<n>, …)` — governing skill → Gate Enforcement → Binding decisions] |
| **Decision** | PENDING |
```

3. Notify the Architect:
   > "I have encountered a deviation from the Implementation Plan. I have stopped
   > implementation and documented it under the Deviations section of
   > `phase-05-implementation/phase.md`. Please review and signal how to proceed."

4. Wait for Architect decision before continuing.

5. When the Architect decides, update the deviation entry Decision field:
   - `APPROVED — [rationale]` → continue with the deviation
   - `REJECTED — [rationale]` → revert to the plan as written

**A binding deviation becomes an ADR.** Run the reach tests (governing skill → Gate Enforcement
→ Binding decisions) on every deviation and add a **Reach** row to its entry. When it is binding
and approved, ask with the decision: "Record this decision as an ADR? — yes / not yet". On "yes",
write its binding ADR and scribe the Architect's decision into it
(`skills/sdd/sdd-governing-workflow/references/adr-scribing.md`). List every binding ADR of this
phase in `{{PHASE_FILE}}` under `<a id="adrs-raised"></a> ## ADRs raised in this phase`, in the
table format of Phase 04 (`skills/sdd/sdd-specification/SKILL.md` → Strategy Evaluation), and
in the summary.

*In a delegated mode steps 3–5 are replaced — see **Mode behaviour**.*

**Example deviation:**

```markdown
### Deviation 1 — 2026-03-10

|     | Info |
| --- | --- |
| **Planned** | Conditional thinking block rendered inside the bot message `<Padder>` using `@if (!string.IsNullOrEmpty(message.ThinkingContent))` as a child of `<Padder>`. |
| **Actual** | `<Padder>` in RazorConsole does not support dynamic child counts. Placing `@if` blocks inside `<Padder>` (including the `@if (message.IsUser)` branch) caused the component to fail to render any children — neither the thinking block nor the response block appeared. |
| **Reason** | The original codebase establishes a clear convention: `<Rows>` handles dynamic/conditional children; `<Padder>` always receives a fixed set of children. The Implementation Plan specified the template structure but did not account for this RazorConsole-specific constraint. |
| **Impact** | Phase 3.2 (rendering loop) must be restructured. Conditional content must live at the `<Rows>` level. Each `<Padder>` must have exactly 3 fixed children. Two separate `<Padder>` instances are used for bot messages: one conditional Padder for thinking content, one always-present Padder for the response. |
| **Purpose preserved?** | Yes — the phase still renders the conditional thinking block; only its placement changes. |
| **Decision** | APPROVED — self-evident fix from the existing codebase convention. |
```

**Durable-store graduation candidates.** A deviation often *is* a reusable hiccup-resolution
("the system resisted X; we did Y because Z") — exactly the kind of knowledge the durable
store keeps so the fence keeps its sign. When a deviation (or a learning, below) has
relevance beyond this one feature, mark it as a **graduation candidate** in `{{PHASE_FILE}}`
(a short `graduation-candidate: <why it may be project-wide>` note beside the deviation). This
does not graduate anything now — graduation is resolved only at Phase 06 close-out — it just
hands close-out a clean list to review. If a deviation implements a sanctioned divergence from
a Tier-2 ADR recorded in Phase 03 (a scoped override), note that too: it graduates by
necessity at close-out. Do not write to `.speccen/` during Phase 05.

### Step 6 — Update workflow state after each phase

After each implementation phase is complete, update `{{FOLDER_NAME}}/STATE.md`:
- `Phase Status` → `IN PROGRESS — Implementation Phase [N] complete`
- `Last Updated` → today's date
- `Pending Architect Action` → `Review Phase [N] output. Signal to proceed to Phase [N+1].`

### Step 7 — On acceptance, hand off to Phase 06

*In a delegated mode the notification and the wait are replaced by the gate test — see **Mode behaviour**.*

When all implementation phases are complete **and the Phase 04 Test Plan's tests are written
and passing** (or explicitly waived; at level `none`, also the existing suite of Step 4.5) **with no divergence in the register**, write `{{SUMMARY_FILE}}`
(`{{FOLDER_NAME}}/phase-05-implementation/summary.md`) — work completed, outcome, the test
result (what was tested, all green / waived items, with the counts per class from
[test-register.md](../test-register.md)), any deviations, and the ADRs raised in this phase
(`adrs-raised`), linking back into `{{PHASE_FILE}}`'s anchors — then notify the Architect:

> "Implementation is complete and the planned tests pass [or: with the following waived:
> [T-<n> | what the test checks], …].
> Please review and either accept, or reject (which triggers Rejection & Revert). On
> acceptance, the workflow advances to Close-out."

On the **acceptance** — the Architect's signal, or the delegate's passed gate test in a delegated
mode — the Governing Workflow advances to Phase 06,
governed by `skills/sdd/sdd-close-out/SKILL.md`. This skill does not perform documentation itself.

---

## Mode behaviour

**`interactive` and `guided`** — Phase 05a and Phase 05b apply as written.

**Delegated modes (`supervised`, `autonomous`, `factory`)** — before the phase starts, read [`references/delegated.md`](references/delegated.md)
(`skills/sdd/sdd-implementation/references/delegated.md`) and follow it. It holds every change this phase makes in a delegated mode. In `interactive` and `guided` mode, do not read it.

---

## Phase 05b — Rejection & Revert

If the Architect rejects the implementation (in a delegated mode the delegate rejects it — see
**Mode behaviour**):

### Step 1 — Stop all implementation activity immediately

Do not make further changes to the codebase.

### Step 2 — Document the rejection

Add to `{{PHASE_FILE}}` under `## Implementation Iterations`:

```markdown
### Implementation Iteration [N] — REJECTED [YYYY-MM-DD]
**Rejection reason:** [the stated reason, verbatim — the Architect's, or in a delegated mode the failed check]
**Reverted:** [YYYY-MM-DD]
```

### Step 3 — Revert the codebase

The changed files are reverted via the source code repository.
Confirm with the Architect that the revert is complete before proceeding (in a delegated mode
the delegate verifies it).

### Step 4 — Extract learnings

Analyse what went wrong and document it under the same section:

```markdown
### Learnings from Iteration [N]
- [Learning 1 — what assumption was wrong, what was missed, what should change]
- [Learning 2]
- ...
```

A learning with relevance beyond this feature is a durable-store **graduation candidate**
(a `lesson`) — mark it as such for Phase 06 to review, exactly as for deviations above. Note,
though, that a rejected-and-reverted iteration whose bundle never reaches close-out will not
graduate its candidates — which is correct, since the reverted code shipped nothing.

### Step 5 — Update the Implementation Plan

Based on the learnings, propose updates to the Implementation Plan that address
the rejection reason. These updates are treated as ADRs — the Architect must
review and approve the updated plan before Phase 05a re-enters.

### Step 6 — Update workflow state

Update `{{FOLDER_NAME}}/STATE.md`:
- `Phase Status` → `AWAITING ARCHITECT REVIEW`
- `Pending Architect Action` → `Review updated Implementation Plan. Signal go for next implementation iteration.`

---

## What This Skill Does NOT Do

- Does not begin implementation without the Architect's go signal (`interactive`, `guided`) or a passed delegate gate check at the Phase 04 exit (a delegated mode)
- Does not skip checklist items silently
- Does not continue past a deviation without a decision by the Architect or its delegate
- Does not self-accept an implementation — only the Architect accepts, or its delegate in a delegated mode after a passed gate test
- Does not perform documentation & cleanup — that is Phase 06's separate skill

---

## Quality Criteria

### Phase 05a complete when:
- [ ] Extensions: every file in `.speccen/extensions/implementation/` is in the Extensions table; every active one was applied, each applicable requirement met or marked "not applicable, because…"
- [ ] Project conventions re-read and re-confirmed before implementation started
- [ ] All Implementation Plan checklist items are ticked
- [ ] All deviations are documented with decisions by the Architect or its delegate
- [ ] Each deviation states whether its phase's **Why** still holds
- [ ] Each deviation has a reach; every binding one has its binding ADR, listed under `## ADRs raised in this phase` in `phase.md` and in the summary
- [ ] Each phase ended with a build-and-validate step
- [ ] The Phase 04 Test Plan's tests are written and passing (or explicitly waived, recorded as deviations)
- [ ] Safety-net tests were written and passing on the unchanged code before it changed
- [ ] Every `first` test was seen red for the right reason before its behaviour existed; every Proof test whose test level requires it killed its mutant
- [ ] Test assertions derive from the plan/contract, not from the just-written code; no assertion, class, scenario or requirement was weakened to make a test pass
- [ ] `test-register.md` is regenerated with `--final` and shows no divergence
- [ ] At level `none`: the existing suite ran and passed, or its absence is recorded (`## Existing suite`)
- [ ] `STATE.md` is updated after each phase
- [ ] `index.md` lists every bundle file this phase wrote, with its current `status` and `description`
- [ ] Delegated modes: `## Delegate gate check` is written in the summary, with evidence for every item

### Phase 05b complete when:
- [ ] Rejection is documented with the reason verbatim (the Architect's, or in a delegated mode the failed check)
- [ ] Revert is confirmed
- [ ] Learnings are documented
- [ ] Updated Implementation Plan is approved by the Architect or its delegate (in a delegated mode a delegated decision, not an ADR)
