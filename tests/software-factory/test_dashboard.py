import copy
import datetime
import json
import math
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "skills", "factory", "engine"))

from dashboard import combine, render  # noqa: E402
from factory import schema  # noqa: E402
from factory.modes import MODES  # noqa: E402

CFG = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "skills", "factory", "engine",
                                "config.example.json"), encoding="utf-8"))
CFG["dataEnvironmentOrderPipeline"] = ["DATA", "PRD", "ACC", "DEV"]
CFG["dataEnvironmentOrderPolicy"] = ["DATA", "DEV", "ACC", "PRD"]
NOW = datetime.datetime(2026, 12, 20, 9, 0, tzinfo=datetime.timezone.utc)


def env(connector, **extra):
    base = {"schemaVersion": "1.0", "connector": connector, "readAt": "2026-12-20T08:59:00Z",
            "from": "2026-12-06T09:00:00Z", "lookbackFrom": "2026-09-21T09:00:00Z",
            "status": "ok", "error": None, "items": [], "unkeyed": []}
    base.update(extra)
    return base


def commit(sha, parents, date, keys=(), subject="x", claude=False):
    return {"sha": sha, "parents": list(parents), "date": date, "author": "dev", "subject": subject,
            "keys": list(keys), "claudeCoAuthored": claude}


def jira_issue(key, typ="Task", title="t", status="To Do", category="To Do", labels=(), backlog=False):
    return {"key": key, "type": typ, "title": title, "status": status, "statusCategory": category,
            "sprint": None, "epic": None, "parent": None, "assignee": None,
            "created": "2026-11-01T10:00:00.000+0000", "updated": "2026-12-10T10:00:00.000+0000",
            "resolved": None, "labels": list(labels), "labelHistory": [], "backlog": backlog}


def stage(e, result="succeeded", finished="2026-12-16T22:00:00Z"):
    return {"env": e, "result": result, "finished": finished}


def active(start, minutes):
    """The time of a speccen run that was active once: from `start` (UTC), for so many minutes."""
    start = datetime.datetime.fromisoformat(start + ":00+00:00")
    return {"activeMinutes": minutes, "idleMinutes": 0, "stretches": [
        {"from": start.isoformat(), "to": (start + datetime.timedelta(minutes=minutes)).isoformat()}]}


def not_measured(*entry):
    """The time of a speccen run with no log entry, or with one (its time in UTC)."""
    return {"activeMinutes": None, "idleMinutes": None, "stretches": [{"from": f"{at}:00+00:00", "to": f"{at}:00+00:00"} for at in entry]}


def dataset():
    # main: a <- b(ACME-1 merged) <- c ; sprint branch: c <- d(ACME-2) ; old: z (outside graph)
    git = env("git",
              branches=[{"name": "main", "role": "integration", "head": "c"},
                        {"name": "feature/sprint-48", "role": "intermediate", "head": "d"},
                        {"name": "feature/acme-3-x", "role": "key", "head": "e"}],
              commits=[commit("a", [], "2026-11-30T10:00:00+01:00"),
                       commit("b", ["a"], "2026-12-10T10:00:00+01:00", ["ACME-1"], claude=True),
                       commit("c", ["b"], "2026-12-11T10:00:00+01:00"),
                       commit("d", ["c"], "2026-12-15T10:00:00+01:00", ["ACME-2"]),
                       commit("e", ["c"], "2026-12-18T10:00:00+01:00", ["ACME-3"])],
              items=[{"key": "ACME-1", "branches": [], "commits": ["b"]},
                     {"key": "ACME-2", "branches": [], "commits": ["d"]},
                     {"key": "ACME-3", "branches": ["feature/acme-3-x"], "commits": ["e"]}])
    jira = env("jira", releaseTasks=[{"key": "ACME-90", "title": "Release Sprint 48", "sprint": 48,
                                      "subtasks": [{"key": "ACME-91", "title": "Deploy", "done": True},
                                                   {"key": "ACME-92", "title": "PRD", "done": False}]}],
               pipelineLabelsInUse=False,
               items=[jira_issue("ACME-1", status="Done", category="Done"),
                      jira_issue("ACME-2"),
                      jira_issue("ACME-3"),
                      jira_issue("ACME-4", typ="Bug", backlog=True),
                      jira_issue("ACME-5", typ="Story", backlog=True),
                      jira_issue("ACME-6", backlog=True)])
    speccen = env("speccen", removed=[], idleLimitMinutes=30, idleLimitIgnored=None, items=[{
        "key": "ACME-6", "bundle": "ACME-6.thing", "title": "thing", "branches": ["main"], "phase": 4,
        "phaseName": "SPECIFICATION PHASE", "phaseStatus": "AWAITING ARCHITECT REVIEW", "mode": "interactive",
        "pendingArchitectAction": "Approve the plan", "phaseHistory": [{"phase": 1, "at": "2026-12-12T10:00:00+01:00"}],
        "time": active("2026-12-12T09:00", 60), "retrospective": False, "lastUpdated": "2026-12-14"}])
    azdo = env("azdo",
               prs=[{"id": 7, "title": "ACME-3 work", "keys": ["ACME-3"], "source": "feature/acme-3-x",
                     "target": "main", "status": "active", "isDraft": False, "created": "2026-12-18T11:00:00Z",
                     "closed": None, "mergeSha": None, "author": "Ann",
                     "reviewers": [{"name": "Alice", "vote": 0}, {"name": "Bram", "vote": 0},
                                   {"name": "Bob", "vote": 10}]}],
               softwareRuns=[{"pipeline": "Release", "runName": "2026.050", "sourceBranch": "main",
                              "sourceSha": "c", "queuedBy": "Dana",
                              "stages": [stage("DEV"), stage("ACC"), stage("PRD", finished="2026-12-17T22:00:00Z"),
                                         stage("DATA", "waitingForApproval", None)]},
                             {"pipeline": "Release", "runName": "2026.030", "sourceBranch": "main",
                              "sourceSha": "z", "queuedBy": "Dana",
                              "stages": [stage("DATA", finished="2026-10-27T22:00:00Z")]}],
               dataRuns=[{"runName": "2026.051", "queuedBy": "Dana",
                          "stages": [stage("DATA", finished="2026-12-17T01:00:00Z"),
                                     stage("PRD", finished="2026-12-17T23:00:00Z")]}],
               pendingApprovals=[{"pipeline": "Release", "runName": "2026.050",
                                  "stage": "DEPLOY_TO_DATA", "env": "DATA",
                                  "approvers": ["Dev team"]}])
    return {"jira": jira, "git": git, "speccen": speccen, "azdo": azdo}


