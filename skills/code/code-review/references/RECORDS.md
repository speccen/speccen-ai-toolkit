# Records — the schema of a review run

**Applies when:** writing or reading `run.json`, `coverage-ledger.json`, `findings.json` or `resolution.json`, and when `review_tool.py validate` reports a breach. This file is the schema; `scripts/review_tool.py validate` enforces it, rule by rule (V-1 …).

Every run folder `.speccen/reviews/<id>/run-<YYYYMMDDTHHMMSSZ>/` holds three JSON files, written
as UTF-8, and a fourth, `resolution.json`, when the Resolution domain is selected. `review.html` (the report) and `review.md` (its Markdown version) are derived from them by
`review_tool.py render` and are never edited by hand. Paths in the records are repository-relative, with `/` separators.

## `run.json`

| Field | Type | Values / rule |
|---|---|---|
| `run_id` | string | `run-YYYYMMDDTHHMMSSZ` (UTC); equals the folder name (V-1) |
| `review_id` | string | `<prefix>.<name_snake_case>`; the parent folder's name |
| `name` | string | the review name as given |
| `scope` | object | `kind` (`branch`, `uncommitted`, `pr`, `paths`, `range`), `base` (string or null), `head` (string or null), `paths` (list of strings) |
| `profile` | string | `quick`, `standard`, `deep` (V-2) |
| `domains_selected` | list of strings | each a domain with a package under `references/domains/` (V-3) |
| `domains_unavailable` | list of strings | domains this version does not have; listed in the coverage statement |
| `isolation` | string | `subagents` or `none` (V-4) |
| `prior_run` | string or null | the `run_id` of the newest earlier run in the same review folder that has a `findings.json` |
| `blueprint` | object or null | `kind` (`bundle`, `feature`, `analysis`, `path`), `path` |
| `companions` | object | per domain, the list of companion files Recon selected |
| `run_status` | string | `in_progress`, `complete`, `incomplete` (V-5) |
| `incomplete_reason` | string or null | required when `run_status` is `incomplete` (V-5) |
| `assessment` | string | `open`, `approved`, `changes_requested`, `rejected` (V-6) |
| `assessed_by` | string or null | the person who set the assessment; null while it is `open` (V-6) |

## `coverage-ledger.json`

`{ "units": [ … ] }`. One unit per changed unit × selected domain × check class. In the `quick`
profile, one unit per changed file × selected domain, with `check_class` `*`.

| Field | Type | Values / rule |
|---|---|---|
| `unit_id` | string | unique in the ledger (V-10) |
| `changed_unit` | object | `path` (string), `symbol` (string or null) |
| `domain` | string | one of `run.json` → `domains_selected` (V-11) |
| `check_class` | string | an id listed in `references/domains/<domain>/CLASSES.md`; `*` only when `profile` is `quick` (V-12) |
| `status` | string | `planned`, `covered`, `candidate`, `not_applicable`, `out_of_scope`, `deferred`, `blocked` (V-13) |
| `reason` | string or null | required for `not_applicable`, `out_of_scope`, `deferred`, `blocked`: the source fact that excludes the unit (V-14) |
| `reviewed_paths` | list of strings | what the reviewer read |
| `fingerprints` | list of strings | the records this unit produced |
| `reviewer` | string or null | the reviewer's agent id |

A run whose `run_status` is `complete` has no `planned` unit (V-15).

## `findings.json`

`{ "records": [ … ], "resolved": [ … ] }`.

### Fields of every record

| Field | Type | Values / rule |
|---|---|---|
| `fingerprint` | string | `<check_class>:<path>:<slug>`; unique in the run (V-20); stable across runs for the same root cause |
| `verdict` | string | `confirmed`, `needs_validation`, `rejected`, `consider` (V-21) |
| `domain` | string | as in the ledger |
| `check_class` | string | as in the ledger |
| `title` | string | one line |
| `description` | string | what is wrong, in plain words |
| `reference` | object | `kind` (`requirement`, `scenario`, `adr`, `rule`, `pattern`, `boundary`, `failure-mode`, `contract`), `source` (path or id; for `pattern`, the cited sibling files and lines), `quote` (the exact text) |
| `location` | list | one or more `{path, line_start, line_end}`, with `1 <= line_start <= line_end` (V-22) |
| `evidence` | list | one or more `{path, line, quote}` (V-22) |
| `reviewer` | string | the agent id that raised the candidate |
| `verifier` | string | the agent id that gave the verdict; never equal to `reviewer` (V-23) |
| `unit_ids` | list of strings | at least one; each a `unit_id` in the ledger (V-24) |
| `prior` | object | `run` (string or null), `status` (`new`, `open`, `regressed`) |

