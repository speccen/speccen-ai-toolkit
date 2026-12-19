# Close-out Phase (06) — delegated modes

**Applies when:** the run's mode is a delegated mode (`supervised`, `autonomous` or `factory`). Read it together with
`skills/sdd/sdd-governing-workflow/references/delegated-execution.md`.

> Part of the `sdd-close-out` skill (`../SKILL.md`). Step numbers, the Quality Criteria and section
> names refer to that file. This file is the single source of truth for its content.

**Delegated modes** (Close-out runs under the run's mode) — Steps 1–5 and 10 apply as written.
Steps 6 to 9 change:

- **Step 6.** Path 1 (overrides), the feature node, the graduated specification and test
  register, and the regenerated store index and timeline are mechanical and run as written. Path 2 (discretionary
  promotions) is the Architect's, so do not ask. Write the candidates with their evidence under
  `<a id="graduation-proposal"></a> ## Graduation Proposal` in `{{PHASE_FILE}}` and leave it
  pending. Write nothing discretionary to `.speccen/`.
- **Step 7.** Add to the summary: `**Delegated decisions:** [count] →
  [decisions.md](../decisions.md)`, the binding count line with the pending
  binding ADRs named, and `**Graduation proposal:** pending →
  [detail](./phase.md#graduation-proposal)`.
- **Step 8.** `Pending Architect Action` → `Decide the binding ADRs, review the delegated
  decisions and decide the graduation proposal` (drop the first part when no binding ADR is
  pending).
- **Step 9.** Replace the closing message with the end-of-run report described in
  **Delegated Execution** (`skills/sdd/sdd-governing-workflow/references/delegated-execution.md` → Transitions and the end of a run). Name the optional passes; do not
  start them. If any delegated decision or gate check exists, recommend the Retrospective.
- **Deciding the proposal later.** When the Architect resumes and decides, put the binding ADRs
  and the proposal through the review round (`sdd-interview` → The review round), scribe the
  decided ADRs and append their compliance responses, write the approved entries in the entry format
  (`skills/sdd/sdd-governing-workflow/references/durable-store-entries.md` → Entry format), update the feature node's `produced` list and the inverse `produced-by`
  edges, regenerate the store index and timeline, and set `Pending Architect Action` to `none`
  once no review is outstanding.
- **Factory.** Close-out runs after Phase 07 and its repair. Step 9 sends no report: Phase 08 follows. Step 10 commits on the run's branch, then pushes.
