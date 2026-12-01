# Handoff: raise speccen `code-review` to Cloudflare security-audit rigor, across all domains

Session `fe944116-e3e0-48a6-bf95-0c879631a28d`, 2026-12-01. Repo: `speccen/speccen-ai-toolkit`.
State at handoff: `main` at `a06c19f`, clean. **Nothing in the repo has been changed yet.** Only design discussion has happened.

## How to resume

**Option A: fresh session with this file (works on any plan, light on context).**
Open Claude Code in the repo and say:
> Read `<path>/HANDOFF.md` and continue from "Next step".

**Option B: resume the exact session (full transcript, about 1.2 MB).**
1. Find the project folder Claude Code uses on the new machine: it is the repo's absolute path with every
   `/` and `.` replaced by `-`, under `~/.claude/projects/`. For example `/Users/peter/Projects/speccen/speccen-ai-toolkit`
   → `~/.claude/projects/-Users-peter-Projects-speccen-speccen-ai-toolkit/`. If you're not sure, start
   `claude` once in the repo and exit; the folder will then exist.
2. Copy `fe944116-e3e0-48a6-bf95-0c879631a28d.jsonl` into that folder.
3. From the repo root: `claude --resume fe944116-e3e0-48a6-bf95-0c879631a28d`.
   A smaller context window may compact the transcript right away. Option A loses less in that case.

**Memory:** copy `memory/code-review-target-rigor.md` into `~/.claude/projects/<that folder>/memory/` and add
this line to `MEMORY.md` there:
`- [code-review target rigor](code-review-target-rigor.md) — code-review skill to reach Cloudflare security-audit level, with selectable domains`

## Goal (set by the user)

Clean up `skills/code/code-review/SKILL.md` and extend it to the level of
https://github.com/cloudflare/security-audit-skill/tree/main/skills/security-audit (MIT, commit
`c1c8a8c1471069fb0e188eeaff69b8e8db6564a8`). The rigor applies to **every review domain, not only
security**. Reviewers choose the domains at the start of a review.

## Cleanup findings on the current skill (to be fixed in stage 1)

