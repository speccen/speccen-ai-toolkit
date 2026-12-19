# Code Analysis Phase (02) — delegated modes

**Applies when:** the run's mode is a delegated mode (`supervised`, `autonomous` or `factory`). Read it together with
`skills/sdd/sdd-governing-workflow/references/delegated-execution.md`.

> Part of the `sdd-code-analysis` skill (`../SKILL.md`). Step numbers, the Quality Criteria and section
> names refer to that file. This file is the single source of truth for its content.

**Delegated modes** — the delegate ends the phase with its gate test, in place of Steps 7 and 8:

- Run the Quality Criteria of `../SKILL.md` item by item with cited evidence. The evolution-gap
  determination (Step 5) is already your call from evidence; the Architect's "generate it
  anyway" override has no counterpart here, so record the determination and its basis.
- Add one check: **no blocking open question**. An open question the basis cannot answer, whose
  answer is material, is a stop. A non-material one is decided and recorded in
  `decisions.md`.
- Write `## Delegate gate check` into `{{SUMMARY_FILE}}`, then transition (Phase Transition
  Protocol). Send no Step 8 message.
- **Verifier claims.** Convention quotes that bind the change, counts, "none found" claims, and
  the code facts behind each pattern or risk conclusion (`skills/sdd/sdd-governing-workflow/references/delegated-execution.md` → Gate test).
- **Binding decisions.** Give every DD its reach. List the binding ones under
  `## Binding decisions for Phase 03` in `{{PHASE_FILE}}` (one row each: `DD-<n>` subject, the
  tests that hold). Phase 03 writes their ADRs; this phase writes none
  (`skills/sdd/sdd-governing-workflow/references/delegated-execution.md` → Binding decisions).
- Decision basis, stop conditions and records: **Delegated Execution** (`skills/sdd/sdd-governing-workflow/references/delegated-execution.md`).
- **Factory.** An open question the basis cannot answer and whose answer is material is a proposal, recorded `MATERIAL — unconfirmed`; one that blocks Phase 03 ends the run unfinished.
