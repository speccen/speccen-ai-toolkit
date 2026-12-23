---
name: software-factory-speccen-connector
description: Software factory connector for speccen. Reads speccen bundles (phase, mode, phase timestamps, pending Architect action) per Jira key from the tracked branches via git into one JSON data set. Read-only. Use when the software-factory-dashboard skill gathers its data, or when asked to refresh the speccen data set.
---

# Software Factory — speccen connector

Builds its own data set. Never reads another connector's file.

    python3 <skill-folder>/../engine/connectors/speccen_connector.py [--config <path>] [--period <days>]

- Reads `.speccen/bundles/*/STATE.md`, `log.md` and `speccen-config.yaml` from each tracked branch with
  `git ls-tree` and one `git cat-file --batch` — never from the working tree.
- Phase from STATE.md "Current Phase" (01 Feature analysis … 08 Reference); mode from the bundle's
  `speccen-config.yaml`, else `.speccen/speccen-config.yaml` (`interactive`, `guided`, `supervised`,
  `autonomous` or `factory`; any other value, such as an older name, counts as `interactive`); phase
  history = the first time each phase appears in `log.md`. A bundle on several branches is shown once,
  with its most advanced phase.
- The Jira key comes from the bundle folder name (`<KEY>.<slug>`); bundles without a key go to `unkeyed`.
