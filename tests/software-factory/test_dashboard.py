import copy
import datetime
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "skills", "factory", "engine"))

from dashboard import combine, render  # noqa: E402
from factory import schema  # noqa: E402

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
    speccen = env("speccen", items=[{
        "key": "ACME-6", "bundle": "ACME-6.thing", "title": "thing", "branches": ["main"], "phase": 4,
        "phaseName": "SPECIFICATION PHASE", "phaseStatus": "AWAITING ARCHITECT REVIEW", "mode": "interactive",
        "pendingArchitectAction": "Approve the plan", "phaseHistory": [{"phase": 1, "at": "2026-12-12T10:00:00+01:00"}],
        "retrospective": False, "lastUpdated": "2026-12-14"}])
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
        for title in ("Release cycle", "Needs development team", "Factory velocity", "<h2>Pipeline", "Charts"):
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
