---
name: software-factory-git-connector
description: Software factory connector for git. Reads the commit graph of the tracked branches (integration, intermediate and Jira-key branches) with Jira keys and the Co-Authored-By Claude trailer into one JSON data set. Read-only. Use when the software-factory-dashboard skill gathers its data, or when asked to refresh the git data set.
---

# Software Factory — git connector

Builds its own data set. Never reads another connector's file.

    python3 <skill-folder>/../engine/connectors/git_connector.py [--config <path>] [--period <days>]

- Repository: `repoPath` in the config. The script runs only an allow-list of read commands (`fetch`,
  `rev-list`, `log`, `show`, `ls-tree`, `for-each-ref`, `merge-base`, `rev-parse`, `cat-file`);
  `git fetch` is the only one that touches refs. It never checks out, resets, commits or pushes.
- Tracked branches: `integrationBranches`, `intermediateBranchPatterns`, and every remote branch whose
  name contains a key of `jira.projectKeys`.
- Output: `branches[] {name, role, head}`, `commits[] {sha, parents, date, author, subject, keys,
  claudeCoAuthored}` over the look-back window, and `items[]` per key. Subjects only, never commit bodies.
