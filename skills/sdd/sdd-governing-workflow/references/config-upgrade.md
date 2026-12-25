# Upgrading the project file

**Applies when:** Session Start Step 0, only when `.speccen/speccen-config.yaml` is not current (its `version` differs from the template's, or a template key is missing).

> Part of the governing skill (`../SKILL.md`). A bold section name without a file — for
> example **Configuration** or **ADR Protocol** — refers to a section of `../SKILL.md`, or of
> this file where it appears here. This file is the single source of truth for its content.

## Upgrading the project file

The project file is the one place a team sees every setting speccen offers, so it must keep up
with the template as speccen gains keys. At every session start (Step 0) the AI compares it with
the project-file template in [`configuration.md`](configuration.md) → Templates (read it now), key by key — every top-level key, every phase entry, every key a phase takes,
every tier under `models`. The file is current when its `version` matches the template's and no
key is missing. If it is not current:

- **Add every missing key**, at the position the template gives it, with the template's comment
  lines for that key — including its line in a shared comment block, such as the per-phase legend
  above `phases:`. Inserting such a line is adding, not changing a comment.
- **An added key keeps the effective setting unchanged**: it gets the value that means what its
  absence meant — `mode: interactive`, `repairs` with `gate: 5`, `tests: 2` and `retrospective: 2`,
  `tests: standard` and `lock: false` at the top; `inherit` for a phase's `tests` and `model`; `0` for
  `prototypes`; `false` for a phase's `lock`; and the built-in fallback for a tier under `models`.
  (Before version 6 the absence values also named `mode: gated`, `stops: ask` and `fixes: 5`.) So a phase's `model` is added as `inherit`, not as the
  template's tier — choosing a tier is the Architect's change to make.
- **Set `version`** to the template's version (add it if missing).
- **Never change anything already there** — except the version-6 upgrade below: not a value (even an invalid one — the fail-safe
  handles it), not a comment, not the order, not a key the template does not know.
- **A newer file is left alone.** A `version` higher than the template's was written by a later
  speccen: change nothing, and say once "the project config is from a newer speccen version".
- **A file that cannot be read** as the YAML subset is not upgraded: it already makes the bundle
  `interactive` until it is fixed (see the fail-safe).
- **Only the project file.** The bundle file holds only what differs, and the local files only
  what a person set — neither is ever filled in or rewritten. Files written before version 6 are
  mapped when read (governing skill → Configuration → Files written before version 6).

**Example.** A project file written before `stops` and `version` existed — `mode: autonomous`, no
`stops` anywhere — gets these lines, marked `+`, and nothing else, when it is upgraded to version 1:

```yaml
# A bundle overrides them in its own speccen-config.yaml; a person in speccen-config.local.yaml.

+version: 1                   # the template version — speccen adds new keys at session start

# How the workflow leaves a phase:
#   ...
mode: autonomous                                           # kept as it was
+# What the delegate does with a material decision the recorded intent leaves open (autonomous only):
+#   ask      stop and wait for the Architect (default)
+#   proceed  take its own proposed answer, record it as unconfirmed, and put it to the review round
+# Hard stops (new dependency, conflicting ADRs, irreversible action, failed gate or tests) always halt.
+stops: ask
lock: false

# Per phase. "inherit" means: use the mode above, or the session's model.
#   mode        inherit · gated · autonomous
+#   stops       inherit · ask · proceed — autonomous only: see the top-level stops
#   model       ...
phases:
  feature-analysis:
    mode: inherit
+    stops: inherit
    lock: false
  # ... and `stops: inherit` after `mode` in code-analysis, compliance-review, specification
  # and implementation; close-out, retrospective, reference and models are unchanged
```

`stops: ask` is the value absence meant, so the delegate behaves exactly as before; switching to
`proceed` stays the Architect's edit. The Step 0 line reads: "project config upgraded to version 1:
added `version`, `stops`, `stops` on 5 phases".

An upgrade to version 2 also adds `model: inherit` to `specification` and `implementation`, and
sets `version: 2`.

An upgrade to version 3 adds `fixes: 5` at the top and `fixes: inherit` to the five phases that
take `stops`, and sets `version: 3`. An autonomous phase then makes up to five fix attempts; set
`fixes: 1` to keep one.

An upgrade to version 4 adds `tests: standard` at the top, with its comment lines and the legend line,
and `tests: inherit` to `specification`, `implementation` and `retrospective`, and sets
`version: 4`. `standard` is what absence means and what the template gives a new project file. A
`tests: full` that an earlier upgrade wrote stays; moving that project to `standard` is the
Architect's edit. The Step 0 line reads: "project config upgraded to version 4: added `tests`,
`tests` on 3 phases".

An upgrade to version 5 inserts one comment line into the top-level `tests` block, directly
above `#   light`: `#   none      no new tests are required; the Test Plan says why; the existing
suite still runs`, and sets `version: 5`. It adds no key and changes no value or other line;
the per-phase legend keeps its text. `none` is never set by an upgrade. The Step 0 line reads:
"project config upgraded to version 5: added the `none` comment line".

## Upgrading to version 6 — the one upgrade that rewrites

Version 6 replaces `mode` + `stops` with one mode per run and `fixes` with `repairs:`. It is the only
upgrade that changes values, and only in the project file. A file at version 1 – 4 is first brought
to version 5 as above, then upgraded to version 6. Map the effective value, never the word:

| Version 5 (effective) | Version 6 |
|---|---|
| `mode: gated` (any `stops`) | `mode: interactive` |
| `mode: autonomous` with `stops: ask`, or with `stops` missing everywhere | `mode: supervised` |
| `mode: autonomous` with `stops: proceed` | `mode: autonomous` |
| `fixes: n` (or none) | `repairs.gate: n` (or `5`); `repairs.tests: 2`; `repairs.retrospective: 2` |

Keep the old top-level `stops` as `v5-stops:` (`ask` when it was missing), with the comment
`# read only for bundle files written before version 6`, directly below `mode`. Remove `stops`,
`fixes` and every per-phase `mode`, `stops` and `fixes`; for each per-phase value that differed
from `inherit`, say in one line which phase lost which value. Replace the comment lines of the
removed keys with the template's comment lines for `mode` and `repairs`, and the per-phase legend
with the template's legend. Set `version: 6`. Every other line — other values, comments, order,
keys the template does not know — stays as it is.

The Step 0 line names every rewrite, for example: "project config upgraded to version 6:
`mode: autonomous` + `stops: proceed` → `mode: autonomous`; `fixes: 5` → `repairs.gate: 5`; kept
`v5-stops: proceed`; removed `phases.specification.mode: gated`". The run's behaviour stays the
same, except that a removed per-phase value no longer applies — the line names each one, so the
Architect can set the run's `mode` instead.

The upgrade is a change to a committed file: it is announced in one line (Step 0), recorded in the
bundle's `log.md` at the session's first entry, and committed with the next phase-transition
commit.

When the template gains a key, its `version` goes up by one, and the key, its comment and the
value that means its absence are added above. When an existing key gains a value, its `version`
goes up by one too, and the comment line for the value is inserted; no value changes.
