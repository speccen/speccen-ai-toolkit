# speccen

**speccen** [ˈspɛkŋ] · West Flemish · noun · means candy

**makes spec-driven software development a little sweeter**

---

**Specification-driven. Lean by design. Autonomous by choice.**

*A sweet spot for AI engineering.*

speccen takes a request — a feature, refactoring, fix or idea — through six core phases — from deep analysis, to an
agreed specification, to implementation and close-out — with two optional post-completion
passes. A Software Architect decides; the AI assists (Claude Code CLI or Copilot CLI).

> For a high-level map of how the whole system fits together — the skills, the disposable
> per-feature bundle, and the durable project store — see [`ARCHITECTURE.md`](ARCHITECTURE.md).

---

## Skills

The skills are grouped by workflow: the spec-driven development (SDD) skills in `skills/sdd/`,
the maturity audit in `skills/audit/`, the code documentation and review skills in `skills/code/`,
the early system-ontology skills in `skills/arch/`, and the software factory dashboard in
`skills/factory/`. All their output lives under `.speccen/`, except the software factory's, which
lives next to its own config file; the copy it can publish in the repository is in `.speccen/factory/`.

### Spec-driven development (`skills/sdd/`)

| Folder | Skill | Phase |
|---|---|---|
| `sdd-governing-workflow/` | Governing Workflow | All phases — orchestrator |
| `sdd-feature-analysis/` | Feature Analysis | FEATURE ANALYSIS PHASE |
| `sdd-code-analysis/` | Code Analysis | CODE ANALYSIS PHASE |
| `sdd-compliance-review/` | Compliance & Review | COMPLIANCE & REVIEW PHASE (iterative) |
| `sdd-specification/` | Specification | SPECIFICATION PHASE |
| `sdd-implementation/` | Implementation | IMPLEMENTATION PHASE (incl. rejection & revert) |
| `sdd-close-out/` | Close-out & Seeds | CLOSE-OUT PHASE |
| `sdd-retrospective/` | Retrospective | RETROSPECTIVE PHASE *(optional, post-06)* |
| `sdd-reference/` | Reference | REFERENCE PHASE *(optional, post-06)* |
| `sdd-reconcile/` | Store Reconciliation | *not a phase — repo-level store op, run on main after a merge* |
| `sdd-remove-bundle/` | Bundle Removal | *not a phase — repo-level op, run on main after a merge: retires the bundle's Safety-net tests and deletes the bundle, after a rehearsal and your go* |
| `sdd-interview/` | Interview | *not a phase — works through open decisions in rounds of numbered questions, each with a proposed answer; you answer in `interactive` and `guided` mode, the delegate records its own answers in `autonomous` mode* |

### Application maturity audit (`skills/audit/`)

A second, independent workflow (not part of the six phases): `/speccen:audit` scores a
codebase's production maturity across eleven dimensions, stops at an Architect review gate, then
writes executive, business and technical seeds. Runs live in `.speccen/audits/<id>/`; the first
run of a codebase is `YYYY-MM-DD.baseline`, and every later run is compared with the previous
run and the baseline (`trend.md`), with a scoreboard of all runs in `.speccen/audits/history.md`.

| Folder | Skill | Stage |
|---|---|---|
| `audit-maturity/` | Governing Audit (`audit-maturity`) | All stages — orchestrator |
| `audit-recon/` | Recon | RECON — scaffold the run, orient on the codebase |
| `audit-dimension-analysis/` | Dimension Analysis | SCORING — score each dimension against its rubric |
| `audit-scorecard-review/` | Scorecard & Review | AGGREGATE, TREND & REVIEW — compute signals, compare runs, hold the gate |
| `audit-synthesis/` | Synthesis | SYNTHESIS — write the audience documents |

### Code documentation and review (`skills/code/`)

Two skills, independent of the six phases and of each other. They predate the speccen bundle and
work from the code and project conventions — and, for the review, from a blueprint (a bundle, a
feature node or a legacy ANALYSIS document) where one exists. Their output lives under `.speccen/`, in a folder speccen derives (they never ask for
one), with the same id format as everywhere else in `.speccen/`.

| Folder | Skill | Purpose | Output |
|---|---|---|---|
| `code-documentation/` | Code Documentation | Two-phase gated technical documentation of an implementation | `.speccen/documentation/<id>/` — `<name_snake_case>_documentation.html` (authored source) + `.md` (working state and reduced projection) |
| `code-review/` | Code Review | Static review of a change in the domains the reviewer selects (Security, Resolution, Testing, Reliability, Conventions), run as parallel subagents; Resolution checks that the change delivers its feature, fixes its issue or reaches its refactoring goal; every finding names the reference it breaks and its consequence, and a fresh verifier checks it; optional GitHub Issues or a PR comment | `.speccen/reviews/<id>/run-<YYYYMMDDTHHMMSSZ>/` — `run.json`, `coverage-ledger.json`, `findings.json`, `resolution.json` (validated), `review.html` (derived report) and `review.md` (its Markdown version) |

> Claude Code also has a built-in `/code-review`; this plugin's is `speccen:code-review`.

### System ontology (`skills/arch/`) — early

The start of a system ontology that gives AI agents richer context about a system, built from
the back: first the data, then the components layer of the code that uses it — which components
carry which business operations, and which tables and external APIs each operation reaches — then
the business rules: first the domain layer, the internal state rules of a codebase (lifecycles,
invariants, side effects, hidden filters) — then the behaviour layer, the integration rules that drive
how components call each other, with one page per operation that explains its behaviour. Next to them, the rules layer holds what an agent
reads in the code and its comments: the rules in plain English, each with a proof that a script checks, and the
places where a comment and the code disagree. The data meaning layer explains the tables of a database: what each one is for, and who owns its content. The system map puts all codebases and databases together: the parts of the
complete system and the relations between them, each with its evidence. A business
capability layer is planned on top. Every rule that a scan finds is one record in a
shared format ([`skills/arch/rule-model.md`](skills/arch/rule-model.md)), in two columns: Simplified Technical English,
and a formal text in the rule DSL ([`skills/arch/rule-dsl.md`](skills/arch/rule-dsl.md)), with conditions in standard CEL. Its output is plain, self-describing files with
frontmatter that an agent in a research, analysis or implementation flow loads selectively —
index, summary, then only the tables or components it needs — plus a single-page view per data
store and per codebase to browse. Every link states its provenance: `declared`, `inferred` or
`certified`.

