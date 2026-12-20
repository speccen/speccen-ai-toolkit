---
name: software-factory-azdo-connector
description: Software factory connector for Azure DevOps. Reads pull requests, release and integration runs with per-environment stage results, master-data runs and pending approvals into one JSON data set. Read-only. Use when the software-factory-dashboard skill gathers its data, or when asked to refresh the Azure DevOps data set.
---

# Software Factory — Azure DevOps connector

Builds its own data set. Never reads another connector's file. Never writes to Azure DevOps.

    python3 <skill-folder>/../engine/connectors/azdo_connector.py [--config <path>] [--period <days>]

Prerequisite: the Azure CLI with the `azure-devops` extension, signed in with read access to the
configured project. The Azure DevOps MCP server has no build-timeline call, and per-environment stage
results live in the timeline, so the script uses `az repos pr list` and `az devops invoke` — GET only;
it refuses any other `az` command.

- Pipelines (`azdo.softwareDefinitions`, `azdo.dataDefinitions`): definition id → display name.
- Stages are matched by name with `azdo.softwareStagePattern` and `azdo.dataStagePattern`, each with a
  named group `env` that must be one of the configured `environments` codes. A pending stage with an
  open `Checkpoint.Approval` is `waitingForApproval` and is listed in `pendingApprovals`.
- PRs: created in the look-back window or still active; keys from title and source branch; `mergeSha` is
  the last merge commit of a completed PR.
