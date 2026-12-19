---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: Replace mode + stops with one word per run (interactive, guided, supervised, autonomous), add --mode, config v6 with repairs:, rename the decisions file
---

<a id="phase-top"></a>
# run modes — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="feature-description"></a>
## Request Description

### Request Summary

**Kind:** feature (session-start Work kind, log.md 10:06; the brief adds modes, a start parameter and a config block).

The workflow's run behaviour is set today by two keys, `mode` (`gated` · `autonomous`) and
`stops` (`ask` · `proceed`), each settable at top level and per phase, with a separate `fixes`
budget. The request replaces them with **one word per run**, chosen once at session start and kept
for the whole bundle:

| Mode | Replaces | Who answers the interviews | How a phase is left |
|---|---|---|---|
| `interactive` | `gated` | the Architect | the Architect's go |
| `guided` | new | the Architect | 01 → 02 by the passed gate test; from the end of 02 the Architect's go |
| `supervised` | `autonomous` + `ask` | the delegate; stops on an open material decision | the passed gate test |
| `autonomous` | `autonomous` + `proceed` | the delegate; takes its proposal, `MATERIAL — unconfirmed` | the passed gate test |

`factory` is reserved for part 3 (#63): `--mode factory` is refused with one line until then.

Alongside: `speccen:start --mode <mode>` for every mode; config **version 6** (`stops` and
per-phase `mode` removed; `fixes` replaced by a top-level `repairs:` block with `gate`, `tests`,
`retrospective`); a v5 → v6 **migration that maps effective values**; the fail-safe resolves to
`interactive`; "delegated mode" as the collective term; `delegated-decisions.md` renamed to
`decisions.md`. Source: the brief, [files/gh-61-run-modes.md](../files/gh-61-run-modes.md).

**Done when:** open — Phase 04 (working hypothesis [H-1 | What "done" means for the run-modes change](#h-1)).

### Domain Context

speccen's governing workflow — the configuration, the Session Start Protocol, the gates and the
autonomous execution rules — and every phase skill that branches on the mode. The capability served
is **telling the workflow how much the Architect is present**, in one word, from fully present
(`interactive`) to present only for hard stops and the review (`autonomous`). The problem it solves:
`stops` only matters under `autonomous` (so `gated + proceed` silently equals `gated + ask`); there is
no way to answer the Phase 01 interview live and let the run flow into Phase 02; per-phase overrides
are unused and make runs harder to reason about; and "gated" clashes with the *gate test* every
delegated phase has (brief §1). It is part 1 of a three-part redesign; parts 2 (#62, the ADR fence
and dependency policy) and 3 (#63, `factory`) build on it.

### Scope

**In scope** (brief §2):
- the four modes and their behaviour; one mode per run; "delegated mode" as the collective term;
- `speccen:start --mode <mode>`, passed through to the Session Start Protocol (the Mode question is skipped); `--mode factory` refused until #63;
- the fail-safe resolving to `interactive`;
- config version 6: top-level `mode` with the four values; `stops` and per-phase `mode` removed; `repairs:` (`gate`, `tests`, `retrospective`) replacing `fixes`, top level only; `tests`, `model`, `prototypes`, `lock` stay per phase;
- the v5 → v6 migration mapping effective values, with one line per rewrite;
- renaming `delegated-decisions.md` to `decisions.md`, with a fallback for existing bundles;
- README, config templates and comments updated to match.

**Out of scope** (brief §3): the ADR fence and the dependency policy (#62); `factory` — non-interactive
start, allowlist, draft PRs, retrospective repair (#63). Old `log.md` entries are not rewritten.

**Unclear** — each an open item with the phase that settles it: how the migration treats bundle and
local files ([O-2](#o-2)); how a v5 bundle file is told from a v6 one ([O-3](#o-3)); how far the rename of
`gated` reaches ([O-4](#o-4)); which checks this repository runs ([O-1](#o-1)); acceptance ([O-5](#o-5)).

### Key Concepts & Terminology

| Term | As the Architect uses it |
|---|---|
| **mode** | how a run behaves, one word for the whole run (log.md: "single-word-expressed-modes"; "one per flow/run") |
| `interactive` | the renamed `gated`: the Architect answers and gives every go (log.md: "yes, interactive and guided") |
| `guided` | the Architect answers the Phase 01 interview, and the run goes on into Phase 02 without a stop (log.md: "in gated, runninh phase 01 and 02 without stopping"; "phase 01 should hold a interview round") |
| `supervised` | today's `autonomous` + `ask` (log.md: "yes, keep autonomous + ask") |
| `autonomous` | today's `autonomous` + `proceed`, phases 01 – 06 (log.md: "introduce a mode (name) for autonomous + proceed from phase 01 up and including phase 06"; "keep autonomous for that?") |
| `factory` | the software-factory mode, part 3 (log.md: "should  'delegated' not be called 'factory'") |
| **delegate** | the AI acting in the Architect's seat; stays the actor name in every delegated mode |
| **delegated mode** | collective term for `supervised`, `autonomous` and (later) `factory` (brief §2.1) |
| **repairs** | the budgets of the repair loops — gate, tests, retrospective (log.md: "repair loops sounds better"; "yes repairs") |
| **gate test** | the delegate's end-of-phase check; keeps its name (brief §2.1) |
| **hard stop** | a stop condition other than an open material decision; still waits in `supervised` and `autonomous` |

<a id="hypotheses"></a>
## Working Hypotheses

<a id="h-1"></a>
**H-1 — What "done" means for the run-modes change.** Every skill, template, command and the
README use the four modes, `--mode` and `repairs:`; a v5 project config upgrades to v6 with the
mapping and one line per rewrite; no `gated`, `stops` or `fixes` remain as live settings outside the
migration and historical bundle records; the repository's existing checks pass. *Confirms:* the Phase
04 acceptance scenarios cover each point. *Refutes:* the Architect names a different end point.
*Settles in:* Phase 04 (from [01/1 | When is the run-modes change done?](#interview)).

<a id="h-2"></a>
**H-2 — The migration rewrites the project file only.** The v5 → v6 upgrade at Session Start
Step 0 rewrites `.speccen/speccen-config.yaml`; bundle and local files are **mapped when read**, not
rewritten, and each mapping is reported in one line. *Why the hypothesis:* the brief says the mapping
"applies to bundle files and local files when a bundle is resumed" (brief §2.3) without saying
whether they are rewritten, and who may write which config file is a rule in the skills. *Confirms:*
Phase 02 finds that the AI may not write a bundle or local config file on its own initiative.
*Refutes:* no such rule. *Settles in:* Phase 02 (the ownership facts), Phase 03 (the decision) (from
[01/5 | Does the migration rewrite bundle and local config files, or map them when read?](#interview)).

<a id="h-3"></a>
**H-3 — A bundle file carries a version from v6 on.** A bundle `speccen-config.yaml` written
under v5 with `mode: autonomous` means `+ ask` unless a file above says `proceed`; under v6 the same
line means `autonomous` (`+ proceed`). From v6 on, a bundle file carries `version: 6`; a bundle file
without it is read with the v5 mapping. *Confirms:* Phase 02 finds bundle files carry no version today.
*Refutes:* they already carry one, or another marker tells them apart. *Settles in:* Phase 03 (from
[01/6 | How does a reader tell a v5 bundle config file from a v6 one?](#interview)).

<a id="h-4"></a>
**H-4 — The rename reaches every place the workflow mode is named.** `gated` becomes `interactive`
wherever it names the workflow mode — including skills outside the core phases that describe
themselves as "gated only". A different concept that uses the word *gate* (the gate test, a review
gate on scores) keeps its name. *Confirms:* the Phase 02 inventory separates the two uses cleanly.
*Refutes:* some uses cannot be separated. *Settles in:* Phase 02 (inventory), Phase 03 (decision)
(from [01/7 | Does renaming gated reach the audit and code skills?](#interview)).

<a id="open-items"></a>
## Open Questions

<a id="o-1"></a>
- **O-1 — Which checks does this repository run?** (tests, evals, validators, CI) — for the
  Done-when and the Test Plan at test level `light`. *Settles in:* Phase 02 (facts in the code).
<a id="o-2"></a>
- **O-2 — Bundle and local config files in the migration** — [H-2](#h-2). *Settles in:* Phase 02 / Phase 03.
<a id="o-3"></a>
- **O-3 — Telling a v5 bundle file from a v6 one** — [H-3](#h-3). *Settles in:* Phase 03.
<a id="o-4"></a>
- **O-4 — Reach of the `gated` rename** — [H-4](#h-4). *Settles in:* Phase 02 / Phase 03.
<a id="o-5"></a>
- **O-5 — Acceptance** — [H-1](#h-1). *Settles in:* Phase 04.

No open question blocks Phase 02: the area is named (the governing workflow, the phase skills, the
config templates, `commands/start.md`, `README.md` — brief §4).

<a id="interview"></a>
## Interview

Mode: `autonomous` (bundle config); `stops: proceed` (project config). The delegate answered from the
decision basis: the Architect's prompts in `log.md` (the design conversation, recorded 10:05) and the
brief they asked to be filed ([files/gh-61-run-modes.md](../files/gh-61-run-modes.md)). What the brief
states clearly — the four modes, one mode per run, `--mode` for every mode, `factory` refused until #63,
the fail-safe, the v6 keys, the migration table, the rename — is settled and not asked again.

**Round 1**

| # | Question | depends on | proposed | answer |
|---|---|---|---|---|
| 01/1 | When is the run-modes change done? | — | every skill, template, command and the README use the four modes, `--mode` and `repairs:`; v5 upgrades to v6; no live `gated`/`stops`/`fixes` left; existing checks pass | hypothesis: [H-1](#h-1) — settles in Phase 04 |
| 01/2 | In `guided`, does Phase 01 still end with "Is this where we stand?", and do its "yes" and the passed gate test start Phase 02 without a separate go? | — | binding (B-1) — record as ADR: yes | delegate: yes — basis: log.md 10:05 "in gated, runninh phase 01 and 02 without stopping"; "but phase 01 should hold a interview round to clarify the task, requirement, specification, ..." — [DD-1](../delegated-decisions.md#dd-1) (`MATERIAL — unconfirmed`) |
| 01/3 | In `guided`, does the AI run the Phase 01 gate test and write it under `## Delegate gate check`, stopping for the Architect if a repair within `repairs.gate` does not pass it? | 01/2 | binding (B-1) — record as ADR: yes | delegate: yes — basis: brief §2.1 "In `guided`, the gate test replaces the go signal at 01 → 02" — [DD-2](../delegated-decisions.md#dd-2) |
| 01/4 | Does `--mode` apply only when a bundle is created, so a different `--mode` on resume is reported in one line and ignored? | — | binding (B-1) — record as ADR: yes | delegate: yes — basis: log.md 10:05 "4: one per flow/run"; brief §2.1 "The mode is chosen at session start and kept for the whole bundle" — [DD-3](../delegated-decisions.md#dd-3) |
| 01/5 | Does the migration rewrite bundle and local config files, or map them when read? | — | the project file is rewritten; bundle and local files are mapped when read | hypothesis: [H-2](#h-2) — settles in Phase 02 / Phase 03 |
| 01/6 | How does a reader tell a v5 bundle config file from a v6 one? | 01/5 | from v6 on a bundle file carries `version: 6`; without it, the v5 mapping applies | hypothesis: [H-3](#h-3) — settles in Phase 03 |
| 01/7 | Does renaming `gated` reach the audit and code skills? | — | yes, wherever it names the workflow mode; other uses of *gate* keep their name | hypothesis: [H-4](#h-4) — settles in Phase 02 / Phase 03 |
| 01/8 | Is `repairs.retrospective` added in this bundle, although only `factory` (#63) reads it? | — | binding (B-1) — record as ADR: yes, documented as `factory`-only and unused until #63 | delegate: yes — basis: brief §2.2 config block "retrospective: 2 # 0–5 — factory only, see part 3" — [DD-4](../delegated-decisions.md#dd-4) |

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

| DD | Tests that hold |
|---|---|
| [DD-1 \| In `guided`, the closing "yes" and the passed gate test start Phase 02](../delegated-decisions.md#dd-1) | B-1 |
| [DD-2 \| In `guided`, the AI runs the Phase 01 gate test](../delegated-decisions.md#dd-2) | B-1 |
| [DD-3 \| `--mode` applies only at bundle creation](../delegated-decisions.md#dd-3) | B-1 |
| [DD-4 \| `repairs.retrospective` is added now, `factory`-only](../delegated-decisions.md#dd-4) | B-1 |

<a id="outcome"></a>
## Outcome

A feature that replaces `mode` + `stops` (+ per-phase overrides and `fixes`) with one word per run —
`interactive`, `guided`, `supervised`, `autonomous` — chosen at session start or with `--mode`, backed by
config v6 with a `repairs:` block and a migration that maps effective values. Four delegated decisions
(one `MATERIAL — unconfirmed`) shape `guided` and `--mode`; four hypotheses go to Phases 02 – 04, chiefly
how the migration treats bundle and local files and how far the `gated` rename reaches.
