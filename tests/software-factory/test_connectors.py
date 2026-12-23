import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "skills", "factory", "engine"))

from connectors import gitcmd, git_connector, speccen_connector, jira_connector  # noqa: E402
from factory import schema  # noqa: E402

CFG = {
    "integrationBranches": ["main", "stream/main"],
    "intermediateBranchPatterns": ["feature/sprint-*", "stream/*/main"],
    "jira": {"projectKeys": ["ACME"], "backlogJql": "project = ACME AND x",
             "releaseTaskPattern": "^\\s*Release Sprint\\s+(\\d+)"},
    "stageLabels": ["ReadyForTriage", "ReadyForDevelopment"],
    "environmentDeployLabels": {"PRD": "DeployedToPrd"},
    "markerLabels": ["OnHold"],
}

STATE = """---
type: State
---

# Workflow State

| Field | Value |
|---|---|
| Current Phase | IMPLEMENTATION PHASE |
| Current Phase Folder | phase-05-implementation |
| Phase Status | AWAITING ARCHITECT REVIEW |
| Last Updated | 2026-12-15 |
| Pending Architect Action | Review the delegated decisions |
"""

LOG = """# Workflow History

## 2026-12-09

- **14:54 — IMPLEMENTATION subagent** — gate-check
- **11:23 — SPECIFICATION subagent** — gate-check

## 2026-12-08

- **10:59 — FEATURE ANALYSIS** — interview
"""


def git(repo, *args, env=None):
    subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, env=env)


class TempRepo:
    def __enter__(self):
        self.path = tempfile.mkdtemp()
        git(self.path, "init", "-q", "-b", "main")
        git(self.path, "config", "user.email", "t@example.com")
        git(self.path, "config", "user.name", "Tester")
        return self

    def commit(self, message, files=None):
        files = files or {f"f{len(os.listdir(self.path))}.txt": message}
        for name, content in files.items():
            full = os.path.join(self.path, name)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8", newline="\n") as f:
                f.write(content)
        git(self.path, "add", "-A")
        git(self.path, "commit", "-q", "-m", message)

    def __exit__(self, *exc):
        shutil.rmtree(self.path, ignore_errors=True)


class GitCmdTests(unittest.TestCase):
    def test_push_is_not_allowed(self):
        with self.assertRaises(ValueError):
            gitcmd.run(".", "push")

    def test_reset_is_not_allowed(self):
        with self.assertRaises(ValueError):
            gitcmd.run(".", "reset", "--hard")


