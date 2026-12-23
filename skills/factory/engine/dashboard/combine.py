"""Combine the four connector data sets into one snapshot. Pure: no I/O, no git, no network.

Every derived fact (columns, environment ladder, label checks, release cycle, velocity) is
computed here from the data sets alone (owner's rule: connectors gather, the dashboard combines).
"""
import datetime
import re
import statistics

from factory.modes import MODES

# Environment context, set from the config at the start of combine() (combine is not re-entrant).
ENV_ORDER = []          # environment codes, in release-pipeline order
ENV_LABELS = {}         # code → label
PRD = None              # the production environment code
AFTER_PRD = []          # environments after production in the pipeline (e.g. a data acceptance stage)
RELEASE_TASK = None     # compiled jira.releaseTaskPattern


def _set_context(cfg):
    global ENV_ORDER, ENV_LABELS, PRD, AFTER_PRD, RELEASE_TASK
    ENV_ORDER = [e["code"] for e in cfg["environments"]]
    ENV_LABELS = {e["code"]: e.get("label", e["code"]) for e in cfg["environments"]}
    PRD = cfg.get("productionEnvironment") or ENV_ORDER[-1]
    AFTER_PRD = ENV_ORDER[ENV_ORDER.index(PRD) + 1:] if PRD in ENV_ORDER else []
    RELEASE_TASK = re.compile(cfg.get("jira", {}).get("releaseTaskPattern", r"^\s*Release Sprint\s+\d+"),
                              re.IGNORECASE)


def _meta(cfg):
    jira, azdo = cfg.get("jira", {}), cfg.get("azdo", {})
    pr_base = (f"{azdo['org'].rstrip('/')}/{azdo['project']}/_git/{azdo['repository']}/pullrequest/"
               if azdo.get("org") else "")
    return {
        "projectName": cfg.get("projectName", ""),
        "environments": [{"code": e["code"], "label": e.get("label", e["code"]), "note": e.get("note", ""),
                          "tip": e.get("tip", "")} for e in cfg["environments"]],
        "production": PRD,
        "afterProduction": AFTER_PRD,
        "integrationBranches": cfg.get("integrationBranches", []),
        "links": {"jiraBrowse": jira.get("siteUrl", "").rstrip("/") + "/browse/" if jira.get("siteUrl") else "",
                  "pullRequest": pr_base},
    }
PHASE_SHORT = {1: "Analysis", 2: "Code analysis", 3: "Review", 4: "Spec", 5: "Impl", 6: "Close-out",
               7: "Retro", 8: "Reference"}
WAITING_RESULTS = {"pending", "inProgress", "waitingForApproval"}
TIME_TYPES = ("Bug", "Task", "Story")  # the issue types of the time chart: the bugs first, then the rest


# ── time helpers ─────────────────────────────────────────────────────────────

def parse_time(value):
    """ISO-8601 (with Z, +01:00 or +0100) → aware UTC datetime; None when empty/unparseable."""
    if not value:
        return None
    text = value.strip().replace("Z", "+00:00")
    if len(text) >= 5 and text[-5] in "+-" and text[-3] != ":":
        text = text[:-2] + ":" + text[-2:]
    try:
        moment = datetime.datetime.fromisoformat(text)
    except ValueError:
        try:
            moment = datetime.datetime.fromisoformat(text[:10])
        except ValueError:
            return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=datetime.timezone.utc)
    return moment.astimezone(datetime.timezone.utc)


