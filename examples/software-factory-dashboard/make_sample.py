#!/usr/bin/env python3
"""Build the sample page of the software factory dashboard in this folder: an invented library project.

    python -I examples/software-factory-dashboard/make_sample.py

The library, its people and all numbers are invented. This script describes the project as the four
connectors would read it from Jira, git, the speccen bundles and Azure DevOps on 23 December 2026:
the items on the board, with at least one in every state, and the older work behind the charts. The
engine then combines and renders it like a real run, into ./index.html. Rerun it after a change to
the engine; tests/software-factory checks that the committed page is current.
"""
import datetime
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ENGINE = HERE.parent.parent / "skills" / "factory" / "engine"
sys.path.insert(0, str(ENGINE))

from dashboard import combine, render  # noqa: E402
from factory import schema  # noqa: E402

UTC = datetime.timezone.utc
NOW = datetime.datetime(2026, 12, 23, 8, tzinfo=UTC)

CONFIG = json.loads((ENGINE / "config.example.json").read_text(encoding="utf-8"))
CONFIG["projectName"] = "City Library (sample)"
CONFIG["jira"].update(siteUrl="https://jira.example.com", projectKeys=["LIB"])
CONFIG["azdo"].update(org="https://dev.example.com", project="library", repository="library")

issues, commits, git_items, branches, bundles, pull_requests = [], [], [], [], [], []
unkeyed, removed = [], []  # bundles without a Jira key, and bundles that were deleted after the merge


def at(day, hour=10):
    """'12-21', 9.5 -> 21 December 2026, 09:30 UTC."""
    month, date = map(int, day.split("-"))
    return datetime.datetime(2026, month, date, tzinfo=UTC) + datetime.timedelta(hours=hour)


