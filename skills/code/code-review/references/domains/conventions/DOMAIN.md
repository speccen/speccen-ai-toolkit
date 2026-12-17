# Domain: Conventions

**Applies when:** Recon selects the Conventions domain. Read it before you review or verify a Conventions unit.

The Conventions domain asks one question of a change: **does the changed code follow the
project's own rules for style, standards and patterns — the written ones, and the ones the code
around it shows?** It reviews against the project's rules, never against taste or a general
style guide.

Seed material: `sdd-code-analysis` → Project Conventions Confirmation and Coding style;
`sdd-retrospective` → Conventions; the repository's own rule files.

## When it applies

Every changed unit that a project rule covers. Rule sources, in this order:

1. **Written rules** — `CLAUDE.md`, `AGENTS.md`, every `.md` under `.claude/` and `.github/`
   (instructions, contributing guides), linter and formatter settings (`.editorconfig`,
   `pyproject.toml` tool sections, `.eslintrc*`, `.prettierrc*`, `stylecop.json`,
   `.golangci.yml` and the like), and the Project Conventions Confirmation of a speccen bundle
   (`phase-02-code-analysis/phase.md`) when the review has one. Settings files are read, never
   run (Rule 1).
2. **Inferred rules** — a pattern the code shows without a written rule. A pattern is a rule
   only with at least two sibling files outside the change that follow it, each cited with path
   and line, and no file in the same folder that departs from it. With fewer, the breach is a
   `consider` note.

A rule that a CI workflow in the repository already enforces on the changed paths (a lint, a
format check, a type check) is not reviewed: record those units `not_applicable` with the
workflow and step as the reason ("`.github/workflows/lint.yml` → `ruff check app/`").

It does **not** apply to generated or vendored code that the rule files exclude, or to a rule
for a technology the change does not touch.

## Gate

A Conventions finding names all four:

1. **The rule** — a written rule quoted with its file and line (`reference.kind` `rule`), or an
   inferred rule with its cited siblings (`reference.kind` `pattern`, `source` listing each
   sibling's path and line).
2. **Where** — the changed lines that break it.
3. **The consequence**, in this form:
   - **who** — the maintainers or the callers of the changed code;
   - **what** — the cost the rule exists to prevent, as the rule or its cited siblings state it:
     a second way to do the same thing, a layer crossed, a name that breaks a convention callers
     rely on, an error type handlers do not catch;
   - **condition** — the next read, call or change of that code.
4. **The evidence** — the breaching lines, quoted, next to the rule or a conforming sibling.

A breach whose rule states no purpose and has no cited siblings is a `consider` note, never a
finding. A deviation that the rule file itself allows is not a breach.

## Severity anchors

Only `confirmed` records get a severity. There is no `critical`: a convention breach alone does
not lose data or money; when it does, another domain reports that.

- **high** — a written rule marked CRITICAL, MANDATORY, NEVER or ALWAYS is broken, or an
  architecture-boundary rule (a layer, a module boundary, a forbidden import).
- **medium** — another written rule is broken in code that others call or copy: a public name,
  an exported type, a new pattern that siblings will follow.
- **low** — a written rule broken in local code, and **every** breach of an inferred rule
  (`reference.kind` `pattern` — the validator rejects anything higher, V-28).
- **info** — a breach that only matters together with another finding.

## Needs validation

Use `needs_validation` when the decisive fact is outside the source:

- the rule depends on configuration outside the repository (a shared linter config, an org-wide
  style guide that the rule files link to but the review cannot read);
- the rule file names a source the review cannot read;
- whether CI enforces the rule depends on a workflow outside the repository.

## Smallest fix

Name the rule and show the conforming form, citing a sibling that follows it ("import the
repository as `app/handlers/orders.py:3` does"). Never propose a project-wide clean-up: the fix
touches only the changed lines.

## Anti-patterns

1. Reporting taste — a style no rule and no two siblings support.
2. Reporting a rule that the change's own folder breaks everywhere: the folder's practice is the
   rule there, or the rule is stale; at most a `consider` note.
3. Re-reporting a rule that CI already enforces on the changed paths.
4. Treating one example as a pattern.
5. Applying a rule written for another technology, layer or folder than the change touches.
6. Reporting code the change did not touch.