1. `gh issue create --label task,review-finding` fails: neither label exists in the repo (only GitHub's defaults). Check with `gh label list` and create missing labels after confirmation. `sdd-retrospective` has the same bug (`SKILL.md:268-276`).
2. "GitHub Issue Type Bug/Task" are really labels; issue types are an org-level feature that `gh issue create` doesn't set.
3. The inline `--body "<...>"` breaks on backticks, `$` and quotes. Use `--body-file`.
4. The "Standalone Usage" example shows `/code-review`, which is Claude Code's built-in review. It should be `/speccen:code-review`.
5. "Invocation" says the skill prompts for the output folder; the protocol (step 2) says never to ask.
6. Issue eligibility is set by bucket (Must/Should Fix), while a rule excludes MEDIUM/LOW/INFO by severity. These conflict.
7. The skill says it reviews state, not authorship, yet asks "changes made by humans after AI implementation" and has a "Modified by Humans" table. It never says how to find the implementation commit.
8. Stale: "Analysis-Gated Workflow" and "invoked from Phase 06". Phase 06 is now `sdd-close-out`, and nothing calls `code-review`. The retrospective (post-06) is the review inside the workflow.
9. Stale `ANALYSIS` document model. Step 4 looks for `*_analysis.md` inside the reviews folder, and bundle reading is undefined.
10. `.claude/review-config.json` is documented but never loaded. Its default paths are uppercase.
11. Convention sources skip root `CLAUDE.md` and `AGENTS.md`.
12. Duplicates `sdd-retrospective` (checklist plus GitHub Issues flow).

## Design agreed so far (pending the open decisions below)

**Engine, modelled on Cloudflare's phases. Static only: it never executes project code.**
- **Phase 0, Setup:** a single AskUserQuestion call settles:
  - name
  - scope: branch vs base, uncommitted, PR, paths, or ref range
  - domains: presets or pick
  - profile: quick / standard / deep (breadth only, never the evidence bar)

  Output goes to `.speccen/reviews/<id>/`.
- **Phase 1, Recon:** map the changed units, the trust boundaries and contracts they touch, and the blueprint:
  - bundle plan, acceptance scenarios, ADRs
  - store Tier-2 ADRs and lessons
  - conventions
  - prior runs

  Write `coverage-ledger.json`: one unit per changed unit × domain × check class. Excluded classes are recorded with the source fact that excludes them.
- **Phase 2, Domain review:** isolated subagents, one per domain, each with its ledger units and its domain package. They return structured candidates. A coverage critic then looks for gaps.
- **Phase 3, Verification:** a fresh verifier tries to disprove each candidate and gives a verdict: `confirmed` / `needs_validation` (no severity, only the exact missing fact) / `rejected`.
- **Phase 4, Structured output:** `findings.json` plus a schema and validators (stdlib Python, like `scripts/check_guardrails.py`).
- **Phase 5, Record check** (standard and deep only): fresh agents re-check the final records.
- **Phase 6, Report:** `review.md` is derived from `findings.json` and records which domains were covered and which weren't. The Architect decides the assessment. Issues and PR comments are generated from `findings.json`.
- **Re-runs build on each other:** earlier findings are re-checked and marked resolved, open or regressed.

**Gate for every domain** (generalising Cloudflare's "boundary + result"). A finding names:
- the reference it breaks
- where in the code
- the concrete consequence, and who it hits
- the evidence

Without a consequence it is a "Consider" note, not a finding.

| Domain | Reference that gets broken | Concrete result the finding must show |
|---|---|---|
| Plan conformance | A requirement or acceptance scenario | Observed behaviour that differs from it, on a stated input |
| Conventions | A mandatory rule (with its stated reason) | The place it's broken, and the harm that reason guards against |
| Architecture | A declared layer, boundary or ADR | A dependency or call that crosses it |
| Security | A trust boundary (Cloudflare) | An unauthorised effect on a principal or resource |
| Reliability | A failure mode: a slow or failing dependency, a retry, a restart | Lost data, a hang, a swallowed error, a partial write |
| Performance | A workload size or input shape | Cost that grows with it, at a stated scale |
| Testing | A required behaviour | No test for it, or a test that doesn't fail when the code is wrong (a surviving mutant) |
| Contract compatibility | A published API, schema, event or format | A named consumer that breaks |
| Dependency health | A new or changed dependency | A reachable CVE, a licence conflict, or abandonment |
| Observability | An operation or failure mode | Operators can't detect or diagnose it |
| CI/CD & deployment | A deploy or rollback step | It fails, or can't be undone |
| Documentation | A public surface that changed | Documentation that is now wrong (missing documentation is only a Consider) |
| Code quality | An existing helper or pattern, or a stated simplicity rule | A concrete defect risk or duplicated logic, not taste |
| Delegation (autonomous bundles) | A delegated decision and the basis it cites | Code that doesn't match it, or a basis that doesn't support it |

**One package per domain**, in `skills/code/code-review/references/domains/<domain>/`, each as deep as Cloudflare's attack classes:
- `DOMAIN.md`:
  - when the domain applies
  - the gate
  - severity anchors with examples
  - facts that usually lie outside the source and so lead to `needs_validation`
  - how to state the smallest effective fix
  - anti-patterns
- `CLASSES.md`: named, stable check classes, which the ledger refers to.
- Companion files, chosen by recon from what the change actually touches.

Security copies Cloudflare's `ATTACK-CLASSES.md` and companion files with MIT credit. The other thirteen are written by us, starting from the audit rubrics in `skills/audit/audit-dimension-analysis/references/`.

**Quality check:** fixture repositories with planted defects per domain. These measure how many planted defects a domain finds and how many false findings it reports. A domain isn't done until it does well enough on its fixtures.

**Domain presets at setup:**
- Standard: plan, conventions, quality, security, testing, reliability
- Everything that applies
- Security-focused: security, reliability, dependencies, contracts
- Pick: four grouped multi-select questions

## Proposed stages

1. Engine plus four domains: Security (copied), Plan conformance, Testing, Reliability. Includes all cleanup fixes.
2. Run `sdd-retrospective` on the engine (adds the Delegation domain, writes to `phase-07-retrospective/`). One shared issues and PR-output path.
3. The remaining nine domains, each written as a parallel speccen work order and accepted only once it passes its fixtures.

## Open decisions (for the Phase 01/03 interview)

1. Run `sdd-retrospective` on the same engine? (Recommended: yes.)
2. Domain checklists: reuse the audit rubrics' "What to look for" lists, so there's one source per dimension, or write separate packages for reviewing a change?
3. Security material: copy Cloudflare's files and keep them in step, or hand off to their skill when it's installed?
4. Default profile: `standard` for a branch, `quick` for uncommitted changes?

## Next step

Start stage 1 through the repo's own workflow: `/speccen:start`. Phase 01 records this file as the feature request, and the open decisions go to an interview round. The user hadn't yet confirmed whether to use the workflow or implement directly on a branch.