def find(snapshot, key):
    for group in snapshot["columns"]["backlog"].values():
        for item in group:
            if item["key"] == key:
                return "backlog", item
    for item in snapshot["columns"]["iteration"]:
        if item["key"] == key:
            return "iteration", item
    for lane, items in snapshot["columns"]["release"].items():
        for item in items:
            if item["key"] == key:
                return f"release:{lane}", item
    return None, None


class CombineTests(unittest.TestCase):
    def setUp(self):
        self.snap = combine.combine(dataset(), CFG, NOW)

    def test_snapshot_matches_schema(self):
        self.assertEqual(schema.validate(self.snap, schema.load("snapshot")), [])

    def test_merged_and_deployed_item_lands_in_furthest_lane(self):
        column, item = find(self.snap, "ACME-1")
        self.assertEqual(column, "release:PRD")
        self.assertEqual(item["environments"]["DEV"], "yes")
        self.assertEqual(item["environments"]["PRD"], "yes")

    def test_deploy_commit_outside_graph_is_unknown_never_yes(self):
        _, item = find(self.snap, "ACME-1")
        self.assertEqual(item["environments"]["DATA"], "unknown")

    def test_merged_only_into_intermediate_stays_in_iteration(self):
        column, item = find(self.snap, "ACME-2")
        self.assertEqual(column, "iteration")
        self.assertEqual(item["station"], "Integrated in feature/sprint-48")

    def test_item_with_open_pr_is_iteration_review(self):
        column, item = find(self.snap, "ACME-3")
        self.assertEqual((column, item["station"]), ("iteration", "PR"))

    def test_item_with_bundle_is_never_backlog(self):
        column, item = find(self.snap, "ACME-6")
        self.assertEqual(column, "iteration")
        self.assertEqual(item["station"], "04 Spec")

    def test_backlog_groups_by_type_while_labels_not_in_use(self):
        self.assertFalse(self.snap["labelsInUse"])
        groups = self.snap["columns"]["backlog"]
        self.assertEqual([i["key"] for i in groups["Bug"]], ["ACME-4"])
        self.assertEqual([i["key"] for i in groups["Story"]], ["ACME-5"])
        for column in ("iteration",):
            for item in self.snap["columns"][column]:
                self.assertEqual(item["labelCheck"], [])

    def test_needs_team_lists_waiting_reviewers_and_architect(self):
        whats = {(n["key"], n["what"]): n["who"] for n in self.snap["needsTeam"]}
        self.assertEqual(whats[("ACME-3", "Pull request")], ["Alice", "Bram"])
        self.assertIn(("ACME-6", "speccen: Approve the plan"), whats)
        self.assertIn((None, "Approval: Release 2026.050 → DATA"), whats)

    def test_release_cycle_prd_same_window_and_release_task(self):
        rc = self.snap["releaseCycle"]
        prd = next(r for r in rc["rows"] if r["env"] == "PRD")
        self.assertTrue(prd["sameWindow"])
        self.assertEqual(rc["releaseTask"]["done"], 1)
        self.assertEqual(rc["releaseTask"]["total"], 2)
        self.assertTrue(any("data pipeline" in o for o in self.snap["observations"]))

    def test_velocity_counts_commits_and_claude_share(self):
        self.assertEqual(self.snap["kpis"]["agenticShare"], 25)  # 1 of 4 commits in the period
        self.assertEqual(len(self.snap["velocity"]["sprints"]), CFG["velocitySprints"])

    def test_phase_durations_are_per_mode_that_ran_most_architect_presence_first(self):
        data = dataset()
        two_phases = [{"phase": 1, "at": "2026-12-12T10:00:00+01:00"}, {"phase": 2, "at": "2026-12-12T13:00:00+01:00"}]
        first = data["speccen"]["items"][0]
        first["phaseHistory"], first["mode"] = two_phases, "supervised"
        data["speccen"]["items"].append({**first, "key": "ACME-2", "bundle": "ACME-2.other", "mode": "interactive"})
        snap = combine.combine(data, CFG, NOW)
        self.assertEqual(list(snap["velocity"]["phaseDurations"].items()),
                         [("interactive", {"1": 3.0}), ("supervised", {"1": 3.0})])
        page = render.render(snap)
        self.assertIn('<div class="q">Interactive</div>', page)
        self.assertIn('<div class="q">Supervised</div>', page)
        self.assertNotIn("Gated", page)
        self.assertNotIn('<div class="q">Guided</div>', page)

    def test_stale_connector_still_renders(self):
        data = dataset()
        data["azdo"] = None
        snap = combine.combine(data, CFG, NOW)
        self.assertIn("azdo", snap["staleSources"])
        _, item = find(snap, "ACME-1")
        self.assertEqual(item["environments"]["DEV"], "unknown")
        self.assertIn("ACME-1", render.render(snap))

    def test_labels_in_use_turns_on_label_checks(self):
        data = dataset()
        data["jira"]["pipelineLabelsInUse"] = True
        data["jira"]["items"][1]["labels"] = ["ReadyForTriage"]  # ACME-2 is integrated: label is stale
        snap = combine.combine(data, CFG, NOW)
        _, item = find(snap, "ACME-2")
        self.assertTrue(item["labelCheck"])


def items(snapshot):
    return {i["key"]: i for i in snapshot["items"]}


def steps(item, status):
    return [name for name, s in item["steps"] if s == status]


def blocked_run(data, key="ACME-6"):
    """The bundle of a factory run that ended unfinished, with the draft pull request it opened."""
    data["speccen"]["items"][0].update(
        key=key, phase=5, phaseName="IMPLEMENTATION PHASE", phaseStatus="BLOCKED", mode="factory",
        pendingArchitectAction="Unfinished (factory) - tests red after 2 repairs - review the draft PR")
    data["azdo"]["prs"].append({**data["azdo"]["prs"][0], "id": 8, "title": f"{key} thing", "keys": [key],
                                "isDraft": True, "reviewers": []})
    return data


