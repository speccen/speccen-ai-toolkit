# Configuration — key reference, templates, local files

**Applies when:** creating `.speccen/speccen-config.yaml` or a bundle's `speccen-config.yaml` (bundle creation); upgrading the project file (with `config-upgrade.md`); before creating or editing any config file at the Architect's request; when the Architect asks what a key does.

> Part of the governing skill (`../SKILL.md`). A bold section name without a file — for
> example **Configuration** or **ADR Protocol** — refers to a section of `../SKILL.md`, or of
> this file where it appears here. This file is the single source of truth for its content.
> The resolution order, locks, fail-safe and ownership rules stay in `../SKILL.md` →
> **Configuration**; nothing here relaxes them.

## Keys

| Key | Values | Meaning |
|---|---|---|
| `version` | a whole number | The template version the file follows; the current version is `6`. The project file always has it; a bundle file has it from version 6 on, and a bundle or local file without it was written earlier (governing skill → Configuration → Files written before version 6). See [`config-upgrade.md`](config-upgrade.md) |
| `mode` | `interactive` · `guided` · `supervised` · `autonomous` | The run's mode, top level only — one mode per run. `interactive`: the Architect answers and gives every go. `guided`: as `interactive`, but Phase 01 is left by its gate test. `supervised`: the delegate decides; an open material decision is a stop. `autonomous`: the delegate decides; it takes its own proposal on an open material decision and records it for review (Delegated Execution → Proceeding on a proposal) |
| `repairs.gate` | `1` – `10` | Delegated modes, and `guided`'s Phase 01; default `5`. How many fix attempts the delegate makes on a failing gate test before it stops (Delegated Execution → Gate test) |
| `repairs.tests` | `1` – `5` | Delegated modes; default `2`. How many times a rejected implementation is reverted and retried before it stops (Delegated Execution → Stop conditions, 6) |
| `repairs.retrospective` | `0` – `5` | `factory` only; default `2`. Counts retrospective repair iterations |
| `v5-stops` | `ask` · `proceed` | **Project file only**, written by the version-6 upgrade. Read only to map a bundle or local file written before version 6 (governing skill → Configuration → Files written before version 6) |
| `tests` | `none` · `light` · `standard` · `full` | How deep the testing goes; the default at that level. `none`: no new tests are required; the Test Plan records why (`none, because …`), and the project's existing suite still runs. Not for a refactoring. `light`: red-first and green for every Proof and Regression test, no mutant check. `standard`: also a mutant check for each Proof test of a **fast type**. `full`: a mutant check for each Proof test. Every first test is seen red at every level. Absent everywhere means `standard` |
| `phases.<phase>.tests` | `inherit` · `none` · `light` · `standard` · `full` | The test level for one phase. `inherit` means no value at this level |
| `phases.<phase>.model` | `inherit` · `economy` · `balanced` · `premium` | The **tier** for that phase's subagent work (Subagent Execution). `inherit` means the session's model |
| `models.<tier>` | a model name for this host | Maps a tier to a model — the team default in the project file, a person's budget or host in their local file |
| `phases.compliance-review.prototypes` | `0` or more | Delegated modes only: how many prototypes the delegate may build for one material choice before it stops (Phase 03, Step 5a) |
| `lock` | `true` · `false` | **Committed files only.** `true`: no file below it can change anything |
| `phases.<phase>.lock` | `true` · `false` | **Committed files only.** `true`: no file below it can change this phase |

Which phases take which key:
- `mode` and `repairs`: no phase — they are top-level keys. The run's `mode` governs every point
  in every phase where the Architect decides, including each phase's exit gate (for
  `implementation`, the accept); close-out and the optional passes run under it too. A
  `phases.<phase>.mode`, `stops` or `fixes` is ignored and mentioned once.
- `tests`: `specification`, `implementation`, `retrospective`. Phase 04 states the level and plans
  to it; Phase 05 and the register script follow it; Phase 07 audits against it. Which file
  wins: bundle local, then bundle, then project local, then project; in each, the phase's
  `tests` before the top-level `tests`.
- `model`: `code-analysis`, `compliance-review`, `specification`, `implementation`, `close-out`,
  `retrospective`, `reference` — the phases with subagent units.
- `lock`: any of these eight.

