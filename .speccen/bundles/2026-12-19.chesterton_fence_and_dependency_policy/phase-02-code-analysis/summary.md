---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: Every part of the request has a seam in the skills; the brief's bypass/override collide with the store's override/supersession names
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** All analysis dimensions over the governing skill, its references, the six phase skills, the interview skill, README and the durable store; 12 findings (P02-1 … P02-12); conventions confirmed (`.claude/` empty, `.github/SECURITY.md`, workflows, CODEOWNERS, store decisions and lessons); baseline checks run (213 tests OK, guardrails `ok`).

**Outcome:** Nothing structural resists the change; the brief's **bypass** is the store's *override* and its **override** is the store's *supersession*, so Phase 03 must settle the names first → [full detail](./phase.md#outcome)

**Open items carried forward:** [O-2 \| The source of the quoted "Why" for a bundle ADR](../phase-01-feature-analysis/phase.md#o-2), [O-3 \| Marking an older ADR superseded under Invariant 4](../phase-01-feature-analysis/phase.md#o-3), [O-4 \| Numbering of fence records](../phase-01-feature-analysis/phase.md#o-4), [O-5 \| The config version](../phase-01-feature-analysis/phase.md#o-5), [O-6 \| What "touches a decided ADR" means](../phase-01-feature-analysis/phase.md#o-6), [O-9 \| Names for bypass and override](./phase.md#o-9), [O-10 \| The first fence: ossie_validation_without_dependency](./phase.md#o-10), [O-11 \| Where the fence rules live](./phase.md#o-11) (Phase 03); [O-8 \| Acceptance](../phase-01-feature-analysis/phase.md#o-8) (Phase 04). Closed: O-1, O-7 → [detail](./phase.md#open-items)

**Evolution-gap doc:** not generated — no structural evolution-blocker found; the feature slots into the current architecture. The ADR status values and the delegated-only `decisions.md` ([P02-3](./phase.md#p02-3), [P02-4](./phase.md#p02-4)) need template changes the brief itself asks for (§4), not a structural change; indicators 1–6 do not fire.

**Delegated decisions:** none in this phase (4 in Phase 01 → [decisions.md](../decisions.md)).

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 7 corrections (six line citations and the store's decision counts corrected after re-opening the cited files: `adr-scribing.md:23`, `sdd-compliance-review/SKILL.md:61` and `:76-97`, `SKILL.md:738-741`, `:723-757`, `:453-513`, `sdd-specification/references/delegated.md:26-28`; 54 files / 52 `active`).

| item | result | evidence | verified |
|---|---|---|---|
| Extensions table complete | pass | no `.speccen/extensions/` (Phase 01 K-5); [phase.md#extensions](./phase.md#extensions) holds the single "No extensions" row | n/a — bundle-internal |
| Architecture overview with position | pass | [phase.md#code-analysis](./phase.md#code-analysis) → Architecture Overview: seam table for every part of the request (K-1, K-9, K-10, K-11, K-15) | confirmed (run 1) |
| Full behavioural analysis, all paths | pass | Behavioural Analysis: today's paths for dependency and ADR contradiction, per mode; findings P02-1 … P02-12 (K-6, K-7, K-8) | confirmed (run 1) |
| ASCII flow diagram matches real branches | pass | Behavioural Analysis diagram; each branch cites its rule (`delegated-execution.md:188-189`, `sdd-compliance-review/SKILL.md:82-97`, `references/delegated.md:32-34`) (K-10, K-11) | confirmed (run 1) |
| Data model with types and cardinalities | pass | Data Model table: five structures, fields, counts (K-5) | confirmed (run 1) |
| `.claude/` and `.github/` scanned, every `.md` read | pass | Conventions: `.claude/` empty, no root `CLAUDE.md`/`AGENTS.md` (K-14); `.github/SECURITY.md` read; workflows and CODEOWNERS read | confirmed (run 1) |
| Conventions confirmation table | pass | [phase.md#conventions](./phase.md#conventions); SECURITY.md rules verbatim | n/a — bundle-internal |
| Coding patterns and practices | pass | Coding Patterns & Style; test conventions incl. "`tests/sdd-implementation` runs in no CI workflow" (K-2) and the baseline (K-3) | confirmed (run 1) |
| Performance with complexity estimates | pass | Performance Characteristics: context cost (K-4), O(decisions × ADRs) fence reads | confirmed (run 1) |
| Comparison with similar components | pass | Relationship to Similar Components: binding decisions, config files, Ossie decision | n/a — bundle-internal |
| Known issues and commentary verbatim | pass | Known Issues: no TODO/FIXME/HACK/XXX beyond three rule lines (K-13); brief paths mapped (K-15) | confirmed (run 1) |
| Executive Summary under `outcome` | pass | [phase.md#outcome](./phase.md#outcome) | n/a — bundle-internal |
| Evolution-gap determination | pass | negative recorded above with reason; P02-3, P02-4 are template changes the brief asks for | n/a — bundle-internal |
| Summary written, links back | pass | this file links `./phase.md#outcome`, `#open-items`, `#o-9` … `#o-11`, `#p02-3`, `#p02-4` | n/a — bundle-internal |
| index.md lists every file | pass | index.md regenerated after this summary | n/a — bundle-internal |
| No blocking open question | pass | Open Items: "No open item blocks Phase 03"; O-9 … O-11 are Phase 03 decisions the basis can take or propose | n/a — bundle-internal |
| Every DD has a reach; binding DDs listed | pass | no new DD; [phase.md#binding-decisions](./phase.md#binding-decisions) points to DD-1 … DD-4 | n/a — bundle-internal |
| No parked "later" question | pass | no interview in this phase; none parked in Phase 01 | n/a — bundle-internal |
| noticed-1 | `config-upgrade.md:51` starts with `+`: diff-style example text, not live rule text | not relevant, because P02-8 already names that line "the upgrade example"; it changes with the template comment it copies | `phase.md#p02-8` | — |

Claims
- K-1 (row 2) · `skills/sdd/sdd-compliance-review/SKILL.md:82` holds "Precedence: a Tier-2 ADR governs by default." · `sed -n 82p` · present → confirmed
- K-2 (row 8) · no file in `.github/workflows/` runs `tests/sdd-implementation` · `grep -rn "sdd-implementation" .github/workflows \| wc -l` · 0 → confirmed
- K-3 (row 8) · baseline: `python3 -I -m unittest discover -s tests/<suite>` gives 53 / 62 / 98 tests OK for `sdd-implementation` / `code-review` / `arch-ontology`, and `python3 scripts/check_guardrails.py` prints `ok` · run the four commands · as stated → confirmed
- K-4 (row 9) · `wc -lw skills/sdd/sdd-governing-workflow/SKILL.md skills/sdd/sdd-governing-workflow/references/delegated-execution.md` · 1019 lines / 9731 words; 366 / 3589 → confirmed
- K-5 (row 5) · `.speccen/decisions/` holds 54 files, 52 `status: active`, 2 `status: superseded` · `grep -h '^status:' .speccen/decisions/*.md \| sort \| uniq -c` · 52 / 2 → confirmed
- K-6 (row 3) · `skills/sdd/sdd-governing-workflow/references/durable-store-entries.md:149-150`: `supersedes` "replaces an earlier decision globally"; `overrides` "scoped exception; parent valid elsewhere" · `sed -n 149,150p` · both → confirmed
- K-7 (row 3) · `skills/sdd/sdd-governing-workflow/SKILL.md:726` is `status: DECIDED              # DECIDED \| PENDING`, and `references/adr-scribing.md:23` holds "A `DECIDED` ADR is never edited." · `sed -n` each · both → confirmed
- K-8 (row 3) · `references/delegated-execution.md:302-303` says `decisions.md` is created at the first recorded decision and "a bundle that never runs in a delegated mode has none" · `sed -n 302,303p` · present → confirmed
- K-9 (row 2) · `skills/sdd/sdd-governing-workflow/SKILL.md:951` allows at session start only "the missing keys and `version` of `.speccen/speccen-config.yaml`, or its one version-6 rewrite" · `sed -n 951p` · present → confirmed
- K-10 (rows 2, 4) · `references/delegated-execution.md:188-189` are stop conditions 2 ("ADR against ADR, or an ADR against the brief") and 3 ("a new dependency is needed") · `sed -n 188,189p` · both → confirmed
- K-11 (rows 2, 4) · `skills/sdd/sdd-compliance-review/references/delegated.md:32-34` holds the Conflicts bullet ending "that override is the Architect's ADR to write" · `sed -n 32,34p` · present → confirmed
- K-12 (row 3, P02-8) · exhaustive: the phrase "new dependency" occurs on exactly 7 lines under `skills/` and `README.md`: `delegated-execution.md:189`, `sdd-interview/SKILL.md:164`, `sdd-implementation/references/delegated.md:15`, `configuration.md:90`, `config-upgrade.md:51`, `README.md:266`, `README.md:311` · `grep -rn "new dependency" skills README.md` · 7 lines, as listed → confirmed
- K-13 (row 11) · exhaustive: `grep -rnE "TODO\|FIXME\|HACK\|XXX" skills/sdd` gives 3 lines, all rule text (`sdd-code-analysis/SKILL.md:252`, `sdd-retrospective/SKILL.md:102`, `sdd-implementation/SKILL.md:54`) · run it · 3 lines → confirmed
- K-14 (row 6) · `.claude/` exists and is empty; no `CLAUDE.md` and no `AGENTS.md` at the repository root · `ls -A .claude; ls CLAUDE.md AGENTS.md` · empty; both missing → confirmed
- K-15 (rows 2, 11) · `skills/sdd/sdd-governing-workflow/SKILL.md:894-896` is the Phase 03 bullet "reads Tier-2 ADRs as standing constraints and **enforces** them, and records any scoped override" · `sed -n 894,896p` · present → confirmed
