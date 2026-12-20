"""Jira connector: the configured projects' issues via `orca jira search --json`. Read-only."""
import datetime
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from factory import envelope  # noqa: E402

PAGE_CAP = 100  # orca jira search returns at most 100 rows, whatever --limit says
DONE_CATEGORIES = {"done"}


def orca_search(jql):
    result = subprocess.run(["orca", "jira", "search", jql, "--limit", "1000", "--json"],
                            capture_output=True, text=True, encoding="utf-8", shell=(os.name == "nt"))
    if result.returncode != 0:
        raise RuntimeError(f"orca jira search failed: {result.stderr.strip()[:300]}")
    data = json.loads(result.stdout)
    if not data.get("ok", True):
        raise RuntimeError(f"orca jira search error: {str(data)[:300]}")
    return data.get("result", [])


def search_windowed(search, base_jql, start, end, depth=0):
    """Run base_jql per updated-date window; halve any window that hits the page cap."""
    jql = f'{base_jql} AND updated >= "{start.isoformat()}" AND updated < "{end.isoformat()}"'
    rows = search(jql)
    if len(rows) < PAGE_CAP or (end - start).days <= 1 or depth > 12:
        return rows
    mid = start + datetime.timedelta(days=(end - start).days // 2)
    return search_windowed(search, base_jql, start, mid, depth + 1) + \
        search_windowed(search, base_jql, mid, end, depth + 1)


def _is_subtask(raw):
    issue_type = raw.get("issueType") or {}
    return bool(issue_type.get("subtask")) or "sub" in issue_type.get("name", "").lower()


def _issue(raw):
    status = raw.get("status") or {}
    parent = raw.get("parent") or {}
    assignee = raw.get("assignee") or {}
    return {
        "key": raw["key"].upper(),
        "type": (raw.get("issueType") or {}).get("name", "Unknown"),
        "title": raw.get("title") or raw.get("summary") or "",
        "status": status.get("name", ""),
        "statusCategory": status.get("categoryName", ""),
        "sprint": None,
        "epic": parent.get("key") if parent.get("issueTypeName") == "Epic" else None,
        "parent": parent.get("key"),
        "assignee": assignee.get("displayName") if isinstance(assignee, dict) else None,
        "created": raw.get("createdAt") or raw.get("created") or "",
        "updated": raw.get("updatedAt") or raw.get("updated") or "",
        "resolved": raw.get("resolvedAt") or raw.get("resolved"),
        "labels": list(raw.get("labels") or []),
        "labelHistory": [],
    }


def collect(cfg, from_, lookback_from, search=orca_search):
    issues = {}
    start = datetime.date.fromisoformat(lookback_from[:10]) if lookback_from[:4].isdigit() else datetime.date(2000, 1, 1)
    end = datetime.date.today() + datetime.timedelta(days=1)
    jira = cfg["jira"]
    projects = ", ".join(jira["projectKeys"])
    release_task = re.compile(jira.get("releaseTaskPattern", r"^\s*Release Sprint\s+(\d+)"), re.IGNORECASE)
    rows = search(jira["backlogJql"])
    if len(rows) >= PAGE_CAP:
        rows = search_windowed(search, jira["backlogJql"], datetime.date(2015, 1, 1), end)
    backlog_count = len(rows)
    rows += search_windowed(search, f"project in ({projects}) AND issuetype not in subTaskIssueTypes()", start, end)
    backlog_keys = set()
    for raw in rows[:backlog_count]:
        backlog_keys.add(raw["key"].upper())
    for raw in rows:
        issue = _issue(raw)
        issue["backlog"] = issue["key"] in backlog_keys
        if not _is_subtask(raw):  # sub-tasks are never board items
            issues.setdefault(issue["key"], issue)
    pipeline = set(cfg["stageLabels"]) | set(cfg["environmentDeployLabels"].values()) | set(cfg["markerLabels"])
    in_use = any(set(i["labels"]) & pipeline for i in issues.values())
    release_tasks = []
    release = [i for i in issues.values() if release_task.match(i["title"])]
    sub_rows = search(f'parent in ({", ".join(i["key"] for i in release)})') if release else []
    subtasks = [_issue(r) for r in sub_rows]  # only for the release task's progress, never board items
    for issue in release:
        m = release_task.match(issue["title"])
        if m:
            subs = [{"key": s["key"], "title": s["title"],
                     "done": s["statusCategory"].lower() in DONE_CATEGORIES}
                    for s in subtasks if s.get("parent") == issue["key"]]
            release_tasks.append({"key": issue["key"], "title": issue["title"], "sprint": int(m.group(1)),
                                  "subtasks": sorted(subs, key=lambda s: s["key"])})
    items = sorted(issues.values(), key=lambda i: i["key"])
    return envelope.make("jira", from_, lookback_from, items, [],
                         extra={"releaseTasks": sorted(release_tasks, key=lambda r: r["sprint"]),
                                "pipelineLabelsInUse": in_use})


if __name__ == "__main__":
    from connectors import common
    sys.exit(common.main("jira", collect))
