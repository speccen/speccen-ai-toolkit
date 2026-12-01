---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: Stage 1 of raising speccen code-review to Cloudflare security-audit rigor — a static review engine with selectable domains (Security, Plan conformance, Testing, Reliability), verified findings, a schema and validator, plus the 12 cleanup fixes
---

<a id="phase-top"></a>
# code-review-rigor — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions applied

| Extension | Why | Where it applies | Outcome |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="feature-description"></a>
## Request Description

The request comes from the Architect's words in session `fe944116` (carried verbatim into
[log.md](../log.md)) and from [HANDOFF.md](../files/HANDOFF.md), which the Architect accepted as the
feature request ([log.md](../log.md), 11:46 approach answer).

### Request Summary

**Kind:** feature, which includes a set of cleanup fixes. Settled.

Clean up the speccen `code-review` skill (`skills/code/code-review/SKILL.md`) and extend it to the
rigor of Cloudflare's `security-audit` skill (MIT, commit `c1c8a8c1471069fb0e188eeaff69b8e8db6564a8`).
The Architect's words: "it should be cleaned and extended"; "multiple domains for code review
should/could be selected at start"; "this is the level we should be working towards"; "... but for
each domain we identify, not just security".

This bundle covers **stage 1** ([01/1](#interview), DD-1):

1. **A review engine**, static only ([01/2](#interview)). It runs in these phases:
   - Setup: one structured question settles the name, the scope, the domains and the profile.
   - Recon: writes a coverage ledger.
   - Domain review: one isolated reviewer per domain returns structured candidates, and a
     coverage critic then looks for gaps.
   - Verification: an adversarial verifier gives each candidate a verdict of `confirmed`,
     `needs_validation` or `rejected`.
   - Structured output: `findings.json`, with a schema and a validator.
   - Record check: runs only in the `standard` and `deep` profiles.
   - Report: `review.md`, derived from `findings.json`.
   - Re-runs build on earlier runs.
2. **Four domain packages:** Security (copied from Cloudflare, [01/6](#interview)), Plan conformance,
   Testing and Reliability. Each package has the domain's gate (the reference it breaks → the
   concrete consequence), named check classes, severity anchors, `needs_validation` triggers, the
   way to state the smallest fix, and anti-patterns.
3. **The 12 cleanup fixes** listed in [HANDOFF.md](../files/HANDOFF.md) → "Cleanup findings".
4. **Fixture repositories** with planted defects for each of the four domains
   ([01/9](#interview)).

**Done when:** open, settled in Phase 04 (see [H-7](#hypotheses), [O-3](#open-items)). The working
form:
- the 12 cleanup findings are fixed;
- a review run on a branch writes a coverage ledger, a `findings.json` that passes the validator,
  and a `review.md` derived from that file;
- each of the four domains reaches the Phase 04 threshold on its fixtures.

### Domain Context

`speccen-ai-toolkit` is a Claude Code / Copilot CLI plugin that ships skills. `code-review` is a
**code skill** (`skills/code/`), not a workflow phase. A developer or the Architect invokes it on its
own as `/speccen:code-review` to review an implementation against its blueprint, the project
conventions and security standards. Inside the speccen workflow, the post-06 Retrospective
(`sdd-retrospective`) does a similar review.

The problem: the current skill is a flat checklist. Its findings are not verified, it has no
severity anchors, and its Security section reports checklist gaps as vulnerabilities, which is the
first anti-pattern Cloudflare's skill names ([HANDOFF.md](../files/HANDOFF.md) → Goal; memory
note). The improvement is a review whose findings each name a broken reference and a concrete
consequence, are verified by a fresh agent, and are recorded in a validated structure. Reviewers
pick the domains for each review.

### Scope

**In scope (stage 1):**
- the engine described in the Request Summary;
- the Security, Plan conformance, Testing and Reliability domain packages;
- the 12 cleanup fixes;
- fixtures for those four domains;
- the schema and validators (stdlib Python, [H-4](#hypotheses));
- domain selection at setup (presets and pick);
- the profiles `quick`, `standard` and `deep`.

**Out of scope:**
- Stage 2: moving `sdd-retrospective` onto the engine, and the Delegation domain. Stage 1 only
  keeps the engine reusable for it ([01/5](#interview)).
- Stage 3: the other nine domains (Conventions, Code quality, Architecture, Performance, Contract
  compatibility, Dependency health, Observability, CI/CD & deployment, Documentation).
- Running project code during a review ([01/2](#interview)).
- Creating labels or issues on GitHub while building the skill. That is an external side effect.
  The skill tells its user to check and create labels, after confirmation, at review time.

**Unclear, each with the phase that settles it:** [O-1](#open-items) (Phase 02 facts),
[O-2](#open-items) (Phase 03 decisions), [O-3](#open-items) (Phase 04 acceptance).

### Key Concepts & Terminology

| Term | Meaning as used here |
|---|---|
| Domain | An area a review checks, for example Security or Testing. The reviewer selects domains at setup. |
| Domain package | `skills/code/code-review/references/domains/<domain>/`: `DOMAIN.md`, `CLASSES.md` and companion files |
| Gate | The test every finding must pass: it names the **reference it breaks**, **where in the code**, the **concrete consequence and who it hits**, and the **evidence** |
| Consider note | An observation that cannot show a concrete consequence. It is not a finding. |
| Check class | A named, stable kind of check inside a domain (`CLASSES.md`), which ledger units refer to |
| Coverage ledger | `coverage-ledger.json`: one unit for each changed unit × domain × check class. An excluded class is recorded together with the fact that excludes it. |
| Candidate | A possible finding that a domain reviewer returns, before verification |
| Verifier | A fresh agent that tries to disprove a candidate |
| Verdict | `confirmed`, `needs_validation` (no severity, only the exact missing fact) or `rejected` |
| Severity anchor | A severity level defined by the impact shown, with examples |
| Profile | `quick`, `standard` or `deep`. It sets breadth and redundancy, never the evidence bar. |
| Preset | A named set of domains offered at setup: Standard, Everything that applies, Security-focused, or Pick |
| Companion file | A domain reference file that recon loads only when the change touches its subject (Cloudflare's term for attack-class companions) |
| Record check | A re-check of each final record against the source by fresh agents (`standard` and `deep` profiles) |
| Fixture repository | A small repository with planted defects, used to measure how many defects a domain finds and how many false findings it reports |
| Run / re-run | One review in `.speccen/reviews/<id>/`. A re-run re-checks earlier findings and marks each one resolved, open or regressed. |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirms / refutes | Settles in |
|---|---|---|---|
| H-1 | The 12 cleanup findings in [HANDOFF.md](../files/HANDOFF.md) still hold at `a06c19f` | Phase 02 checks each against the code | Phase 02 |
| H-2 | Nothing in the repo invokes `code-review` (cleanup finding 8) | a repository-wide search for invocations | Phase 02 |
| H-3 | Skills must also work on hosts without subagents (Copilot CLI). Without subagents, the engine's phases run in sequence in the main session: isolation is lost, but verification still runs. | the project's host conventions (`ARCHITECTURE.md`, governing skill → Subagent Execution) | Phase 02 (fact), Phase 03 (fallback design) |
| H-4 | The validators follow the repo's stdlib-Python convention (for example `scripts/check_guardrails.py`) and have tests run the same way | the location of the existing scripts and how their tests are run | Phase 02 |
| H-5 | The audit rubrics (`skills/audit/audit-dimension-analysis/references/`) are the starting material for each domain package, but are not reused verbatim, because a rubric scores a codebase while a review checks a change ([01/8](#interview)) | what the rubrics contain and how they are worded | Phase 02 (fact), Phase 03 (decision) |
| H-6 | Cloudflare's `ATTACK-CLASSES.md` and companion files can be copied unchanged as the Security package. Only the engine-facing parts are replaced: its own phases, output schema and Node validators. | reading the pinned files against the engine design | Phase 02 (fact), Phase 03 (decision) |
| H-7 | Fixture quality is measured by an agent eval: an agent runs the skill on a fixture repository, and a stdlib script scores its `findings.json` against the list of planted defects. It is not a unit test, and its threshold is set per domain. | whether the repo has an eval convention; what a run costs | Phase 03 (design), Phase 04 (threshold) |
| H-8 | The output folder `.speccen/reviews/<id>/` fits the `.speccen/` layout and is outside the durable store's graph | the durable-store reference and `.speccen/index.md` | Phase 02 (fact), Phase 03 (decision) |

<a id="open-items"></a>
## Open Questions

| # | Open item | Settles in |
|---|---|---|
| O-1 | **Facts in the code.** H-1, H-2, H-3, H-4, H-6 and H-8. What `sdd-retrospective` shares with `code-review` (checklist, issues flow). How skills and their scripts are tested in this repo. Where plugin manifests, commands and docs (`README`, `ARCHITECTURE.md`) list `code-review`. | Phase 02 |
| O-2 | **Decisions.** [01/8](#interview) (H-5). The fixture harness (H-7). The shape of the `findings.json` schema and the ledger. Re-run semantics. The shared output path for issues and PR comments. The labels the issues flow needs. The fallback without subagents (H-3). Where the Security package's provenance and re-sync rule are recorded. | Phase 03 |
| O-3 | **Acceptance.** The fixture thresholds per domain, the acceptance scenarios for each engine phase, and the final "Done when". | Phase 04 |

None of these blocks Phase 02: the system and area are known (`skills/code/code-review/` in this
repository).

<a id="interview"></a>
## Interview

All answers were given under delegation (autonomous). Effective settings: `mode: autonomous`
(bundle config), `stops: proceed` (project config). Under `stops: proceed`, a material question
that the basis leaves open is answered with the proposed answer and recorded as
`MATERIAL — unconfirmed` for the review round.

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | Does this bundle cover stage 1 only (engine, the four domains Security, Plan conformance, Testing and Reliability, the 12 cleanup fixes), with stages 2 and 3 left to later bundles? | — | yes | delegate: yes — basis: the approach answer ([log.md](../log.md) 11:46: "the engine, four domains and the cleanup fixes"); `/speccen:start` arguments (11:50); [HANDOFF.md](../files/HANDOFF.md) → Proposed stages — [DD-1](../delegated-decisions.md#dd-1) (MATERIAL — unconfirmed) |
| 01/2 | Is the review static only: it reads the code and never runs project code, so a fact that only a runtime could settle becomes `needs_validation`? | — | yes | delegate: yes — basis: [HANDOFF.md](../files/HANDOFF.md) → Design agreed so far ("Static only: it never executes project code") — [DD-2](../delegated-decisions.md#dd-2) |
| 01/3 | Does the rigor (the gate, named check classes, severity anchors, verdicts, verification) apply to every selected domain, not only Security? | — | yes | delegate: yes — basis: Architect, 05:41 UTC: "... but for each domain we identify, not just security" — [DD-3](../delegated-decisions.md#dd-3) |
| 01/4 | Does the reviewer choose the domains at the start of each review, through presets or by picking them? | — | yes | delegate: yes — basis: Architect, 05:38 UTC: "eg. multiple domains for code review should/could be selected at start"; [HANDOFF.md](../files/HANDOFF.md) → Domain presets — [DD-4](../delegated-decisions.md#dd-4) |

**Round 2**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/5 | Should stage 1 build the engine so that `sdd-retrospective` can run on it later, and leave the move of the retrospective onto the engine out of this bundle? | 01/1 | yes | delegate: yes — basis: [HANDOFF.md](../files/HANDOFF.md) → Open decision 1 ("Recommended: yes") and Proposed stages 2; 01/1 — [DD-5](../delegated-decisions.md#dd-5) (MATERIAL — unconfirmed) |
| 01/6 | Should the Security package copy Cloudflare's files, pinned to commit `c1c8a8c` with MIT credit and a recorded manual re-sync rule, and not hand off to their skill when it is installed? | 01/1, 01/3 | copy, pinned | delegate: copy, pinned — basis: [HANDOFF.md](../files/HANDOFF.md) → Design ("Security copies Cloudflare's `ATTACK-CLASSES.md` and companion files with MIT credit"); 01/3 needs one gate and verdict model across every domain, which a hand-off to another skill does not give — [DD-6](../delegated-decisions.md#dd-6) (MATERIAL — unconfirmed) |
| 01/7 | Is the default profile `standard` for a branch or PR, and `quick` for uncommitted changes? | 01/1 | yes | delegate: yes — basis: [HANDOFF.md](../files/HANDOFF.md) → Open decision 4; the user can always pick another profile at setup — [DD-7](../delegated-decisions.md#dd-7) |
| 01/8 | Should the domain packages reuse the audit rubrics' "What to look for" lists as their single source, or be written as separate review packages? | 01/1, 01/3 | separate packages, seeded from the rubrics | hypothesis: separate packages that cite their rubric as seed material — settles in Phase 03 after Phase 02 reads the rubrics ([H-5](#hypotheses)) |
| 01/9 | Are the fixture repositories with planted defects for the four domains part of stage 1, with each domain's pass threshold set in Phase 04? | 01/1 | yes | delegate: yes — basis: [HANDOFF.md](../files/HANDOFF.md) → Quality check ("A domain isn't done until it does well enough on its fixtures") — [DD-8](../delegated-decisions.md#dd-8) (MATERIAL — unconfirmed) |

No question was answered "later".

<a id="outcome"></a>
## Outcome

This bundle is stage 1 of raising `code-review` to Cloudflare `security-audit` rigor:
- a static review engine with verified findings, a schema, a validator and re-runs;
- four domain packages built to one gate, which the reviewer selects at setup;
- fixtures for those four domains;
- the 12 cleanup fixes.

Phase 02 confirms the cleanup findings and the conventions (O-1). Phase 03 decides how the
rubrics, fixtures, schema and fallback are designed (O-2).
