# Dependency policy

**Applies when:** Session Start Step 0 finds no `.speccen/dependency-policy.yaml`; a new dependency comes up in any phase.

> Part of the governing skill (`../SKILL.md`). A bold section name without a file — for
> example **Configuration** or **ADR Protocol** — refers to a section of `../SKILL.md`, or of
> this file where it appears here. This file is the single source of truth for its content.

The rules are in the governing skill → **Dependency policy**: one committed file, the fail-safe, what
a new dependency is, and what each mode does. This file holds the template and the procedure.

## Template

```yaml
# speccen dependency policy — committed. Read by the delegate in supervised, autonomous and factory runs.
# A new dependency that this policy does not allow is never added by the delegate.
# In interactive and guided runs the Architect decides; this file is shown as guidance.
#
# With no active rules (everything commented, as generated) NO new dependency is allowed.

version: 1

# Where packages may come from, per ecosystem.
# registries:
#   nuget:  [https://api.nuget.org/v3/index.json]
#   npm:    [https://registry.npmjs.org]
#   pypi:   [https://pypi.org/simple]

# Licences allowed (SPDX ids). Anything else is refused.
# licences: [MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC]

# A version must have been published at least this long ago (guards against fresh supply-chain attacks).
# min_age_days: 14

# Versions must be pinned exactly (no ranges, no floating tags).
# pin: exact

# At most this many new direct dependencies per run.
# max_new_per_run: 2

# Always refused, whatever the rules above say.
# deny:
#   - npm:event-stream
#   - nuget:SomeVendor.*

# Always allowed — still pinned, still recorded as a decision.
# allow:
#   - nuget:Microsoft.Extensions.*
#   - npm:@types/*

# Dev and test-only dependencies: the same rules, unless set here.
# dev:
#   max_new_per_run: 3
```

## Evaluation order

For each new dependency, in this order:

1. No active rule → refused.
2. A `deny` match → refused.
3. An `allow` match → allowed, still subject to `pin` and `max_new_per_run`.
4. Otherwise allowed only when every other active rule passes: `registries`, `licences`,
   `min_age_days`, `pin`, `max_new_per_run`.

Keys under `dev` replace the top-level value of the same key for a dev or test-only dependency. A rule
the delegate cannot check counts as not met.

## What is a new dependency

A package, module or tool that a manifest, lock file or build file references for the first time as a
direct dependency, dev and test-only ones included. A version change of a package the project already
references is an ordinary implementation decision, not a new dependency. A transitive package that a
new direct dependency brings in is not counted separately.

## Recording

`supervised`, `autonomous` and `factory`: an allowed dependency is a binding `DD-<n>` with its placeholder ADR
(B-4 when the codebase did not use it before, else B-1), in the phase that adds it; a refused one is
stop condition 3, and the stop names the rule. In `factory` a refused one is designed around, or the
run ends unfinished, naming the rule. `interactive` and `guided`: the question carries one
line per new dependency — `policy: allowed`, `policy: refused — <rule>` or `policy: not checkable — <rule>`. The Architect decides; the line never decides.

## Generation

Session Start Step 0 writes the template when the file is missing, whatever the config version. The
file is never rewritten after that; only the Architect changes it. It carries its own `version: 1`;
the config `version` does not change.
