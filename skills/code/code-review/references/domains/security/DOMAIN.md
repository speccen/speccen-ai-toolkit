# Domain: Security

**Applies when:** Recon selects the Security domain. Read it before you review or verify a Security unit, together with [ATTACK-CLASSES.md](ATTACK-CLASSES.md) and the companions that Recon selected.

The Security domain asks: **can a lower-trust principal, through this change, get an effect on a
principal or resource that it must not get?**

This package uses Cloudflare's `security-audit` material, copied verbatim at a pinned commit
(MIT; see [PROVENANCE.md](PROVENANCE.md) and [LICENSE-cloudflare.txt](LICENSE-cloudflare.txt)).
The gate and the severity anchors below quote Cloudflare's `SKILL.md` → Core principles. The
copied files were written for Cloudflare's own audit runtime; the adapter rules in this file
say how this review engine reads them.

## When it applies

- The change touches a trust boundary: an entry point that takes input from a less-trusted
  principal (HTTP route, CLI argument, message, file, webhook, model output), an authorisation
  decision, a query or command built from input, a file path, an outbound request, a credential
  or secret, a tenant or object boundary, or a dependency, build or release step.
- **Companion selection.** For each changed unit, Recon reads the "Attack classes — choose and
  split" list at the top of [ATTACK-CLASSES.md](ATTACK-CLASSES.md) and selects a companion only
  when the change touches that kind of **boundary** — never because a language, framework or
  library name appears. Recon records the selected companions in `run.json` →
  `companions.security`.
- A unit that touches no trust boundary (an internal pure function whose inputs are all trusted)
  is `not_applicable`, with that fact as the reason.

### Adapter rules — how this engine reads the copied files

1. **Static only.** This engine never runs project code. Where a copied file says "bounded local
   test", "local fixture", "local harness", "sandbox" or "observed local result", read it as:
   the decisive behaviour could be settled by such a check, so the record is `needs_validation`,
   and the check is its validation plan. A `confirmed` record rests on the source trace alone —
   every step of the path is in the quoted code.
2. **Agent roles.** "`subagent_type: general`" or "`research`" tags name Cloudflare's hunter and
   verifier roles. Here they are the Security domain reviewer and the candidate verifier
   ([REVIEW-AND-VERIFY.md](../../REVIEW-AND-VERIFY.md)).
3. **Phases.** "Phase 1" means this engine's Recon; "Phase 3" and "Phase 5" mean the candidate
   verification and the record check. Cloudflare's output directory, write isolation, budget and
   Node validators do not apply: this engine writes `run.json`, `coverage-ledger.json` and
   `findings.json` ([RECORDS.md](../../RECORDS.md)) and validates them with `review_tool.py`.
4. **Records.** Cloudflare's `confirmed` / `needs_validation` / `rejected` map to the same
   verdicts. Its `execution` field has no counterpart: the `evidence` quotes carry the trace.

## Gate

Cloudflare, "Require a boundary and result": *"For every candidate, name the lower-trust
principal, accepted input or action, intended control, crossed boundary, affected principal or
resource, and concrete observed or owner-observable result. Do not elevate a missing best
practice, guessed deployment behavior, generic parser crash, or self-impact into a security
finding."*

In this engine's record: `reference` is the intended control and the boundary it guards;
`consequence.who` is the affected principal or resource; `consequence.condition` is the
lower-trust principal and its input; `consequence.what` is the concrete result; `evidence`
quotes the source path from the input to the effect.

## Severity anchors

Only `confirmed` records get a severity. Cloudflare, "Separate priority from certainty": overall
severity cannot exceed demonstrated impact.

- **critical** — *"an unauthenticated actor gains code execution, full data-store access, or
  takeover of arbitrary accounts."*
- **high** — *"an actor fully defeats an explicit security control with real consequences:
  authentication bypass, cross-tenant read or write, stored script execution affecting other
  users, authenticated code execution, or an unauthenticated remote stop of a shared service."*
- **medium** — *"a real boundary violation with limited blast radius, uncommon preconditions, or
  consequences confined to a narrow resource set."*
- **low** — *"disclosure of non-secret internals, or an effect requiring sustained effort for
  minimal gain."*
- **info** — *"a confirmed but minimal-impact observation, useful mainly as a prerequisite inside
  a larger finding."*

The discriminator: *"does the demonstrated result fully defeat an explicit control for an action
with real consequences, or only weaken it? If you cannot state the concrete damage, the severity
is lower than it feels."*

## Needs validation

Cloudflare, "Respect source visibility": deployment controls, proxy behaviour, provider settings,
browser headers, identity policy, broker ACLs, packaging and topology are real controls. When a
control the path depends on is not in the repository, do not assume it is present or absent:
record `needs_validation` with the exact missing fact (`missing_fact`) and a safe plan
(`validation_plan`) — an owner-observed configuration value or a bounded local check the owner
can run. Each companion file's "Validation rules" name the facts that most often lie outside the
source for its boundary.

## Smallest fix

Cloudflare, "Recommend the smallest effective source fix": identify the invariant the code must
enforce and the narrowest source change that enforces it at the last trusted decision point.
Prefer a specific repository-relative change and a regression test over generic hardening
advice. The review describes the fix; it never changes the code.

## Anti-patterns

Cloudflare's anti-patterns that apply to a change review:

1. Checklist deviations presented as vulnerabilities.
2. Defense-in-depth advice with no reachable boundary violation.
3. Guessing provider, proxy, browser, identity or deployment behaviour not present in source.
4. Treating intended same-principal authority or self-impact as a cross-boundary result.
5. Reporting a parser or runtime effect stronger than the one the source shows.
6. Prose-only reviewer results that cannot be deduplicated or verified.
7. Assigning severity to `needs_validation` records.
8. Writing the report before independent verification, or letting prose and JSON disagree.
