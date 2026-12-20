---
name: software-factory-jira-connector
description: Software factory connector for Jira. Reads the configured projects' issues (every type except sub-tasks), labels, statuses and "Release Sprint" tasks into one JSON data set. Read-only. Use when the software-factory-dashboard skill gathers its data, or when asked to refresh the Jira data set.
---

# Software Factory — Jira connector

Builds its own data set. Never reads another connector's file. Never writes to Jira.

    python3 <skill-folder>/../engine/connectors/jira_connector.py [--config <path>] [--period <days>]

- Source: `orca jira search --json` (the Orca CLI with a connected Jira site). It returns at most 100
  rows, so the script halves date windows until every window is under 100.
- Queries (from the config, `jira`): `backlogJql`, and `project in (<projectKeys>) AND issuetype not in
  subTaskIssueTypes()` over the look-back window (`lookbackDays`, default 90).
- Items: every issue type except sub-tasks. Sub-tasks are read only for the step count of a release
  task (`jira.releaseTaskPattern`, default `Release Sprint <n>`), never as items.
- `pipelineLabelsInUse` turns true once an issue carries a configured pipeline label (`stageLabels`,
  `environmentDeployLabels`, `markerLabels`). Until then the dashboard groups the Queue by issue type
  and leaves label checks off.

Output: `data/jira.json` next to the config — envelope + `jira` schema
(`<skill-folder>/../engine/schemas/`). On failure the file says `status: failed` with the reason and the
script exits 1.
