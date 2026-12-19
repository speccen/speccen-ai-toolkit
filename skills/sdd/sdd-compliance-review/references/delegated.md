# Compliance & Review Phase (03) — delegated modes

**Applies when:** the run's mode is a delegated mode (`supervised`, `autonomous` or `factory`). Read it together with
`skills/sdd/sdd-governing-workflow/references/delegated-execution.md`.

> Part of the `sdd-compliance-review` skill (`../SKILL.md`). Step numbers, the Quality Criteria and section
> names refer to that file. This file is the single source of truth for its content.

**Delegated modes** — the delegate takes the Architect's decisions in this phase:

- **Iteration.** Process every ADR in `adrs/` — those are the Architect's; you decide none. Run
  at most **two** iterations. If the Definition of Ready is still not met after the second, stop.
- **Prototypes.** If `phases.compliance-review.prototypes` is `n > 0` and a material choice has two
  or more viable approaches that the basis does not decide, build up to `n` prototypes (Step 5a),
  then stop with the comparison table — the choice is the Architect's. With `0`, the default,
  stop at the choice as before. Prototypes do not count against the two-iteration limit.
- **Definition of Ready.** Evaluate every criterion with cited evidence. The last criterion
  ("the Architect or its delegate has signalled readiness") is met by your recorded readiness
  decision and its basis. Also check that no `status: PENDING` placeholder ADR remains: a
  placeholder blocks the transition, exactly as Step 6 says. A binding placeholder (`reach:
  binding`) is the exception: it does not block, and it waits for the review round.
- **Open questions and undecided ADRs.** Work through them with the interview (Step 6, Handling
  unresolved open questions): answer what the basis decides, and record each answer as a
  delegated decision linked to its question, with its reach. A binding one also gets its
  binding placeholder ADR in the same step
  (`skills/sdd/sdd-governing-workflow/references/delegated-execution.md` → Binding decisions). Material ones the basis does not decide go to the
  Architect as one stop round. One still undecided after that — answered "later" — becomes the
  placeholder ADR described in Step 6 (`status: PENDING`, which blocks exactly as it does today). When the Architect
  answers, they either edit the placeholder to `DECIDED` or ask you to record it — and then only
  per **Scribing a stated decision** (`skills/sdd/sdd-governing-workflow/references/adr-scribing.md`). An answer that states no decision leaves the placeholder
  `PENDING` and the stop stands.
- **Conflicts.** An ADR that conflicts with another ADR or with the brief is a stop — precedence names the
  side to comply with, never settles it. So is an analysis that would cross a decided ADR when no compliant
  answer exists: write the fence question as its fence record
  (`skills/sdd/sdd-governing-workflow/references/fence-check.md`); the bypass or override is the Architect's to
  choose.
- **End.** Write `## Delegate gate check` into `{{SUMMARY_FILE}}`, then transition. Send no
  Step 9 message.
- **Verifier claims.** The code facts behind an ADR's rationale or a prototype's result
  (`skills/sdd/sdd-governing-workflow/references/delegated-execution.md` → Gate test).
- Decision basis, stop conditions and records: **Delegated Execution** (`skills/sdd/sdd-governing-workflow/references/delegated-execution.md`).
- **Factory.** See [`factory.md`](../../sdd-governing-workflow/references/factory.md) → Running the phases: the ADR wins over the brief, the newer decided ADR wins only with a recorded relation, two iterations at most, and a prototype choice is a proposal.
