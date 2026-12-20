"""Short HTML summary of snapshot.json for the Confluence page (the full page is the Atlassian Artifact)."""
import html
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from factory import config  # noqa: E402


def summary(snap, artifact_url):
    k, p = snap["kpis"], snap["period"]
    rows = [("Queue", k["backlog"]), ("Iteration", k["iteration"]), ("Released", k["released"]),
            ("On PRD", k["onPrd"]), ("Completed (merged)", k["completed"]), ("PRD deploys", k["prdDeploys"]),
            ("Lead time (median days)", k["leadTimeDays"]), ("Merge → PRD (median days)", k["mergeToPrdDays"]),
            ("Deploys OK (%)", k["deploySuccessRate"]), ("Agentic share (%)", k["agenticShare"])]
    cells = "".join(f"<tr><td>{html.escape(a)}</td><td>{'–' if b is None else b}</td></tr>" for a, b in rows)
    needs = "".join(f"<li>{html.escape(n.get('key') or '')} {html.escape(n['what'])} — "
                    f"{html.escape(', '.join(n['who']))}</li>" for n in snap["needsTeam"]) or "<li>Nobody is being waited on.</li>"
    stale = (f"<p><strong>Stale source:</strong> {html.escape(', '.join(snap['staleSources']))}</p>"
             if snap["staleSources"] else "")
    return (f"<p>Period {p['from'][:10]} – {p['to'][:10]} ({p['days']} days). Generated {snap['generatedAt'][:16]} UTC "
            f"by the software-factory bot.</p>{stale}"
            f"<p><a href=\"{html.escape(artifact_url or '')}\">Open the full Software Factory Dashboard</a></p>"
            f"<table><tbody>{cells}</tbody></table><h2>Needs development team</h2><ul>{needs}</ul>")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import argparse
    parser = argparse.ArgumentParser(description="Confluence summary of the dashboard")
    parser.add_argument("artifact_url", nargs="?", default="")
    parser.add_argument("--config", default=None)
    args = parser.parse_args()
    config.load(args.config)
    snap = json.load(open(os.path.join(config.dashboard_dir(), "snapshot.json"), encoding="utf-8"))
    print(summary(snap, args.artifact_url))
