"""Azure DevOps connector: PRs, release/integration runs with per-stage results, data runs, pending approvals.

Read-only. Uses the Azure CLI (`az repos pr list`, `az devops invoke` GET) with the machine's signed-in
account: the Azure DevOps MCP server has no build-timeline call, and the per-environment stage results
live in the timeline.
"""
import concurrent.futures
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from factory import envelope, keys  # noqa: E402

RESULT_MAP = {"succeeded": "succeeded", "succeededWithIssues": "succeeded", "failed": "failed",
              "canceled": "canceled", "skipped": "skipped", "abandoned": "canceled"}


def az(args):
    """Run an allow-listed, read-only az command and return parsed JSON."""
    if args[:3] == ["repos", "pr", "list"]:
        pass
    elif args[:2] == ["devops", "invoke"] and "--http-method" not in args and "--in-file" not in args:
        pass
    else:
        raise ValueError(f"az command not allowed for the connector: {args[:4]}")
    result = subprocess.run(["az", *args, "-o", "json"], capture_output=True, text=True, encoding="utf-8",
                            shell=(os.name == "nt"), timeout=180)
    if result.returncode != 0:
        raise RuntimeError(f"az {' '.join(args[:3])} failed: {result.stderr.strip()[:300]}")
    return json.loads(result.stdout or "null")


def _branch(ref):
    return (ref or "").replace("refs/heads/", "")


def _prs(cfg, lookback_from, run):
    a = cfg["azdo"]
    kp = keys.from_config(cfg)
    rows = run(["repos", "pr", "list", "--org", a["org"], "--project", a["project"], "--repository",
                a["repository"], "--status", "all", "--top", "500"])
    prs = []
    for r in rows or []:
        created = r.get("creationDate") or ""
        if r.get("status") != "active" and created[:10] < lookback_from[:10]:
            continue
        found = keys.extract_keys(f"{r.get('title', '')} {r.get('sourceRefName', '')}", kp)
        merge = (r.get("lastMergeCommit") or {}).get("commitId") if r.get("status") == "completed" else None
        prs.append({
            "id": r["pullRequestId"], "title": (r.get("title") or "")[:200], "keys": found,
            "source": _branch(r.get("sourceRefName")), "target": _branch(r.get("targetRefName")),
            "status": r.get("status", "active"), "isDraft": bool(r.get("isDraft")), "created": created,
            "closed": r.get("closedDate"), "mergeSha": merge,
            "author": (r.get("createdBy") or {}).get("displayName", ""),
            "reviewers": [{"name": v.get("displayName", ""), "vote": int(v.get("vote", 0))}
                          for v in r.get("reviewers", [])],
        })
    return prs


def _invoke(cfg, area, resource, route, query, run):
    a = cfg["azdo"]
    args = ["devops", "invoke", "--org", a["org"], "--area", area, "--resource", resource,
            "--route-parameters", *route, "--api-version", "7.1"]
    if query:
        args += ["--query-parameters", *query]
    return run(args)


def _builds(cfg, lookback_from, run):
    a = cfg["azdo"]
    ids = ",".join(list(a["softwareDefinitions"]) + list(a["dataDefinitions"]))
    route = [f"project={a['project']}"]
    done = _invoke(cfg, "build", "builds", route,
                   [f"definitions={ids}", f"minTime={lookback_from}", "$top=500"], run) or {}
    running = _invoke(cfg, "build", "builds", route,
                      [f"definitions={ids}", "statusFilter=inProgress,notStarted", "$top=50"], run) or {}
    seen, builds = set(), []
    for b in (done.get("value") or []) + (running.get("value") or []):
        if b["id"] not in seen:
            seen.add(b["id"])
            builds.append(b)
    return builds


def _stages(timeline, patterns, env_codes):
    """[(env, stage name, result, finished)] from a build timeline; patterns name the env group."""
    records = (timeline or {}).get("records") or []
    children = {}
    for r in records:
        children.setdefault(r.get("parentId"), []).append(r)

    def approval_waiting(record_id):
        stack = list(children.get(record_id, []))
        while stack:
            r = stack.pop()
            if r.get("type") == "Checkpoint.Approval" and r.get("state") == "inProgress":
                return True
            stack.extend(children.get(r.get("id"), []))
        return False

    out = []
    for r in records:
        name = r.get("identifier") or r.get("name") or ""
        m = next((p.match(name) for p in patterns if p.match(name)), None)
        if r.get("type") != "Stage" or not m or m.group("env") not in env_codes:
            continue
        state = r.get("state")
        if state == "completed":
            result = RESULT_MAP.get(r.get("result") or "", "failed")
        elif approval_waiting(r["id"]):
            result = "waitingForApproval"
        else:
            result = "inProgress" if state == "inProgress" else "pending"
        out.append((m.group("env"), name, result, r.get("finishTime")))
    return out


def collect(cfg, from_, lookback_from, run=az):
    a = cfg["azdo"]
    prs = _prs(cfg, lookback_from, run)
    builds = _builds(cfg, lookback_from, run)
    route = lambda b: [f"project={a['project']}", f"buildId={b['id']}"]  # noqa: E731
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.get("timelineWorkers", 6)) as pool:
        timelines = list(pool.map(lambda b: _invoke(cfg, "build", "timeline", route(b), None, run), builds))
    software, data, approvals = [], [], []
    patterns = [re.compile(a["softwareStagePattern"]), re.compile(a["dataStagePattern"])]
    env_codes = {e["code"] for e in cfg["environments"]}
    for b, timeline in zip(builds, timelines):
        definition = str(b["definition"]["id"])
        stages = _stages(timeline, patterns, env_codes)
        run_record = {"runName": b.get("buildNumber", str(b["id"])),
                      "queuedBy": (b.get("requestedFor") or {}).get("displayName"),
                      "stages": [{"env": env, "result": result, "finished": finished}
                                 for env, _kind, result, finished in stages]}
        if definition in a["dataDefinitions"]:
            data.append(run_record)
            pipeline = a["dataDefinitions"][definition]
        else:
            run_record.update({"pipeline": a["softwareDefinitions"].get(definition, definition),
                               "sourceBranch": _branch(b.get("sourceBranch")), "sourceSha": b.get("sourceVersion", "")})
            run_record = {"pipeline": run_record["pipeline"], **run_record}
            software.append(run_record)
            pipeline = run_record["pipeline"]
        for env, kind, result, _ in stages:
            if result == "waitingForApproval":
                approvals.append({"pipeline": pipeline, "runName": run_record["runName"], "stage": kind, "env": env,
                                  "approvers": ["approvers (Azure DevOps)"]})
    items = {}
    for pr in prs:
        for k in pr["keys"]:
            items.setdefault(k, {"key": k, "prs": []})["prs"].append(pr["id"])
    return envelope.make("azdo", from_, lookback_from, sorted(items.values(), key=lambda i: i["key"]), [],
                         extra={"prs": prs, "softwareRuns": software, "dataRuns": data,
                                "pendingApprovals": approvals})


if __name__ == "__main__":
    from connectors import common
    sys.exit(common.main("azdo", collect))
