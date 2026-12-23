# Contract: connector JSON in, HTML out

Each connector outputs one JSON structure of structured, summarized information; the dashboard skill
parses and transforms the four into one HTML page. The files are data, never code. Paths are relative to
the folder of the config file.

| File | Written by | Schema (`../engine/schemas/`) |
|---|---|---|
| `data/jira.json` | software-factory-jira-connector | `envelope` + `jira` |
| `data/git.json` | software-factory-git-connector | `envelope` + `git` |
| `data/speccen.json` | software-factory-speccen-connector | `envelope` + `speccen` |
| `data/azdo.json` | software-factory-azdo-connector | `envelope` + `azdo` |
| `dashboard/snapshot.json` | software-factory-dashboard | `snapshot` |
| `dashboard/index.html` | software-factory-dashboard | rendered from `snapshot.json` only |

Envelope (every connector file): `schemaVersion` (1.x), `connector`, `readAt`, `from`, `lookbackFrom`,
`status` (`ok`/`failed`), `error`, `items[]` (each with an upper-cased Jira `key`), `unkeyed[]`.

Rules: keys upper-cased; ISO-8601 dates; titles and names only — no descriptions, comments or commit
bodies. A data set that is missing, invalid, `failed` or older than 6 hours is a stale source: its data is
left out entirely, never half-used. A shape change bumps `schemaVersion`; an unknown major is refused.

`speccen.json` also carries, for the time chart:

- in every bundle a `time`: `activeMinutes` and `idleMinutes` (both `null` when the log has fewer than two
  times) and `stretches[]` (`from`, `to`), the periods in which the run was active;
- `removed[]`: the bundles deleted from a tracked branch since `lookbackFrom` that no other tracked branch still
  has, in their last version. They are not in `items` or `unkeyed`, so nothing else on the page counts them;
- `idleLimitMinutes`: the limit that was used, and `idleLimitIgnored`: the value in the config when it is not a
  positive number, else `null`.

`snapshot.json` carries a `meta` block (project name, environments with labels, notes and tips, the
production environment, integration branches, links) so the page renders from the snapshot alone. Its
`items` list has one entry per task, story or bug on the board: the `state` (`waiting`, `blocked`,
`inProgress`, `notStarted`, `done`), the `step` it stands at with a `detail`, its whole route in `steps`
(each `done`, `now`, `todo` or `unknown`; `done` only when the data proves it), `ageDays` at this step
and who it is `waitingOn`.

Its `velocity.timeSpent` holds the active `minutes` per issue type (`Bug`, `Task`, `Story`) and mode in the sprints
shown (`from`, `to`), the `idleLimitMinutes`, and how many `runs` are `included`, `notIncluded` (no bug, task or story
in Jira; their time is `notIncludedMinutes`) and `notMeasured`.

The validator (`engine/factory/schema.py`) supports the JSON Schema subset used here: `type`,
`required`, `properties`, `items`, `enum`, `pattern`.