| Folder | Skill | Purpose | Output |
|---|---|---|---|
| `arch-governing-workflow/` | Architecture Governing Workflow | Runs the skills below in the correct order: shows what is missing, old or open, proposes one next step, runs it, and updates the progress and the start page. Started by `/speccen:arch-start` | `.speccen/architecture/progress.json` and the start page |
| `arch-ontology-data-store/` | Data Store Ontology | Reads a SQL Server or PostgreSQL database's catalog — tables, views, columns, keys, foreign keys with their actions, checks, indexes, estimated row counts — read-only and metadata only; the connection string comes from an environment variable, the chat (sent to standard input) or a hidden prompt and is never stored | `.speccen/architecture/ontology/` — `index.md` (entry point) and per data store `data-stores/<database_snake_case>/`: `summary.md` (split into `summary-<schema>.md` for a large multi-schema store), `tables/<schema>.<table>.md` (one page per table, for agents), `schema.json` (for scripts), `ossie.json` (the same structure as an Apache Ossie semantic model, for other tools) and `view.html` (a browsable single-page diagram); all deterministic, no timestamps |
| `arch-ontology-components/` | Components Ontology | Maps a .NET / EF Core codebase by a pluggable component taxonomy (Löwy's IDesign by default: Managers own the business operations, Engines execute the work, ResourceAccess reaches stored data and external APIs): each component's service contract (interface methods with full signatures), operations, call chains through DI, the models exchanged between components (requests, DTOs, entities, enums — properties, attributes, defaults), links to EF Core entities and the data store's tables and columns, and to external APIs — reads the source as text, never builds it, never records a configuration value; the agent proposes roles for what no rule matches, the person certifies links | `.speccen/architecture/ontology/components/<codebase>/` — `summary.md`, `components/<Name>.md` (one page per component, for agents), `models/<Name>.md` (one page per model), `components.json` (for scripts) and `view.html` (components by role, in the role colours, at three detail levels — names, contract, signatures — with a minimap; click an operation to trace it to its tables and APIs); the person's `certified.json` survives every run |
| `arch-ontology-components-domain/` | Components Domain Ontology | Inventories the internal state rules of a .NET / EF Core codebase, anchored on its components layer: lifecycles and transitions (guards as written, the operations that perform them, values traced one call level), cross-field invariants, implicit side effects (save hooks, soft deletes, database defaults, concurrency tokens), hidden visibility (query filters), state-dependent behaviour and reactions (events raised with a transition) — facts with provenance, each in STE and in the rule DSL, never verdicts; a state set held in a lookup table is named, never read; the agent proposes statements, the person certifies rules | `.speccen/architecture/ontology/domain/<codebase>/` — `summary.md`, `entities/<Entity>.md` (one page per entity, for agents), `domain.json` (rules in `speccen.ontology.rules/1`, for scripts) and `view.html` (one state diagram per lifecycle); the person's `certified.json` survives every run |
| `arch-ontology-components-behaviour/` | Components Behaviour Ontology | Inventories the integration rules of a .NET / EF Core codebase, anchored on its components layer and linked to its domain layer: gates, routes, rejects (guard clauses, FluentValidation validators, validation attributes), sequences (compensating `catch` and `finally` blocks, event handler chains), derived arguments, failures (what a caller does with a fault or an exception) and permissions (authorization attributes), each with `file:line` and provenance; one page per operation explains its steps, the rules that trigger them, the conditions and constraints, and the domain rules and data-store constraints in play. The page for people has a generated sequence diagram for each operation: the components, the calls in order, the conditions, the places where it stops, and links to the rules. Each rule is in STE and in the rule DSL. Facts, not verdicts | `.speccen/architecture/ontology/behaviour/<codebase>/` — `summary.md`, `operations/<Component>.<Operation>.md`, `behaviour.json`, `view.html` |
| `arch-ontology-frontend/` | Frontend Ontology | Maps an Angular app: its components, directives, pipes, services, guards and routes, how they use each other, and each API call with the controller action that it reaches and the component that starts it. Answers "which screen uses this operation?". Reads the source with the TypeScript and Angular compiler from the `node_modules` of the project; installs, builds and runs nothing | `.speccen/architecture/ontology/frontend/<frontend>/` — `summary.md`, `api-calls.md`, `features/<folder>.md`, `frontend.json`, and `view.html` for people: a picture from page to backend, a card for each page and a search for who uses what |
| `arch-ontology-rules-reading/` | Rules Reading | Reads the code and its comments of one subject after the other, in any language, and writes the business rules in plain English, each with a proof: a file and a text in it. Lists the places where a comment or a name says something else than the code does, each with one conclusion: the code is probably wrong, the comment is wrong or old, or the code is not used. The agent reads, a script finds the line of each proof at every build and stops when a proof is gone, and the person decides what is a bug. Creates an issue only after a clear go; works without an issue tracker | `.speccen/architecture/ontology/rules/<codebase>/` — `rules.txt` (written by the agent), `rules.md`, `rules.json` (format `speccen.ontology.rules-reading/1`), `view.html` |
| `arch-ontology-data-meaning/` | Data Meaning | Explains the tables of a data store: what each table is for, by business area, who owns its content and where it comes from, which enum of the code belongs to a code list, and which version, status or date makes a row valid. The agent writes one short file for each part; a script checks that each table has exactly one place and that each proof is still in the code, and repeats the searches that must find nothing. It reads rows only when a person approves the exact tables and columns, and then shows which values are only in the table or only in the enum. An owner is documented, inferred or not known, never a guess. Connects to no database | `.speccen/architecture/ontology/data-meaning/<data store>/` — `catalog.md`, `ownership.md`, `codelists.md`, `versions.md`, `data-meaning.json` |
| `arch-ontology-system-map/` | System Map | Puts all codebases and databases together in one map: the applications, services, jobs, databases, caches, queues, people and external systems, and the relations between them (calls, reads, writes, publishes, …). You and the agent write it in one text file; a script checks at every build that each evidence is still in its file, and adds nothing itself. A relation that only a document has is shown as such. Also writes the lineage: for each table the components that read or write it, directly or through a cache. Stops on a host name, an address or a configuration value | `.speccen/architecture/ontology/system-map/` |
| `arch-data-probe/` | Data Probe | Answers "which data is missing?": turns the ontology and the code behind a named screen into hypotheses, and settles them with read-only, aggregate-only queries that a script builds from declared tables and foreign keys (no free SQL) and that run only after you approve each one | `.speccen/diagnostics/<YYYY-MM-DD>.<name_snake_case>/` — `round-NN.plan.json`, `round-NN.results.json` (counts only) and `probe.md` (the record) |

**Start here.** `/speccen:arch-start` looks at what exists in `.speccen/architecture/`, proposes one next step with its reason, runs the skill or the script for it, and
then updates the progress and the start page. There are no phases: each run adds something and can be the last one.

| Argument | What it does |
|---|---|
| `'<subject>'` | Starts with this subject, without a proposal, for example `'rules for locks'` |
| `--status` | Shows what is missing, old or open. Changes no file |
| `--page` | Builds only the start page again |
| `--update` | Updates all old layers without questions, and shows the report |

`.speccen/architecture/progress.json` has the subjects that are read or open, and what is left out with the reason. A step that is left out is not proposed again.
The rules that all architecture skills share are in [`skills/arch/shared-rules.md`](skills/arch/shared-rules.md). Each skill still works alone.

**Start page.** `python skills/arch/render_start_page.py --root <repo-root>` makes a dashboard over all layers that exist:
`.speccen/architecture/index.html`. It has a card for each subject with its status, charts (the operations with the most rules, rules by kind, tables
per schema, the differences between comments and code), what needs attention, and one search. The search also finds the words in the sentence of a rule. A
block without data is not shown. The page opens from a local file, without a server. Run the script again after a layer changed.

- `index.md` has the same content without the search and the colours, for agents and for the git website.
- `pages/` has a copy in HTML of each Markdown page that the dashboard links to, because a browser shows a `.md` file as plain text. Never edit a copy.

To add pages of your own, write `.speccen/architecture/start-page.json`; its paths start at `.speccen/architecture/`:

```json
{"title": "Architecture of our system",
 "reading_order": ["system-map/system-map.html"],
 "pages": [{"question": "How do we release?", "path": "release/release.md"},
           {"question": "How are these pages made?", "path": "docs/how-it-works.md", "card": "About", "icon": "info", "number": 3, "unit": "pages of the team"}]}
```

A page with `card` is on a card with that title; pages with the same `card` are links on one card. `icon`, and `number` with `unit`, are optional.
Icons: `map`, `component`, `database`, `book`, `behaviour`, `states`, `flow`, `rules`, `info`. A page without `card` is in the list "Where do I find it?".

**Is it out of date?** `python skills/arch/ontology_status.py --root <repo-root>` says for each layer if it still matches the source and the
other layers: `current`, `source changed`, `layer changed` or `not known`. It names the changed files (the first ten) and the proofs that are
gone, and gives the skills to run again, in order. It compares hashes and writes nothing; `--json` is for scripts. Exit code 0: all is current;
3: something is out of date; 2: usage error; 1: the check failed. The start page shows the result of the moment that it was built.

**Update without a person.** `python skills/arch/update_architecture.py --root <repo-root>` builds the layers that are old, the layers that read them, and
the start page, on a computer or in a pipeline. It asks nothing, never commits, and writes a short report for a pull request. `--check` changes
nothing. It reads `.speccen/architecture/settings.json`, which the skills write the first time; `--init` makes it for an older analysis. A new
version of the toolkit needs `--accept-version` one time. The settings, the exit codes and an example for GitHub Actions and Azure Pipelines are in
[`skills/arch/update-architecture.md`](skills/arch/update-architecture.md).

- A layer from an older version of the toolkit is `not known` until you build it one time.
- `appsettings*.json` files do not count as source: a new settings key alone does not make a layer old.
- A data store is always `not known`, because the check does not connect to a database. It does not change the exit code.
- `current` means: the same inputs. A newer version of the toolkit can still give other pages.

Worked examples — an invented database, its agent-facing pages and its browsable diagram — are
in [`examples/data-store-ontology/`](examples/data-store-ontology/), and the same database with an
invented .NET codebase over it, both layers together, in
[`examples/components-ontology/`](examples/components-ontology/), and all three layers with the
state rules in [`examples/components-domain-ontology/`](examples/components-domain-ontology/).

It needs Python 3 and one driver: `pyodbc` (with Microsoft's ODBC Driver for SQL Server) or
`pymssql` for SQL Server, `psycopg` or `psycopg2` for PostgreSQL.

### Software factory dashboard (`skills/factory/`) — early

One page that shows the work flowing through an agentic software factory, in two tabs. **Workflow** is
the board: Queue (Jira, not started), Iteration (speccen bundles, branches, pull requests, merges into
sprint or stream branches) and Release (merged, then each environment in release-pipeline order).
**Work items** has one row per task, story or bug: its state (waiting, blocked, in progress, not
started, done), the steps it has passed, how long it has been at this step and who it waits for. Below
the tabs come the release cycle of software and master data, who the team waits for, and factory
velocity charts (throughput, git activity, releases per environment, merge-to-environment staircase,
time spent per issue type and speccen mode, speccen phase durations per mode, aging work in progress).
Four connectors each build their own JSON data set and never read another's; the governing skill
validates, combines and renders them, and can publish the page to
an Atlassian Artifact, a Confluence page and a dedicated branch of the repository through a pull
request chain. Whether an item has reached an environment is proven by walking the commit graph from
the deployed commit, never guessed. Everything project-specific — Jira site and keys, branches,
environments, pipelines, stage names, publish targets — lives in one config file
(`skills/factory/engine/config.example.json`). A sample page for an invented project is in
[`examples/software-factory-dashboard/`](examples/software-factory-dashboard/).

| Folder | Skill | Purpose | Output |
|---|---|---|---|
| `software-factory-dashboard/` | Software Factory Dashboard | Governs the run: gather, validate, combine, render, publish; read-only connectors, guarded git publish, never a branch-policy override | `dashboard/snapshot.json` and `dashboard/index.html` next to the config; optionally an Atlassian Artifact, a Confluence page and `.speccen/factory/dashboard/` in the repository |
| `software-factory-jira-connector/` | Jira connector | Issues of the configured projects (no sub-tasks), labels, statuses, release tasks, via `orca jira search` | `data/jira.json` |
| `software-factory-git-connector/` | git connector | Commit graph of the tracked branches with Jira keys and the Claude co-author trailer, allow-listed read commands only | `data/git.json` |
| `software-factory-speccen-connector/` | speccen connector | speccen bundles per Jira key — phase, mode, phase timestamps, active time — read from the branches, never the working tree; also the bundles removed after a merge | `data/speccen.json` |
| `software-factory-azdo-connector/` | Azure DevOps connector | Pull requests, release and data pipeline runs with per-environment stage results and pending approvals, via the Azure CLI (GET only) | `data/azdo.json` |

The copy in the repository is in `.speccen/factory/dashboard/` because speccen keeps what it writes in a
repository together in `.speccen/`. The publish step never changes the rest of `.speccen/`. A config that still
names the older folder, `.factory/dashboard`, keeps working; how to switch is in the dashboard skill, under "The
dashboard folder".

It needs Python 3 (standard library only), git, the Orca CLI with a connected Jira site, and the Azure
CLI with the `azure-devops` extension.

The interview skill is inspired by [grilling](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling)
by Matt Pocock (MIT).

Each workflow run produces an **analysis bundle** — a folder of markdown files rather than
a single document. See [Core Principles](#core-principles) for the layout and the reasoning
behind it.

---

## Installation

### Via Claude Code CLI (recommended)

Add the marketplace, then install the plugin:

```bash
/plugin marketplace add speccen/speccen-ai-toolkit
/plugin install speccen@speccen-ai-toolkit
```

### Via GitHub Copilot CLI

```bash
# Add the marketplace
copilot plugin marketplace add speccen/speccen-ai-toolkit

# Install the plugin
copilot plugin install speccen@speccen-ai-toolkit
```

### Via VS Code Extension (easiest for VS Code users)

Install the [Agent Plugins extension](https://github.com/timheuer/vscode-agent-plugins) for VS Code, which provides a UI for managing marketplaces and skills:

1. Install the extension from the VS Code marketplace
2. Open the Command Palette (`Ctrl+Shift+P` / `Cmd+Shift+P`)
3. Run: `Agent Plugins: Add Marketplace`
4. Enter: `https://github.com/speccen/speccen-ai-toolkit.git`
5. Install the skill scoped to your workspace or user settings

The extension makes it easy to browse, install, and manage skills without command-line tools.

### Local installation

Copy the skill folders (grouped under `skills/sdd/`, `skills/audit/` and `skills/code/` — copy them flat, so each skill folder sits directly in the skills directory) to your project or user skills directory, and the `agents/` folder for
subagent support:

```bash
# Project-level (shared via version control)
mkdir -p .claude/skills && cp -r skills/sdd/* skills/audit/* skills/code/* .claude/skills/
cp -r agents/ .claude/agents/

# User-level (available in all your Claude Code sessions)
mkdir -p ~/.claude/skills && cp -r skills/sdd/* skills/audit/* skills/code/* ~/.claude/skills/
cp -r agents/ ~/.claude/agents/
```

> Upgrading a local copy from before the `sdd-` and `audit-` prefixes: the workflow skill folders
> were renamed (`00-governing-workflow/` → `sdd-governing-workflow/`, … `interview/` →
> `sdd-interview/`), and so were the audit skill folders (`00-governing-audit/` →
> `audit-maturity/`, … `04-synthesis/` → `audit-synthesis/`). Remove the old folders from your
> skills directory before you copy the new ones, or both sets load: `00-governing-workflow/`,
> `01-feature-analysis/`, `02-code-analysis/`, `03-compliance-review/`, `04-specification/`,
> `05-implementation/`, `06-close-out/`, `07-retrospective/`, `08-reference/`, `interview/`,
> `reconcile/`, `00-governing-audit/`, `01-recon/`, `02-dimension-analysis/`,
> `03-scorecard-review/` and `04-synthesis/`.

### Auto-install for your team

Add to `.claude/settings.json` in your project repository so team members who trust
the project folder are offered the marketplace and the plugin:

```json
{
  "extraKnownMarketplaces": {
    "speccen-ai-toolkit": {
      "source": {
        "source": "github",
        "repo": "speccen/speccen-ai-toolkit"
      }
    }
  },
  "enabledPlugins": {
    "speccen@speccen-ai-toolkit": true
  }
}
```

## How to Start

On Claude Code, use the shortcut command:

```
/speccen:start
```

(Type `start` in the command picker to filter to it. It takes an optional feature name;
the workflow asks for anything missing.) The command is a thin shortcut — it defers to the
Governing Workflow skill, which is the single source of truth.

On any host, or without the command, start by loading the skill directly:

```
Read skills/sdd/sdd-governing-workflow/SKILL.md and follow its Session Start Protocol.
```

Either way, the Governing Workflow skill handles everything from there — new session or
resume. A new session asks for an id prefix, the feature name, the work kind and the mode
(see [Configuration](#configuration)); `/speccen:start --mode <mode>` answers the mode up front.

---

## Configuration

speccen is configured in small YAML files at two levels — your project (`.speccen/`) and each
bundle — with a committed file and a personal one at each level:

| File | Committed | Holds |
|---|---|---|
| `.speccen/speccen-config.yaml` | yes | the project defaults: every phase, every key, the team's tier mapping |
| `.speccen/speccen-config.local.yaml` | no | your own project-wide settings — mainly your tier mapping, for your budget or host |
| `.speccen/bundles/<id>/speccen-config.yaml` | yes | this bundle's overrides, starting with your session-start Mode answer |
| `.speccen/bundles/<id>/speccen-config.local.yaml` | no | your personal override for one bundle |

The project file is created with the first bundle, the bundle file with each bundle. The personal
files do not exist until you ask for them, and `.speccen/.gitignore` keeps them out of git. All of
them are plain YAML with no frontmatter, and you edit them by hand.

The project file always lists every setting speccen offers. At the start of every session speccen
checks it against the current template — its `version` and every key — and adds whatever a newer
speccen introduced, with the value its absence means (`interactive`, `inherit`, `5`, `standard`, `0`,
`false`), and tells you which keys it added. It never changes a value you set, your comments or your
order, and it never fills in a bundle file or a personal file — with one exception: the upgrade to
version 6 rewrites `mode` + `stops` into one mode and `fixes` into `repairs:` (see below).

### Modes

One mode per run, from most to least of your presence — chosen at session start (or with
`--mode`) and kept for the whole bundle:

- **`interactive`** — the default. You answer every interview; every phase ends with a stop, and
  nothing advances without your go.
- **`guided`** — you answer the Phase 01 interview; once its gate test passes, Phase 02 starts
  without a stop. From then on, as `interactive`.
- **`supervised`** — the delegate decides and advances; it stops on every material choice your
  recorded intent leaves open, and on every hard stop.
- **`autonomous`** — the delegate decides and advances; on an open material choice it takes its
  own proposal and records it for your review; only hard stops halt it.
- **`factory`** — the whole flow, 01 to 08, with nobody at the keyboard: started only by
  `speccen:start --mode factory --brief <issue-url | file>`; every stop becomes a decision, an
  unfinished end, or an out-of-scope note; the Retrospective runs before close-out and can repair
  the specification; the run ends with a draft pull request, which is the review.

`supervised`, `autonomous` and `factory` are the **delegated modes**. A factory run works on its own
branch `speccen/factory/<bundle-id>`, pushes only that branch, and opens only a draft pull request;
it never merges, deploys or files issues. Its rules are in the governing skill (**Factory**) and its
procedures in `skills/sdd/sdd-governing-workflow/references/factory.md`.

### Delegated modes

In a delegated mode an agent acts as **your delegate**. It takes your decisions in the phase —
signalling readiness, approving the plan, accepting the implementation — but not your identity
and not your authority records.

- **It decides only on what you recorded:** your ADRs and the project's standing decisions, your
  own prompts (kept verbatim in `log.md`), the project conventions, and earlier artifacts once
  frozen (the specification freezes when Phase 04 closes).
- **It tests itself at every phase end.** A gate test checks the phase's own criteria, item by
  item, with cited evidence, and writes the result into that phase's summary under
  `## Delegate gate check`. Phase 04 adds a traceability check: every requirement and ADR is
  covered by a scenario, every scenario by a test, and nothing is invented. Phase 05 accepts only
  if every scenario has a passing test (at test level `none`: cited evidence) and every deviation has a decision.
- **It stops on hard stops** — when ADRs conflict, a decision would cross a fence and nothing
  complies, a new dependency is needed that the dependency policy does not allow, a gate test keeps
  failing (`repairs.gate`), a rejected implementation has been retried `repairs.tests` times, or an
  action cannot be undone — and, in `supervised`, also when your recorded intent does not decide a
  material choice: a contract, the data model, security, the plan's structure. In `autonomous` it
  takes its proposal on such a choice instead, marked `MATERIAL — unconfirmed`. It collects those questions
  into one numbered round with its proposed answers, each item named as `[number | text]` so you
  can answer from the message alone; you answer "yes", "no, use X" or "later",
  and it carries on.
- **It records what it decides.** Non-trivial choices go into `decisions.md` as `DD-n`
  entries marked "decided under delegation", for you to adopt or override. Every interview
  question it answers is recorded with who answered it, so you can follow its decision tree. It never decides an ADR — it can only raise a pending
  placeholder question, as Phase 03 does today, and, only if you ask, record your stated decision
  into it verbatim.
- **Binding decisions become ADRs, whoever takes them.** Every decision gets a *reach*: `local`,
  or `binding` when it sets a rule that code after this feature must follow — a lock, an ordering
  rule, a limit on shared storage, a new mechanism, a lasting limit users see, or a change to a
  standing ADR. In `interactive` and `guided` mode the interview proposes "record as ADR" for a
  binding answer of yours. In a delegated mode the delegate writes a pending placeholder ADR next to its `DD-n`,
  with its proposed answer, and carries on. Close-out proposes every binding ADR for promotion
  to the durable store, so the rule outlives the bundle.
- **Some things stay yours:** deciding ADRs, bypassing or overriding a fence, changing the
  dependency policy, promoting knowledge to the durable store, waiving a test, skipping a phase, changing the mode, and starting the optional passes (retrospective and
  reference).
- **A run ends at close-out**, with one numbered review round: first each binding placeholder
  ADR, named as `[ADR <id> | the question]`, then each delegated decision, named as
  `[DD-<n> | what was decided]` (adopt, override or later), and each graduation candidate
  (promote, keep local or later). One "yes" to "Record these decisions into their ADRs?" turns
  the decided placeholders into full ADRs.

### Fences and the dependency policy

A decided ADR is a **fence**: it stands for a reason, even when the code no longer shows that
reason. Every decision that touches a fence gets a fence record (`FR-<n>` in `decisions.md`), in
every mode. The record quotes why the fence stands and says whether the decision crosses it. When it
crosses, you choose — comply, **bypass** (a one-time exception for this feature) or **override**
(a new ADR that supersedes the old one). In a delegated mode the delegate complies when it can; when
nothing complies, the run stops with one fence question. The delegate never bypasses or overrides.

`.speccen/dependency-policy.yaml` says which new dependencies the delegate may add without a stop.
speccen writes it at session start when it is missing, with every rule commented out — so it allows
nothing until you set rules. An allowed dependency is added and recorded for your review; any other
is a hard stop. In `interactive` and `guided` runs you decide, and the policy's verdict is shown as
guidance. The template and the rules are in
[`references/dependency-policy.md`](skills/sdd/sdd-governing-workflow/references/dependency-policy.md).

### The project defaults

This is `.speccen/speccen-config.yaml` as it is created (`mode` comes from your first Mode
answer). Every phase and every key is written out; `inherit` means "use the level above":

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

### Model tiers

Phases with subagent work name a **tier** — what the work needs — not a model: `economy`,
`balanced`, `premium`, or `inherit` (your session's model). The project file maps the tiers to
Claude Code models. You map them to your own budget or host in your personal file, tier by tier:

```yaml
# .speccen/speccen-config.local.yaml — a tight budget
models:
  balanced: haiku
  premium: sonnet
```

```yaml
# .speccen/speccen-config.local.yaml — Copilot CLI or another host
models:
  economy: "<your host's small model>"
  balanced: "<your host's mid-size model>"
  premium: "<your host's large model>"
```

Searches (finding and quoting evidence for one question) run on the phase's tier, in Phases 02
to 05 for code and in any phase for the bundle and store.

Gates, ADRs, the delegate's decisions and the gate-test verifier always run on your session's
model, whatever the tiers say. Subagents need host support: Claude Code loads the plugin's
`agents/speccen-worker.md`. Where that is not available, the work runs inline on your session's
model and the AI tells you.

### Bundle overrides and personal settings

A bundle's `speccen-config.yaml` holds only what differs from the project:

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

Two setups worth knowing — each as a few lines in the project or the bundle file:

```yaml
# You state the intent in Phase 01; the code analysis follows without a stop
mode: guided
```

```yaml
# Fully autonomous: no halt on open material choices, prototypes for the rest
mode: autonomous
phases:
  compliance-review:
    prototypes: 2
```

A mode holds for the whole run: there is no per-phase mode. A bundle or personal file written
before version 6 is mapped when it is read (`mode: gated` → `interactive`; `mode: autonomous` → `supervised` or
`autonomous`, by its old `stops`), never rewritten.

Your personal bundle file changes only your own sessions:

```yaml
# Your personal override for this bundle only — not committed. Created only when you ask.
mode: autonomous
```

### Which setting wins

`mode` and `repairs` have only a top-level value: your bundle file, then the bundle file, then your
project file, then the project file, then the default (`interactive`; `repairs` 5, 2, 2). For
`tests`, the phase's own value wins, then the top-level value, then `standard`. `model` and `prototypes`
have only a phase value; without one, they are `inherit` and `0`.

`inherit` counts as "not set here". A `lock: true` in the project file shuts out the bundle file
and every personal file for that phase (or for everything, at the top level); a lock in the bundle
file shuts out only personal files. A lock in a personal file does nothing.

### Safety

- Every doubt resolves to `interactive`: an invalid mode is `interactive` at the level where it
  was written, an invalid `repairs` value counts as its lowest (1, 1, 0), and an unreadable file
  makes the whole bundle `interactive` until it is fixed.
- The AI never chooses or changes the mode on its own. Saying "just run through it" in chat
  changes nothing; it offers to put the setting in your local file and writes it only after you
  confirm.
- Before it creates a personal file, the AI checks that a `.gitignore` ignores it, adds the line if
  it is missing, and refuses to create the file if it still cannot make sure.
- Each phase transition in `log.md` records the mode that applied and where it came from
  (`default`, `project config`, `project local config`, `bundle config` or `bundle local config`),
  so the committed history shows what ran even though personal files are not committed.
- Each phase boundary is committed as usual when the project is a git repository, so every
  autonomous phase has a revert point.

---

## Extensions

Your project can add its own rules to a phase without forking speccen: **extensions**, committed
markdown files the phase reads and applies. A team might require certain kinds of tests, a
formatting step, or a document template.

```
.speccen/extensions/
├── specification/
│   └── testing.md         # required kinds of tests go into the Test Plan
├── implementation/
│   └── testing.md         # how those tests are run
└── retrospective/
    └── testing.md         # check the required tests are real, not placeholders
```

- **Folder** = the phase (`feature-analysis` … `reference`); **file name** = the topic. A folder
  can hold any number of files; they apply in file-name order.
- **Every file states why.** Frontmatter `type: Extension`, `status: active` (or `draft`),
  `owner`, `since` and `why`, then *What* and *How*. Without a `why` it is not applied.
- **Add or tighten only.** An extension can add inputs, conventions, steps, required items,
  criteria, stop conditions and templates, or make a rule stricter. It can never remove a step,
  weaken a gate or criterion, or widen what the delegate may decide — such a part is ignored.
- **Nothing disappears silently.** Every item an extension adds is tagged `[ext: <topic>]`. A
  requirement that applies is met or marked "not applicable, because …"; only you can set it
  aside.
- **Visible in every phase.** Each `phase.md` has an **Extensions applied** table — every file,
  with its why, where it applied and its outcome — and the summary and `log.md` name them too.
- **Conflicts are yours to settle.** An extension that contradicts an ADR, your brief or another
  extension becomes an interview question in `interactive` and `guided` mode and a stop in a
  delegated mode.

Extensions are instructions the AI follows, so protect the folder in `CODEOWNERS`, for example
`/.speccen/extensions/ @speccen/team-leads`. A complete example — required test kinds — is in
[`examples/extensions/`](examples/extensions/).

---

## Core Principles

### The analysis bundle

The **analysis bundle** is the persistent memory of a workflow run — a single folder,
one per request, holding the entire analysis as a set of small markdown
files rather than one growing document. Its shape:

```
.speccen/bundles/<id>/     # one bundle; id e.g. 2026-10-18.pump_safety_rule_engine
├── index.md                              # regenerable root listing — links + descriptions, no live state
├── STATE.md                              # live workflow state: current phase, status, pending action
├── log.md                                # every user prompt, verbatim, date-grouped newest-first
├── decisions.md                          # delegated modes: decisions the delegate took, for you to adopt or override
├── test-register.md                      # from Phase 05: every planned test, its class and its runs — regenerated, never hand-edited
├── speccen-config.yaml                   # this bundle's overrides of the project configuration — committed
├── speccen-config.local.yaml             # optional personal override — never committed (the bundle's .gitignore ignores it)
├── .gitignore                            # one line: speccen-config.local.yaml
├── files/                                # supporting files for this request — always committed
│   └── .gitkeep                          # empty — keeps the folder in git
├── phase-01-feature-analysis/
│   ├── phase.md                          # full analysis content for the phase
│   └── summary.md                        # compact "what happened / outcome / open items", sorts last
├── phase-02-code-analysis/
│   ├── phase.md
│   ├── summary.md
│   └── doc-evolution-gap.md              # optional: current-state gap vs specs (budget case)
├── phase-03-compliance-review/
│   ├── phase.md
│   ├── summary.md
│   └── prototype-<N>.md                  # optional: one per prototype run, with its outcome
├── phase-04-specification/
│   ├── phase.md
│   ├── summary.md
│   ├── specification.html                # the complete assembled spec (intent + requirements/scenarios)
│   ├── specification.md                  # reduced projection of it
│   ├── doc-executive.md                  # intent seed: business-outcome brief (forward-looking)
│   └── doc-business.md                   # intent seed: business process & experience (forward-looking)
├── phase-05-implementation/
│   ├── phase.md
│   └── summary.md
├── phase-06-close-out/
│   ├── phase.md                          # thin working notes
│   ├── summary.md                        # the bundle's front-door summary
│   ├── doc-executive.md                  # audience seed: business-outcome brief
│   ├── doc-business.md                   # audience seed: business process & experience
│   └── doc-technical.md                  # audience seed: technical record
├── phase-07-retrospective/               # optional pass — only if run
│   ├── phase.md
│   ├── summary.md
│   └── retrospective.md                  # the Retrospective Report
├── phase-08-reference/                   # optional pass — only if run
│   ├── phase.md
│   ├── summary.md
│   ├── reference.html                    # layered technical reference (authored source)
│   └── reference.md                      # reduced Markdown projection of the HTML
└── adrs/
    └── <prefix>.<short_snake_case>.md    # one file per Architecture Decision Record
```

Every bundle lives at `.speccen/bundles/<id>/` (a fixed home — speccen derives the
location, the Architect never names a path), and the id (`YYYY-MM-DD.feature_snake_case`, or an
issue ref like `WPX-1042.feature_snake_case`) is shared with the feature node it graduates into.

### Why a bundle instead of one document

A single analysis document grows without bound. By the implementation phase it carries
feature analysis, code analysis, compliance iterations, ADRs, the implementation plan,
deviations, and the prompt log — all at once. Two readers pay for that: the AI reloads the
whole thing into context every session, and a developer wanting one fact has to scroll
past everything else to find it.

The core insight driving the layout: **not everyone needs all the information all the
time.** Splitting the document by phase, and giving every phase a compact `summary.md`
alongside its full `phase.md`, lets each reader load only what their task needs:

| Reader / task | Reads |
|---|---|
| Resuming a session | `STATE.md` + current phase's `summary.md` |
| Checking a decision | the relevant file in `adrs/` |
| Reviewing what a phase concluded | that phase's `summary.md` |
| Needing full detail on a phase | that phase's `phase.md` |
| Onboarding to the whole feature | `index.md`, then drill down |
| Auditing the conversation | `log.md` |

`summary.md` is bounded in size no matter how large `phase.md` grows, so orientation stays
cheap even when the underlying analysis is deep. It links back into `phase.md` via stable
anchors, so "give me the detail" is always one click away.

### Audience documents: gap (Phase 02), intent (Phase 04), outcome (Phase 06)

The workflow produces **audience-targeted seed documents at up to three moments**, each
serving a different decision, for the non-technical audiences of a software project:

- **Phase 02 (Code Analysis)** — an *optional*, executive-framed **evolution-gap** seed
  (`doc-evolution-gap.md`): what the current system lacks *in relation to the specifications*,
  so a budget owner can defend spend on the **concrete feature** rather than on a vague
  "modernization" line item. It is generated **on the AI's own determination, only when the analysis finds an
  evidence-backed structural blocker** (a missing seam, an architectural conflict, a data-model
  limit, a scalability wall, a collision with a deferred design, or consolidation that
  resists clean extraction — evidenced by a failed prior attempt or a decision that bakes in
  partial extraction) — never on generic "the
  system is old" grounds. If the rule doesn't fire, the summary records that plainly, and the
  Architect can still request the doc before Compliance. It states the gap and its business
  consequence only — no solution, timeline, or cost — and is explicitly provisional (written
  before solution decisions). This serves the **fund-the-work?** decision.
- **Phase 04 (Specification)** — alongside the plan, two **forward-looking** seeds
  describe *what the plan will deliver and why*: `doc-executive.md` (business-outcome brief;
  TCO out of scope) and `doc-business.md` (business process; UI/UX as where it surfaces). The
  Implementation Plan itself is the technical view. These serve the **approve-this-approach?**
  decision, before any code is written.
- **Phase 06 (Close-out)** — three **outcome** seeds describe *what was
  actually delivered*: `doc-executive.md`, `doc-business.md`, and `doc-technical.md`. These
  reference the Phase 04 intent seeds to compare promise against outcome ("intended X →
  deviation Z → delivered Y"). This serves the **what-did-we-get?** review.

| File | Audience | Phase 02 (gap) | Phase 04 (intent) | Phase 06 (outcome) |
|---|---|---|---|---|
| `doc-evolution-gap.md` | Executive / sponsor | ✓ (conditional) | — | — |
| `doc-executive.md` | Executive / sponsor | — | ✓ | ✓ |
| `doc-business.md` | Business stakeholder | — | ✓ | ✓ |
| `doc-technical.md` | Development team | — | — (the plan is the technical view) | ✓ |

All are **expansion seeds, not finished documents**: terse bullets under fixed headings,
marked `expandable: true`, never shared verbatim outside the development team — an external
reader always receives a redacted and/or expanded version generated from the seed. They are
written in the **style of Simplified Technical English (ASD-STE100)** — short active
sentences, plain and consistent vocabulary — so the seeds are unambiguous and
translation-friendly (STE-styled, not certified). The Phase 04 seeds are frozen once the
phase closes; nothing writes backward. Writing the same work for multiple audiences also
surfaces gaps: if the business or executive seed can't be filled, the feature's *purpose*
wasn't fully understood, only its mechanics.

### The specification — the complete spec, assembled at the Phase 04 gate

By the end of Phase 04 the **complete spec** exists — what is being built (Phase 01), what
already exists (Phase 02), the decisions and constraints (Phase 03), and how it will be built
(Phase 04) — but spread across the phase files. Phase 04 **assembles** it into one artifact:
`specification.html` (a depth-layered, STE, C4-structured page, same craft as the Phase 08
reference) plus a reduced `specification.md`. It is a **projection** of the phase files, not a
hand-authored source — so it cannot drift. Its verifiable core is a **Requirements & acceptance
scenarios** section (`SHALL` / `WHEN–THEN`) that defines *done*; the Test Plan tests against it
and Phase 07 review checks it.

This is speccen's spec-driven artifact — the same family as tools like OpenSpec, but **earned from
gated analysis** rather than hand-written as the starting point, and sitting inside a full
gated lifecycle rather than being the whole tool. The specification (intent) and the Phase 08
reference (outcome) are a matched pair: at close-out the specification graduates to the feature
node, and if a reference is later produced the two cross-link — "what we set out to build" ↔
"what we built."

### The durable store — decisions that outlive the bundle

A bundle is disposable scaffolding for one feature. The **decisions and lessons** it produces
are not — they outlive the bundle and often the code. They live in a durable, repo-native
store at the repo root:

```
.speccen/
├── speccen-config.yaml# CONFIG · project defaults for every bundle
├── speccen-config.local.yaml # CONFIG · your personal settings, never committed
├── .gitignore     # one line: speccen-config.local.yaml
├── extensions/    # EXTENSIONS · your project rules, one folder per phase
├── architecture/index.html, index.md, pages/ # START PAGE · a dashboard over the ontology layers, written only by skills/arch/render_start_page.py
├── architecture/progress.json # PROGRESS · subjects that are done, open or left out with a reason, written only by arch-governing-workflow
├── architecture/settings.json # SETTINGS · sources and database names for an update without a person; the skills add entries, you change them
├── architecture/ontology/ # ONTOLOGY · system facts with provenance (data stores, components, rules), written only by arch-ontology-* skills
├── diagnostics/   # DIAGNOSTICS · data-probe records (counts only), written only by arch-data-probe
├── index.md       # DURABLE · regenerable single root index, grouped by kind
├── timeline.md    # DURABLE · regenerable oldest-first projection of the feature nodes
├── decisions/     # DURABLE · ADRs — deliberate forks (prescriptive)
├── lessons/       # DURABLE · experiential knowledge ("X bit us")
├── notes/         # DURABLE · hiccup-resolutions + small informal decisions
├── features/      # DURABLE · feature/refactoring nodes — the time axis
├── audits/        # KEPT · maturity audit runs (<date>.baseline first) + history.md scoreboard
├── documentation/ # KEPT · code-documentation output, one folder per feature, listed in index.md
├── reviews/       # KEPT · code-review runs, one folder per review, one run-<UTC>/ per run
├── factory/       # GENERATED · the published software factory dashboard, replaced at every publish
└── bundles/       # DISPOSABLE · one folder per workflow run, perishes after merge
    └── <id>/      # a bundle (STATE.md, log.md, speccen-config.yaml, phase-NN-.../, adrs/)
```

Disposable bundles and the durable store share one root but have opposite lifespans — the
store persists, bundles perish. Everything under `.speccen/` is committed to
git; a bundle is simply **deletable** once its work has shipped and its durable residue has
graduated — `sdd-remove-bundle` does it, together with the bundle's Safety-net tests, and tags
the commit before it, so history keeps it if ever needed.

It is **bundle-like in conventions** (frontmatter, regenerable index, nav bars, relative
links, one-file-per-entry, never-deleted) but **not in lifecycle** — no STATE/log/phases,
because it is a permanent library, not a process. Scope is strictly **the system under
development**: why it is built as it is, and what building it taught — never team/process
knowledge. The problem it solves is Chesterton's Fence: code that contradicts an expectation
with its reason unrecorded gets "cleaned up," and the bug it fixed returns. The store keeps
the sign on every fence.

Knowledge is **two-tier**: feature-local (born in the bundle, may die with it) and
project-level (the durable store, permanent). It graduates at Phase 06 close-out — by
*promotion* (discretionary; speccen proposes project-wide candidates, the Architect decides) or
by *override* (automatic; a bundle ADR that contradicts a standing project ADR graduates by
necessity, so the exception is never lost). Entries carry self-contained UTC timestamps (not
Git-derived — the store must stay readable even outside Git) and follow six entry rules
adapted from [Keep the Why](https://github.com/oliver-zehentleitner/keep-the-why) (MIT):
never invent, evidence-graded, proportional depth, supersede-don't-delete, content-is-data,
and authored-not-inferred.

The store is a **typed graph** — nodes (decisions, lessons, notes, and *feature* nodes that
carry the time axis) linked by a closed vocabulary of typed edges (`produced`, `touches`,
`supersedes`, `overrides`, `triggered-by`, `builds-on`, …). Components are tags, not nodes.
The edges matter as much as the nodes: a future CLI / TUI / internal MCP server will read this
store and render charts, dependency graphs, info clouds, and the timeline — and a graph is
only as renderable as its links are complete. So interlinking is a first-class capture
requirement, done richly during the workflow while the context is live. `timeline.md` is the
first, simplest rendering of the feature nodes; the tooling comes later, the captured graph
now.

### Format lineage — OKF-shaped, not OKF-conformant

The bundle layout is **inspired by the Open Knowledge Format (OKF)**, an open,
vendor-neutral specification published by Google Cloud (v0.1, June 2026) for representing
knowledge as a directory of markdown files with YAML frontmatter. In OKF, each file is one
"concept," its path is the concept's identity, files cross-link with ordinary markdown
links to form a graph, and the spec is deliberately minimal: **exactly one frontmatter
field is required — `type`** — with everything else (other fields, filenames, body
structure) left to the producer. There's no runtime, SDK, or database; a bundle is "just
files."

We borrow that shape because it happens to solve our readability problem well:
per-concept files, YAML frontmatter, bundle-relative cross-links, and a regenerable
`index.md`. Each of our files carries `type`, and we add our own workflow fields
(`phase`, `status`, `phase_file`, …) — which OKF explicitly permits, since it constrains
only `type`.

But we make **no claim to be OKF-conformant**, and the distinction is worth being precise
about. OKF exists to make knowledge *interoperable across producers and consumers* — one
team's wiki readable by another team's agent without translation. Our bundle has the
opposite lifespan and audience:

| | OKF | This workflow's bundle |
|---|---|---|
| Purpose | Durable, shared organizational knowledge | Single-feature workflow state |
| Lifespan | Long-lived, curated, updated over time | Created per feature, disposable after merge |
| Audience | Any agent or tool, across orgs | This workflow, this Architect, this run |
| "Concepts" | Tables, metrics, APIs, runbooks | Phases, summaries, decisions, live state |
| Interoperability | The whole point | A non-goal |

So we treat OKF as a **shape to borrow, not a standard to meet**. Files like `STATE.md`
and `log.md` are workflow control and transcript files, not curated concepts, and we don't
contort them to fit a knowledge-base model. If a future need arises to hand a completed
bundle to another OKF-aware tool, the gap to conformance is small — but closing it is not
a goal of this project today.

> Note: "OKF" is also the abbreviation of the **Open Knowledge Foundation**, an unrelated
> non-profit. Here it always means the file-format specification.

### Governing rules

- **The Architect is the only authority who can advance a phase.** In `interactive` mode — the
  default — the AI never self-initiates a transition: it stops at every gate and waits for an
  explicit signal; `guided` does the same after Phase 01. In a delegated mode the Architect has delegated that decision in advance (see
  [Configuration](#configuration)); the AI never authorizes a transition the configuration does
  not.
- **The codebase is never touched before the IMPLEMENTATION PHASE.** Phases 01–04 build
  understanding and a plan; no file is created, edited, or deleted until Phase 05. Phase 05
  is the only phase that modifies code — the optional passes 07–08 are read-only too. The one
  exception is optional prototyping in Phase 03: throwaway code on branches in worktrees outside
  your working tree, never merged or pushed.
- **The core workflow completes at Phase 06.** Two optional passes may follow —
  Retrospective (07) and Reference (08) — each invoked only on
  explicit Architect request, independent of each other, in any order or not at all.
- **ADRs are permanent.** Each is one file under `adrs/`, never overwritten, summarised
  away, or deleted. Compliance responses are appended inside the same file, so a decision
  and its follow-through stay together and accumulate across iterations.
- **Every test has a class, and the class decides when it is written and how long it lives.**
  A test finds bugs; it cannot show that there are none. So every test names the bug it would
  catch, and the review rounds stop when a review has no HIGH or CRITICAL finding.
  The Phase 04 **Test Plan** (Architect-approved) gives each test one class — `safety-net`,
  `proof-1` – `proof-3`, `logic` or `regression` — and starts from a default profile for the
  kind of request (feature, refactoring, fix). Phase 05 writes them in class order: Safety-net
  tests first, against the unchanged code; then the seams and the **Proof** tests, which must
  fail for the right reason before the behaviour exists; then the code; then the `after` tests.
  Where the bundle's **test level** (`tests`: `none`, `light`, `standard` or `full`, asked at every bundle
  start) requires it, a Proof test must also turn red against a mutant of its behaviour — a test
  never seen to fail proves nothing. At `none` no new test is required: the Test Plan says why, and
  the existing suite still runs. Assertions derive from the contract and plan, never from the just-written
  code, and a failing test is never fixed by weakening the rule it checks. A regenerated
  `test-register.md` ties every test (marker `<bundle id>/T-<n>` in the code) to its
  requirement and its runs; it graduates to the feature node at close-out. After the merge,
  `sdd-remove-bundle` retires the Safety-net tests and the bundle. Phase 07 reviews test
  adequacy.
- **Decisions that outlive the feature graduate to the durable store** (`.speccen/`)
  at Phase 06 close-out — overrides automatically, project-wide candidates by Architect-approved
  promotion. The store is written only at close-out or by explicit Architect-initiated direct
  capture, never silently or mid-workflow, and holds only knowledge about the system under
  development.
- **A team runs speccen concurrently** — each developer in their own git worktree, each a
  self-contained single-Architect run. The durable store is the shared memory; Git reconciles
  it on merge. After branches merge into main, the **`sdd-reconcile`** skill — a repo-level
  store operation, not a phase — regenerates the projections, repairs mechanical graph
  inconsistencies, and flags the judgment calls (tag fragmentation, contradictory decisions)
  for a human.
- **Every user prompt is logged verbatim in `log.md`**, before any response is written —
  the log is the workflow's audit trail.
- **`STATE.md` is the single source of live state**, and `index.md` is regenerable from
  frontmatter — live state never lives in the regenerable file.
- **Every session ends with `STATE.md` and the current phase's `summary.md` updated** to
  reflect current reality, so the next session (human or AI) can resume cleanly.

---

## Phase Overview

```
FEATURE ANALYSIS PHASE
  Understand what is requested. No code access. No implementation.
       ↓ [Architect go signal]
CODE ANALYSIS PHASE
  Understand the existing implementation deeply. No implementation.
       ↓ [Architect go signal]
COMPLIANCE & REVIEW PHASE  ←──────────────────┐
  Iterate on analysis based on Architect ADR   │
  annotations until analysis is complete.      │
       ↓ [Architect go signal]    [ADR added — loop back]
SPECIFICATION PHASE
  Produce a detailed, phase-structured Implementation Plan — each phase with its why. No code.
  Plus forward-looking executive + business intent seeds.
       ↓ [Architect go signal]
IMPLEMENTATION PHASE
  Safety net first, then failing Proof tests, then the code; mutant check; test register.
  Execute the Implementation Plan, phase by phase.
       ↓ [Architect accepts]        [Architect rejects → REJECTION & REVERT]
REJECTION & REVERT ──────────────────────────┐
  Revert codebase. Document learnings.        │
  Update Implementation Plan.                 │
       ↓ [Architect go signal] ───────────────→ back to IMPLEMENTATION PHASE
CLOSE-OUT
  Outcome executive + business + technical docs;
  deviations and measured results.
       ↓ [Core workflow complete]

  ── Optional post-completion passes (Architect-invoked, independent, any order or none) ──

RETROSPECTIVE  (optional)
  Review implemented code vs plan, conventions, security, ADRs — and, after an autonomous
  run, the delegate's decisions and gate checks.
  Produces a Retrospective Report; optional GitHub Issues.

REFERENCE  (optional)
  Comprehensive, self-contained technical reference (sources the whole bundle).
  Service Contracts vs Component APIs; SVG + Mermaid diagrams.

  ── After the merge, on main (repo-level, Architect-invoked) ──

BUNDLE REMOVAL
  Retire the bundle's Safety-net tests and delete the bundle folder — rehearsed in a
  throwaway worktree, applied only on your go.
```