def iso(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


# --- what each connector would read

def issue(key, kind, title, created, status="In Progress", labels=(), backlog=False):
    issues.append({"key": key, "type": kind, "title": title, "status": status,
                   "statusCategory": status if status in ("To Do", "Done") else "In Progress",
                   "sprint": None, "epic": None, "parent": None, "assignee": None, "created": iso(at(created, 9)),
                   "updated": iso(at("12-22", 15)), "resolved": None, "labels": list(labels), "labelHistory": [],
                   "backlog": backlog})


def commit(sha, parents, moment, keys=(), claude=True):
    commits.append({"sha": sha, "parents": list(parents), "date": iso(moment), "author": "dev", "subject": "x",
                    "keys": list(keys), "claudeCoAuthored": claude})
    return sha


def branch(key, moment, claude=True):
    """A branch of its own, one commit ahead of main."""
    sha = commit(f"{key}-1", [main_head], moment, [key], claude)
    git_items.append({"key": key, "branches": [f"feature/{key.lower()}"], "commits": [sha]})
    branches.append({"name": f"feature/{key.lower()}", "role": "key", "head": sha})


def pull_request(number, key, created, reviewers=(), draft=False, merged=None, merge_sha=None):
    pull_requests.append({"id": number, "title": key, "keys": [key], "source": f"feature/{key.lower()}", "target": "main",
                          "status": "completed" if merged else "active", "isDraft": draft, "created": iso(created),
                          "closed": iso(merged) if merged else None, "mergeSha": merge_sha, "author": "Tobias",
                          "reviewers": [{"name": name, "vote": vote} for name, vote in reviewers]})


# the part of a phase in which the run moves, per mode; the rest is a pause
ACTIVE = {"interactive": .07, "guided": .07, "supervised": .1, "autonomous": .18, "factory": .17}


def run_time(mode, phases):
    """The time in the log of a run: each phase starts with a stretch of work, a pause follows."""
    stretches = [(start, start + datetime.timedelta(minutes=round((end - start).total_seconds() / 60 * ACTIVE[mode])))
                 for (_, start), (_, end) in zip(phases, phases[1:])] + [(phases[-1][1], phases[-1][1])]
    active = sum((b - a).total_seconds() for a, b in stretches) // 60
    whole = (phases[-1][1] - phases[0][1]).total_seconds() // 60
    measured = len(phases) > 1
    return {"activeMinutes": int(active) if measured else None, "idleMinutes": int(whole - active) if measured else None,
            "stretches": [{"from": iso(a), "to": iso(b)} for a, b in stretches]}


def bundle(key, mode, status, phases, pending=None, into=bundles):
    """`phases`: [(phase, when it started)], the last one is the current phase."""
    current, since = phases[-1]
    into.append({"key": key, "bundle": f"{key or since.strftime('%Y-%m-%d')}.{mode}_run", "title": key, "branches": ["main"], "phase": current,
                 "phaseName": combine.PHASE_SHORT[current].upper(), "phaseStatus": status, "mode": mode,
                 "pendingArchitectAction": pending, "phaseHistory": [{"phase": p, "at": iso(m)} for p, m in phases],
                 "time": run_time(mode, phases), "retrospective": any(p == 7 for p, _ in phases),
                 "lastUpdated": since.strftime("%Y-%m-%d")})


# median hours of phase 01 to 06, per mode
HOURS = {"interactive": [3, 5, 6, 7, 16, 2], "guided": [2.5, 4, 5, 6, 13, 1.5], "supervised": [2, 3, 3, 5, 10, 1],
         "autonomous": [.8, 1.5, 1, 2, 7, .7], "factory": [.5, 1.2, .8, 1.6, 6, .5]}


def core_phases(mode, end, factor=1.0):
    """Phase 01 to 06, one after the other, finished at `end`."""
    hours = [h * factor for h in HOURS[mode]]
    start, phases = end - datetime.timedelta(hours=sum(hours)), []
    for phase, duration in enumerate(hours, 1):
        phases.append((phase, start))
        start += datetime.timedelta(hours=duration)
    return phases


# --- merged work, oldest first: main is one chain of commits

EARLIER = {"Story": ["Filter the catalogue by language", "Show the card number in the header", "Sort reservations by date",
                     "Add a wish list"],
           "Bug": ["Loan period is wrong for magazines", "Crash when a cover image is missing",
                   "Member search is slow for long names", "Late fee ignores public holidays", "Reminder is sent twice"],
           "Task": ["Clean up the old import jobs", "Move the e-mail texts to one place"]}
EARLIER_DAYS = {"Story": ["10-08", "10-16", "10-21", "10-28", "10-30", "11-05", "11-12", "11-17", "11-20", "11-25", "11-27", "12-03"],
                "Bug": ["10-07", "10-15", "10-22", "10-23", "10-29", "11-04", "11-09", "11-13", "11-18", "11-19", "11-24", "11-26",
                        "12-02", "12-07"],
                "Task": ["10-12", "10-27", "11-10", "11-23", "12-04"]}
merged = [(f"LIB-{60 + n}", kind, EARLIER[kind][n % len(EARLIER[kind])], day, "Done")
          for n, (day, kind) in enumerate(sorted((day, kind) for kind, days in EARLIER_DAYS.items() for day in days))]
merged += [("LIB-104", "Story", "Export the loan history to a spreadsheet", "12-09", "Done"),
           ("LIB-107", "Bug", "Login page is blank on older tablets", "12-10", "Done"),
           ("LIB-109", "Task", "Upgrade the e-mail library", "12-10", "Done"),
           ("LIB-110", "Bug", "Reservation is lost when two members click at the same time", "12-11", "Done"),
           ("LIB-111", "Story", "Show the borrower's name on the loan overview", "12-14", "Done"),
           ("LIB-112", "Story", "Pay a fine online", "12-17", "User Acceptance Testing"),
           ("LIB-114", "Bug", "Wrong date on the printed reservation slip", "12-18", "User Acceptance Testing"),
           ("LIB-116", "Story", "Add a photo to a member card", "12-21", "In Progress"),
           ("LIB-119", "Bug", "Sorting by title puts 'The' under the letter T", "12-22", "In Progress")]

main_head, main_history = commit("main-0", [], at("10-05"), claude=False), []
for n, (key, kind, title, day, status) in enumerate(merged):
    when, mode, own = at(day, 11 + n % 5), ["interactive", "autonomous", "guided", "supervised", "factory"][n % 5], []
    size = 2 + n % 3  # commits per item
    for c in range(size):
        main_head = commit(f"{key}-{c}", [main_head], when - datetime.timedelta(minutes=30 * (size - c)), [key], (n + c) % 4 != 1)
        own.append(main_head)
    main_history.append((when, main_head))
    git_items.append({"key": key, "branches": [], "commits": own})
    issue(key, kind, title, (when - datetime.timedelta(days=6 + n % 9)).strftime("%m-%d"), status)
    pull_request(300 + 2 * n, key, when - datetime.timedelta(hours=20), [("Noor", 10)], merged=when, merge_sha=main_head)
    finished = when - datetime.timedelta(hours=22)
    extra = [(8, finished)] if mode == "factory" else []
    bundle(key, mode, "COMPLETE", core_phases(mode, finished, .8 + n % 4 * .15) + extra)


def main_at(moment):
    return [sha for when, sha in main_history if when <= moment][-1]


# --- work in progress

issue("LIB-118", "Story", "Show since when a book is overdue", "12-08")  # waits for the Architect
bundle("LIB-118", "guided", "AWAITING ARCHITECT REVIEW",
       [(1, at("12-14", 9)), (2, at("12-15", 9)), (3, at("12-16")), (4, at("12-17", 9))],
       "Review Implementation Plan. Add ADR annotations if corrections needed. Signal go for Phase 05 to begin implementation.")

issue("LIB-121", "Bug", "Overdue books are missing when the due date is today", "12-14")  # waits for two reviewers
branch("LIB-121", at("12-21", 8))
bundle("LIB-121", "interactive", "COMPLETE", core_phases("interactive", at("12-21", 7)))
pull_request(412, "LIB-121", at("12-21", 9), [("Noor", 0), ("Elias", 0), ("Mira", 10)])

issue("LIB-123", "Story", "Send a reminder two days before the due date", "12-10")  # changes requested: waits for its author
branch("LIB-123", at("12-19", 9))
bundle("LIB-123", "autonomous", "COMPLETE", core_phases("autonomous", at("12-19", 8)))
pull_request(405, "LIB-123", at("12-19"), [("Noor", -5), ("Elias", 10)])

issue("LIB-124", "Task", "Import the old card catalogue", "12-11")  # a factory run that ended unfinished
branch("LIB-124", at("12-21", 21))
bundle("LIB-124", "factory", "BLOCKED", core_phases("factory", at("12-21", 22))[:5],
       "Unfinished (factory) — 3 of the 12 import tests are still red after 2 repairs — review the draft PR")
pull_request(414, "LIB-124", at("12-21", 22), draft=True)

issue("LIB-125", "Bug", "Barcode scanner drops the last digit", "12-09", labels=["OnHold"])
bundle("LIB-125", "guided", "IN PROGRESS", [(1, at("12-14", 9)), (2, at("12-14", 13)), (3, at("12-15", 9))])

issue("LIB-126", "Bug", "Returning a book twice crashes the desk app", "12-15")
branch("LIB-126", at("12-22", 17))
bundle("LIB-126", "supervised", "IN PROGRESS — Implementation Phase 2 complete",
       [(1, at("12-20", 9)), (2, at("12-20", 11)), (3, at("12-20", 14)), (4, at("12-20", 17)), (5, at("12-21", 8))])

issue("LIB-127", "Story", "Print a receipt for each loan", "12-16")
bundle("LIB-127", "interactive", "IN PROGRESS", [(1, at("12-22", 11)), (2, at("12-22", 15))])

issue("LIB-128", "Story", "Suggest books by the same author", "12-16")  # a finished factory run: waits for the Architect
branch("LIB-128", at("12-23", 1))
bundle("LIB-128", "factory", "COMPLETE", core_phases("factory", at("12-23", 1)) + [(8, at("12-23", 1))],
       "Decide the binding ADRs, review the delegated decisions and decide the graduation proposal.")
pull_request(416, "LIB-128", at("12-23", 2), draft=True)

issue("LIB-129", "Story", "Let a friend return a borrowed book", "12-08")  # integrated in the sprint branch only
sprint_head = commit("LIB-129-1", [main_at(at("12-18", 9))], at("12-19", 15), ["LIB-129"])
git_items.append({"key": "LIB-129", "branches": [], "commits": [sprint_head]})

issue("LIB-130", "Task", "Move the opening hours to the settings page", "12-17")  # a branch, nothing else yet
branch("LIB-130", at("12-22", 16), claude=False)

# --- runs that only the time chart shows

for key, mode, end in (("LIB-62", "interactive", "10-13"), ("LIB-66", "guided", "10-20"), ("LIB-71", "interactive", "10-29")):
    bundle(key, mode, "COMPLETE", core_phases(mode, at(end)), into=removed)
bundle("LIB-75", "guided", "IN PROGRESS", [(1, at("11-06"))], into=removed)  # one log entry: no time to measure
for mode, end in (("guided", "11-17"), ("factory", "12-03")):
    bundle(None, mode, "COMPLETE", core_phases(mode, at(end)), into=unkeyed)
    del unkeyed[-1]["key"]

# --- the queue

for key, kind, title in (("LIB-131", "Story", "Renew a loan from your phone"), ("LIB-133", "Bug", "Search ignores accents in author names"),
                         ("LIB-134", "Story", "Reserve a book that is out on loan"), ("LIB-136", "Task", "Remove the old card reader settings"),
                         ("LIB-137", "Bug", "Fine is charged twice when a book comes back on the due date")):
    issue(key, kind, title, "12-18", "To Do", backlog=True)


# --- deployments, newest first

def stage(env, finished, result="succeeded"):
    return {"env": env, "result": result, "finished": iso(finished) if finished else None}


def release(number, sha, *stages):
    return {"pipeline": "Release", "runName": f"2026.{number:03d}", "sourceBranch": "main", "sourceSha": sha,
            "queuedBy": "Mira", "stages": list(stages)}


releases = [
    release(118, main_at(at("12-21", 20)), stage("DEV", at("12-21", 22))),
    release(117, sprint_head, stage("FEATURE", at("12-19", 18))),
    release(115, main_at(at("12-18", 20)), stage("DEV", at("12-18", 21)), stage("ACC", at("12-18", 23)),
            stage("PRD", None, "waitingForApproval")),
    release(110, main_at(at("12-14", 20)), stage("DEV", at("12-14", 21)), stage("ACC", at("12-15", 7)), stage("PRD", at("12-16", 21)))]
for n in range(22):  # before that: DEV every three days, the other environments less often
    day = at("12-10", 20) - datetime.timedelta(days=3 * n)
    stages = [stage("DEV", day)]
    if n % 2 == 0:
        stages.append(stage("ACC", day + datetime.timedelta(hours=11), "failed" if n == 6 else "succeeded"))
    if n % 4 == 0:
        stages.append(stage("PRD", day + datetime.timedelta(hours=26)))
    if n % 8 == 4:
        stages.append(stage("DATA", day + datetime.timedelta(days=3)))
    if n % 3 == 1:
        stages.append(stage("FEATURE", day - datetime.timedelta(hours=4)))
    releases.append(release(106 - 3 * n, main_at(day), *stages))

data_releases = [{"runName": name, "queuedBy": "Mira", "stages": stages} for name, stages in (
    ("2026.111", [stage("DATA", at("12-16", 20)), stage("PRD", at("12-16", 23))]),
    ("2026.098", [stage("DATA", at("12-02", 20)), stage("PRD", at("12-02", 23)), stage("ACC", at("12-03", 7)), stage("DEV", at("12-03", 9))]),
    ("2026.081", [stage("DATA", at("11-18", 20)), stage("PRD", at("11-18", 23))]))]


def envelope(connector, items=(), **extra):
    return {"schemaVersion": "1.1", "connector": connector, "readAt": iso(NOW - datetime.timedelta(minutes=6)),
            "from": iso(NOW - datetime.timedelta(days=14)), "lookbackFrom": iso(NOW - datetime.timedelta(days=90)),
            "status": "ok", "error": None, "items": list(items), "unkeyed": [], **extra}


def build(out):
    """Write the sample page under `out` and return its path."""
    steps = ("Release notes", "Deploy to ACC", "Acceptance", "Deploy to PRD", "Check production")
    data = {
        "jira": envelope("jira", issues, pipelineLabelsInUse=False, releaseTasks=[
            {"key": "LIB-140", "title": "Release Sprint 48", "sprint": 48,
             "subtasks": [{"key": f"LIB-{141 + n}", "title": step, "done": n < 2} for n, step in enumerate(steps)]}]),
        "git": envelope("git", git_items, commits=commits, branches=[
            {"name": "main", "role": "integration", "head": main_head},
            {"name": "feature/sprint-48", "role": "intermediate", "head": sprint_head}] + branches),
        "speccen": envelope("speccen", bundles, unkeyed=unkeyed, removed=removed, idleLimitMinutes=30, idleLimitIgnored=None),
        "azdo": envelope("azdo", prs=pull_requests, softwareRuns=releases, dataRuns=data_releases, pendingApprovals=[
            {"pipeline": "Release", "runName": "2026.115", "stage": "DEPLOY_TO_PRD", "env": "PRD", "approvers": ["Release team"]}])}
    for connector, content in data.items():
        errors = schema.validate_connector(content, connector)
        if errors:
            raise ValueError(f"{connector}: {errors[:3]}")
    snapshot = combine.combine(data, CONFIG, NOW)
    snapshot["observations"].append("Sample page: the library, the people and all numbers are invented.")
    page = pathlib.Path(out) / "index.html"
    page.write_text(render.render(snapshot), encoding="utf-8")
    return page


if __name__ == "__main__":
    print(build(HERE))
