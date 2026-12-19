# Implementation Phase (05) — delegated modes

**Applies when:** the run's mode is a delegated mode (`supervised`, `autonomous` or `factory`). Read it together with
`skills/sdd/sdd-governing-workflow/references/delegated-execution.md`.

> Part of the `sdd-implementation` skill (`../SKILL.md`). Step numbers, the Quality Criteria and section
> names refer to that file. This file is the single source of truth for its content.

**Delegated modes** — the delegate takes the Architect's decisions in this phase:

- **Step 2.** Write the Project Conventions Re-Confirmation as usual. Confirm the Implementation
  Plan yourself: record "Plan confirmed by the delegate" with the date in `{{PHASE_FILE}}`, and do
  not wait.
- **Step 3.** Execute as written. The report after each plan phase (Step 6) is a progress report
  and does not stop the run. A new dependency the dependency policy does not allow, a build error
  you cannot resolve and a null-safety risk the plan does not address are stops; a dependency the
  policy allows is added and recorded as a binding decision with its placeholder ADR.
- **Step 5 (deviation).** Stop implementing and document the deviation (steps 1–2). Then, if it
  changes no acceptance scenario, no contract and no scope, and the phase's **Why** still holds,
  decide it: set `Decision` to
  `APPROVED (delegated) — [rationale]` or `REJECTED (delegated) — [rationale]`, record it in
  `decisions.md` with its reach, and continue. A binding one also gets its binding
  placeholder ADR, listed under `## ADRs raised in this phase` (`skills/sdd/sdd-governing-workflow/references/delegated-execution.md` → Binding decisions); it does not stop the run. If it changes any of them, or defeats the phase's **Why**, stop. Never waive a planned
  test. Never lower the test level: that is the Architect's recorded decision, and after Phase 04 a deviation.
- **Steps 3.1 and 4.3.** Run only the mutant checks the bundle's test level requires; a check
  the level does not require is not a waiver. A Safety-net test that fails on the unchanged code,
  and a surviving mutant whose scenario cannot tell it from the correct code, are stops: both say the analysis or
  the requirement is wrong, and only the Architect changes those.
- **Step 7 (accept).** Instead of notifying and waiting, run the gate test: the Phase 05a
  criteria of `../SKILL.md`; every acceptance scenario of the specification has a passing planned test
  (cite the test); at level `none`, every acceptance scenario has instead either a passing planned test or a cited
  check that shows its THEN (a command and its output, or a `file:line`), the build is clean, and
  the existing suite of Step 4.5 passed or is recorded as "no suite"; `test_register.py sync --final` exits 0 for the bundle's test level (cite its output and the level); no waiver; every deviation has a decision; the delivered behaviour matches the
  scenarios (cite files and tests). If it passes, the delegate accepts and the workflow advances
  to Phase 06. If it fails, fix and test again, up to `repairs.gate` attempts,
  with the gate test's guards (`skills/sdd/sdd-governing-workflow/references/delegated-execution.md` → Gate test). If the next
  fix would change a phase conclusion, an ADR, or what a delegated decision decides, stop; a fix
  that only repairs how a decision is recorded is not such a change (`skills/sdd/sdd-governing-workflow/references/delegated-execution.md` → Gate test). If it still fails
  when the budget is used up, or a run makes no progress, the delegate rejects: run Phase 05b.
- **Phase 05b.** The rejection reason is the failed check, recorded verbatim. Revert only the
  files this iteration changed; if that cannot be established — unrelated uncommitted changes in
  those files, or no repository — stop. Verify the revert instead of asking the Architect to
  confirm it. Record plan updates as delegated decisions, not ADRs — a binding plan update also gets its
  binding placeholder ADR — and re-enter Phase 05a.
  After `repairs.tests` rejected iterations (default `2`), stop.
- **Verifier claims.** The implementation does what the row says: a single named test run, a
  symbol present, a pattern absent. Never the full suite — the main session runs that itself
  (`skills/sdd/sdd-governing-workflow/references/delegated-execution.md` → Gate test).
- Write `## Delegate gate check` into `{{SUMMARY_FILE}}`. Decision basis, stop conditions and
  records: **Delegated Execution** (`skills/sdd/sdd-governing-workflow/references/delegated-execution.md`).
- **Factory.** A deviation may change how, never what. After the accept, Phase 07 runs next, not Phase 06.