The test levels, in one table (**Type** is the Test Plan's type column; a **fast type** is `unit`
unless the Test Plan's `Fast types:` line names others):

| Level | Red-first and green | Mutant check | Proof test of a type that is not fast |
|---|---|---|---|
| `none` | only the rows the plan holds (none required) | none | no mutant |
| `light` | every Proof and Regression test | none | no mutant |
| `standard` | every Proof and Regression test | Proof tests of a fast type | no mutant; the register reports "mutant not required at level standard" — this is not a divergence and not a waiver |
| `full` | every Proof and Regression test | every Proof test | a mutant per test |

A bundle raises or lowers its level only by a recorded decision (`log.md` in `interactive` and
`guided` mode, a delegated decision in a delegated mode). Lowering it after Phase 04 is a deviation.
Setting or lowering a bundle to `none` is the Architect's decision only, never a delegated one.

The modes:
- **`interactive`** — every phase ends with a stop and the Architect's go signal is required. This
  is the default: the Gate Enforcement table applies unchanged.
- **`guided`** — as `interactive`, except that Phase 01 ends with its gate test after the
  Architect's "yes" to the closing question, and Phase 02 starts with no go signal.
- **`supervised`** — the Architect's delegate takes the Architect's decisions and advances once the
  phase's gate test passes; a material decision the recorded intent does not decide is a stop.
- **`autonomous`** — as `supervised`, except that the delegate takes its own proposal on such a
  decision, records it as `MATERIAL — unconfirmed` and puts it to the review round; only hard stops
  halt it. The protocol for both delegated modes is **Delegated Execution**.

**Tiers** say what the work needs; a person's mapping decides what it costs them. A tier is
mapped per tier: the personal project file first, then the project file, then the built-in
fallback `economy → haiku`, `balanced → sonnet`, `premium → opus` (Claude Code's names).

Later versions add keys under the same structure. Unknown keys are ignored.

## Templates

`.speccen/speccen-config.yaml` — written once, when a bundle is created and the project has none
(`mode` from the Mode answer; `interactive` shown; `tests: standard` — the default for a new project), and brought up to date at every session start (see
[`config-upgrade.md`](config-upgrade.md)):

```yaml
# speccen project configuration — committed. The defaults for every bundle in this repository.
# A bundle overrides them in its own speccen-config.yaml; a person in speccen-config.local.yaml.

version: 6                   # the template version — speccen adds new keys at session start

# How much the Architect is present — one mode for the whole run:
#   interactive  you answer every interview and give every go
#   guided       you answer the Phase 01 interview; Phase 02 follows without a stop, then you give every go
#   supervised   the delegate decides; it stops on every open material decision and every hard stop
#   autonomous   the delegate decides and proposes; it stops only on hard stops
# Hard stops (a new dependency the dependency policy does not allow, conflicting ADRs, a fence question, irreversible action, failed gate or tests) always halt.
mode: interactive
# How often the delegate repairs before it stops. A repair also stops when it makes no progress,
# or would change a conclusion, an ADR or what a delegated decision decides.
repairs:
  gate: 5                    # 1–10 — repairs of a failing gate test, per phase
  tests: 2                   # 1–5  — reverts and retries of a still-red planned test
  retrospective: 2           # 0–5  — factory only: retrospective repair iterations
# How deep Phase 05 tests (every first test is seen red at every level):
#   none      no new tests are required; the Test Plan says why; the existing suite still runs
#   light     red-first and green for every Proof and Regression test; no mutant checks
#   standard  mutant checks only for Proof tests of a fast type (unit, or the types the Test Plan lists)
#   full      a mutant check for every Proof test
tests: standard
lock: false                  # true: no bundle file and no local file can change anything

# Per phase. "inherit" means: use the level above, or the session's model.
#   tests       inherit · none · light · standard · full — see the top-level tests
#   model       inherit · economy · balanced · premium — the tier for the phase's subagent work
#   prototypes  0 or more — delegated modes only: prototypes the delegate may build (Phase 03)
#   lock        true: no bundle file and no local file can change this phase
# Tiers say what the work needs. Each person maps them to models in their local file.
# Decision seats and the gate-test verifier always run on the session's model.
phases:
  feature-analysis:          # 01 — discovery interview
    lock: false
  code-analysis:             # 02 — evidence reading runs as a subagent
    model: economy
    lock: false
  compliance-review:         # 03 — ADR interview; optional prototypes run as subagents
    model: balanced
    prototypes: 0
    lock: false
  specification:             # 04 — the plan and the intent freeze
    tests: inherit
    model: economy           # searches
    lock: false
  implementation:            # 05 — the code and the accept
    tests: inherit
    model: economy           # searches
    lock: false
  close-out:                 # 06 — the audience documents run as subagents
    model: balanced
    lock: false
  retrospective:             # 07 — optional; the review runs as a subagent
    tests: inherit
    model: premium
    lock: false
  reference:                 # 08 — optional; gathering and authoring run as a subagent
    model: balanced
    lock: false

# Tier-to-model mapping — the team default, set for Claude Code.
# A person's local file overrides it, per tier, for their own budget or host.
models:
  economy: haiku
  balanced: sonnet
  premium: opus
```

`.speccen/speccen-config.local.yaml` — never created by default; written only when the Architect
asks:

```yaml
# speccen personal project settings — not committed. Set only what you change.

# Override the team's tier mapping for your budget or host — only the tiers you change:
# models:
#   premium: sonnet

# Your personal default for every bundle (optional):
# mode: autonomous
```

`.speccen/.gitignore` — one line, so every personal file is ignored at any depth below `.speccen/`:

```
speccen-config.local.yaml
```

`<bundle>/speccen-config.yaml` — written at bundle creation:

```yaml
# This bundle's overrides of .speccen/speccen-config.yaml — committed. Set only what differs.
version: 6                   # the template version this file was written under
mode: interactive            # chosen at session start (or --mode) — kept for the whole run
tests: standard              # chosen at session start — none · light · standard · full

# For example:
# phases:
#   compliance-review:
#     prototypes: 2
```

`<bundle>/speccen-config.local.yaml` — never created by default; written only when the Architect
asks, with just the setting requested:

```yaml
# Your personal override for this bundle only — not committed. Created only when you ask.
mode: autonomous
```

The bundle's own `.gitignore` holds the same single line, so the bundle stays safe if it is ever
copied out of `.speccen/`.

## Local files and git

`.speccen/.gitignore` and the bundle's own `.gitignore` each hold one line,
`speccen-config.local.yaml`. The auto-commit step never stages a local file and never force-adds
an ignored file. **Before creating a local file**, make sure a `.gitignore` covers it: add the
line if it is missing — the one write to a `.gitignore` allowed after creation. Then confirm with
`git check-ignore -q <path of the local file>` (it works before the file exists; exit code 0
means ignored). If it does not exit 0, do not create the file and tell the Architect why. If git
cannot answer because the folder is not a repository (exit code 128), there is nothing to
commit, so the `.gitignore` line alone is enough.