class WorkItemTests(unittest.TestCase):
    """snapshot["items"]: one row per task, story or bug, with its state and where it stands."""

    def snap(self, data=None):
        return combine.combine(data or dataset(), CFG, NOW)

    def test_the_rows_are_exactly_the_items_on_the_board(self):
        snap = self.snap()
        cols = snap["columns"]
        board = [c["key"] for cards in cols["backlog"].values() for c in cards] + \
            [c["key"] for c in cols["iteration"]] + [c["key"] for cards in cols["release"].values() for c in cards]
        self.assertEqual(sorted(i["key"] for i in snap["items"]), sorted(board))

    def test_open_reviews_make_an_item_wait_for_those_reviewers_only(self):
        item = items(self.snap())["ACME-3"]
        self.assertEqual((item["state"], item["step"], item["detail"]), ("waiting", "Pull request", "2 reviews open"))
        self.assertEqual(item["waitingOn"], ["Alice", "Bram"])
        self.assertEqual(item["pr"], 7)

    def test_requested_changes_make_an_item_wait_for_the_author(self):
        data = dataset()
        data["azdo"]["prs"][0]["reviewers"][0]["vote"] = -5
        item = items(self.snap(data))["ACME-3"]
        self.assertEqual((item["state"], item["detail"], item["waitingOn"]), ("waiting", "changes requested", ["Ann"]))

    def test_an_approved_or_draft_pull_request_waits_for_nobody(self):
        for change, detail in (({"reviewers": [{"name": "Bob", "vote": 10}]}, "approved"), ({"isDraft": True}, "draft"),
                               ({"reviewers": []}, "no reviewers")):
            data = dataset()
            data["azdo"]["prs"][0].update(change)
            item = items(self.snap(data))["ACME-3"]
            self.assertEqual((item["state"], item["detail"], item["waitingOn"]), ("inProgress", detail, []))

    def test_a_pending_architect_action_makes_an_item_wait_for_the_architect(self):
        item = items(self.snap())["ACME-6"]
        self.assertEqual((item["state"], item["step"], item["detail"], item["waitingOn"]),
                         ("waiting", "04 Spec", "Approve the plan", ["Architect"]))

    def test_a_finished_factory_run_waits_for_the_architect_although_its_status_is_complete(self):
        data = blocked_run(dataset())
        data["speccen"]["items"][0].update(phase=8, phaseStatus="COMPLETE", pendingArchitectAction="Review the draft PR")
        item = items(self.snap(data))["ACME-6"]
        self.assertEqual((item["state"], item["detail"], item["waitingOn"]),
                         ("waiting", "Review the draft PR", ["Architect"]))

    def test_a_pending_action_counts_whichever_of_the_bundles_has_it(self):
        data = dataset()
        first = data["speccen"]["items"][0]
        data["speccen"]["items"].append({**first, "bundle": "ACME-6.second", "phase": 6, "pendingArchitectAction": None})
        item = items(self.snap(data))["ACME-6"]
        self.assertEqual((item["state"], item["detail"], item["waitingOn"]), ("waiting", "Approve the plan", ["Architect"]))

    def test_a_blocked_run_is_blocked_with_its_reason_not_an_ordinary_pull_request(self):
        snap = self.snap(blocked_run(dataset()))
        item = items(snap)["ACME-6"]
        self.assertEqual((item["state"], item["waitingOn"]), ("blocked", ["Architect"]))
        self.assertIn("tests red after 2 repairs", item["detail"])
        self.assertIn("tests red after 2 repairs", find(snap, "ACME-6")[1]["blocked"])
        self.assertIsNone(find(snap, "ACME-3")[1]["blocked"])

    def test_a_merged_item_is_no_longer_blocked(self):
        snap = self.snap(blocked_run(dataset(), "ACME-1"))
        self.assertEqual(items(snap)["ACME-1"]["state"], "done")
        self.assertIsNone(find(snap, "ACME-1")[1]["blocked"])

    def test_queue_iteration_and_release_items_get_their_state(self):
        found = items(self.snap())
        self.assertEqual({k: found[k]["state"] for k in ("ACME-1", "ACME-2", "ACME-4")},
                         {"ACME-1": "done", "ACME-2": "inProgress", "ACME-4": "notStarted"})
        data = dataset()
        data["azdo"]["softwareRuns"][0]["stages"] = [stage("DEV"), stage("ACC")]  # not on production yet
        item = items(self.snap(data))["ACME-1"]
        self.assertEqual((item["state"], item["step"]), ("inProgress", "On ACC"))

    def test_the_steps_show_only_what_is_proven(self):
        found = items(self.snap())
        spec = found["ACME-6"]
        self.assertEqual(steps(spec, "done"), ["01 Analysis", "02 Code analysis", "03 Review"])
        self.assertEqual(steps(spec, "now"), ["04 Spec"])
        self.assertEqual(steps(spec, "todo"), ["05 Impl", "06 Close-out", "Pull request", "Merged", "Feature", "DEV",
                                               "ACC", "PRD", "DATA"])
        done = found["ACME-1"]  # no bundle: its route starts at the branch; no pull request was found for it
        self.assertEqual(steps(done, "done"), ["Branch", "Merged", "DEV", "ACC", "PRD"])
        self.assertEqual((steps(done, "todo"), steps(done, "unknown")), (["Feature"], ["Pull request", "DATA"]))
        self.assertEqual(found["ACME-4"]["steps"], [])  # not started: its route is not known yet

    def test_a_completed_pull_request_proves_that_step_of_a_merged_item(self):
        data = dataset()
        data["azdo"]["prs"].append({**data["azdo"]["prs"][0], "id": 5, "keys": ["ACME-1"], "status": "completed"})
        self.assertIn("Pull request", steps(items(self.snap(data))["ACME-1"], "done"))

    def test_an_integrated_item_stands_at_its_own_step_with_the_pull_request_to_main_still_to_do(self):
        item = items(self.snap())["ACME-2"]
        self.assertEqual(item["step"], "Integrated in feature/sprint-48")
        self.assertEqual((steps(item, "done"), steps(item, "now")), (["Branch"], ["Integrated"]))
        self.assertIn("Pull request", steps(item, "todo"))

    def test_an_extra_pass_is_a_step_of_its_own_and_a_factory_run_does_07_before_06(self):
        def route(**bundle):
            data = dataset()
            data["speccen"]["items"][0].update(bundle)
            item = items(self.snap(data))["ACME-6"]
            return item["step"], steps(item, "done")[-1], steps(item, "now"), steps(item, "todo")[0]
        self.assertEqual(route(phase=7, mode="factory", phaseStatus="COMPLETE"),
                         ("07 Retro", "05 Impl", ["07 Retro"], "06 Close-out"))
        self.assertEqual(route(phase=7, mode="guided"), ("07 Retro", "06 Close-out", ["07 Retro"], "Pull request"))
        self.assertEqual(route(phase=8, mode="factory"), ("08 Reference", "06 Close-out", ["08 Reference"], "Pull request"))

    def test_a_merged_item_does_not_claim_phases_its_bundle_never_reached(self):
        data = blocked_run(dataset(), "ACME-1")
        item = items(self.snap(data))["ACME-1"]
        self.assertIn("05 Impl", steps(item, "done"))
        self.assertIn("06 Close-out", steps(item, "unknown"))

    def test_a_finished_run_with_a_pull_request_has_passed_all_its_phases(self):
        data = blocked_run(dataset())
        data["speccen"]["items"][0].update(phase=8, phaseStatus="COMPLETE")
        item = items(self.snap(data))["ACME-6"]
        self.assertEqual(steps(item, "done")[-2:], ["06 Close-out", "08 Reference"])
        self.assertEqual(steps(item, "now"), ["Pull request"])

    def test_a_draft_pull_request_does_not_mark_open_phases_as_done(self):
        item = items(self.snap(blocked_run(dataset())))["ACME-6"]
        self.assertEqual(steps(item, "now"), ["05 Impl", "Pull request"])
        self.assertIn("06 Close-out", steps(item, "todo"))

    def test_the_time_at_the_step_counts_from_when_it_got_there(self):
        found = items(self.snap())
        self.assertEqual(found["ACME-3"]["ageDays"], 1.9)   # pull request opened 18 Dec 11:00
        self.assertEqual(found["ACME-1"]["ageDays"], 2.5)   # on PRD since 17 Dec 22:00
        self.assertIsNone(found["ACME-4"]["ageDays"])       # nobody knows when it entered the queue

    def test_rows_come_by_state_and_then_longest_at_the_step_first(self):
        self.assertEqual([i["key"] for i in self.snap(blocked_run(dataset(), "ACME-2"))["items"]],
                         ["ACME-3", "ACME-2", "ACME-4", "ACME-5", "ACME-6", "ACME-1"])
        self.assertEqual([i["key"] for i in self.snap()["items"]][:2], ["ACME-6", "ACME-3"])

    def test_the_needs_team_table_did_not_change(self):
        data = blocked_run(dataset())
        data["azdo"]["prs"].append({**data["azdo"]["prs"][0], "id": 9, "reviewers": [{"name": "Alice", "vote": -10}]})
        whats = [(n["key"], n["what"], n["who"]) for n in self.snap(data)["needsTeam"]]
        self.assertEqual(whats, [("ACME-3", "Pull request", ["Alice", "Bram"]),
                                 ("ACME-3", "Pull request: waiting for author", ["Ann"]),
                                 (None, "Approval: Release 2026.050 → DATA", ["Dev team"])])


