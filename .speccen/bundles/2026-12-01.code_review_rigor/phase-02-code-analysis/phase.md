---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: code-review is a 546-line single-file checklist skill; all 12 cleanup findings hold at a06c19f; nothing invokes it; Cloudflare's material is copyable but its validators are Node and its companions assume bounded local execution; the repo has no unit-test suite for scripts
---

<a id="phase-top"></a>
# code-review-rigor — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions applied

| Extension | Why | Where it applies | Outcome |
|---|---|---|---|
| — | — | — | No extensions for this phase |

Evidence base: `a06c19f` (worktree `feature/extend-code-review-skill`), plus Cloudflare
`security-audit-skill` cloned at `c1c8a8c1471069fb0e188eeaff69b8e8db6564a8` into the session
scratchpad (outside the repository; read only).

<a id="code-analysis"></a>
## Code Analysis

### Architecture Overview

- **Position.** `skills/code/code-review/SKILL.md` (546 lines, the only file in the folder) is
  one of two **code skills** under `skills/code/`, outside the phase chain. The plugin manifest
  loads it through `"./skills/code/"` (`.claude-plugin/plugin.json`). Users invoke it as
  `/speccen:code-review` (`README.md:72`: "Claude Code also has a built-in `/code-review`; this
  plugin's is `speccen:code-review`").
- **Dependents.** None. Outside this bundle, `code-review` is named only in `ARCHITECTURE.md`,
  `README.md` and its own `SKILL.md`. No skill, command or agent invokes it
  (H-2 confirmed, [K-9](./summary.md#delegate-gate-check)).
- **Dependencies.** The skill defers its question rules to
  `skills/sdd/sdd-governing-workflow/SKILL.md` → "Structured questions" (`SKILL.md:31-37`). It
  reads `.speccen/bundles/` and `.speccen/reviews/` when it proposes names (`SKILL.md:40-41`). It
  calls `gh` for issues (`SKILL.md:186-198`).
- **Output home.** `.speccen/reviews/<id>/`, one Markdown report per run, named
  `<name_snake_case>_review_<YYYYMMDD_HHMMSS>.md` (`SKILL.md:46-58`). `ARCHITECTURE.md` marks
  `reviews/` as **KEPT**, like `audits/` and `documentation/`. It is not part of the durable store
  graph, and the store `index.md` does not list it (H-8 confirmed). `code-documentation` upserts
  its own line in the store index; `code-review` does not.
- **Lifecycle.** Each invocation runs once: setup questions, a review, a report, and optional
  GitHub issues. There is no state file, no re-run logic and no structured output.

### Behavioural Analysis

The skill's flow, as `SKILL.md` describes it (an instruction flow, not code):

```
        ┌───────────────────────────────┐
        │ /speccen:code-review [name]   │
        └───────────────┬───────────────┘
                        ▼
        ┌───────────────────────────────┐
        │ AskUserQuestion: Name + Scope │  (SKILL.md:38-45)
        └───────────────┬───────────────┘
                        ▼
        ┌───────────────────────────────┐
        │ .speccen/reviews/*.<name>     │
        │ exists?                       │  (SKILL.md:46-51)
        └──────┬─────────────────┬──────┘
            yes│                 │no
               ▼                 ▼
      ┌────────────────┐ ┌──────────────────────┐
      │ reuse folder   │ │ create <today>.<name>│
      └───────┬────────┘ └──────────┬───────────┘
              └──────────┬──────────┘
                         ▼
        ┌───────────────────────────────┐
        │ ANALYSIS doc found?           │  (SKILL.md:59-63: <folder>/<name>_analysis.md,
        │                               │   then .speccen/bundles/, then a user path)
        └──────┬─────────────────┬──────┘
            yes│                 │no
               ▼                 ▼
   ┌──────────────────────┐ ┌────────────────────────┐
   │ blueprint = ANALYSIS │ │ conventions only       │
   └──────────┬───────────┘ └───────────┬────────────┘
              └───────────┬─────────────┘
                          ▼
        ┌───────────────────────────────┐
        │ one pass over the Review      │  (SKILL.md:289-327, six checklist groups)
        │ Checklist, in the main session│
        └───────────────┬───────────────┘
                        ▼
        ┌───────────────────────────────┐
        │ write <name>_review_<ts>.md   │  (SKILL.md:331-463)
        │ severity CRITICAL…INFO,       │
        │ Must/Should/Consider buckets, │
        │ assessment by the AI draft    │
        └───────────────┬───────────────┘
                        ▼
        ┌───────────────────────────────┐
        │ AskUserQuestion: create       │  (SKILL.md:98-103)
        │ GitHub issues?                │
        └──────┬─────────────────┬──────┘
             no│                 │yes
               ▼                 ▼
          ┌────────┐  ┌──────────────────────────┐
          │  end   │  │ repo, findings, label →  │
          └────────┘  │ confirm → gh auth status │  (SKILL.md:105-199)
                      └──────┬──────────────┬────┘
                   authed    │              │ not authed
                             ▼              ▼
              ┌──────────────────────┐ ┌──────────────────────┐
              │ gh issue create      │ │ print commands +     │
              │ --body "<...>"       │ │ <details> fallback   │
              │ --label bug|task,    │ └──────────────────────┘
              │   review-finding     │
              └──────────────────────┘
```

- **Inputs:** a name and scope (the user), an optional ANALYSIS document or bundle, the
  conventions in `.claude/` and `.github/`, and git.
- **Outputs:** one Markdown report; optional GitHub issues.
- **Side effects:** `gh issue create` on the user's repository after a confirmation
  (`SKILL.md:179-180`).
- **What it does not do:** no verification of findings, no structured record, no coverage
  statement, no domain selection, no re-run comparison, no subagents.

### Data Model

**Current report** (`SKILL.md:348-463`): Markdown with a header, a Summary (assessment and counts
per severity), Findings by severity (Title, Severity, File, Description, Evidence,
Recommendation, Reference), a Compliance Assessment of checkmarks, a Change Delta with a
"Modified by Humans" table, Recommendations (Must Fix / Should Fix / Consider) and an Approval
Status. Severity has 5 levels with no anchors. There is no schema and no machine-readable form.

**Cloudflare's model** (the target level), read at `c1c8a8c`:
- `findings.json`: an array of records. `report-schema.json` (14 955 bytes) is a `oneOf` of three
  verdict branches with `additionalProperties: false`:
  - `confirmed` uses `root_cause`, `intended_behavior`, `conditions`, `execution`, `remediation`,
    `severity` and `confidence`;
  - `needs_validation` uses `claimed_root_cause`, `trace`, `evidence`, `blockers` and
    `validation_plan`, with no severity;
  - `rejected` uses `claimed_root_cause`, `trace`, `evidence` and `reason`
    (`VALIDATION-AND-REPORTING.md:95-110`).

  Every record has a stable fingerprint, a title, a description and repository-relative paths.
- `coverage-ledger.json`: one unit per `surface × boundary × subsystem × attack_class`.
  - 19 required fields per unit (`validate-coverage-ledger.cjs:26-46`), among them
    `coverage_id`, `canonical_refs`, `prior_status`, `attempts`, `status`, `reviewed_paths`,
    `local_checks`, `result_fingerprints` and `unresolved`.
  - 8 unit statuses: `planned`, `not_applicable`, `out_of_scope`, `in_progress`, `covered`,
    `candidate`, `blocked`, `deferred`.
  - 11 prior statuses (`:48-80`).
- `run-metadata.json` holds `profile`, `scope_paths`, `budget`, `source_ref`, prior-run paths and
  `run_status`.
- **Severity anchors** (`SKILL.md:150-162`): critical, high, medium, low, informational. Each is
  defined by demonstrated impact. Overall severity never exceeds demonstrated impact.

**Typical cardinalities** for this repository's own reviews: a change touches 1–20 skill or script
files. Under the agreed ledger (units = changed unit × domain × check class), 4 domains × about 8
classes × 10 changed units gives several hundred potential units before exclusions. That is why
Cloudflare coarsens units in `quick` (`SKILL.md:111`).

### Coding Patterns & Style

Skills in this repository:
- **Frontmatter.** Every `SKILL.md` has `name` and `description` only (for example
  `skills/code/code-review/SKILL.md:1-4`).
- **Structured questions.** A skill uses the `AskUserQuestion` tool, names its constraints and
  the prose fallback, and puts a series of dependent decisions through `sdd-interview` → "Outside
  a bundle" (`skills/code/code-documentation/SKILL.md:32-41`;
  `skills/sdd/sdd-interview/SKILL.md` "Outside a bundle").
- **References on demand.** Procedures live in `references/` and are read at a named trigger.
  Each reference file starts with an `**Applies when:**` line and is linked from `SKILL.md`. For
  the governing skill, `scripts/check_guardrails.py` enforces this, and the "Rules resident,
  procedures on demand" design note gives the reason (`ARCHITECTURE.md`, Design notes).
- **Skill scripts.** Scripts sit in `<skill>/scripts/`:
  - `skills/sdd/sdd-implementation/scripts/test_register.py`;
  - `skills/audit/audit-scorecard-review/scripts/build_scorecard.py` and
    `compare_scorecards.py`.

  They are **standard library only** and use `argparse`. They exit 0 when there is no
  divergence, 1 when there is one, and 2 on a usage or input error (`test_register.py:1-23`). A
  skill names its scripts by repository path.
- **Windows.** A script that writes text must pass `encoding="utf-8"`. A script run without it
  fails on Windows (store lesson `2026-11-18.audit_scorer_needs_utf8_and_fix_changes_hash`).
- **Attribution.** Material taken from MIT projects is credited inline: `sdd-interview`
  frontmatter `metadata.inspired-by` / `-url` / `-license`, and Keep the Why credited in the
  governing skill and `ARCHITECTURE.md`.
- **Error handling in instructions.** Every side effect goes through a confirmation gate, a
  missing tool has a fallback, and an empty answer is never acted on.

**Test conventions:**
- **No unit-test suite.** The repository has 4 Python scripts outside `.speccen/`, and none of
  them is a test. There is no `tests/` folder, no `unittest` or `pytest` file and no test
  runner ([K-12](./summary.md#delegate-gate-check)).
- **CI.** CI runs only `python scripts/check_guardrails.py`, and only on pull requests that touch
  `skills/sdd/sdd-governing-workflow/**` or the guardrail files
  (`.github/workflows/guardrails.yml:3-9`).
- **How earlier bundles tested.** Phase 05 wrote a **bundle-local check script**
  (`<bundle>/files/phase-05-text-checks.py`, run as `python -I -B`). Its expected values come from
  the Test Plan, never from the new code, and a `MUTATE=<T-n>` move test proves that each check
  can fail (`.speccen/bundles/2026-11-18.rename_audit_skills/files/phase-05-text-checks.py:1-11`).
  The store lessons `text_checks_read_their_place` and `run_error_checks_on_planned_text` record
  how to do this well.
- **What this bundle adds.** It is the first bundle that **ships executable logic** (validators)
  that users run, so a durable test for that logic has no precedent here. Phase 03 decides where
  the tests live and how they run (P03-4).

<a id="conventions"></a>
## Project Conventions Confirmation

No `CLAUDE.md`, no `AGENTS.md` and no `.claude/` folder exist in the repository
([K-11](./summary.md#delegate-gate-check)). The `.github/` folder holds no `.md` instruction
file except `SECURITY.md`. The project's development rules live in `ARCHITECTURE.md` (Design
notes) and the governing skill. They are read here as conventions.

#### `.github/SECURITY.md`
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."  
**Architecture Boundaries:** N/A  
**Technology Constraints:** N/A  
**Naming Conventions:** calendar versions `YY.MDD.N`  
**Critical Workflows:** private vulnerability reporting through the Security tab  
**Hard Constraints:** in scope: "Instructions or commands that could cause an assistant to run unintended or destructive actions"; "Prompt-injection weaknesses in the skills and workflows"; "Vulnerabilities in the GitHub Actions workflows (for example, script injection or token misuse)". These bind this change: the review engine reads untrusted repository content and composes `gh` commands.

#### `.github/CODEOWNERS`
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** N/A  
**Architecture Boundaries:** `/.github/` and `/.claude-plugin/` are owned by `@speccen/team-leads` ("Workflows and release automation can change what runs with write access"; "Plugin manifests carry the published version and marketplace metadata")  
**Technology Constraints:** N/A · **Naming Conventions:** N/A · **Critical Workflows:** N/A  
**Hard Constraints:** a change to CI (for example a new test workflow) or to the manifests needs team-lead review.

#### `.github/workflows/guardrails.yml`, `.github/workflows/bump-version.yml`
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** N/A  
**Technology Constraints:** Python `3.x` on `ubuntu-latest`; standard library only  
**Critical Workflows:** the guardrail check runs on PRs that touch the governing skill; the version bump runs in CI after a merge (`[chore] bump version … [skip ci]`). Never bump the version by hand.  
**Hard Constraints:** N/A

#### `ARCHITECTURE.md` (design notes and the code-skills section)
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "The AI never self-initiates a phase transition, never modifies code before the implementation phase, and never refers to itself as the author of any artifact." "Rules resident, procedures on demand … A rule (never / only / always) stays in `SKILL.md`, so a missed reference read can only leave a procedure missing, never loosen a guardrail."  
**Architecture Boundaries:** code skills are "outside the phase chain and independent of each other"; their output has "a fixed home under `.speccen/` that speccen derives … never a folder the user names"; "`code-review` stays Markdown only" (stated at `a06c19f`)  
**Technology Constraints:** standard-library Python for scripts  
**Naming Conventions:** `.speccen` ids `<prefix>.<name_snake_case>`; skills grouped `skills/sdd|audit|code/`  
**Critical Workflows:** naming the `AskUserQuestion` tool explicitly ("a skill steers only with words")  
**Hard Constraints:** the reviewer or author is never the AI (`code-review` `SKILL.md:352`, retrospective Step 4)

#### `README.md` (install and code-skills sections)
**Read:** ✓  
**Technology Constraints:** a local install copies skill folders **flat** into `.claude/skills/` (`README.md:117-124`). A skill's own `references/` and `scripts/` therefore travel with it; paths into another skill's folder only work in the plugin layout.  
**Naming Conventions:** `/speccen:<skill>` for invocation (`README.md:72`)  
**Hard Constraints:** the README restates parts of the skills. Change both together (store lesson `2026-11-05.readme_restates_config_template`).

### Performance Characteristics

The cost of a review is **agent invocations and context**, not CPU:
- **Today:** one main-session pass. Cost grows linearly with the size of the diff, which the
  session reads once.
- **Target:** the cost is the ledger units (reviewer assignments) plus 1–2 verifier calls per
  candidate (`profile`), plus critics. Cloudflare bounds this with an optional **budget** in agent
  invocations and coarsens the units in `quick` (`SKILL.md:107-134`). Without coarsening, the
  product units × domains × classes grows fast (see Data Model). This is O(changed units × selected
  domains × classes) reviewer work before exclusions.
- **Validators:** they run linearly over `findings.json` and the ledger. Cloudflare caps the input
  at 5 MiB and 1,000 findings (`VALIDATION-AND-REPORTING.md:117`).

### Relationship to Similar Components

| Component | Relation | Evidence |
|---|---|---|
| `sdd-retrospective` | Near-duplicate checklist and issues flow. It adds test adequacy and delegation checks and already runs the review as a subagent. It has the same `gh issue create … --body "…" --label "bug,review-finding"` bug. | `skills/sdd/sdd-retrospective/SKILL.md:79-163`, `:265-279` |
| `code-documentation` | The sibling code skill. It uses the newer pattern: `AskUserQuestion` for closed choices plus `sdd-interview` "Outside a bundle" for open decisions, and upserts its line in `.speccen/index.md`. | `skills/code/code-documentation/SKILL.md:32-41`, `:279-283` |
| Audit rubrics | One file per dimension (`references/<dimension>.md`, 39–119 lines). Each has a "What to look for" evidence checklist, levels 0–4 and quick-win recommendations. They score **a codebase**; they have no gate, no consequence test and no verdicts. Useful as seed material (H-5 confirmed). | `skills/audit/audit-dimension-analysis/references/reliability.md`, `testing.md`, `security.md` |
| Cloudflare `security-audit` | The target level. `SKILL.md` (22 KB), `RECONNAISSANCE.md`, `HUNTING.md`, `VALIDATION-AND-REPORTING.md`, `ATTACK-CLASSES.md`, 10 companion files, the schema and 2 Node validators with their tests (4 `.cjs` files, about 120 KB). MIT, "Copyright (c) 2025-2026 Cloudflare, Inc." | clone at `c1c8a8c` |
| `speccen-worker` agent | The plugin's only subagent. Its description limits it to "a decision-free unit of a speccen phase … Use only when a speccen skill launches it with a work order". It does not list review-domain reviewers or verifiers for a code skill. | `agents/speccen-worker.md:1-5` |

**What copying Cloudflare's material involves (H-6):**
- **The class material can be copied as-is.** `ATTACK-CLASSES.md` and the 10 companion files
  are content: a "When to use this file" section, a "Core discipline" block, attack classes, and
  "Validation rules". This content fits the static engine.
- **Their wording assumes Cloudflare's runtime.**
  - 12 of the 15 Cloudflare `.md` files cite **bounded local tests or fixtures** as the way to
    reach `confirmed`.
  - The companions tag each class block with `subagent_type: general`.
  - They refer to "Phase 1".

  The static engine ([DD-2](../delegated-decisions.md#dd-2)) cannot run local tests. Copied
  unchanged, these files need an engine-side rule that maps "bounded local validation" to
  `needs_validation` with a validation plan.
- **The runtime files cannot be copied.**
  - `SKILL.md`, `HUNTING.md`, `VALIDATION-AND-REPORTING.md` and `RECONNAISSANCE.md` carry the
    sandbox, write-isolation and hunter-promotion procedure. The engine has no use for it.
  - The validators are **Node** (`.cjs`). The repository's script convention is stdlib Python,
    so the validators are rewritten, not copied.

### Template Structure

Not applicable. No document template is involved. The report template is inline
(`SKILL.md:348-463`).

### Known Issues & Code Commentary

`code-review` has no TODO, FIXME or HACK comments. The 12 cleanup findings from
[HANDOFF.md](../files/HANDOFF.md) were checked at `a06c19f`. All hold (H-1 confirmed):

| # | Finding | Evidence (verbatim) | Holds |
|---|---|---|---|
| C-1 | Labels `task` and `review-finding` don't exist in the repo | `SKILL.md:126` "`task`", `:128` "Always add the label `review-finding` automatically", `:197` `--label "bug,review-finding{{,USER_LABEL}}"`; `gh label list` (speccen/speccen-ai-toolkit) shows 10 labels (GitHub's defaults plus `accessibility`) and neither name; same flow in `sdd-retrospective/SKILL.md:276` | yes |
| C-2 | "GitHub Issue Type Bug/Task" are labels | `SKILL.md:116-117` "will be created as Bug issues" / "Task issues"; `:123-126` table header "GitHub Issue Type"; the command sets only `--label` | yes |
| C-3 | Inline `--body` breaks on backticks, `$`, quotes | `SKILL.md:196` `--body "<issue body>" \`; retrospective `:276` `--body "..."` | yes |
| C-4 | Example shows built-in `/code-review` | `SKILL.md:275` `/code-review` | yes |
| C-5 | "prompts for folder" vs "never ask" | `SKILL.md:264-266` "The skill will prompt you for: … 2. Folder for storing the Review Report" vs `:46` "never ask for it" | yes |
| C-6 | Bucket eligibility vs severity rule | `SKILL.md:96` "Only **Must Fix (Blocking)** and **Should Fix (Non-blocking)** items are eligible" vs `:236` "Do not generate issue content for MEDIUM, LOW, or INFO findings" | yes |
| C-7 | State, not authorship, vs authorship checks; no way to find the implementation commit | `:25` "reviews the current codebase state, not authorship" vs `:326` "Were changes made by humans after AI implementation?", `:430` "### Modified by Humans Post-Implementation"; `:426` "**Implementation Commit:** [SHA]" with no rule to find it | yes |
| C-8 | Stale workflow references | `:8` "integrated with Analysis-Gated Workflow"; `:282` "When invoked from Phase 06 of the workflow"; `:494` "Can be invoked automatically at Phase 06"; Phase 06 is `sdd-close-out` (governing skill, Phase-to-Skill Map) | yes |
| C-9 | Stale ANALYSIS model | `:59` "first `{{FOLDER_NAME}}/{{FEATURE_NAME_SNAKE}}_analysis.md`" (inside the reviews folder); bundle reading is "then the matching speccen bundle" with no files named | yes |
| C-10 | `review-config.json` documented, never loaded | `:512` "Create `.claude/review-config.json`"; no step reads it; `:523-524` uppercase `*_ANALYSIS.md`; the only mention outside bundles ([K-10](./summary.md#delegate-gate-check)) | yes |
| C-11 | Convention sources skip `CLAUDE.md`, `AGENTS.md` | `:69` "Read project conventions (.claude/, .github/)"; `:249` "Project conventions — .claude/ and .github/ folders" | yes |
| C-12 | Duplicates `sdd-retrospective` | see Relationship table | yes |

Additional observations, not in the handoff list:
- **O-a.** The report template names an "Overall Assessment" that the AI fills
  (`SKILL.md:360`, `:456`). "What This Skill Does NOT Do" says "Does not auto-approve"
  (`:483`). Under the agreed design the Architect sets the assessment ([HANDOFF.md](../files/HANDOFF.md)
  → Phase 6).
- **O-b.** The issue body (`SKILL.md:140-162`) embeds finding text taken from the reviewed code.
  This text is **untrusted** and goes into a command line. That is the in-scope risk class
  "Instructions or commands that could cause an assistant to run unintended … actions"
  (`.github/SECURITY.md`). `--body-file` (C-3) also removes the injection path.

<a id="outcome"></a>
## Executive Summary

**Dominant finding:** `code-review` is a one-pass checklist with no structure for rigor. It has no
domains, no gate, no verdicts, no structured record, no coverage statement and no re-runs. Its
issue flow has four defects (C-1 – C-3, C-6), and its text is stale against the current workflow
(C-4, C-5, C-7 – C-11). All 12 cleanup findings hold, and nothing depends on the skill. The
rebuild therefore has no compatibility constraint other than the output home
`.speccen/reviews/<id>/` and the invocation `/speccen:code-review`.

**Key insight for Phase 03:**
- Cloudflare's **class material** can be copied, but needs an engine rule for its "bounded local
  test" wording.
- Its **runtime machinery** (sandbox, Node validators) cannot be copied. The validators are
  rewritten in stdlib Python.
- The repository has **no test suite** for shipped scripts, so the validators' tests and the
  fixture harness need a decided home and runner.

<a id="open-items"></a>
## Open Items

Carried to Phase 03 (decisions). None blocks Phase 03:

| # | Open item | Source |
|---|---|---|
| P03-1 | How to copy the Security package: verbatim files plus an engine-side adapter rule ("bounded local validation" → `needs_validation`; `subagent_type` tags read as reviewer roles), or edited copies | H-6, Relationship table |
| P03-2 | The `findings.json` schema and ledger: adapt Cloudflare's three verdict branches for a static, multi-domain review (`execution` → static evidence; `attack_class` → `domain` + `check_class`) | Data Model |
| P03-3 | The validators: a stdlib Python rewrite, which subset of Cloudflare's checks, UTF-8 handling | Data Model, UTF-8 lesson |
| P03-4 | Where the validator tests and the fixture repositories live (not inside the skill folder, which ships flat to users) and how they run (a CI job needs team-lead review per CODEOWNERS) | Test conventions, `README.md:117-124` |
| P03-5 | Which agent runs domain reviewers and verifiers: `speccen-worker` with an extended description, or the host's general agent, and the fallback without subagents (H-3: "every skill works without it", governing skill `SKILL.md:550`) | Relationship table |
| P03-6 | Domain packages built from the rubrics as seed (01/8, H-5 confirmed) | Relationship table |
| P03-7 | The fixture harness: an agent eval scored by a stdlib script (H-7) | Test conventions |
| P03-8 | Issues and PR output from `findings.json`, `--body-file`, label check and create after confirmation, the Architect sets the assessment (C-1 – C-3, C-6, O-a, O-b) | Known issues |
| P03-9 | What replaces `.claude/review-config.json` (C-10): nothing, or project extensions | Known issues |
| P03-10 | The run layout under `.speccen/reviews/<id>/` (one folder per run, so the ledger and findings of re-runs sit side by side) and the docs to update (`README.md:60-72`, `:647`; the `ARCHITECTURE.md` code-skills section) | Architecture Overview |
