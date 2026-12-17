---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: code-review is a pluggable domain engine; new domains slot in, but concurrency is unstated and the record schema has no place for a Resolution table
---

<a id="phase-top"></a>
# code-review conventions and resolution domains — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Applies | Requirement | Status |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="code-analysis"></a>
## Code Analysis

Scope read: `skills/code/code-review/` (SKILL.md, 4 procedure references, 4 domain packages,
`scripts/review_tool.py`), `tests/code-review/` (3 test modules, `fixture_tool.py`, `helpers.py`,
4 fixtures), `.github/workflows/code-review.yml`, `agents/speccen-worker.md`, the README and
ARCHITECTURE rows that restate the skill, and the durable store entries for
`2026-12-01.code_review_rigor` (feature node, specification, two lessons). Baseline:
`python3 -I -m unittest discover -s tests/code-review` → `Ran 40 tests … OK`.

### Architecture Overview

- **Position.** `code-review` is a stand-alone code skill (no bundle, no phases), invoked as
  `/speccen:code-review [name] [scope] [domains] [profile]` (`SKILL.md:13`). It writes only
  `.speccen/reviews/<id>/run-<UTC>/`.
- **Structure — an engine plus pluggable domain packages.**
  - `SKILL.md` — 10 rules, 7 steps (Setup → Recon → Domain review → Verification → Records →
    Record check → Report).
  - `references/RECON.md`, `REVIEW-AND-VERIFY.md`, `RECORDS.md`, `OUTPUT.md` — procedure.
  - `references/domains/<domain>/DOMAIN.md` + `CLASSES.md` — one package per domain
    (security, plan-conformance, testing, reliability). Plan conformance has a third file,
    `BLUEPRINTS.md` (where intent is found); Security has 11 verbatim Cloudflare companion files
    plus licence and provenance.
  - `scripts/review_tool.py` (stdlib only) — `validate`, `render`, `issues`.
- **Domain discovery is by folder.** `review_tool.py:22` `DOMAINS_DIR = …/references/domains`;
  `domain_classes()` (`:76`) reads class ids from `<domain>/CLASSES.md` with the regex
  `^\|\s*`?([a-z0-9-]+\.[a-z0-9-]+)`?\s*\|`. A domain is valid in `run.json` →
  `domains_selected` iff that file exists (V-3). **Adding a domain needs no code change in the
  validator** — only a package folder.
- **Dependencies / dependents.**
  - Runs units on the plugin agent `speccen-worker` (`agents/speccen-worker.md:3,27-30` names
    the four code-review units).
  - Restated by `README.md:72` (code-skills row lists the four domains by name) and
    `ARCHITECTURE.md:324-329`.
  - CI: `.github/workflows/code-review.yml` runs `python -I -m unittest discover -s
    tests/code-review` on PRs touching the skill or its tests.
  - `sdd-retrospective` reuses only the issue-command conventions (feature node R-14).
- **Lifecycle.** One run = one folder; the main session is the only writer of the three JSON
  files; subagents return JSON only (`REVIEW-AND-VERIFY.md:5-9`).

### Behavioural Analysis

Primary flow of one run (`SKILL.md` Steps 1–7, `REVIEW-AND-VERIFY.md`):

```
          ┌─────────────────────────────────────┐
          │ /speccen:code-review name scope     │
          │              domains profile        │
          └──────────────────┬──────────────────┘
                             ▼
              ┌───────────────────────────────┐
              │ Step 1 Setup: ask open fields │
              │ (one AskUserQuestion call)    │
              │ write run.json in_progress    │
              └──────────────┬────────────────┘
                             ▼
              ┌───────────────────────────────┐
              │ Step 2 Recon: base..head,     │
              │ changed units, blueprint,     │
              │ companions, prior run, ledger │
              └──────────────┬────────────────┘
                             ▼
                 ┌──────────────────────┐
                 │ host can launch      │
                 │ speccen-worker?      │
                 └────┬────────────┬────┘
                   yes│            │no
                      ▼            ▼
   ┌──────────────────────────┐  ┌──────────────────────────────┐
   │ Step 3 one reviewer per  │  │ inline: one domain at a time │
   │ domain (2 in deep), then │  │ notes to file; isolation:none│
   │ coverage critic; gaps →  │  └──────────────┬───────────────┘
   │ reviewer once            │                 │
   └────────────┬─────────────┘                 │
                └───────────────┬───────────────┘
                                ▼
              ┌───────────────────────────────┐
              │ Step 4 one fresh verifier per │
              │ candidate → confirmed /       │
              │ needs_validation / rejected / │
              │ consider (gate fail→consider) │
              └──────────────┬────────────────┘
                             ▼
              ┌───────────────────────────────┐
              │ Step 5 write findings.json,   │
              │ ledger, run.json; validate    │◄──────┐
              └──────────────┬────────────────┘       │
                             ▼                        │
                    ┌──────────────────┐   breaches   │
                    │ validate exit 0? ├──────────────┘
                    └────────┬─────────┘  (fix records)
                          yes│
                             ▼
                    ┌──────────────────┐
                    │ profile quick?   │
                    └───┬──────────┬───┘
                     yes│          │no
                        │          ▼
                        │  ┌───────────────────────────┐
                        │  │ Step 6 record check, one  │
                        │  │ fresh agent per confirmed │
                        │  │ / needs_validation record;│
                        │  │ validate again            │
                        │  └────────────┬──────────────┘
                        └───────┬───────┘
                                ▼
              ┌───────────────────────────────┐
              │ Step 7 render review.md; ask  │
              │ the assessment; offer issues  │
              │ (confirmed only) / PR comment │
              └───────────────────────────────┘
```

