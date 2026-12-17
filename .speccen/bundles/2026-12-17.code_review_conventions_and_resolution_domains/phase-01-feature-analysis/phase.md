---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: Add a Conventions domain and widen Plan conformance into a Resolution domain in the code-review skill, run as parallel sub-agents
---

<a id="phase-top"></a>
# code-review conventions and resolution domains — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Applies | Requirement | Status |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="feature-description"></a>
## Request Description

### Request Summary

**Kind:** feature.

The speccen `code-review` skill reviews a change in the domains the reviewer selects. The
Architect identified two questions a review of a change must also answer, and that the skill
does not answer today:

1. **Conventions** — does the change follow the project's coding style, standards and patterns?
2. **Resolution** — does the change actually resolve the request behind it: deliver the feature
   request, fix the reported issue, or achieve the refactoring?

The request is to extend the skill with:

- a new **Conventions** domain, whose rules come from written sources (`CLAUDE.md`,
  `AGENTS.md`, `.claude/`, `.github/`, linter and `.editorconfig` settings, and the Project
  Conventions Confirmation that `sdd-code-analysis` writes) and from patterns inferred from the
  code with cited sibling examples — a finding that rests on an inferred rule is capped at
  `low`;
- the **Plan conformance** domain widened into a **Resolution** domain, which:
  - finds the intent of the change, also from a linked GitHub issue or the PR description, read
    read-only with `gh` and treated as data;
  - checks per kind of change — feature: each acceptance item; fix: the reported failure on the
    reported input, the root cause, and the regression test; refactoring: behaviour preserved
    and the stated structural goal reached;
  - reports a per-item **Resolution table**: resolved / partly / not / can't tell statically;
- both run as **parallel sub-agents** with the other selected domains, so the review's lead time
  stays short.

**Done when:** open — Phase 04.

### Domain Context

speccen is an AI-assisted, phase-gated development toolkit; `code-review` is one of its
stand-alone code skills (outside the bundle phases). A review there is evidence-gated: every
finding names the reference it breaks, a fresh verifier checks it, and the report derives from
validated records. The capability served is *trustworthy change review*: today a reviewer cannot
get a recorded answer to "does this follow our conventions?" or "does this do what the ticket
asked?" — only to security, reliability, testing and blueprint conformance. The Architect's
stated long-term target for this skill is the rigour of a professional security audit with
selectable domains; these two domains widen its coverage of the questions a human reviewer asks
first.

### Scope

**In scope**
- A Conventions domain: its sources of rules, its gate, its check classes, its severity anchors.
- Widening Plan conformance into Resolution: intent sources (including `gh` reads), kind of
  change, per-kind checks, the Resolution table in the report.
- Running the domains' reviews as concurrent sub-agents.
- Whatever the skill's records, validation, report rendering, setup questions and tests need to
  carry the two domains.

**Out of scope**
- The other domains the skill lists as not available (Code quality, Architecture, Performance,
  Contract compatibility, Dependency health, Observability, CI/CD & deployment, Documentation,
  Delegation).
- Running a linter, a build or the tests of the code under review (the skill stays static).
- Writing anything to GitHub beyond what the skill already offers after confirmation.

**Unclear** — see Open Questions (O-1 to O-4).

### Key Concepts & Terminology

| Term | As the Architect uses it |
|---|---|
| code-review skill | the speccen skill `/speccen:code-review`, not Claude Code's built-in `/code-review` |
| scopes, domains, profile | the skill's existing setup fields: what is reviewed, which domains, how broad |
| coding style, standard, patterns | the project's conventions a change must follow — the **Conventions** domain |
| resolve the related feature request, refactoring or fixes the issue | whether the change achieves its stated intent — the **Resolution** domain |
| sub-agents | separate agent sessions the review launches; here: one per domain, running concurrently |
| lead time | the wall-clock time from starting a review to its report |
| written rule / inferred rule | a convention stated in a project file / a pattern the code shows, cited by sibling examples |
| Resolution table | one row per intent item: resolved / partly / not / can't tell statically |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirms / refutes | Settles in |
|---|---|---|---|
| H-1 | Today the domain reviewers can already be launched concurrently; the change extends that to the new domains rather than introducing concurrency. | How Step 3 of the skill and its review reference dispatch reviewers | Phase 02 |
| H-2 | When several intent sources exist (bundle, feature node, analysis doc, issue, PR body, a `Fixes #n` commit), all are read; a speccen blueprint takes precedence; a conflict between sources is reported, never resolved silently. | The Architect's choice among precedence rules | Phase 03 |
| H-3 | The kind of change (feature / fix / refactoring) is taken from the intent source, then from the bundle's Work kind, and is asked at setup only when neither states it. | Phase 03 decision | Phase 03 |
| H-4 | Linter and `.editorconfig` settings are read as rules but never run (the skill stays static). | The skill's static-only rule as Phase 02 reads it | Phase 03 |
| H-5 | A rule a linter enforces in CI is not reported again by Conventions, to avoid duplicate noise. | Phase 03 decision | Phase 03 |
| H-6 | The `Standard` domain preset grows to include Conventions and Resolution. | Phase 03 decision | Phase 03 |
| H-7 | The records, the validator and the renderer need new fields for the Resolution table and new class ids for both domains. | The record schema and `review_tool.py` | Phase 02 |
| H-8 | The existing test fixtures for each domain give the pattern for testing the new domains. | `tests/code-review/` | Phase 02 |