def iso(moment):
    return moment.astimezone(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z") \
        if moment else None


def days_between(start, end):
    return round((end - start).total_seconds() / 86400, 1) if start and end else None


def median(values):
    values = [v for v in values if v is not None]
    return round(statistics.median(values), 1) if values else None


# ── graph ────────────────────────────────────────────────────────────────────

class Graph:
    """The git connector's commit graph. Reachability is computed by walking parent links."""

    def __init__(self, git):
        self.commits = {c["sha"]: c for c in (git or {}).get("commits", [])}
        self._cache = {}

    def known(self, sha):
        return sha in self.commits

    def ancestors(self, sha):
        if sha not in self._cache:
            seen, stack = set(), [sha] if sha in self.commits else []
            while stack:
                current = stack.pop()
                if current in seen:
                    continue
                seen.add(current)
                stack.extend(p for p in self.commits.get(current, {}).get("parents", []) if p in self.commits)
            self._cache[sha] = seen
        return self._cache[sha]

    def reachable(self, start, target):
        """True/False, or None when either commit is not in the graph (never guess)."""
        if not (self.known(start) and self.known(target)):
            return None
        return target in self.ancestors(start)


# ── main entry ───────────────────────────────────────────────────────────────

def combine(data, cfg, now):
    _set_context(cfg)
    period_days = cfg.get("periodDays", 14)
    period_from = now - datetime.timedelta(days=period_days)
    stale = sorted(name for name in ("jira", "git", "speccen", "azdo") if not data.get(name))
    jira, git, speccen, azdo = (data.get(n) or {} for n in ("jira", "git", "speccen", "azdo"))
    graph = Graph(git)
    labels_in_use = bool(jira.get("pipelineLabelsInUse"))

    branches = git.get("branches", [])
    integration = [b for b in branches if b["role"] == "integration"]
    intermediate = [b for b in branches if b["role"] == "intermediate"]
    last_deploy = _last_successful_deploys(azdo, cfg) if azdo else {}

    items = _gather_items(jira, git, speccen, azdo)
    all_records, records, hidden_unknown = [], [], []
    for key, src in sorted(items.items()):
        rec = _build_record(key, src, graph, integration, intermediate, last_deploy, azdo, cfg, now)
        rec["column"] = _place(rec, period_from)
        if not rec["inJira"] or RELEASE_TASK.match(rec["title"] or ""):
            if rec["column"] and not rec["inJira"]:
                hidden_unknown.append(key)
            rec["column"] = None
        all_records.append(rec)
        if rec["column"]:
            rec["labelCheck"] = _label_check(rec, cfg) if labels_in_use else []
            records.append(rec)

    columns = _columns(records, cfg, labels_in_use)
    snapshot = {
        "generatedAt": iso(now),
        "period": {"from": iso(period_from), "to": iso(now), "days": period_days},
        "labelsInUse": labels_in_use,
        "staleSources": stale,
        "readAt": {n: (data.get(n) or {}).get("readAt") for n in ("jira", "git", "speccen", "azdo")},
        "columns": columns,
        "items": _work_items(records, now),
        "needsTeam": _needs_team(records, speccen, azdo, cfg),
        "releaseCycle": _release_cycle(azdo, jira, cfg, now),
        "meta": _meta(cfg),
        "observations": _observations(cfg, azdo, speccen) + ([
            f"{len(hidden_unknown)} Jira keys found in git or pull requests are not in the Jira data "
            "(most likely sub-tasks) and are not shown as items."] if hidden_unknown else []),
    }
    snapshot["velocity"] = _velocity(records, all_records, items, jira, git, speccen, azdo, graph, cfg, now)
    snapshot["kpis"] = _kpis(records, git, azdo, columns, period_from, now)
    snapshot["pipeline"] = _pipeline_strip(columns, now)
    return snapshot


# ── items ────────────────────────────────────────────────────────────────────

def _gather_items(jira, git, speccen, azdo):
    items = {}

    def slot(key):
        return items.setdefault(key, {"jira": None, "bundles": [], "git": None, "prs": []})

    for issue in jira.get("items", []):
        slot(issue["key"])["jira"] = issue
    for bundle in speccen.get("items", []):
        slot(bundle["key"])["bundles"].append(bundle)
    for record in git.get("items", []):
        slot(record["key"])["git"] = record
    for pr in azdo.get("prs", []):
        for key in pr.get("keys", []):
            slot(key)["prs"].append(pr)
    return items


def _build_record(key, src, graph, integration, intermediate, last_deploy, azdo, cfg, now):
    issue = src["jira"] or {}
    git_rec = src["git"] or {"branches": [], "commits": []}
    commits = [s for s in git_rec["commits"] if graph.known(s)]
    commits += [pr["mergeSha"] for pr in src["prs"] if pr.get("mergeSha") and graph.known(pr["mergeSha"])]

    merged_into = [b["name"] for b in integration if any(graph.reachable(b["head"], s) for s in commits)]
    integrated_in = [b["name"] for b in intermediate if any(graph.reachable(b["head"], s) for s in commits)]
    merged_prs = [pr for pr in src["prs"] if pr["status"] == "completed"]
    merge_times = [parse_time(pr.get("closed")) for pr in merged_prs if pr.get("closed")]
    if not merge_times and merged_into:
        merge_times = [parse_time(graph.commits[s]["date"]) for s in commits
                       if any(graph.reachable(b["head"], s) for b in integration)]
    merged_at = max((t for t in merge_times if t), default=None)

    environments, landed_at = {}, {}
    for env in ENV_ORDER:
        deploy = last_deploy.get(env)
        if not azdo or not deploy:
            environments[env] = "unknown" if not azdo else ("no" if commits else "unknown")
            continue
        results = [graph.reachable(deploy["sha"], s) for s in commits]
        if any(r is True for r in results):
            environments[env] = "yes"
            first = next((st for moment, run, st in _successful_stages(azdo.get("softwareRuns", []), env)
                          if any(graph.reachable(run["sourceSha"], c) for c in commits)), None)
            landed_at[env] = (first or {}).get("finished") or deploy["finished"]
        elif not commits or any(r is None for r in results):
            environments[env] = "unknown"
        else:
            environments[env] = "no"

    active_prs = [pr for pr in src["prs"] if pr["status"] == "active"]
    bundle = max(src["bundles"], key=lambda b: b["phase"], default=None)
    last_commit = max((parse_time(graph.commits[s]["date"]) for s in commits), default=None)
    return {
        "key": key,
        "type": issue.get("type", "Unknown"),
        "title": issue.get("title") or (bundle or {}).get("title") or (src["prs"][0]["title"] if src["prs"] else ""),
        "status": issue.get("status"),
        "statusCategory": issue.get("statusCategory"),
        "labels": issue.get("labels", []),
        "inJira": bool(src["jira"]),
        "backlogQuery": bool(issue.get("backlog")),
        "acceptance": issue.get("status") if issue.get("status") in cfg.get("acceptanceStatuses", []) else None,
        "created": issue.get("created"),
        "bundles": [{"bundle": b["bundle"], "phase": b["phase"], "mode": b["mode"], "phaseStatus": b["phaseStatus"],
                     "pendingArchitectAction": b.get("pendingArchitectAction"), "lastUpdated": b.get("lastUpdated")}
                    for b in src["bundles"]],
        "bundleTop": bundle,
        "branches": git_rec["branches"],
        "prs": [{"id": pr["id"], "status": pr["status"], "target": pr["target"], "isDraft": pr["isDraft"]}
                for pr in src["prs"]],
        "activePr": active_prs[0] if active_prs else None,
        "mergedInto": merged_into,
        "integratedIn": integrated_in,
        "mergedAt": iso(merged_at),
        "lastCommitAt": iso(last_commit),
        "environments": environments,
        "landedAt": landed_at,
    }


def _place(rec, period_from):
    """Release / iteration / backlog, first rule that matches; None = not shown."""
    def in_period(value):
        moment = parse_time(value) if isinstance(value, str) else value
        return bool(moment and moment >= period_from)

    if rec["mergedInto"]:
        if in_period(rec["mergedAt"]) or any(in_period(t) for t in rec["landedAt"].values()):
            return "release"
        return None
    bundle = rec["bundleTop"]
    bundle_active = bundle and (in_period(bundle.get("lastUpdated")) or
                                any(in_period(h["at"]) for h in bundle.get("phaseHistory", [])))
    pr_active = rec["activePr"] is not None
    if bundle_active or pr_active or rec["integratedIn"] or (rec["branches"] and in_period(rec["lastCommitAt"])):
        return "iteration"
    if bundle or rec["branches"] or rec["prs"]:
        return None  # work exists but is quiet in the period: not backlog either
    if rec["backlogQuery"] and (rec["statusCategory"] or "").lower() != "done":
        return "backlog"
    return None


def _phase_label(phase):
    return f"{phase:02d} {PHASE_SHORT.get(phase, '')}".strip()


def _station(rec):
    if rec["activePr"]:
        return "PR"
    if rec["integratedIn"]:
        return f"Integrated in {rec['integratedIn'][0]}"
    bundle = rec["bundleTop"]
    if bundle and bundle["phase"]:
        return _phase_label(bundle["phase"])
    return "Branch"


def _furthest_env(rec):
    landed = [e for e in ENV_ORDER if rec["environments"].get(e) == "yes"]
    return landed[-1] if landed else "MERGED"


def _card(rec):
    card = {k: rec[k] for k in ("key", "type", "title", "status", "acceptance", "labels", "bundles", "branches",
                                "prs", "mergedInto", "integratedIn", "mergedAt", "environments", "labelCheck",
                                "landedAt", "created")}
    card["inJira"] = rec["inJira"]
    card["onHold"] = "OnHold" in rec["labels"]
    card["blocked"] = _blocked(rec)
    return card


def _columns(records, cfg, labels_in_use):
    backlog, iteration = {}, []
    release = {lane: [] for lane in ["MERGED"] + ENV_ORDER}
    group_order = cfg.get("backlogLabelGroups", []) if labels_in_use else []
    for rec in records:
        card = _card(rec)
        if rec["column"] == "backlog":
            group = next((g for g in group_order if g in rec["labels"]), None) if labels_in_use else rec["type"]
            backlog.setdefault(group or "Other", []).append(card)
        elif rec["column"] == "iteration":
            card["station"] = _station(rec)
            card["stationSince"] = _station_since(rec)
            iteration.append(card)
        else:
            card["lane"] = _furthest_env(rec)
            release[card["lane"]].append(card)
    if labels_in_use:
        ordered = {g: backlog[g] for g in group_order + ["Other"] if g in backlog}
    else:
        type_order = ["Bug", "Story", "Task", "Epic"]
        ordered = {t: backlog[t] for t in type_order if t in backlog}
        ordered.update({t: v for t, v in backlog.items() if t not in ordered})
    return {"backlog": ordered, "iteration": iteration, "release": release}


def _station_since(rec):
    if rec["activePr"]:
        return rec["activePr"].get("created")
    bundle = rec["bundleTop"]
    if bundle and bundle.get("phaseHistory"):
        same = [h["at"] for h in bundle["phaseHistory"] if h["phase"] == bundle["phase"]]
        return same[0] if same else bundle["phaseHistory"][-1]["at"]
    return rec["lastCommitAt"]


# ── work items: one row per task, story or bug ───────────────────────────────

ITEM_STATES = ("waiting", "blocked", "inProgress", "notStarted", "done")  # in the order of the page


def _blocked(rec):
    """Why an unmerged item is blocked: the pending action of its bundle that ended BLOCKED; None when it is not."""
    if rec["mergedInto"]:
        return None
    return next((b["pendingArchitectAction"] or "no reason recorded" for b in rec["bundles"]
                 if b["phaseStatus"].upper().startswith("BLOCKED")), None)


def _pr_waits_for(pr):
    """(names, changes requested?): nobody for a draft, or once every reviewer has approved."""
    if pr["isDraft"]:
        return [], False
    if any(r["vote"] < 0 for r in pr["reviewers"]):
        return [pr["author"]], True
    return [r["name"] for r in pr["reviewers"] if r["vote"] == 0], False


def _where(rec, lane, blocked):
    """Where an item stands: (step, detail, who it waits for)."""
    if rec["column"] == "backlog":
        return "Queue", rec["status"] or "", []
    if rec["column"] == "release":
        return ("Merged", "not deployed yet", []) if lane == "MERGED" else (f"On {ENV_LABELS[lane]}", "", [])
    pr = rec["activePr"]
    step = "Pull request" if pr else _station(rec)
    if blocked:
        return step, blocked, ["Architect"]
    who, changes_requested = _pr_waits_for(pr) if pr else ([], False)
    if who:
        return step, "changes requested" if changes_requested else f"{len(who)} review{'s' * (len(who) > 1)} open", who
    pending = next((b["pendingArchitectAction"] for b in rec["bundles"] if b["pendingArchitectAction"]), None)
    if pending:
        return step, pending, ["Architect"]
    if pr:
        return step, "draft" if pr["isDraft"] else "approved" if pr["reviewers"] else "no reviewers", []
    if step == "Branch":
        return step, "no pull request yet", []
    return step, "" if rec["integratedIn"] else rec["bundleTop"]["phaseStatus"].lower(), []


def _phase_steps(bundle, moved_on, merged):
    """The speccen phases of a route. 07 and 08 are extra passes after 06; only a factory run does 07 before it."""
    at, route = bundle["phase"], [1, 2, 3, 4, 5, 6]
    if at > 6:
        route.insert(5 if at == 7 and bundle["mode"] == "factory" else 6, at)
    here = route.index(at)
    passed = merged or (moved_on and bundle["phaseStatus"].upper().startswith("COMPLETE"))
    return [[_phase_label(phase), "done" if i < here or (i == here and passed) else "now" if i == here
             else "unknown" if merged else "todo"] for i, phase in enumerate(route)]


def _steps(rec, lane, state):
    """The item's route as [step, done | now | todo | unknown]: a step is only done when the data proves it."""
    if state == "notStarted":
        return []
    merged, pr, integrated, bundle = bool(rec["mergedInto"]), rec["activePr"], rec["integratedIn"], rec["bundleTop"]
    moved_on = bool(pr or integrated)
    if bundle and bundle["phase"]:
        steps = _phase_steps(bundle, moved_on, merged)
    else:
        steps = [["Branch", "done" if merged or moved_on else "now"]]
    if merged:
        steps.append(["Pull request", "done" if any(p["status"] == "completed" for p in rec["prs"]) else "unknown"])
    else:
        if integrated:
            steps.append(["Integrated", "done" if pr else "now"])
        steps.append(["Pull request", "now" if pr else "todo"])
    steps.append(["Merged", "todo" if not merged else "now" if lane == "MERGED" else "done"])
    for env in ENV_ORDER:
        landed = rec["environments"].get(env, "unknown")
        if landed == "yes":
            status = "now" if merged and env == lane and state != "done" else "done"
        else:
            status = "unknown" if merged and landed == "unknown" else "todo"
        steps.append([ENV_LABELS[env], status])
    return steps


def _work_items(records, now):
    rows = []
    for rec in records:
        lane, blocked = _furthest_env(rec), _blocked(rec)
        step, detail, who = _where(rec, lane, blocked)
        if rec["column"] == "backlog":
            state, since = "notStarted", None  # when it entered the queue is not recorded
        elif rec["column"] == "release":
            state = "done" if lane in [PRD] + AFTER_PRD else "inProgress"
            since = rec["mergedAt"] if lane == "MERGED" else rec["landedAt"].get(lane)
        else:
            state = "blocked" if blocked else "waiting" if who else "inProgress"
            since = _station_since(rec)
        rows.append({"key": rec["key"], "type": rec["type"], "title": rec["title"], "acceptance": rec["acceptance"],
                     "onHold": "OnHold" in rec["labels"], "state": state, "step": step, "detail": detail,
                     "steps": _steps(rec, lane, state), "ageDays": days_between(parse_time(since), now),
                     "waitingOn": who, "pr": rec["activePr"]["id"] if rec["activePr"] else None})
    return sorted(rows, key=lambda r: (ITEM_STATES.index(r["state"]), -(r["ageDays"] or 0), r["key"]))


# ── label checks (only while labels are in use) ──────────────────────────────

def _derived_stage(rec):
    if rec["environments"].get(PRD) == "yes":
        return "Released"
    if rec["mergedInto"]:
        return "ReviewDone"
    if rec["activePr"]:
        return "ReadyForReview"
    if rec["integratedIn"] or rec["branches"] or rec["bundleTop"]:
        return "Development"
    return None


def _label_check(rec, cfg):
    problems = []
    stage_labels = [l for l in rec["labels"] if l in cfg["stageLabels"]]
    derived = _derived_stage(rec)
    backlog_labels = set(cfg["stageLabels"][:5])
    if stage_labels and derived:
        label = stage_labels[0]
        if label in backlog_labels and derived != "Released" and derived:
            problems.append(f"label {label}, but the data shows work started ({derived})")
        elif label in ("ReadyForReview", "DevelopmentDone") and derived in ("ReviewDone", "Released"):
            problems.append(f"label {label}, but it is already merged")
        elif derived == "Released" and label != "ReadyForRelease" and label in backlog_labels | {"ReadyForReview"}:
            problems.append(f"label {label}, but it is on PRD")
    for env, label in cfg["environmentDeployLabels"].items():
        has, landed = label in rec["labels"], rec["environments"].get(env)
        if landed == "yes" and not has:
            problems.append(f"on {ENV_LABELS.get(env, env)} but no {label}")
        elif has and landed == "no":
            problems.append(f"{label}, but the {ENV_LABELS.get(env, env)} deploy does not contain it")
    return problems


# ── needs development team ───────────────────────────────────────────────────

def _needs_team(records, speccen, azdo, cfg):
    titles = {r["key"]: r["title"] for r in records}
    out = []
    for pr in (azdo or {}).get("prs", []):
        who, changes_requested = _pr_waits_for(pr)
        if pr["status"] != "active" or not who:
            continue
        key = pr["keys"][0] if pr["keys"] else None
        out.append({"key": key, "title": titles.get(key, pr["title"]),
                    "what": "Pull request: waiting for author" if changes_requested else "Pull request",
                    "who": who, "link": f"pr:{pr['id']}"})
    for bundle in (speccen or {}).get("items", []):
        if "AWAITING" in bundle["phaseStatus"].upper() and bundle.get("pendingArchitectAction"):
            out.append({"key": bundle["key"], "title": titles.get(bundle["key"], bundle["title"]),
                        "what": f"speccen: {bundle['pendingArchitectAction'][:80]}", "who": ["Architect"],
                        "link": f"bundle:{bundle['bundle']}"})
    labels = ENV_LABELS
    for approval in (azdo or {}).get("pendingApprovals", []):
        env = approval.get("env") or approval["stage"]
        out.append({"key": None, "title": approval["stage"],
                    "what": f"Approval: {approval['pipeline']} {approval['runName']} → {labels.get(env, env)}",
                    "who": approval["approvers"], "link": f"run:{approval['runName']}"})
    latest = _latest_stage_per_env((azdo or {}).get("softwareRuns", []))
    for env, (run, st) in latest.items():
        if st["result"] == "failed":
            out.append({"key": None, "title": f"{run['pipeline']} {run['runName']}",
                        "what": f"Failed deploy to {labels.get(env, env)}",
                        "who": [run.get("queuedBy") or "release owner"], "link": f"run:{run['runName']}"})
    return out


# ── deploys and release cycle ────────────────────────────────────────────────

def _latest_stage_per_env(runs):
    latest = {}
    for run in runs:
        for st in run["stages"]:
            moment = parse_time(st.get("finished"))
            if moment is None and st["result"] in WAITING_RESULTS:
                moment = datetime.datetime.max.replace(tzinfo=datetime.timezone.utc)  # still running: newest
            if moment is None:
                continue
            if st["env"] not in latest or moment > latest[st["env"]][2]:
                latest[st["env"]] = (run, st, moment)
    return {env: (run, st) for env, (run, st, _) in latest.items()}


def _last_successful_deploys(azdo, cfg):
    best = {}
    for run in azdo.get("softwareRuns", []):
        for st in run["stages"]:
            if st["result"] != "succeeded":
                continue
            moment = parse_time(st.get("finished"))
            if moment and (st["env"] not in best or moment > best[st["env"]]["moment"]):
                best[st["env"]] = {"sha": run["sourceSha"], "run": run["runName"], "finished": st.get("finished"),
                                   "moment": moment}
    return best


def _successful_stages(runs, env):
    out = []
    for run in runs:
        for st in run["stages"]:
            if st["env"] == env and st["result"] == "succeeded" and parse_time(st.get("finished")):
                out.append((parse_time(st["finished"]), run, st))
    return sorted(out, key=lambda x: x[0])


def _release_cycle(azdo, jira, cfg, now):
    labels = ENV_LABELS
    software, data = (azdo or {}).get("softwareRuns", []), (azdo or {}).get("dataRuns", [])
    latest_sw, latest_data = _latest_stage_per_env(software), _latest_stage_per_env(data)
    rows = []
    for env in ENV_ORDER:
        sw_ok = _successful_stages(software, env)
        data_ok = _successful_stages(data, env)
        sw = {"run": sw_ok[-1][1]["runName"], "finished": sw_ok[-1][2]["finished"]} if sw_ok else None
        dt = {"run": data_ok[-1][1]["runName"], "finished": data_ok[-1][2]["finished"]} if data_ok else None
        sw_latest = latest_sw.get(env, (None, {}))[1].get("result")
        data_latest = latest_data.get(env, (None, {}))[1].get("result")
        if sw_latest == "failed" or data_latest == "failed":
            state = "failed"
        elif sw_latest in WAITING_RESULTS:
            state = "waits for software"
        elif data_latest in WAITING_RESULTS:
            state = "waits for data"
        elif sw and dt:
            state = "ready"
        else:
            state = "no data"
        row = {"env": env, "label": labels.get(env, env), "software": sw, "data": dt, "state": state,
               "softwareLatest": sw_latest, "dataLatest": data_latest}
        if env == PRD and sw and dt:
            gap = abs((parse_time(sw["finished"]) - parse_time(dt["finished"])).total_seconds()) / 3600
            row["sameWindow"] = gap <= cfg.get("sameWindowHours", 12)
        rows.append(row)
    tasks = sorted((jira or {}).get("releaseTasks", []), key=lambda t: t["sprint"])
    task = tasks[-1] if tasks else None
    return {
        "sprint": _sprint_of(now, cfg)[0],
        "rows": rows,
        "releaseTask": {"key": task["key"], "title": task["title"], "sprint": task["sprint"],
                        "done": sum(s["done"] for s in task["subtasks"]), "total": len(task["subtasks"])}
        if task else None,
    }


def _observations(cfg, azdo, speccen):
    notes = []
    if speccen.get("idleLimitIgnored"):
        notes.append(f"idleLimitMinutes is {speccen['idleLimitIgnored']} in the config, which is not a positive number: "
                     f"{speccen['idleLimitMinutes']} minutes is used.")
    yaml_order, policy = cfg.get("dataEnvironmentOrderPipeline"), cfg.get("dataEnvironmentOrderPolicy")
    if yaml_order and policy and yaml_order != policy:
        lab = ENV_LABELS
        notes.append("The data pipeline runs its stages in the order ("
                     + " → ".join(lab.get(e, e) for e in yaml_order)
                     + "), but the documented release policy says ("
                     + " → ".join(lab.get(e, e) for e in policy) + "). For the owner to resolve.")
    return notes


# ── sprints, velocity, KPIs ──────────────────────────────────────────────────

def _sprint_of(moment, cfg):
    anchor = datetime.datetime.fromisoformat(cfg.get("sprintAnchor", "2026-12-01")).replace(tzinfo=datetime.timezone.utc)
    index = (moment - anchor).days // 14
    start = anchor + datetime.timedelta(days=14 * index)
    return cfg.get("sprintAnchorNumber", 47) + index, start, start + datetime.timedelta(days=14)


def _velocity(records, all_records, items, jira, git, speccen, azdo, graph, cfg, now):
    count = cfg.get("velocitySprints", 6)
    number, start, _ = _sprint_of(now, cfg)
    sprints = []
    for back in range(count - 1, -1, -1):
        s_start = start - datetime.timedelta(days=14 * back)
        sprints.append({"sprint": number - back, "start": s_start, "end": s_start + datetime.timedelta(days=14)})

    def bucket(moment):
        for s in sprints:
            if moment and s["start"] <= moment < s["end"]:
                return s
        return None

    for s in sprints:
        s.update({"completed": {}, "commits": 0, "claudeCommits": 0, "deploys": {e: 0 for e in ENV_ORDER},
                  "failedDeploys": 0, "dataReleases": 0})
    # completed = merged into an integration branch, by merge time and type
    for rec in all_records:
        if not rec["inJira"]:
            continue  # e.g. a sub-task key in a commit message: never counted as an item
        s = bucket(parse_time(rec["mergedAt"]))
        if s:
            typ = rec["type"]
            s["completed"][typ] = s["completed"].get(typ, 0) + 1
    for c in (git or {}).get("commits", []):
        s = bucket(parse_time(c["date"]))
        if s:
            s["commits"] += 1
            s["claudeCommits"] += int(c["claudeCoAuthored"])
    for run in (azdo or {}).get("softwareRuns", []):
        for st in run["stages"]:
            s = bucket(parse_time(st.get("finished")))
            if s and st["result"] == "succeeded":
                s["deploys"][st["env"]] += 1
            elif s and st["result"] == "failed":
                s["failedDeploys"] += 1
    for run in (azdo or {}).get("dataRuns", []):
        first_env = (cfg.get("dataEnvironmentOrderPipeline") or [None])[0]
        first = next((st for st in run["stages"] if (first_env is None or st["env"] == first_env)
                      and st["result"] == "succeeded"), None)
        s = bucket(parse_time(first.get("finished"))) if first else None
        if s:
            s["dataReleases"] += 1

    staircase = _staircase(all_records, azdo, graph, items, cfg.get("staircase") or ENV_ORDER[1:])
    phases = _phase_durations(items)
    time_spent = _time_spent(speccen, jira, cfg, start - datetime.timedelta(days=14 * (count - 1)),
                             start + datetime.timedelta(days=14))
    aging = [{"key": r["key"], "station": _station(r), "ageDays": days_between(parse_time(_station_since(r)), now)}
             for r in records if r["column"] == "iteration"]
    for s in sprints:
        s["start"], s["end"] = iso(s["start"]), iso(s["end"])
    return {"sprints": sprints, "staircase": staircase, "phaseDurations": phases, "timeSpent": time_spent, "aging": aging}


def _staircase(records, azdo, graph, items, steps):
    """Median days from merge to the first successful deploy containing the item, per environment."""
    runs = (azdo or {}).get("softwareRuns", [])
    result = {}
    for env in steps:
        stages = _successful_stages(runs, env)
        gaps = []
        for rec in records:
            merged = parse_time(rec["mergedAt"])
            if not merged:
                continue
            src = items[rec["key"]]
            commits = [s for s in (src["git"] or {"commits": []})["commits"] if graph.known(s)]
            for moment, run, _ in stages:
                if moment >= merged and any(graph.reachable(run["sourceSha"], c) for c in commits):
                    gaps.append(days_between(merged, moment))
                    break
        result[env] = median(gaps)
    return result


def _phase_durations(items):
    """Median hours per speccen phase, per mode that ran, from consecutive phase entry times."""
    found = {mode: {} for mode in MODES}
    for src in items.values():
        for bundle in src["bundles"]:
            hist = sorted(bundle.get("phaseHistory", []), key=lambda h: h["at"])
            for a, b in zip(hist, hist[1:]):
                d = round((parse_time(b["at"]) - parse_time(a["at"])).total_seconds() / 3600, 1)
                found[bundle["mode"]].setdefault(a["phase"], []).append(d)
    return {mode: {str(p): median(v) for p, v in sorted(per.items())} for mode, per in found.items() if per}


def _time_spent(speccen, jira, cfg, start, end):
    """Active minutes in speccen runs from `start` until `end`, per issue type and mode, and how many runs they come from.

    Only here do the bundles count that were removed since. A run without activity in the period is not counted at all.
    """
    wanted = cfg.get("jira", {}).get("issueTypes") or {}
    names = {name.lower(): typ for typ in TIME_TYPES for name in wanted.get(typ, [typ])}
    types = {issue["key"]: names.get(issue["type"].lower()) for issue in jira.get("items", [])}
    minutes = {typ: dict.fromkeys(MODES, 0) for typ in TIME_TYPES}
    runs, left_out = {"included": 0, "notIncluded": 0, "notMeasured": 0}, 0
    for bundle in speccen.get("items", []) + speccen.get("unkeyed", []) + speccen.get("removed", []):
        stretches = [(parse_time(s["from"]), parse_time(s["to"])) for s in bundle["time"]["stretches"]]
        if bundle["time"]["activeMinutes"] is None:
            dates = [d for d in [a for a, _ in stretches] + [parse_time(bundle.get("lastUpdated"))] if d]
            runs["notMeasured"] += not dates or any(start <= d < end for d in dates)
            continue
        inside = [(max(a, start), min(b, end)) for a, b in stretches if a < end and b >= start]
        if not inside:
            continue
        active = sum(int((b - a).total_seconds()) // 60 for a, b in inside)
        typ = types.get(bundle.get("key"))
        if typ:
            runs["included"] += 1
            minutes[typ][bundle["mode"]] += active
        else:
            runs["notIncluded"] += 1
            left_out += active
    return {"from": iso(start)[:10], "to": iso(end - datetime.timedelta(days=1))[:10],
            "idleLimitMinutes": speccen.get("idleLimitMinutes"), "runs": runs, "notIncludedMinutes": left_out,
            "minutes": {typ: {mode: m for mode, m in per.items() if m} for typ, per in minutes.items()}}


def _kpis(records, git, azdo, columns, period_from, now):
    def in_period(moment):
        return bool(moment and period_from <= moment <= now)

    merged = [r for r in records if in_period(parse_time(r["mergedAt"]))]
    leads = [days_between(parse_time(r["created"]), parse_time(r["mergedAt"])) for r in merged if r["created"]]
    to_prd = [days_between(parse_time(r["mergedAt"]), parse_time(r["landedAt"].get(PRD)))
              for r in merged if r["landedAt"].get(PRD)]
    stages = [st for run in (azdo or {}).get("softwareRuns", []) for st in run["stages"]
              if in_period(parse_time(st.get("finished")))]
    ok = sum(st["result"] == "succeeded" for st in stages)
    failed = sum(st["result"] == "failed" for st in stages)
    commits = [c for c in (git or {}).get("commits", []) if in_period(parse_time(c["date"]))]
    return {
        "backlog": sum(len(v) for v in columns["backlog"].values()),
        "iteration": len(columns["iteration"]),
        "released": sum(len(v) for k, v in columns["release"].items() if k != "MERGED"),
        "onPrd": sum(len(columns["release"].get(e, [])) for e in [PRD] + AFTER_PRD),
        "completed": len(merged),
        "prdDeploys": sum(st["env"] == PRD and st["result"] == "succeeded" for st in stages),
        "leadTimeDays": median(leads),
        "mergeToPrdDays": median([d for d in to_prd if d is not None and d >= 0]),
        "deploySuccessRate": round(100 * ok / (ok + failed)) if ok + failed else None,
        "agenticShare": round(100 * sum(c["claudeCoAuthored"] for c in commits) / len(commits)) if commits else None,
    }


def _pipeline_strip(columns, now):
    boxes = []
    for group, cards in columns["backlog"].items():
        boxes.append({"column": "Queue", "stage": group, "count": len(cards)})
    order = ["01", "02", "03", "04", "05", "06", "07", "08", "Branch", "PR", "Integrated"]
    by_station = {}
    for card in columns["iteration"]:
        station = card["station"]
        name = "Integrated" if station.startswith("Integrated") else station
        by_station.setdefault(name, []).append(days_between(parse_time(card.get("stationSince")), now))
    for name in sorted(by_station, key=lambda n: next((i for i, o in enumerate(order) if n.startswith(o)), 99)):
        boxes.append({"column": "Iteration", "stage": name, "count": len(by_station[name]),
                      "medianDays": median(by_station[name])})
    for lane, cards in columns["release"].items():
        boxes.append({"column": "Release", "stage": lane, "count": len(cards)})
    busiest = max((b for b in boxes if b["column"] != "Queue"), key=lambda b: (b["count"], b.get("medianDays") or 0),
                  default=None)
    if busiest and busiest["count"]:
        busiest["bottleneck"] = True
    return boxes
