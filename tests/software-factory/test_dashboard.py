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

    def test_embedded_details_json_parses_and_covers_every_card(self):
        import re
        snap = combine.combine(dataset(), CFG, NOW)
        page = render.render(snap)
        raw = re.search(r'<script type="application/json" id="sf-data">(.*?)</script>', page, re.S).group(1)
        details = json.loads(raw.replace("<\\/", "</"))["items"]
        keys = set(re.findall(r'data-key="([^"]+)"', page))
        self.assertTrue(keys)
        self.assertEqual(keys, set(details))

    def test_render_has_search_sections_and_keys(self):
        html = render.render(combine.combine(dataset(), CFG, NOW))
        self.assertIn('id="search"', html)
        for text in ("Queue", "Iteration", "Release", "Needs development team", "Factory velocity",
                     "Release cycle", "ACME-1", "ACME-4", "<svg"):
            self.assertIn(text, html)
        self.assertNotIn("<script src", html)


if __name__ == "__main__":
    unittest.main()
