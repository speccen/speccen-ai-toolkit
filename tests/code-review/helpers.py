"""Shared helpers for the code-review tests — standard library only.

`base_run()` is one complete, valid run built from the record contract in the Phase 04 plan
(bundle 2026-12-01.code_review_rigor, plan step 2.1): one record of each verdict and a consistent
ledger. Tests copy it and break one thing at a time.
"""

import copy
import json
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
SKILL_DIR = REPO / "skills" / "code" / "code-review"
REVIEW_TOOL = SKILL_DIR / "scripts" / "review_tool.py"
FIXTURE_TOOL = REPO / "tests" / "code-review" / "fixture_tool.py"
FIXTURES = REPO / "tests" / "code-review" / "fixtures"

RUN_ID = "run-20261201T120000Z"
PRIOR_RUN_ID = "run-20261130T090000Z"
REVIEW_ID = "2026-12-01.sample_change"

# Check-class ids that the domain packages' CLASSES.md files must list (plan Phase 4).
CLASS_SECURITY = "security.access-control"
CLASS_RELIABILITY = "reliability.swallowed-error"
CLASS_TESTING = "testing.missing-proof"
CLASS_PLAN = "resolution.scenario-divergence"


def run_tool(script, *args):
    """Run a script with the current interpreter in isolated mode; return (code, stdout, stderr)."""
    r = subprocess.run([sys.executable, "-I", str(script), *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout, r.stderr


def text_of(path):
    """Read a text file as UTF-8 with CRLF normalised to LF."""
    return pathlib.Path(path).read_bytes().decode("utf-8").replace("\r\n", "\n")


def _record(fp, verdict, domain, check_class, path, units, **extra):
    rec = {
        "fingerprint": fp,
        "verdict": verdict,
        "domain": domain,
        "check_class": check_class,
        "title": f"Title of {fp}",
        "description": f"Description of {fp}",
        "reference": {"kind": "rule", "source": "docs/rules.md#r1", "quote": "Every call has a timeout."},
        "location": [{"path": path, "line_start": 10, "line_end": 12}],
        "evidence": [{"path": path, "line": 11, "quote": "client.get(url)"}],
        "reviewer": "reviewer-" + domain,
        "verifier": "verifier-" + domain,
        "unit_ids": list(units),
        "prior": {"run": None, "status": "new"},
    }
    rec.update(extra)
    return rec


def base_run(profile="standard"):
    """Return {'run': ..., 'ledger': ..., 'findings': ...} for one complete, valid run."""
    run = {
        "run_id": RUN_ID,
        "review_id": REVIEW_ID,
        "name": "Sample change",
        "scope": {"kind": "branch", "base": "aaaaaaa", "head": "bbbbbbb", "paths": []},
        "profile": profile,
        "domains_selected": ["security", "reliability", "testing", "resolution"],
        "domains_unavailable": ["conventions", "code-quality"],
        "isolation": "subagents",
        "prior_run": None,
        "companions": {"security": ["WEB-PROTOCOL-AND-AUTH.md"]},
        "run_status": "complete",
        "incomplete_reason": None,
        "assessment": "open",
        "assessed_by": None,
    }
    units = [
        {"unit_id": "u1", "changed_unit": {"path": "app/api.py", "symbol": "get_order"},
         "domain": "security", "check_class": CLASS_SECURITY, "status": "candidate", "reason": None,
         "reviewed_paths": ["app/api.py"], "fingerprints": ["security.access-control:app/api.py:idor"],
         "reviewer": "reviewer-security"},
        {"unit_id": "u2", "changed_unit": {"path": "app/client.py", "symbol": "fetch"},
         "domain": "reliability", "check_class": CLASS_RELIABILITY, "status": "candidate", "reason": None,
         "reviewed_paths": ["app/client.py"], "fingerprints": ["reliability.swallowed-error:app/client.py:bare-except"],
         "reviewer": "reviewer-reliability"},
        {"unit_id": "u3", "changed_unit": {"path": "app/api.py", "symbol": None},
         "domain": "testing", "check_class": CLASS_TESTING, "status": "candidate", "reason": None,
         "reviewed_paths": ["app/api.py", "tests/test_api.py"], "fingerprints": ["testing.missing-proof:app/api.py:no-test"],
         "reviewer": "reviewer-testing"},
        {"unit_id": "u4", "changed_unit": {"path": "app/api.py", "symbol": None},
         "domain": "resolution", "check_class": CLASS_PLAN, "status": "candidate", "reason": None,
         "reviewed_paths": ["app/api.py"], "fingerprints": ["resolution.scenario-divergence:app/api.py:naming"],
         "reviewer": "reviewer-resolution"},
        {"unit_id": "u5", "changed_unit": {"path": "README.md", "symbol": None},
         "domain": "reliability", "check_class": CLASS_RELIABILITY, "status": "not_applicable",
         "reason": "README.md is documentation; it has no failure path",
         "reviewed_paths": [], "fingerprints": [], "reviewer": None},
    ]
    records = [
        _record("security.access-control:app/api.py:idor", "confirmed", "security", CLASS_SECURITY,
                "app/api.py", ["u1"],
                consequence={"who": "any signed-in user", "what": "reads another tenant's order",
                             "condition": "GET /orders/<id> with an id of another tenant"},
                severity="high", severity_basis="cross-tenant read defeats an explicit control",
                fix={"invariant": "an order is read only by its tenant",
                     "change": "filter the query by the caller's tenant id",
                     "test": "a request for another tenant's order returns 404"}),
        _record("reliability.swallowed-error:app/client.py:bare-except", "needs_validation", "reliability",
                CLASS_RELIABILITY, "app/client.py", ["u2"],
                consequence={"who": "operators", "what": "a failed upstream call looks like an empty result",
                             "condition": "the upstream returns 500"},
                missing_fact="whether the caller treats an empty result as an error",
                validation_plan="read the caller in the deployed service, or run the client against a stub that returns 500"),
        _record("testing.missing-proof:app/api.py:no-test", "rejected", "testing", CLASS_TESTING,
                "app/api.py", ["u3"], reason="tests/test_api.py:40 covers the scenario"),
        _record("resolution.scenario-divergence:app/api.py:naming", "consider", "resolution",
                CLASS_PLAN, "app/api.py", ["u4"], note="the handler name differs from the plan's wording; no behaviour differs"),
    ]
    return {"run": run, "ledger": {"units": units}, "findings": {"records": records, "resolved": []},
            "resolution": resolution_json()}


def resolution_json():
    """A valid resolution.json for base_run(): one intent source and one resolved item.

    Bundle 2026-12-17.code_review_conventions_and_resolution_domains, plan step 3.4."""
    return {
        "intent_sources": [{"id": "S-1", "kind": "bundle", "ref": ".speccen/bundles/2026-11-20.orders"}],
        "items": [
            {"id": "I-1", "source": "S-1", "quote": "R-1: a user sees only their own orders.",
             "kind": "feature", "status": "resolved",
             "evidence": [{"path": "app/api.py", "line": 11, "quote": "orders_for(user)"}],
             "fingerprints": [], "missing_fact": None},
        ],
    }


def as_resolution(data):
    """Return a copy of a base_run() dict whose plan-conformance parts are Resolution parts, with a
    resolution.json. Idempotent: a run that already uses Resolution only gains the file if missing."""
    data = copy.deepcopy(data)
    data["run"]["domains_selected"] = ["resolution" if d == "plan-conformance" else d
                                       for d in data["run"]["domains_selected"]]

    def swap(value):
        return value.replace("plan-conformance", "resolution") if isinstance(value, str) else value

    for unit in data["ledger"]["units"]:
        for key in ("domain", "check_class", "reviewer"):
            unit[key] = swap(unit[key])
        unit["fingerprints"] = [swap(fp) for fp in unit["fingerprints"]]
    for rec in data["findings"]["records"]:
        for key in ("fingerprint", "domain", "check_class", "reviewer", "verifier"):
            rec[key] = swap(rec[key])
    if data.get("resolution") is None:
        data["resolution"] = resolution_json()
    return data


def make_run(tmp, data, run_id=None, review_id=REVIEW_ID):
    """Write data (as from base_run) to <tmp>/<review_id>/<run_id>/ and return that folder."""
    data = copy.deepcopy(data)
    run_id = run_id or data["run"]["run_id"]
    d = pathlib.Path(tmp) / review_id / run_id
    d.mkdir(parents=True, exist_ok=True)
    for name, key in (("run.json", "run"), ("coverage-ledger.json", "ledger"), ("findings.json", "findings"),
                      ("resolution.json", "resolution")):
        if data.get(key) is not None:
            (d / name).write_text(json.dumps(data[key], indent=2), encoding="utf-8")
    return d