class HiddenItemsTests(unittest.TestCase):
    def test_release_task_and_keys_without_jira_are_not_board_items(self):
        data = dataset()
        data["jira"]["items"].append(jira_issue("ACME-90", title="Release Sprint 48", backlog=True))
        data["git"]["items"].append({"key": "ACME-77", "branches": [], "commits": ["b"]})
        snap = combine.combine(data, CFG, NOW)
        self.assertEqual(find(snap, "ACME-90"), (None, None))
        self.assertEqual(find(snap, "ACME-77"), (None, None))
        self.assertTrue(any("not in the Jira data" in o for o in snap["observations"]))

    def test_landing_time_is_the_first_deploy_that_contains_the_item(self):
        data = dataset()
        data["azdo"]["softwareRuns"].append({"pipeline": "Release", "runName": "2026.040",
                                             "sourceBranch": "main", "sourceSha": "b", "queuedBy": "P",
                                             "stages": [stage("DEV", finished="2026-12-10T12:00:00Z")]})
        rec_dev = combine.combine(data, CFG, NOW)
        _, item = find(rec_dev, "ACME-1")
        self.assertEqual(item["environments"]["DEV"], "yes")
        # first DEV deploy with commit b is 2026.040 on 10 Dec, not the later 2026.050
        self.assertEqual(rec_dev["velocity"]["staircase"]["DEV"], 0.1)


def with_runs(*runs, unkeyed=(), removed=()):
    """The data sets with these speccen runs only: (Jira key, mode, time). ACME-4 is a bug, ACME-5 a story, ACME-1 a task."""
    data = dataset()
    base = data["speccen"]["items"][0]

    def bundles(entries):
        return [{**base, "key": key, "bundle": f"{key}.run_{n}", "mode": mode, "time": time} for n, (key, mode, time) in enumerate(entries)]
    data["speccen"].update(items=bundles(runs), unkeyed=bundles(unkeyed), removed=bundles(removed))
    for bundle in data["speccen"]["unkeyed"]:
        del bundle["key"]
    return data