### What each verdict must and must not have (V-25)

| Verdict | Must have | Must not have |
|---|---|---|
| `confirmed` | `consequence` {`who`, `what`, `condition`}; `severity` (`critical`, `high`, `medium`, `low`, `info`); `severity_basis`; `fix` {`invariant`, `change`, `test`} | `missing_fact`, `validation_plan`, `reason`, `note` |
| `needs_validation` | `consequence`; `missing_fact`; `validation_plan` | `severity`, `severity_basis`, `fix`, `reason`, `note` |
| `rejected` | `reason` | `severity`, `severity_basis`, `consequence`, `fix`, `missing_fact`, `validation_plan`, `note` |
| `consider` | `note` | `severity`, `severity_basis`, `consequence`, `fix`, `missing_fact`, `validation_plan`, `reason` |

### Links (V-26, V-27)

- Every ledger unit with status `candidate` is named in some record's `unit_ids` (V-26).
- A unit's `domain` equals the domain of every record that names it (V-27).

### Inferred rules (V-28)

A `pattern` reference is a convention inferred from the code, not a written rule: its `source`
cites at least two sibling files that follow it. A `confirmed` record with a `pattern` reference
has severity `low` or `info`, never higher (V-28).

### `resolved` entries and re-runs (V-30, V-31)

Each entry: `fingerprint`, `prior_run`, `evidence` (why the prior record no longer holds: the
changed lines, or the fix commit).

When `run.json` → `prior_run` is set, the validator reads `../<prior_run>/findings.json`. A fingerprint that starts with `plan-conformance.` (a run from before the domain became Resolution) is the same record as the fingerprint with `resolution.` in its place. Every
prior record with verdict `confirmed` or `needs_validation` must appear in this run, either in
`records` (same fingerprint, `prior.status` `open` or `regressed`) or in `resolved` (V-30). A
`resolved` fingerprint must exist in the prior run (V-31).

## `resolution.json`

Written when `domains_selected` names `resolution`; then it is required (V-40). It holds the
intent that Recon found ([domains/resolution/INTENT.md](domains/resolution/INTENT.md)) and the
status of every intent item.

| Field | Type | Values / rule |
|---|---|---|
| `intent_sources` | list | each `{id, kind, ref}`: `id` unique (`S-<n>`); `kind` `bundle`, `feature`, `analysis`, `path`, `pr`, `issue`; `ref` the path, PR number or issue number (V-41) |
| `items` | list | one per intent item, below |

Each item:

| Field | Type | Values / rule |
|---|---|---|
| `id` | string | unique (`I-<n>`) (V-42) |
| `source` | string | an `intent_sources` id (V-42) |
| `quote` | string | the exact text of the item (V-42) |
| `kind` | string | `feature`, `fix`, `refactoring` (V-43) |
| `status` | string | `resolved`, `partly`, `not`, `unknown` (V-44) |
| `evidence` | list | `{path, line, quote}`; at least one when `status` is `resolved` (V-45) |
| `fingerprints` | list of strings | at least one when `status` is `partly` or `not`, each a `confirmed` or `needs_validation` record of domain `resolution` (V-46) |
| `missing_fact` | string or null | required when `status` is `unknown` (V-47) |

`render` writes a `## Resolution` section from this file, after Coverage and before Findings.

## Exit codes of `validate`

- `0` — no breach.
- `1` — one or more breaches. Each is one line: `V-<n> <file>: <message>`.
- `2` — a file is missing, is not UTF-8, or is not JSON.
