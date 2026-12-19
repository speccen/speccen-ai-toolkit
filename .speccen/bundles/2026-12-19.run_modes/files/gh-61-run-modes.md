# GitHub issue #61 — Run modes: one word per run — interactive, guided, supervised, autonomous (part 1 of 3)

Source: https://github.com/speccen/speccen-ai-toolkit/issues/61 (copied 2026-12-19 as the bundle's brief; filed at the Architect's request, log.md)

---

*Part 1 of 3 of the run-modes redesign. Part 2 (#62): the ADR fence and the dependency policy. Part 3 (#63): the `factory` mode. Run them in that order. The design was settled with the Architect in conversation on 2026-12-19. The decisions below are settled and should not be re-asked.*

## 1. Problem

Two config keys, `mode` (`gated` · `autonomous`) and `stops` (`ask` · `proceed`), describe how a run behaves. Together they give only three real behaviours:

- `stops` only matters under `autonomous`, so `gated + proceed` behaves exactly like `gated + ask`, and the config doesn't say so.
- Under `gated` the Architect answers the interviews *and* gives every go signal. There's no way to answer the Phase 01 interview live and let the run move into Phase 02 without a stop, even though Phase 02 decides nothing.
- `mode`, `stops` and `fixes` can be set per phase. In practice nobody does, and it makes every run harder to reason about.
- "gated" names a mechanism rather than the Architect's role, and it clashes with the **gate test** that every autonomous phase has.

In practice, 12 of the 13 bundles in this repository ran `autonomous` + `proceed`, one ran `autonomous` + `ask`, and none ran `gated`.

## 2. Change

### 2.1 One mode per run, one word each

| Mode | Replaces | Who answers | How a phase is left | Hard stops | 07 / 08 |
|---|---|---|---|---|---|
| `interactive` | `gated` | the Architect | the Architect's go | asked in the interview | on request |
| `guided` | new | the Architect | 01 → 02 flows on once the gate test passes; from the end of 02, the Architect's go | asked in the interview | on request |
| `supervised` | `autonomous` + `ask` | the delegate; it stops on a material decision the basis leaves open | the passed gate test | stop and wait | on request |
| `autonomous` | `autonomous` + `proceed` | the delegate; it takes its proposed answer, marked `MATERIAL — unconfirmed` | the passed gate test | stop and wait | on request |
| `factory` | new — **part 3 (#63)** | | | | |

- **Phase 01 always holds an interview round** to clarify the task, requirements and expected outcome. In `interactive` and `guided` the Architect answers it.
- **In `guided`, the gate test replaces the go signal at 01 → 02.** A question answered "later" blocks that transition, as it does today. The end-of-02 stop shows the Phase 01 summary as well as Phase 02's.
- **One mode per run.** The mode is chosen at session start and kept for the whole bundle. Per-phase `mode` and `stops` are removed.
- **`speccen:start --mode <mode>`** works for every mode, and `commands/start.md` passes it through to the Session Start Protocol, which then skips the Mode question. `factory` is reserved: until part 3 lands, `--mode factory` is refused with one line.
- **Fail-safe:** every doubt resolves to `interactive` (today it resolves to `gated`).
- **"Delegated mode"** is the collective term for `supervised`, `autonomous` and (later) `factory`. Every rule that now says "ran any phase `autonomous`" means a delegated mode, for example the Retrospective's delegation audit, Phase 06's review round and the end-of-run report. The **gate test** keeps its name.

### 2.2 Config: version 6

- Top-level `mode`: `interactive` · `guided` · `supervised` · `autonomous`. `factory` can never come from config; it only comes from the `--mode` parameter (part 3, #63).
- `stops` is removed, at top level and per phase.
- `fixes` is replaced by a top-level **`repairs:`** block, and repair budgets aren't set per phase:

  ```yaml
  # How often the delegate repairs before it stops.
  repairs:
    gate: 5            # 1–10 — repairs of a failing gate test, per phase (was `fixes`)
    tests: 2           # 1–5  — reverts and retries of a still-red planned test (was hard-coded 2)
    retrospective: 2   # 0–5  — factory only, see part 3
  ```

- These keys stay per phase: `tests`, `model`, `prototypes` (03), `lock`.
- The README's config block and the config comments are updated to match.

### 2.3 Migration from version 5

Today the config upgrade only adds keys and never changes an effective setting (`sdd-governing-workflow/SKILL.md:276-280`). Version 6 is the first upgrade that **rewrites values**. It maps the *effective* value, not the word, and reports each rewrite in one line:

| Old effective value | New |
|---|---|
| `gated` (any `stops`) | `interactive` |
| `autonomous` + `ask`, **including when `stops` is missing anywhere** (the old default was `ask`) | `supervised` |
| `autonomous` + `proceed` | `autonomous` |
| `fixes: n` | `repairs.gate: n` |
| a per-phase `mode` / `stops` / `fixes` that differs from top level | removed, with one line per removed key naming the value it had |

The same mapping applies to bundle files and local files when a bundle is resumed. Old `log.md` entries aren't rewritten: they record `mode` and `stops` together, so they stay readable.

### 2.4 Rename `delegated-decisions.md` to `decisions.md`

From part 2 on, the file also holds fence records from `interactive` and `guided` runs, so the name has to cover the Architect's decisions as well as the delegate's. Rename it in the skills, the index template and the bundle layout. Existing bundles keep their file. A resumed bundle reads `delegated-decisions.md` when `decisions.md` is absent.

## 3. Out of scope

- The ADR fence and the dependency policy (part 2, #62).
- `factory`: non-interactive start, the action allowlist, draft PRs, retrospective repair (part 3, #63).

## 4. Where to look

- `skills/sdd/sdd-governing-workflow/SKILL.md`: Session Start Protocol (Mode question), Configuration (keys, resolution, fail-safe), Gate Enforcement, Autonomous Execution
- `skills/sdd/sdd-governing-workflow/references/autonomous-execution.md`, `references/config-upgrade.md`
- every core phase skill's `references/autonomous.md`, plus `sdd-interview`, `sdd-retrospective`, `sdd-close-out`
- `commands/start.md`, `README.md` (config block, mode explanation)