class TimeSpentTests(unittest.TestCase):
    """Active time in speccen runs per issue type and mode, over the sprints of the charts: 2026-10-06 to 2026-12-28."""

    def spent(self, data, cfg=CFG):
        self.assertEqual(schema.validate_connector(data["speccen"], "speccen"), [])
        return combine.combine(data, cfg, NOW)["velocity"]["timeSpent"]

    def test_time_is_split_by_issue_type_and_by_the_mode_of_each_run(self):
        spent = self.spent(with_runs(("ACME-4", "guided", active("2026-12-15T10:00", 60)),
                                     ("ACME-4", "autonomous", active("2026-12-16T10:00", 30)),
                                     ("ACME-1", "interactive", active("2026-11-02T10:00", 120)),
                                     ("ACME-5", "factory", active("2026-12-01T10:00", 50)),
                                     ("ACME-5", "factory", active("2026-12-02T10:00", 40))))
        self.assertEqual(spent["minutes"], {"Bug": {"guided": 60, "autonomous": 30}, "Task": {"interactive": 120},
                                            "Story": {"factory": 90}})
        self.assertEqual(spent["runs"], {"included": 5, "notIncluded": 0, "notMeasured": 0})

    def test_other_jira_type_names_count_as_the_config_says(self):
        data = with_runs(("ACME-5", "guided", active("2026-12-15T10:00", 60)), ("ACME-4", "guided", active("2026-12-15T10:00", 10)))
        data["jira"]["items"][3]["type"], data["jira"]["items"][4]["type"] = "BUG", "User Story"
        mapped = {**CFG, "jira": {**CFG["jira"], "issueTypes": {"Story": ["Verhaal", "User Story"]}}}
        self.assertEqual(self.spent(data, mapped)["minutes"], {"Bug": {"guided": 10}, "Task": {}, "Story": {"guided": 60}})
        unmapped = {**CFG, "jira": {k: v for k, v in CFG["jira"].items() if k != "issueTypes"}}
        self.assertEqual(self.spent(data, unmapped)["minutes"], {"Bug": {"guided": 10}, "Task": {}, "Story": {}})

    def test_what_is_no_bug_task_or_story_is_left_out_and_reported(self):
        data = with_runs(("ACME-4", "guided", active("2026-12-15T10:00", 60)),
                         ("ACME-3", "guided", active("2026-12-15T10:00", 5)),    # an epic
                         ("ACME-77", "guided", active("2026-12-15T10:00", 7)),   # Jira does not return it
                         unkeyed=[(None, "factory", active("2026-12-15T10:00", 9))])
        data["jira"]["items"][2]["type"] = "Epic"
        spent = self.spent(data)
        self.assertEqual(spent["minutes"], {"Bug": {"guided": 60}, "Task": {}, "Story": {}})
        self.assertEqual((spent["runs"], spent["notIncludedMinutes"]), ({"included": 1, "notIncluded": 3, "notMeasured": 0}, 21))

    def test_only_the_time_inside_the_period_counts(self):
        spent = self.spent(with_runs(("ACME-4", "guided", active("2026-10-05T23:30", 50)),       # 20 minutes in the first sprint
                                     ("ACME-4", "supervised", active("2026-12-28T23:50", 30)),   # 10 minutes in the last one
                                     ("ACME-4", "factory", active("2026-10-01T10:00", 60)),
                                     ("ACME-77", "factory", active("2026-10-01T10:00", 60))))
        self.assertEqual((spent["from"], spent["to"]), ("2026-10-06", "2026-12-28"))
        self.assertEqual(spent["minutes"]["Bug"], {"guided": 20, "supervised": 10})
        self.assertEqual(spent["runs"], {"included": 2, "notIncluded": 0, "notMeasured": 0})

    def test_the_first_moment_of_the_period_belongs_to_it_and_the_moment_after_it_does_not(self):
        lone_entries = [with_runs(("ACME-4", "guided", active(at, 0))) for at in ("2026-10-06T00:00", "2026-12-29T00:00")]
        self.assertEqual([self.spent(data)["runs"]["included"] for data in lone_entries], [1, 0])

    def test_a_removed_bundle_still_counts_but_changes_no_other_chart(self):
        kept = with_runs(("ACME-4", "guided", active("2026-12-15T10:00", 60)))
        both = with_runs(("ACME-4", "guided", active("2026-12-15T10:00", 60)), removed=[("ACME-5", "factory", active("2026-12-15T10:00", 15))])
        self.assertEqual(self.spent(both)["minutes"], {"Bug": {"guided": 60}, "Task": {}, "Story": {"factory": 15}})
        before, after = (combine.combine(data, CFG, NOW) for data in (kept, both))
        for snapshot in (before, after):
            del snapshot["velocity"]["timeSpent"]
        self.assertEqual(before, after)

    def test_runs_without_a_measured_time_are_counted_apart(self):
        def run(time, updated=None):
            return {**with_runs(("ACME-4", "guided", time))["speccen"]["items"][0], "lastUpdated": updated}
        data = with_runs()
        data["speccen"]["items"] = [run(not_measured("2026-12-15T10:00")), run(not_measured(), "2026-12-14"),
                                    run(not_measured("2026-09-15T10:00"), "2026-12-14"),
                                    run(not_measured())]  # no date at all: it may belong to the period, so it is reported
        self.assertEqual(self.spent(data)["runs"], {"included": 0, "notIncluded": 0, "notMeasured": 4})
        data["speccen"]["items"] = [run(not_measured("2026-09-15T10:00"), "2026-09-15"), run(not_measured(), "2026-09-15")]
        self.assertEqual(self.spent(data)["runs"], {"included": 0, "notIncluded": 0, "notMeasured": 0})

    def test_a_data_set_without_the_times_is_refused(self):
        for group in ("items", "unkeyed", "removed"):
            run = (("ACME-4", "guided", active("2026-12-15T10:00", 60)),)
            data = with_runs(*run) if group == "items" else with_runs(**{group: run})
            del data["speccen"][group][0]["time"]
            self.assertEqual(schema.validate_connector(data["speccen"], "speccen"), [f"$.{group}[0].time: required"])

    def test_a_data_set_with_an_unknown_mode_is_refused(self):
        for group in ("items", "unkeyed", "removed"):
            run = (("ACME-4", "gated", active("2026-12-15T10:00", 60)),)
            data = with_runs(*run) if group == "items" else with_runs(**{group: run})
            errors = schema.validate_connector(data["speccen"], "speccen")
            self.assertEqual([error.split(":")[0] for error in errors], [f"$.{group}[0].mode"])


FIVE_HOURS = (("ACME-4", "guided", active("2026-12-15T10:00", 60)), ("ACME-4", "autonomous", active("2026-12-16T10:00", 30)),
              ("ACME-1", "interactive", active("2026-11-02T10:00", 120)), ("ACME-5", "factory", active("2026-12-01T10:00", 90)))


