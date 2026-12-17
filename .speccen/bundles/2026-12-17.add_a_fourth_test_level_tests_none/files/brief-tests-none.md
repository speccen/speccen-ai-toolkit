# Brief — an opt-out of test generation (`tests: none`)

This file holds, in order: the Architect's request, the pre-bundle analysis put to the Architect
(written before the bundle existed, in the same session), and the Architect's answers to its four
questions. The request and the answers are the Architect's own words, also logged verbatim in
`log.md` (2026-12-17). The analysis is not the Architect's words; it is the text the answers refer to.

## 1. The request (verbatim)

> for some features/bugs/tasks/ ... there really is no need to generate tests; eg. some very small improvement the development prefer to run it via speccen; at this moment having no tests is not supported, this should be an option, but the default one offcourse; analyze this request and report back to me

## 2. The analysis (pre-bundle, at commit aa4140f)

**Reading of the request:** tests stay the default; "no tests" is an opt-in level for a bundle.

**Why it is not possible today.** The `tests` key has `light · standard · full`; even `light`
requires red-first and green for every requirement. The rule lives in three places:

| Where | Rule |
|---|---|
| `skills/sdd/sdd-governing-workflow/SKILL.md:937` (Invariant 10) | "every requirement has a Proof test" |
| `skills/sdd/sdd-specification/SKILL.md:311` | "Every requirement `R-<n>` … has at least one `proof-*` row" |
| `skills/sdd/sdd-implementation/scripts/test_register.py:324-328` | divergence `[R-n \| no proof]` blocks the Phase 05 accept |

A per-row class `none` ("none, because …") exists, but a bundle cannot be test-free because of the
per-requirement Proof rule.

**Proposal: a fourth level `tests: none`.**
- Config: `none · light · standard · full`. Defaults unchanged (`standard` for new projects,
  `full` when absent, invalid → `full`). Nothing ever falls back to `none`.
- Session start: the Tests question gets a fourth option `none`.
- Template `version` 4 → 5, so existing project files get the comment line.
- Phase 04: at `none` the per-requirement Proof rule is lifted; the Test Plan first line carries a
  mandatory `none, because <reason>`; acceptance scenarios stay, with how each is checked
  (build, existing suite, manual). `none` lifts the obligation, it does not forbid planned tests.
- Phase 05 + `test_register.py`: accept `none`; drop `no proof` at that level; keep the
  unplanned-marker, missing-marker and missing-reason divergences; the register states
  "level none — <reason>". Steps 3–4 are skipped when nothing is planned.
- Phase 06 still graduates the register; Phase 07: no "missing test" findings at `none`, but an
  under-scoped reason is a finding.
- Autonomous: the delegate never chooses or lowers to `none`; lowering after Phase 04 is a
  deviation. The autonomous Phase 05 gate needs an alternative to "every acceptance scenario has
  a passing planned test".
- Invariant 10 is a CORE guardrail: `scripts/check_guardrails.py --update` deliberately.

**Decisions put to the Architect:**
1. Is the existing test suite still run at `none`? (proposed: yes, when the project has one)
2. Which kinds may use `none`? (proposed: feature, fix, idea — not refactoring)
3. Autonomous Phase 05 accept at `none`: force a stop, or rely on evidence (build + suite +
   per-scenario check)? (lean: force a stop)
4. Does `none` also lighten Phases 04–05 beyond tests? (only tests examined)

## 3. The Architect's answers (verbatim)

> 1 yes, 2 agreed, 3 rely on the evidence, 4 only tests

Then, on the composed bundle path and branch `feat/tests-none-level`:

> yes, go ahead
