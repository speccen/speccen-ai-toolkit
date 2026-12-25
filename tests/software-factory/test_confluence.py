import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "skills", "factory", "engine"))

from publish import confluence_summary as cs  # noqa: E402

SNAP = {
    "kpis": {"backlog": 5, "iteration": 9, "released": 12, "onPrd": 0, "completed": 20, "prdDeploys": 1,
             "leadTimeDays": 6.5, "mergeToPrdDays": None, "deploySuccessRate": 96, "agenticShare": 40},
    "period": {"from": "2026-12-06T00:00:00Z", "to": "2026-12-20T00:00:00Z", "days": 14},
    "generatedAt": "2026-12-20T13:35:00Z",
    "needsTeam": [{"key": "ACME-3", "what": "Pull request <review>", "who": ["Alice"]}],
    "staleSources": [],
    "meta": {"projectName": "ACME Shop", "production": "PRD",
             "environments": [{"code": "PRD", "label": "Production"}]},
}


class ConfluenceSummaryTests(unittest.TestCase):
    def test_artifact_link_and_production_label(self):
        out = cs.summary(SNAP, "https://example.com/a/1")
        self.assertIn('href="https://example.com/a/1"', out)
        self.assertIn("On Production", out)
        self.assertIn("ACME Shop", out)
        self.assertIn("Pull request &lt;review&gt;", out)

    def test_no_link_at_all_still_renders(self):
        out = cs.summary(SNAP, None)
        self.assertNotIn("<a ", out)
        self.assertIn("<table>", out)

    def test_fallback_prefers_dashboard_url(self):
        url, _ = cs.fallback_link({"publish": {"dashboardUrl": "https://intranet/sf"},
                                   "remoteUrl": "https://dev.azure.com/acme/Shop/_git/Shop"})
        self.assertEqual(url, "https://intranet/sf")

    def test_fallback_to_azure_devops_repo_file(self):
        url, text = cs.fallback_link({"remoteUrl": "https://dev.azure.com/acme/Shop/_git/Shop",
                                      "publish": {"gitFolder": ".factory/dashboard",
                                                  "auditBranch": "factory/dashboard"}})
        self.assertEqual(url, "https://dev.azure.com/acme/Shop/_git/Shop"
                              "?path=%2F.factory%2Fdashboard%2Findex.html&version=GBfactory%2Fdashboard")
        self.assertIn("repository", text)

    def test_fallback_without_a_folder_uses_the_default(self):
        url, _ = cs.fallback_link({"remoteUrl": "https://dev.azure.com/acme/Shop/_git/Shop"})
        self.assertIn("path=%2F.speccen%2Ffactory%2Fdashboard%2Findex.html", url)

    def test_fallback_unknown_remote(self):
        self.assertEqual(cs.fallback_link({"remoteUrl": "git@example.com:x.git"}), (None, None))


if __name__ == "__main__":
    unittest.main()