class DoughnutTests(unittest.TestCase):
    """The time chart as it is on the page: three rings, from the inside out bug or not, issue type, mode."""

    def card(self, data):
        self.page = render.render(combine.combine(data, CFG, NOW))
        cards = [c for c in re.split(r'<div class="chart[^"]*">', self.page) if c.startswith("<h4>Time spent per issue type and mode</h4>")]
        self.assertEqual(len(cards), 1)
        return cards[0]

    def rings(self, card, digits=2):
        """The slices as drawn, per ring: (name, start, end, fill), the angles as a share of the circle, clockwise from the top."""
        width, height = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', card).groups())

        def turn(point):
            return round(math.atan2(point[0] - width / 2, height / 2 - point[1]) / math.tau % 1, digits) % 1
        rings = {}
        for title, path, fill in re.findall(r'<title>([^<]*)</title><path d="([^"]*)" fill="([^"]*)"', card):
            start, radius, middle, _, end = [tuple(map(float, p)) for p in re.findall(r"(-?[\d.]+),(-?[\d.]+)", path)][:5]
            for point in (start, middle, end):
                self.assertAlmostEqual(math.hypot(point[0] - width / 2, point[1] - height / 2), radius[0], 1)
            self.assertAlmostEqual((turn(middle) - turn(start)) % 1, (turn(end) - turn(middle)) % 1, 2)
            rings.setdefault(radius[0], []).append((title.split(":")[0], turn(start), turn(end) or 1, fill))
        return [rings[radius] for radius in sorted(rings)]

    def names(self, card):
        """The names around the outer ring: (text, x, y, side)."""
        return [(text, float(x), float(y), side) for x, y, side, text in
                re.findall(r'<text x="([\d.]+)" y="([\d.]+)" text-anchor="(start|end)"[^>]*>([^<]*)</text>', card)]

    def test_every_slice_lies_outside_its_own_parts_and_each_ring_is_the_same_total(self):
        self.assertEqual([[s[:3] for s in ring] for ring in self.rings(self.card(with_runs(*FIVE_HOURS)))], [
            [("Bugs", 0, .3), ("Non-bugs", .3, 1)],
            [("Bugs", 0, .3), ("Tasks", .3, .7), ("Stories", .7, 1)],
            [("Bugs · Guided", 0, .2), ("Bugs · Autonomous", .2, .3), ("Tasks · Interactive", .3, .7), ("Stories · Factory", .7, 1)]])

    def test_a_single_run_closes_all_three_rings(self):
        rings = self.rings(self.card(with_runs(("ACME-5", "guided", active("2026-12-15T10:00", 60)))), 5)
        self.assertEqual([[s[:3] for s in ring] for ring in rings], [[("Non-bugs", 0, 1)], [("Stories", 0, 1)], [("Stories · Guided", 0, 1)]])
        self.assertNotRegex(self.page, r"\.rings path\{[^}]*stroke:")  # it would draw a line where the ring closes

    def test_the_gap_between_slices_does_not_hide_a_thin_slice(self):
        card = self.card(with_runs(("ACME-4", "guided", active("2026-12-15T10:00", 5)), ("ACME-5", "guided", active("2026-12-15T10:00", 4995))))
        for (thin, start, end, _), (wide, after, last, _) in self.rings(card, 5):
            self.assertTrue(thin.startswith("Bugs") and .0005 < end - start < .001, (thin, start, end))
            self.assertTrue(end < after and last < 1, (wide, after, last))
        self.assertNotRegex(self.page, r"\.rings path\{[^}]*stroke:")

    def test_pointing_at_a_slice_gives_its_hours_and_shares(self):
        card = self.card(with_runs(*FIVE_HOURS))
        self.assertIn("<title>Bugs · Guided: 1 h · 20% of all time · 67% of bug time</title>", card)
        self.assertIn("<title>Non-bugs: 3.5 h · 70% of all time</title>", card)

    def test_a_minute_does_not_read_as_no_time(self):
        card = self.card(with_runs(("ACME-4", "guided", active("2026-12-15T10:00", 1)), ("ACME-5", "guided", active("2026-12-15T10:00", 600))))
        self.assertIn("<title>Bugs · Guided: &lt;0.1 h · &lt;1% of all time · 100% of bug time</title>", card)
        self.assertIn(">&lt;0.1 h</tspan>", self.card(with_runs(("ACME-4", "guided", active("2026-12-15T10:00", 1)))))

    def test_the_table_lists_every_slice_with_the_same_numbers(self):
        rows = re.findall(r"<tr>((?:<td>[^<]*</td>)+)</tr>", self.card(with_runs(*FIVE_HOURS)))
        self.assertEqual([re.findall(r"<td>([^<]*)</td>", row) for row in rows], [
            ["Bugs", "1.5 h", "30%", ""], ["Bugs · Guided", "1 h", "20%", "67%"], ["Bugs · Autonomous", "0.5 h", "10%", "33%"],
            ["Non-bugs", "3.5 h", "70%", ""],
            ["Tasks", "2 h", "40%", ""], ["Tasks · Interactive", "2 h", "40%", "100%"],
            ["Stories", "1.5 h", "30%", ""], ["Stories · Factory", "1.5 h", "30%", "100%"],
            ["Total", "5 h", "100%", ""]])

    def test_the_names_and_the_total_can_be_read_without_pointing(self):
        card = self.card(with_runs(*FIVE_HOURS))
        self.assertEqual([name for name, *_ in self.names(card)], ["Guided 20%", "Autonomous 10%", "Interactive 40%", "Factory 30%"])
        inside = [" ".join(re.findall(r"<tspan[^>]*>([^<]*)</tspan>", text)) for text in re.findall(r"<text[^>]*>(<tspan.*?)</text>", card)]
        self.assertEqual(inside, ["Bugs 30%", "Non- bugs 70%", "Bugs 30%", "Tasks 40%", "Stories 30%", "Total 5 h 100%"])
        self.assertNotIn('class="legend"', card)

    def test_a_combination_without_time_is_not_shown(self):
        card = self.card(with_runs(*FIVE_HOURS[:3]))  # nothing in factory mode, no story
        for name in ("Factory", "Stories", "Supervised"):
            self.assertNotIn(name, card)
        card = self.card(with_runs(FIVE_HOURS[0]))  # one bug
        self.assertNotIn("Non-bugs", card)
        self.assertIn('aria-label="1 h: bugs 100%"', card)

    def test_the_less_the_architect_is_present_the_lighter_the_slice(self):
        card = self.card(with_runs(*[("ACME-5", mode, active("2026-12-15T10:00", 60)) for mode in reversed(MODES)]))
        shades = re.findall(r'<title>Stories · (\w+):[^<]*</title><path [^>]*fill-opacity="([\d.]+)"', card)
        self.assertEqual([mode.lower() for mode, _ in shades], list(MODES))
        self.assertTrue(all(float(a) > float(b) for (_, a), (_, b) in zip(shades, shades[1:])), shades)

    def test_many_thin_slices_keep_their_names_apart(self):
        def runs(*wide):
            return with_runs(*[(key, mode, active("2026-11-15T10:00", 10000 if (key, mode) in wide else 10))
                               for key in ("ACME-4", "ACME-1", "ACME-5") for mode in MODES])
        top, bottom = runs(("ACME-5", "interactive")), runs(("ACME-4", "interactive"), ("ACME-5", "factory"))
        for where, data in (("top", top), ("bottom", bottom)):
            with self.subTest(where):
                card = self.card(data)
                width, height = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', card).groups())
                names, edge = self.names(card), max(float(r) for r in re.findall(r" A([\d.]+),", card))
                self.assertEqual(sorted(text.split()[0].lower() for text, *_ in names), sorted(MODES * 3))
                for side in ("start", "end"):
                    heights = sorted(y for _, _, y, s in names if s == side)
                    self.assertTrue(all(b - a >= 12 for a, b in zip(heights, heights[1:])), heights)
                    self.assertTrue(8 <= heights[0] and heights[-1] <= height, heights)
                for text, x, y, _ in names:
                    self.assertGreater(math.hypot(x - width / 2, y - height / 2), edge, text)
                self.assertGreater(card.count("<polyline"), 8)  # a line leads to each name that had to move
        self.assertNotIn("<polyline", self.card(with_runs(*FIVE_HOURS)))

    def test_a_legend_names_every_color_when_a_slice_is_too_thin_for_its_name(self):
        card = self.card(with_runs(("ACME-4", "guided", active("2026-12-15T10:00", 5)), ("ACME-5", "guided", active("2026-12-15T10:00", 995))))
        self.assertNotIn(">Bugs</tspan>", card)
        legend = re.findall(r'<i style="background:([^;"]*);opacity:([^"]*)"></i>([^<]*)</span>', card)
        self.assertEqual([name for _, _, name in legend], ["Bugs", "Non-bugs", "Stories"])
        for color, shade, name in legend:
            self.assertRegex(card, rf'<title>{name}: [^<]*</title><path [^>]*fill="{re.escape(color)}" fill-opacity="{shade}"')

    def test_a_type_has_the_color_it_has_on_the_rest_of_the_page(self):
        rings = self.rings(self.card(with_runs(*FIVE_HOURS)))
        cards = dict(map(reversed, re.findall(r'style="background:(var\(--series-\d\))" title="(Bug|Story|Task)"', self.page)))
        drawn = {(name.split(" · ")[0], fill) for ring in rings for name, _, _, fill in ring if name != "Non-bugs"}
        self.assertEqual(drawn, {("Bugs", cards["Bug"]), ("Tasks", cards["Task"]), ("Stories", cards["Story"])})

    def test_it_says_what_it_covers_and_how_it_was_measured(self):
        run = ("ACME-4", "guided", active("2026-12-15T10:00", 60))
        data = with_runs(*[run] * 12, ("ACME-4", "guided", not_measured("2026-12-15T10:00")),
                         unkeyed=[(None, "guided", active("2026-12-15T10:00", 90))] * 3)
        data["speccen"]["idleLimitMinutes"] = 45
        text = re.sub(r"<[^>]*>", " ", self.card(data))
        for part in ("S43–S48 (2026-10-06 – 2026-12-28)", "estimate", "45 minutes", "12 bundles included", "3 not included (4.5 h", "1 not measured"):
            self.assertIn(part, text)
        self.assertIn("1 bundle included", self.card(with_runs(run)))

    def test_without_any_time_there_is_a_message_and_still_the_coverage(self):
        card = self.card(with_runs(unkeyed=[(None, "factory", active("2026-12-15T10:00", 90))]))
        self.assertNotIn("<svg", card)
        self.assertIn('class="empty"', card)
        self.assertIn("0 bundles included", card)
        self.assertIn("1 not included", card)

    def test_a_stale_source_is_named_instead_of_counting_nothing(self):
        for source in ("jira", "speccen"):
            card = self.card({**with_runs(*FIVE_HOURS), source: None})
            self.assertNotIn("<svg", card)
            self.assertIn(source, re.search(r'<div class="empty">([^<]*)', card).group(1))
            self.assertNotIn("included", card)

    def test_an_idle_limit_that_is_no_positive_number_is_reported_on_the_page(self):
        data = with_runs(*FIVE_HOURS)
        self.card(data)
        self.assertNotIn("idleLimitMinutes", self.page)
        data["speccen"]["idleLimitIgnored"] = '"half an hour"'
        self.card(data)
        note = re.search(r'<div class="banner note">([^<]*idleLimitMinutes[^<]*)</div>', self.page).group(1)
        self.assertIn("half an hour", note)
        self.assertIn("30 minutes", note)


