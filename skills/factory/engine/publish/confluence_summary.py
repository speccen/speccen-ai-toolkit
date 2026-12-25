"""Short HTML summary of snapshot.json for the Confluence page.

The link on the page goes to the full dashboard: the Atlassian Artifact when there is one, else
`publish.dashboardUrl` from the config, else the dashboard copy in the repository (derived from
`remoteUrl`, `publish.gitFolder` and `publish.auditBranch` for an Azure DevOps remote).
"""
import html
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from factory import config  # noqa: E402


def fallback_link(cfg):
    """(url, text) for the dashboard when there is no Artifact; (None, None) when nothing is known."""
    pub = cfg.get("publish", {})
    if pub.get("dashboardUrl"):
        return pub["dashboardUrl"], "Open the full Software Factory Dashboard"
    remote = cfg.get("remoteUrl", "")
    if "dev.azure.com" in remote or "visualstudio.com" in remote:
        path = "/" + pub.get("gitFolder", ".speccen/factory/dashboard").strip("/") + "/index.html"
        branch = pub.get("auditBranch", "factory/dashboard")
        query = urllib.parse.urlencode({"path": path, "version": "GB" + branch})
        return f"{remote}?{query}", "The dashboard page in the repository (download index.html to view it)"
    return None, None


def summary(snap, link_url, link_text="Open the full Software Factory Dashboard"):
    k, p = snap["kpis"], snap["period"]
    meta = snap.get("meta", {})
    prd = next((e["label"] for e in meta.get("environments", []) if e["code"] == meta.get("production")), "PRD")
    rows = [("Queue", k["backlog"]), ("Iteration", k["iteration"]), ("Released", k["released"]),
            (f"On {prd}", k["onPrd"]), ("Completed (merged)", k["completed"]), (f"{prd} deploys", k["prdDeploys"]),
            ("Lead time (median days)", k["leadTimeDays"]), (f"Merge → {prd} (median days)", k["mergeToPrdDays"]),
            ("Deploys OK (%)", k["deploySuccessRate"]), ("Agentic share (%)", k["agenticShare"])]
    cells = "".join(f"<tr><td>{html.escape(a)}</td><td>{'–' if b is None else b}</td></tr>" for a, b in rows)
    needs = "".join(f"<li>{html.escape(n.get('key') or '')} {html.escape(n['what'])} — "
                    f"{html.escape(', '.join(n['who']))}</li>" for n in snap["needsTeam"]) or "<li>Nobody is being waited on.</li>"
    stale = (f"<p><strong>Stale source:</strong> {html.escape(', '.join(snap['staleSources']))}</p>"
             if snap["staleSources"] else "")
    link = (f"<p><a href=\"{html.escape(link_url)}\">{html.escape(link_text)}</a></p>" if link_url else "")
    title = f" for {html.escape(meta['projectName'])}" if meta.get("projectName") else ""
    return (f"<p>Software factory{title}: period {p['from'][:10]} – {p['to'][:10]} ({p['days']} days). "
            f"Generated {snap['generatedAt'][:16]} UTC.</p>{stale}{link}"
            f"<table><tbody>{cells}</tbody></table><h2>Needs development team</h2><ul>{needs}</ul>")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import argparse
    parser = argparse.ArgumentParser(description="Confluence summary of the dashboard")
    parser.add_argument("artifact_url", nargs="?", default="", help="the Artifact link; empty when there is none")
    parser.add_argument("--config", default=None)
    args = parser.parse_args()
    cfg = config.load(args.config)
    snap = json.load(open(os.path.join(config.dashboard_dir(), "snapshot.json"), encoding="utf-8"))
    if args.artifact_url:
        print(summary(snap, args.artifact_url))
    else:
        url, text = fallback_link(cfg)
        print(summary(snap, url, text) if url else summary(snap, None))