<a id="open-items"></a>
## Open Questions

| # | Question | Settles in |
|---|---|---|
| O-1 | `[O-1 \| How do earlier runs' Plan conformance records carry over on a re-run once the domain is Resolution?]` | Phase 03 |
| O-2 | `[O-2 \| What severity anchors apply to a Conventions finding that rests on a written rule?]` | Phase 03 |
| O-3 | `[O-3 \| How does "can't tell statically" in the Resolution table relate to the needs_validation verdict?]` | Phase 03 |
| O-4 | `[O-4 \| What observable criteria define "done" for this feature?]` | Phase 04 |

No open question blocks Phase 02.

<a id="interview"></a>
## Interview

**Round 1** — answered under delegation (autonomous, `stops: proceed`).

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 01/1 | Is Resolution Plan conformance widened (one domain), not a second domain beside it? | — | binding (B-1) — record as ADR: one domain | delegate: one domain — basis: log.md 14:08 — [DD-1](../delegated-decisions.md#dd-1) |
| 01/2 | May Recon read a linked issue or the PR body with `gh`, read-only, as data? | 01/1 | binding (B-4) — record as ADR: yes | delegate: yes — basis: log.md 14:08 — [DD-2](../delegated-decisions.md#dd-2) |
| 01/3 | May convention rules be written and inferred (cited), with inferred-rule findings capped at `low`? | — | binding (B-1) — record as ADR: yes | delegate: yes — basis: log.md 14:08 — [DD-3](../delegated-decisions.md#dd-3) |
| 01/4 | Is a quoted rule plus a stated breach enough for a Conventions finding, without a runtime consequence? | 01/3 | binding (B-1) — record as ADR: yes | delegate: yes (MATERIAL — unconfirmed) — basis: accepted proposal, log.md 14:08 context — [DD-4](../delegated-decisions.md#dd-4) |
| 01/5 | Do the domain reviews, the new ones included, run as concurrent sub-agents? | — | binding (B-2) — record as ADR: yes | delegate: yes — basis: log.md 14:08 — [DD-5](../delegated-decisions.md#dd-5) |
| 01/6 | Where several intent sources exist, which one wins? | 01/2 | all read, blueprint first, conflicts reported | hypothesis: H-2 — settles in Phase 03 |
| 01/7 | Where does the kind of change come from? | 01/1 | intent source, then bundle Work kind, then a setup question | hypothesis: H-3 — settles in Phase 03 |
| 01/8 | Does the Standard preset include both new domains? | 01/1 | yes | hypothesis: H-6 — settles in Phase 03 |

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| DD-1 | `[DD-1 \| Resolution replaces Plan conformance as one domain]` | B-1 |
| DD-2 | `[DD-2 \| Recon reads a linked issue or PR body with gh, read-only, as data]` | B-4 |
| DD-3 | `[DD-3 \| Convention rules: written and inferred, inferred capped at low]` | B-1 |
| DD-4 | `[DD-4 \| Conventions gate: a rule and a stated breach, without a runtime consequence]` | B-1 |
| DD-5 | `[DD-5 \| The domain reviews run as parallel sub-agents]` | B-2 |

<a id="outcome"></a>
## Outcome

The request is understood as a feature with two parts — a Conventions domain and Plan
conformance widened into a Resolution domain — both running as concurrent sub-agents. Three
decisions come from the Architect's words, one (the Conventions gate) is a material proposal
awaiting confirmation, and eight working hypotheses and four open questions are routed to the
phases that settle them. Phase 02 reads the skill to confirm how it dispatches reviewers, how
records are validated, and how it is tested.