class RenderTests(unittest.TestCase):
    def test_page_script_is_valid_javascript(self):
        import re
        import shutil
        import subprocess
        import tempfile
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        page = render.render(combine.combine(dataset(), CFG, NOW))
        for i, script in enumerate(re.findall(r"<script>(.*?)</script>", page, re.S)):
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
                f.write(script)
            result = subprocess.run([node, "--check", f.name], capture_output=True, text=True)
            os.unlink(f.name)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_theme_and_search_work_when_the_browser_refuses_to_store_settings(self):
        import re
        import shutil
        import subprocess
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        page = render.render(combine.combine(dataset(), CFG, NOW))
        stub = """
        const heard = [], el = id => ({ textContent: '{"items":{},"meta":{"links":{}}}', setAttribute() {}, removeAttribute() {},
          addEventListener(type, run) { heard.push(id + ':' + type); if (id === 'theme') run(); } });
        globalThis.document = { ...el('document'), documentElement: el('root'), getElementById: el, querySelectorAll: () => [] };
        Object.defineProperty(globalThis, 'localStorage', { get() { throw new Error('storage refused'); } });
        """
        script = stub + "".join(re.findall(r"<script>(.*?)</script>", page, re.S)) + "\nconsole.log(heard.join(' '));"
        result = subprocess.run([node, "-"], input=script, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("theme:click", result.stdout)
        self.assertIn("search:input", result.stdout)

    def test_red_to_orange_means_a_bug_and_nothing_else_in_every_theme(self):
        import colorsys
        import re
        data = dataset()
        data["jira"]["items"][0]["type"] = "Bug"  # merged, so it is in the chart as well as on a card
        data["jira"]["items"][5]["type"] = "Epic"
        page = render.render(combine.combine(data, CFG, NOW))
        types = "(Bug|Story|Task|Epic)"
        cards = re.findall(rf'style="background:var\((--series-\d)\)" title="{types}"', page)
        chart = re.findall(rf'fill="var\((--series-\d)\)"><title>S\d+ · {types}: ', page)
        self.assertEqual(({typ for _, typ in cards}, {typ for _, typ in chart}), ({"Bug", "Story", "Task", "Epic"}, {"Bug"}))
        themes = [dict(re.findall(r"(--series-\d):#([0-9a-f]{6})", line)) for line in page.splitlines() if "--series-1:#" in line]
        self.assertEqual(len(themes), 3)  # light, dark by the system setting, dark by the button
        for theme in themes:
            for slot, typ in {*cards, *chart}:
                red, green, blue = (int(theme[slot][i:i + 2], 16) / 255 for i in (0, 2, 4))
                hue = colorsys.rgb_to_hls(red, green, blue)[0] * 360  # 0 is red, 20 orange, 40 amber, 210 blue
                self.assertEqual(hue < 30 or hue > 330, typ == "Bug", f"{typ} is drawn in #{theme[slot]}")

    def test_embedded_details_json_parses_and_covers_every_card(self):
        import re
        snap = combine.combine(dataset(), CFG, NOW)
        page = render.render(snap)
        raw = re.search(r'<script type="application/json" id="sf-data">(.*?)</script>', page, re.S).group(1)
        details = json.loads(raw.replace("<\\/", "</"))["items"]
        keys = set(re.findall(r'data-key="([^"]+)"', page))
        self.assertTrue(keys)
        self.assertEqual(keys, set(details))

    def parts(self, data=None):
        """The page cut into: above the tabs, the workflow view, the work items view, the metrics below."""
        import re
        page = render.render(combine.combine(data or dataset(), CFG, NOW))
        cut = [page.index(mark) for mark in ('role="tablist"', 'id="view-workflow"', 'id="view-items"', "<h2>Release cycle")]
        self.assertEqual(cut, sorted(cut))
        return page[:cut[1]], page[cut[1]:cut[2]], page[cut[2]:cut[3]], re.split("<div id=.pop.", page[cut[3]:])[0]

    def test_the_workflow_and_the_work_items_each_have_their_own_tab(self):
        top, workflow, work_items, _ = self.parts()
        self.assertIn('aria-controls="view-workflow" aria-selected="true"', top)
        self.assertIn('aria-controls="view-items" aria-selected="false"', top)
        for text in ('class="board"', "Queue", "Iteration", "Release"):
            self.assertIn(text, workflow)
        self.assertNotIn('class="board"', work_items)
        self.assertIn("hidden", work_items[:work_items.index(">")])
        for key in ("ACME-1", "ACME-3", "ACME-4", "ACME-6"):
            self.assertIn(f'data-key="{key}"', workflow)
            self.assertIn(f'data-key="{key}"', work_items)

    def test_without_scripts_both_views_can_still_be_read(self):
        top, _, _, _ = self.parts()
        self.assertIn("<noscript><style>#view-items{display:block!important}</style></noscript>", top)

    def test_the_metrics_stay_below_the_tabs(self):
        _, workflow, work_items, metrics = self.parts()
        for title in ("Release cycle", "Needs development team", "Factory velocity", "<h2>Pipeline", "Charts", "Time spent per issue type"):
            self.assertIn(title, metrics)
            self.assertNotIn(title, workflow + work_items)

    def test_a_work_item_row_says_where_it_stands_and_who_it_waits_for(self):
        import re
        _, _, work_items, _ = self.parts()
        row = re.search(r'<tr class="item"[^>]*data-key="ACME-3".*?</tr>', work_items, re.S).group(0)
        for text in ("<b>Pull request</b>", "2 reviews open", "Alice, Bram", "2 days", "/pullrequest/7"):
            self.assertIn(text, row)
        self.assertIn("Now: Pull request", re.search(r'class="steps"[^>]*aria-label="([^"]*)"', row).group(1))

    def test_every_state_has_a_tile_and_a_group_and_they_add_up(self):
        import re
        _, _, work_items, _ = self.parts(blocked_run(dataset(), "ACME-2"))
        tiles = dict(re.findall(r'<div class="lab">([^<]*)</div><div class="num">(\d+)</div>', work_items))
        self.assertEqual(tiles, {"Waiting": "1", "Blocked": "1", "In progress": "0", "Not started": "3", "Done": "1"})
        self.assertEqual(work_items.count('<details class="lane"'), 5)
        self.assertEqual(work_items.count('<tr class="item"'), 6)

    def test_a_blocked_card_stands_out_and_says_why(self):
        import re
        _, workflow, _, _ = self.parts(blocked_run(dataset()))
        card = re.search(r'<div class="card blocked"[^>]*data-key="ACME-6"[^>]*>.*?</div></div>|'
                         r'<div class="card blocked"[^>]*data-key="ACME-6"[^>]*>', workflow, re.S).group(0)
        self.assertIn("tests red after 2 repairs", re.search(r'data-tip="([^"]*)"', card).group(1))
        self.assertIn("⛔ Blocked", workflow)
        self.assertEqual(workflow.count('class="card blocked"'), 1)

    def test_text_from_the_sources_is_escaped_in_the_rows(self):
        data = blocked_run(dataset())
        data["speccen"]["items"][0]["pendingArchitectAction"] = '"><script>alert(1)</script>'
        data["jira"]["items"][5]["title"] = "<img src=x onerror=alert(1)>"
        _, workflow, work_items, _ = self.parts(data)
        self.assertNotIn("<script>", workflow + work_items)
        self.assertNotIn("<img", workflow + work_items)

    def test_render_has_search_sections_and_keys(self):
        html = render.render(combine.combine(dataset(), CFG, NOW))
        self.assertIn('id="search"', html)
        for text in ("Queue", "Iteration", "Release", "Needs development team", "Factory velocity",
                     "Release cycle", "ACME-1", "ACME-4", "<svg"):
            self.assertIn(text, html)
        self.assertNotIn("<script src", html)


class SampleTests(unittest.TestCase):
    """examples/software-factory-dashboard: the committed page is what the engine makes of the invented project now."""

    def test_sample_is_current(self):
        import importlib.util
        import tempfile
        path = os.path.join(os.path.dirname(__file__), "..", "..", "examples", "software-factory-dashboard", "make_sample.py")
        spec = importlib.util.spec_from_file_location("dashboard_make_sample", path)
        sample = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sample)
        with tempfile.TemporaryDirectory() as tmp:
            fresh = sample.build(tmp).read_text(encoding="utf-8")
        committed = (sample.HERE / "index.html").read_text(encoding="utf-8")
        self.assertTrue(fresh == committed, "index.html is out of date: rerun examples/software-factory-dashboard/make_sample.py")
        work_items = committed[committed.index('id="view-items"'):committed.index("<h2>Release cycle")]
        self.assertNotIn("Nothing here.", work_items, "the sample should have an item in every state")


if __name__ == "__main__":
    unittest.main()