class GitConnectorTests(unittest.TestCase):
    def test_branch_roles(self):
        roles = {n: git_connector.branch_role(n, CFG) for n in [
            "main", "stream/main", "feature/sprint-48", "stream/distributed-cache/main",
            "feature/acme-4404-x", "fix/other"]}
        self.assertEqual(roles, {
            "main": "integration", "stream/main": "integration",
            "feature/sprint-48": "intermediate", "stream/distributed-cache/main": "intermediate",
            "feature/acme-4404-x": "key", "fix/other": None})

    def test_collect_finds_keys_and_claude_trailer(self):
        with TempRepo() as r:
            r.commit("ACME-1 first change")
            r.commit("second\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
            out = git_connector.collect(r.path, CFG, "2026-01-01T00:00:00Z", "2000-01-01T00:00:00Z",
                                        namespace="refs/heads", fetch=False)
        self.assertEqual(schema.validate_connector(out, "git"), [])
        self.assertEqual([i["key"] for i in out["items"]], ["ACME-1"])
        self.assertEqual(len(out["items"][0]["commits"]), 1)
        flags = sorted(c["claudeCoAuthored"] for c in out["commits"])
        self.assertEqual(flags, [False, True])
        self.assertEqual(out["branches"][0]["role"], "integration")


class SpeccenConnectorTests(unittest.TestCase):
    def test_parse_state(self):
        st = speccen_connector.parse_state(STATE)
        self.assertEqual(st["phase"], 5)
        self.assertEqual(st["phaseStatus"], "AWAITING ARCHITECT REVIEW")
        self.assertEqual(st["lastUpdated"], "2026-12-15")
        self.assertEqual(st["pendingArchitectAction"], "Review the delegated decisions")

    def test_parse_log_takes_first_time_per_phase(self):
        hist = speccen_connector.parse_log(LOG)
        self.assertEqual([h["phase"] for h in hist], [1, 4, 5])
        self.assertTrue(hist[0]["at"].startswith("2026-12-08T10:59"))

    def test_collect_reads_bundles_from_git(self):
        with TempRepo() as r:
            r.commit("speccen", {
                ".speccen/speccen-config.yaml": "mode: gated\n",
                ".speccen/bundles/acme-7.do_a_thing/STATE.md": STATE,
                ".speccen/bundles/acme-7.do_a_thing/log.md": LOG,
                ".speccen/bundles/acme-7.do_a_thing/speccen-config.yaml": "version: 6\nmode: supervised   # x\n",
            })
            out = speccen_connector.collect(r.path, CFG, "2026-01-01T00:00:00Z", "2000-01-01T00:00:00Z",
                                            namespace="refs/heads", fetch=False)
        self.assertEqual(schema.validate_connector(out, "speccen"), [])
        item = out["items"][0]
        self.assertEqual((item["key"], item["phase"], item["mode"]), ("ACME-7", 5, "supervised"))
        self.assertEqual(item["branches"], ["main"])

    def test_a_bundle_without_its_own_mode_shows_the_projects_old_gated_as_interactive(self):
        with TempRepo() as r:
            r.commit("speccen", {".speccen/speccen-config.yaml": "mode: gated\n",
                                 ".speccen/bundles/acme-8.other/STATE.md": STATE})
            out = speccen_connector.collect(r.path, CFG, "2026-01-01T00:00:00Z", "2000-01-01T00:00:00Z",
                                            namespace="refs/heads", fetch=False)
        self.assertEqual(schema.validate_connector(out, "speccen"), [])
        self.assertEqual(out["items"][0]["mode"], "interactive")


class JiraConnectorTests(unittest.TestCase):
    def issue(self, key, title="t", labels=None, typ="Task"):
        return {"key": key, "title": title, "labels": labels or [], "issueType": {"name": typ},
                "status": {"name": "To Do", "categoryName": "To Do"},
                "created": "2026-12-01T10:00:00.000+0100", "updated": "2026-12-02T10:00:00.000+0100"}

    def test_merges_queries_and_detects_release_tasks(self):
        calls = []

        def fake(jql):
            calls.append(jql)
            if jql.startswith("parent in"):
                return [self.issue("ACME-10", "Deploy to PRD", typ="Sub-task") | {"parent": {"key": "ACME-9"}}]
            if len(calls) == 1:
                return [self.issue("ACME-1", labels=["ReadyForQA"])]
            return [self.issue("ACME-1"), self.issue("ACME-9", "Release Sprint 48"),
                    self.issue("ACME-11", "a story", typ="Story"),
                    self.issue("ACME-10", "Deploy to PRD", typ="Sub-task") | {"parent": {"key": "ACME-9"}}]

        out = jira_connector.collect(CFG, "2026-12-06T00:00:00Z", "2026-09-21T00:00:00Z", search=fake)
        self.assertEqual(schema.validate_connector(out, "jira"), [])
        # every issue type except sub-tasks is an item
        self.assertEqual(sorted(i["key"] for i in out["items"]), ["ACME-1", "ACME-11", "ACME-9"])
        self.assertFalse(out["pipelineLabelsInUse"])
        self.assertEqual(out["releaseTasks"][0]["sprint"], 48)
        self.assertEqual(out["releaseTasks"][0]["subtasks"][0]["key"], "ACME-10")

    def test_windowed_search_splits_until_under_the_cap(self):
        import datetime

        def fake(jql):
            # 150 issues spread over the window: a full window returns the cap
            return [self.issue(f"ACME-{n}") for n in range(100)] if "2026-01-01" in jql and "2026-03-01" in jql \
                else [self.issue(f"ACME-{n}") for n in range(40)]

        rows = jira_connector.search_windowed(fake, "project = ACME",
                                              datetime.date(2026, 1, 1), datetime.date(2026, 3, 1))
        self.assertEqual(len(rows), 80)  # split once into two windows of 40

    def test_pipeline_label_in_use(self):
        out = jira_connector.collect(CFG, "a", "b",
                                     search=lambda jql: [self.issue("ACME-2", labels=["ReadyForTriage"])])
        self.assertTrue(out["pipelineLabelsInUse"])


if __name__ == "__main__":
    unittest.main()


class AzdoConnectorTests(unittest.TestCase):
    CFG = {"azdo": {"org": "https://dev.azure.com/x", "project": "P", "repository": "R",
                    "softwareDefinitions": {"10": "Release"}, "dataDefinitions": {"12": "Master data"},
                    "softwareStagePattern": "^DEPLOY_TO_(?P<env>[A-Z0-9_]+)$",
                    "dataStagePattern": "^DATA_SYNC_(?P<env>[A-Z0-9_]+)$", "timelineWorkers": 2},
           "jira": {"projectKeys": ["ACME"]},
           "environments": [{"code": c} for c in ("FEATURE", "DEV", "ACC", "PRD", "DATA")]}

    def fake(self, args):
        from connectors import azdo_connector  # noqa: F401
        if args[:3] == ["repos", "pr", "list"]:
            return [{"pullRequestId": 7, "title": "ACME-3 work", "sourceRefName": "refs/heads/feature/acme-3-x",
                     "targetRefName": "refs/heads/main", "status": "completed", "isDraft": False,
                     "creationDate": "2026-12-18T11:00:00Z", "closedDate": "2026-12-19T11:00:00Z",
                     "lastMergeCommit": {"commitId": "abc"}, "createdBy": {"displayName": "Ann"},
                     "reviewers": [{"displayName": "Alice", "vote": 10}]}]
        if "resource=builds" in " ".join(args) or "builds" in args:
            return {"value": [
                {"id": 1, "buildNumber": "2026.051", "definition": {"id": 10}, "sourceBranch": "refs/heads/main",
                 "sourceVersion": "c", "requestedFor": {"displayName": "Alice"}, "status": "completed"},
                {"id": 2, "buildNumber": "2026.050", "definition": {"id": 12}, "sourceBranch": "refs/heads/main",
                 "sourceVersion": "d", "requestedFor": {"displayName": "Dana"}, "status": "completed"}]}
        if "timeline" in args:
            build = [a for a in args if a.startswith("buildId=")][0]
            if build == "buildId=1":
                return {"records": [
                    {"id": "s1", "type": "Stage", "identifier": "DEPLOY_TO_DEV", "state": "completed",
                     "result": "succeeded", "finishTime": "2026-12-17T16:27:33Z"},
                    {"id": "s2", "type": "Stage", "identifier": "DEPLOY_TO_PRD", "state": "pending",
                     "result": None, "finishTime": None},
                    {"id": "c2", "type": "Checkpoint", "parentId": "s2", "state": "inProgress"},
                    {"id": "a2", "type": "Checkpoint.Approval", "parentId": "c2", "state": "inProgress"},
                    {"id": "s3", "type": "Stage", "identifier": "BUILD_COMPONENTS_STAGE", "state": "completed",
                     "result": "succeeded", "finishTime": "2026-12-17T16:15:16Z"}]}
            return {"records": [{"id": "d1", "type": "Stage", "identifier": "DATA_SYNC_DATA", "state": "completed",
                                 "result": "succeeded", "finishTime": "2026-12-16T01:00:00Z"}]}
        raise AssertionError(args)

    def test_collect_maps_stages_approvals_and_prs(self):
        from connectors import azdo_connector
        out = azdo_connector.collect(self.CFG, "2026-12-06T00:00:00Z", "2026-09-21T00:00:00Z", run=self.fake)
        self.assertEqual(schema.validate_connector(out, "azdo"), [])
        run = out["softwareRuns"][0]
        self.assertEqual({s["env"]: s["result"] for s in run["stages"]},
                         {"DEV": "succeeded", "PRD": "waitingForApproval"})
        self.assertEqual(out["pendingApprovals"][0]["stage"], "DEPLOY_TO_PRD")
        self.assertEqual(out["dataRuns"][0]["stages"][0]["env"], "DATA")
        pr = out["prs"][0]
        self.assertEqual((pr["keys"], pr["mergeSha"], pr["target"]), (["ACME-3"], "abc", "main"))
        self.assertEqual([i["key"] for i in out["items"]], ["ACME-3"])

    def test_only_read_commands_are_allowed(self):
        from connectors import azdo_connector
        with self.assertRaises(ValueError):
            azdo_connector.az(["repos", "pr", "update", "--id", "7"])
        with self.assertRaises(ValueError):
            azdo_connector.az(["devops", "invoke", "--http-method", "POST"])