Observations that bear on the request:

- **B-1 — concurrency is not stated.** Step 3 says "One reviewer per selected domain"
  (`REVIEW-AND-VERIFY.md:17`), Step 4 "One fresh verifier per candidate" (`:54`), Step 6 "One
  fresh agent per … record" (`:85`). Nothing in the skill says these units are launched at the
  same time. The governing skill's unit table (`subagent-execution.md:11-21`) has a **Parallel**
  column, but it lists no code-review units. **H-1 is refuted:** the review may run its
  reviewers sequentially today; the change must state concurrency, not just extend it.
- **B-2 — intent comes only from a blueprint.** Recon §3 follows `BLUEPRINTS.md`: a speccen
  bundle, a feature node, a `*_analysis.md`, or a path the person names (`BLUEPRINTS.md:9-37`).
  No blueprint → every Plan conformance unit `not_applicable`, reason "no blueprint"
  (`:39-43`). An issue or PR body is usable only when saved to a file and named.
- **B-3 — `gh` is already a Recon tool.** For `scope.kind: pr`, Recon runs `gh pr view <n>
  --json baseRefOid,headRefOid` (`RECON.md:14`). Reading `body` / a linked issue is a new
  *use* of an existing read-only call, not a new mechanism (bears on DD-2's B-4 evidence).
- **B-4 — conventions already reach every reviewer.** Rule 10 (`SKILL.md:47-48`) and the
  domain work order line `conventions: <CLAUDE.md, AGENTS.md, .claude/, .github/ files that
  exist>` (`REVIEW-AND-VERIFY.md:25`). They are used only "where its gate names a rule"; no
  domain's gate names a style rule, so no convention breach can become a finding.
- **B-5 — the general gate blocks consequence-free findings.** Rule 3: "Without a concrete
  consequence it is a `consider` note, never a finding" (`SKILL.md:28-29`); RECORDS V-25 makes
  `consequence {who, what, condition}` mandatory for `confirmed` and `needs_validation`. A
  Conventions finding (DD-4) must either fill `consequence` with the maintainability /
  consistency cost, or the rule and V-25 must change.
- **B-6 — no kind-of-change concept.** Nothing in Recon or Plan conformance distinguishes
  feature / fix / refactoring; Plan conformance's six classes are requirement- and plan-shaped
  (`plan-conformance/CLASSES.md`).
- **B-7 — re-runs key on fingerprints that embed the class id.** Fingerprint
  `<check_class>:<path>:<slug>` (`RECORDS.md`), and V-30 requires every prior confirmed /
  needs_validation fingerprint to be carried or resolved. Renaming `plan-conformance.*` class
  ids would make every earlier Plan conformance record unmatched on the first re-run after the
  change (bears on O-1).

### Data Model

| Artifact | Shape | Notes for this change |
|---|---|---|
| `run.json` | `run_id`, `review_id`, `name`, `scope{kind,base,head,paths}`, `profile`, `domains_selected[]`, `domains_unavailable[]`, `isolation`, `prior_run`, `blueprint{kind,path}\|null`, `companions{domain:[…]}`, `run_status`, `incomplete_reason`, `assessment`, `assessed_by` | `blueprint.kind` ∈ bundle/feature/analysis/path — no issue/PR kind; validator does **not** reject unknown `run.json` keys or check `blueprint.kind` |
| `coverage-ledger.json` | `units[]`: `unit_id`, `changed_unit{path,symbol}`, `domain`, `check_class`, `status`, `reason`, `reviewed_paths`, `fingerprints`, `reviewer` | units = changed unit × domain × class (`quick`: file × domain × `*`) |
| `findings.json` | `records[]` (13 common + 8 optional fields), `resolved[]` | **unknown record fields are a V-20 breach** (`review_tool.py:183-185`); unknown top-level keys are not checked |
| `review.md` | derived by `render` | sections: header, Coverage, Findings by verdict, Resolved since prior run — no place for a per-intent-item table |

Cardinalities (from the fixtures and the rigor feature): 4 domains; ≥6 class ids per domain
(Security 50+, the others 6); fixtures plant 3 defects + 2 decoys per domain; a standard run on
a small branch yields tens of ledger units.

**H-7 confirmed:** the Resolution table has no home in the schema — not a record (records need
a fingerprint, verdict and location; resolution items need intent-item ids and a
resolved/partly/not/unknown status), and `render` has no section for it.

<a id="conventions"></a>
## Project Conventions Confirmation

#### `.claude/` — not present
**Read:** n/a — the repository has no `.claude/` folder, no `CLAUDE.md` and no `AGENTS.md`.

#### `.github/SECURITY.md`
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."  
**Architecture Boundaries:** N/A  
**Technology Constraints:** calendar versions `YY.MDD.N`; fixes to the latest release only.  
**Naming Conventions:** N/A  
**Critical Workflows:** private vulnerability reporting via the Security tab.  
**Hard Constraints:** In-scope issues explicitly include "Instructions or commands that could cause an assistant to run unintended or destructive actions" and "Prompt-injection weaknesses in the skills and workflows" — **binds this change**: fetched issue/PR text is attacker-controllable and must be treated as data (Rule 2, `SKILL.md:23-25`).

#### `.github/CODEOWNERS` (not .md; read for boundaries)
**Read:** ✓ — `*` and `/.github/` owned by `@speccen/team-leads`; a workflow change needs their review.

#### `.github/workflows/code-review.yml`
**Read:** ✓ — runs `python -I -m unittest discover -s tests/code-review` on PRs touching `skills/code/code-review/**` or `tests/code-review/**`. New tests placed in that folder run in CI with no workflow change.

#### Conventions observed in the code (no file states them)
- **Standard library only** for every script and test (`review_tool.py:2`, `fixture_tool.py:2`, test module docstrings).
- **Simplified, rule-numbered prose** in skill files; every reference file starts with an `**Applies when:**` line; tables over lists for sets.
- **Domain package contract** (feature node R-7, test T-12): `DOMAIN.md` with exactly the six `##` sections *When it applies, Gate, Severity anchors, Needs validation, Smallest fix, Anti-patterns*; `CLASSES.md` with ≥6 unique `<domain>.<slug>` ids.
- **Fixture bar** (R-12): each domain has a fixture under `tests/code-review/fixtures/<domain>/<name>/` with `base/`, `head/`, optional `blueprint/`, and `expected.json` (3 planted, 2 decoys, threshold found ≥2, false confirmed 0); lesson `2026-12-01.eval_fixture_holds_only_planted_defects` — the fixture must hold only planted defects.
- **Restated sites change together** (lesson `2026-11-05.readme_restates_config_template`): README row, ARCHITECTURE section, worker description.

### Coding Patterns & Style

- **Pattern:** engine + plug-in packages (strategy by folder); orchestrator/worker with JSON
  work orders; validate-then-render (single source of truth in JSON, derived Markdown).
- **Naming:** domain ids kebab-case (`plan-conformance`); class ids `<domain>.<kebab-slug>`;
  validator rules `V-<n>` grouped by file (1–6 run, 10–15 ledger, 20–27 findings, 30–31
  re-runs); fingerprints `<check_class>:<path>:<slug>`.
- **Error handling:** `validate` collects breaches as lines `V-<n> <file>: <msg>`, exit 0/1/2;
  `InputError` for unreadable input → exit 2.
- **Test conventions:**
  - Framework: `unittest`, stdlib only, run with `python -I -m unittest discover -s tests/code-review`.
  - Layout: `test_review_tool.py` (validator/render/issues, builds run folders from
    `helpers.py` factories), `test_skill_text.py` (text checks on skill files by section regex),
    `test_fixture_tool.py` (synthetic fixtures in temp dirs).
  - Every test carries a comment marker `<bundle id>/T-<n>` (e.g. `# 2026-12-01.code_review_rigor/T-12`).
  - Agent evals (T-19…T-22) are `proof-1` tests of type `eval`, run by preparing the fixture
    (`fixture_tool.py prepare`), running a review on it, then `fixture_tool.py score`; they are
    not part of the unittest run.
  - **H-8 confirmed:** new domains follow the same three layers — package text test (T-12 loop
    over `DOMAIN_NAMES`, `test_skill_text.py:113`), validator factories in `helpers.py`, and a
    fixture + eval.

### Performance Characteristics

- The validator is O(units + records) with dictionary lookups; `render` sorts records — trivial
  sizes.
- **Lead time is dominated by agent units**, not scripts. Units per `standard` run ≈ D reviewers
  + 1 critic + C verifiers + K record checkers (D domains, C candidates, K confirmed /
  needs_validation). Sequential: wall time ≈ Σ of all units. Concurrent per step: ≈ max(reviewer)
  + critic + max(verifier) + max(record check) — four "rounds" regardless of D, C, K.
- Adding two domains raises D from 4 to 6; sequentially that is +50 % reviewer time, concurrently
  ≈ 0 extra wall time (bounded by the slowest reviewer). Resolution's per-kind work could fan out
  further (one unit per intent item) if one reviewer becomes the slowest.
- The step barriers are real: the critic needs all reviewers' ledger statuses; verifiers need
  merged-by-fingerprint candidates; the record check needs a validated `findings.json`.

### Relationship to Similar Components

| Component | Relation |
|---|---|
| `sdd-retrospective` | Reviews implemented code against "project conventions" with a Reference row "[ADR, convention rule, or plan section violated]" (`sdd-retrospective/SKILL.md:93-95,199`). Closest precedent for a Conventions gate that cites a rule, without a runtime consequence. |
| `sdd-code-analysis` | Writes `## Project Conventions Confirmation` (anchor `conventions`) per bundle — a ready written-rule source for a Conventions reviewer when a bundle exists. |
| Plan conformance package | The Resolution domain's starting point: gate (reference → behaviour on a stated input), `BLUEPRINTS.md` source order, six classes. |
| Testing package | Fix-kind Resolution needs "a regression test pins it" — overlaps Testing's `required behaviour → surviving mutant` gate; boundary needed. |
| Claude Code built-in `/code-review` | Different command; checks "broken CLAUDE.md rules" — comparable surface for Conventions, but not evidence-gated. |

### Template Structure

Not applicable — no document templates are processed.

### Known Issues & Code Commentary

No `TODO`, `FIXME` or `HACK` comments in `skills/code/code-review/` or `tests/code-review/`; the only match is a checklist question in the Security companion (`references/domains/security/ATTACK-CLASSES.md:114`, "Are there any TODO/FIXME/HACK/XXX comments that reference security?"), which is review guidance, not commentary.
Recorded store items: lesson `2026-12-01.class_row_mutant_does_not_isolate_a_class` — "An agent
reviewer that understands a defect reports it through any class that fits"; class-row mutants
survived for Security and Plan conformance and the Architect waived T-19/T-20 mutant checks.
This applies equally to Conventions and Resolution class lists.

<a id="outcome"></a>
## Executive Summary

- **Dominant finding:** `code-review` is already a pluggable domain engine — a new domain is a
  folder with `DOMAIN.md` + `CLASSES.md` and the validator accepts it without code change. The
  Conventions domain slots in on that path.
- **Three real gaps the change must close:**
  1. **Concurrency is unstated** (B-1): the reviewers, verifiers and record checkers are never
     said to run at the same time; the lead-time goal needs explicit "launch together" rules
     and step barriers.
  2. **No home for the Resolution table** (H-7): records reject unknown fields, `render` has no
     section, and `run.json` → `blueprint` has no issue/PR source kind.
  3. **The general gate blocks consequence-free findings** (B-5): DD-4's Conventions gate needs
     either a domain-level consequence form or a change to Rule 3 / V-25.
- **Key insight:** widening Plan conformance into Resolution is cheaper as a *widening of the
  package* than as a rename — the class ids embed the domain id and anchor re-run fingerprints
  (B-7). Whether the id changes is a Phase 03 decision (O-1).

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-1 | `[O-1 \| Rename the plan-conformance domain id (breaks re-run fingerprints, B-7) or keep the id and rename only the title?]` | Phase 03 |
| O-2 | `[O-2 \| Severity anchors for written-rule Conventions findings]` | Phase 03 |
| O-3 | `[O-3 \| "Can't tell statically" vs needs_validation]` | Phase 03 |
| O-4 | `[O-4 \| Observable done criteria]` | Phase 04 |
| O-5 | `[O-5 \| Where the Resolution table lives: a new resolution.json, a top-level findings.json key, or run.json]` | Phase 03 |
| O-6 | `[O-6 \| Conventions consequence: fill consequence{who,what,condition} with the maintainability cost, or relax Rule 3 / V-25 for one domain?]` | Phase 03 |
| O-7 | `[O-7 \| Concurrency rules: which steps launch units together, the barriers between steps, and the inline (isolation none) fallback]` | Phase 03 |
| O-8 | `[O-8 \| Boundary between Resolution's fix "regression test" check and the Testing domain]` | Phase 03 |
| H-2…H-6 | working hypotheses from Phase 01 | Phase 03 |

No open item blocks Phase 03.

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

No new delegated decisions in this phase. DD-1 … DD-5 from Phase 01 still carry to Phase 03
([Phase 01 list](../phase-01-feature-analysis/phase.md#binding-decisions)). Note for DD-2: B-3
above shows `gh` is already used by Recon; its B-4 evidence narrows to "a new use (reading
issue/PR text into the review) of an existing read-only call".
