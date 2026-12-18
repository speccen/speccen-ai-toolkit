#!/usr/bin/env python3
"""code-review record tool — standard library only.

Commands:

  validate <run-dir>                   check run.json, coverage-ledger.json, findings.json and,
                                       when present, resolution.json against references/RECORDS.md
  render   <run-dir>                   write <run-dir>/review.html (the report) and
                                       <run-dir>/review.md (its Markdown version) from those files
  issues   <run-dir> --fingerprint <fp> [--fingerprint <fp> ...] --out <dir>
                                       write one issue body file per confirmed record

Exit code 0 when there is no breach, 1 when there is one, 2 on a usage or input error.
"""

import argparse
import html
import json
import pathlib
import re
import sys

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
DOMAINS_DIR = SKILL_DIR / "references" / "domains"

RUN_ID = re.compile(r"^run-\d{8}T\d{6}Z$")
PROFILES = {"quick", "standard", "deep"}
ISOLATION = {"subagents", "none"}
RUN_STATUS = {"in_progress", "complete", "incomplete"}
ASSESSMENT = {"open", "approved", "changes_requested", "rejected"}
UNIT_STATUS = {"planned", "covered", "candidate", "not_applicable", "out_of_scope", "deferred", "blocked"}
NEEDS_REASON = {"not_applicable", "out_of_scope", "deferred", "blocked"}
VERDICTS = ("confirmed", "needs_validation", "rejected", "consider")
SEVERITIES = ("critical", "high", "medium", "low", "info")
PRIOR_STATUS = {"new", "open", "regressed"}
COMMON = ("fingerprint", "verdict", "domain", "check_class", "title", "description", "reference",
          "location", "evidence", "reviewer", "verifier", "unit_ids", "prior")
OPTIONAL = ("consequence", "severity", "severity_basis", "fix", "missing_fact", "validation_plan",
            "reason", "note")
MUST = {
    "confirmed": ("consequence", "severity", "severity_basis", "fix"),
    "needs_validation": ("consequence", "missing_fact", "validation_plan"),
    "rejected": ("reason",),
    "consider": ("note",),
}
PATTERN_MAX = ("low", "info")
INTENT_SOURCE_KINDS = {"bundle", "feature", "analysis", "path", "pr", "issue"}
ITEM_KINDS = {"feature", "fix", "refactoring"}
ITEM_STATUS = ("resolved", "partly", "not", "unknown")
RESOLUTION = "resolution"
CLASS_ID = re.compile(r"^\|\s*`?([a-z0-9-]+\.[a-z0-9-]+)`?\s*\|", re.M)
COVERAGE_GROUPS = (("Reviewed", ("covered", "candidate")),
                   ("Skipped", ("not_applicable", "out_of_scope")),
                   ("Gaps", ("deferred", "blocked", "planned")))
COVERAGE_GROUP_TIP = {"Reviewed": "units a reviewer went through",
                      "Skipped": "units excluded with a reason from a source fact",
                      "Gaps": "units that should have been reviewed but were not"}
UNIT_STATUS_TIP = {"covered": "reviewed, nothing found",
                   "candidate": "reviewed and raised at least one finding",
                   "not_applicable": "the check cannot apply to this code",
                   "out_of_scope": "excluded from this review",
                   "deferred": "left for a later review on purpose",
                   "blocked": "could not be reviewed",
                   "planned": "assigned but never finished"}
STATUS_TITLE = {"confirmed": "Confirmed", "needs_validation": "Needs validation",
                "rejected": "Rejected", "consider": "Consider"}


class InputError(Exception):
    pass


def load(run_dir, name):
    path = run_dir / name
    if not path.is_file():
        raise InputError(f"{name}: file missing in {run_dir}")
    try:
        return json.loads(path.read_bytes().decode("utf-8"))
    except UnicodeDecodeError:
        raise InputError(f"{name}: not UTF-8")
    except json.JSONDecodeError as e:
        raise InputError(f"{name}: not JSON ({e.msg}, line {e.lineno})")


def load_run(run_dir):
    run_dir = pathlib.Path(run_dir)
    if not run_dir.is_dir():
        raise InputError(f"{run_dir}: not a folder")
    data = {n: load(run_dir, n) for n in ("run.json", "coverage-ledger.json", "findings.json")}
    for name, value in data.items():
        if not isinstance(value, dict):
            raise InputError(f"{name}: the top level is not a JSON object")
    return run_dir, data["run.json"], data["coverage-ledger.json"], data["findings.json"]


def load_resolution(run_dir):
    """resolution.json, or None when the run has none."""
    if not (pathlib.Path(run_dir) / "resolution.json").is_file():
        return None
    value = load(pathlib.Path(run_dir), "resolution.json")
    if not isinstance(value, dict):
        raise InputError("resolution.json: the top level is not a JSON object")
    return value


def domain_classes(domain):
    f = DOMAINS_DIR / domain / "CLASSES.md"
    if not f.is_file():
        return None
    return set(CLASS_ID.findall(f.read_text(encoding="utf-8")))


def text(value):
    return isinstance(value, str) and value.strip() != ""


OLD_PREFIX = "plan-conformance."
NEW_PREFIX = "resolution."


def canonical_fp(fp):
    """A Plan conformance fingerprint from a run before the rename is the same Resolution record."""
    if isinstance(fp, str) and fp.startswith(OLD_PREFIX):
        return NEW_PREFIX + fp[len(OLD_PREFIX):]
    return fp


def validate(run_dir, run, ledger, findings, resolution=None):
    out = []

    def breach(rule, file, msg):
        out.append(f"V-{rule} {file}: {msg}")

    # run.json
    rid = run.get("run_id")
    if not (isinstance(rid, str) and RUN_ID.match(rid)):
        breach(1, "run.json", f"run_id {rid!r} does not match run-YYYYMMDDTHHMMSSZ")
    elif rid != run_dir.name:
        breach(1, "run.json", f"run_id {rid!r} differs from the folder name {run_dir.name!r}")
    profile = run.get("profile")
    if profile not in PROFILES:
        breach(2, "run.json", f"profile {profile!r} is not one of {sorted(PROFILES)}")
    selected = run.get("domains_selected")
    if not isinstance(selected, list) or not selected:
        breach(3, "run.json", "domains_selected is not a non-empty list")
        selected = []
    known = {}
    for d in selected:
        known[d] = domain_classes(d)
        if known[d] is None:
            breach(3, "run.json", f"domains_selected names {d!r}, which has no references/domains/{d}/CLASSES.md")
    if run.get("isolation") not in ISOLATION:
        breach(4, "run.json", f"isolation {run.get('isolation')!r} is not one of {sorted(ISOLATION)}")
    status = run.get("run_status")
    if status not in RUN_STATUS:
        breach(5, "run.json", f"run_status {status!r} is not one of {sorted(RUN_STATUS)}")
    if status == "incomplete" and not text(run.get("incomplete_reason")):
        breach(5, "run.json", "run_status is incomplete but incomplete_reason is empty")
    assessment = run.get("assessment")
    if assessment not in ASSESSMENT:
        breach(6, "run.json", f"assessment {assessment!r} is not one of {sorted(ASSESSMENT)}")
    elif assessment != "open" and not text(run.get("assessed_by")):
        breach(6, "run.json", f"assessment is {assessment!r} but assessed_by is empty")

    # coverage-ledger.json
    units = ledger.get("units")
    if not isinstance(units, list):
        breach(10, "coverage-ledger.json", "units is not a list")
        units = []
    by_id = {}
    for u in units:
        if not isinstance(u, dict):
            breach(10, "coverage-ledger.json", "a unit is not an object")
            continue
        uid = u.get("unit_id")
        if not text(uid):
            breach(10, "coverage-ledger.json", "a unit has no unit_id")
            continue
        if uid in by_id:
            breach(10, "coverage-ledger.json", f"unit_id {uid!r} is not unique")
        by_id[uid] = u
        dom = u.get("domain")
        if dom not in selected:
            breach(11, "coverage-ledger.json", f"unit {uid}: domain {dom!r} is not in domains_selected")
        cls = u.get("check_class")
        if cls == "*":
            if profile != "quick":
                breach(12, "coverage-ledger.json", f"unit {uid}: check_class '*' is allowed only in the quick profile")
        elif known.get(dom) is not None and cls not in known[dom]:
            breach(12, "coverage-ledger.json", f"unit {uid}: check_class {cls!r} is not listed in references/domains/{dom}/CLASSES.md")
        st = u.get("status")
        if st not in UNIT_STATUS:
            breach(13, "coverage-ledger.json", f"unit {uid}: status {st!r} is not one of {sorted(UNIT_STATUS)}")
        if st in NEEDS_REASON and not text(u.get("reason")):
            breach(14, "coverage-ledger.json", f"unit {uid}: status {st} needs a reason")
        if st == "planned" and status == "complete":
            breach(15, "coverage-ledger.json", f"unit {uid}: status planned in a run whose run_status is complete")

    # findings.json
    records = findings.get("records")
    resolved = findings.get("resolved", [])
    if not isinstance(records, list):
        breach(20, "findings.json", "records is not a list")
        records = []
    if not isinstance(resolved, list):
        breach(30, "findings.json", "resolved is not a list")
        resolved = []
    seen = set()
    named_units = set()
    for i, r in enumerate(records):
        if not isinstance(r, dict):
            breach(20, "findings.json", f"record {i} is not an object")
            continue
        fp = r.get("fingerprint")
        label = fp if text(fp) else f"record {i}"
        if not text(fp):
            breach(20, "findings.json", f"{label}: fingerprint is missing")
        elif fp in seen:
            breach(20, "findings.json", f"{fp}: fingerprint is not unique")
        seen.add(fp)
        for k in COMMON:
            if k not in r:
                breach(20, "findings.json", f"{label}: field {k} is missing")
        for k in r:
            if k not in COMMON and k not in OPTIONAL:
                breach(20, "findings.json", f"{label}: unknown field {k}")
        verdict = r.get("verdict")
        if verdict not in VERDICTS:
            breach(21, "findings.json", f"{label}: verdict {verdict!r} is not one of {list(VERDICTS)}")
        else:
            for k in MUST[verdict]:
                if k not in r or r[k] in (None, "", {}, []):
                    breach(25, "findings.json", f"{label}: a {verdict} record must have {k}")
            for k in OPTIONAL:
                if k in r and k not in MUST[verdict]:
                    breach(25, "findings.json", f"{label}: a {verdict} record must not have {k}")
            if verdict == "confirmed" and r.get("severity") not in SEVERITIES:
                breach(25, "findings.json", f"{label}: severity {r.get('severity')!r} is not one of {list(SEVERITIES)}")
            elif verdict == "confirmed" and isinstance(r.get("reference"), dict) \
                    and r["reference"].get("kind") == "pattern" and r.get("severity") not in PATTERN_MAX:
                breach(28, "findings.json", f"{label}: an inferred rule (reference.kind pattern) caps severity at low, not {r.get('severity')!r}")
            if "consequence" in MUST[verdict] and isinstance(r.get("consequence"), dict):
                for k in ("who", "what", "condition"):
                    if not text(r["consequence"].get(k)):
                        breach(25, "findings.json", f"{label}: consequence.{k} is empty")
            if verdict == "confirmed" and isinstance(r.get("fix"), dict):
                for k in ("invariant", "change", "test"):
                    if not text(r["fix"].get(k)):
                        breach(25, "findings.json", f"{label}: fix.{k} is empty")
        locs = r.get("location")
        if not isinstance(locs, list) or not locs:
            breach(22, "findings.json", f"{label}: location needs at least one entry")
        else:
            for loc in locs:
                ok = isinstance(loc, dict) and text(loc.get("path")) and isinstance(loc.get("line_start"), int) \
                    and isinstance(loc.get("line_end"), int) and 1 <= loc["line_start"] <= loc["line_end"]
                if not ok:
                    breach(22, "findings.json", f"{label}: location {loc!r} needs path and 1 <= line_start <= line_end")
        ev = r.get("evidence")
        if not isinstance(ev, list) or not ev:
            breach(22, "findings.json", f"{label}: evidence needs at least one entry")
        else:
            for e in ev:
                if not (isinstance(e, dict) and text(e.get("path")) and isinstance(e.get("line"), int) and text(e.get("quote"))):
                    breach(22, "findings.json", f"{label}: evidence {e!r} needs path, line and quote")
        if text(r.get("reviewer")) and r.get("reviewer") == r.get("verifier"):
            breach(23, "findings.json", f"{label}: verifier equals reviewer ({r.get('reviewer')!r})")
        elif not text(r.get("verifier")):
            breach(23, "findings.json", f"{label}: verifier is empty")
        uids = r.get("unit_ids")
        if not isinstance(uids, list) or not uids:
            breach(24, "findings.json", f"{label}: unit_ids needs at least one ledger unit")
            uids = []
        for uid in uids:
            if uid not in by_id:
                breach(24, "findings.json", f"{label}: unit_ids names {uid!r}, which is not in the ledger")
            else:
                named_units.add(uid)
                if by_id[uid].get("domain") != r.get("domain"):
                    breach(27, "findings.json", f"{label}: unit {uid} is in domain {by_id[uid].get('domain')!r}, the record in {r.get('domain')!r}")
        prior = r.get("prior")
        if not (isinstance(prior, dict) and prior.get("status") in PRIOR_STATUS):
            breach(20, "findings.json", f"{label}: prior.status must be one of {sorted(PRIOR_STATUS)}")
    for uid, u in by_id.items():
        if u.get("status") == "candidate" and uid not in named_units:
            breach(26, "coverage-ledger.json", f"unit {uid}: status candidate, but no record names it")

    # re-runs
    prior_run = run.get("prior_run")
    resolved_fps = set()
    for e in resolved:
        if not (isinstance(e, dict) and text(e.get("fingerprint")) and text(e.get("prior_run")) and e.get("evidence")):
            breach(30, "findings.json", f"resolved entry {e!r} needs fingerprint, prior_run and evidence")
        else:
            resolved_fps.add(canonical_fp(e["fingerprint"]))
    if prior_run:
        prior_dir = run_dir.parent / prior_run
        try:
            prior_findings = load(prior_dir, "findings.json")
        except InputError as e:
            breach(30, "run.json", f"prior_run {prior_run!r}: {e}")
            prior_findings = None
        if isinstance(prior_findings, dict):
            prior_records = prior_findings.get("records") or []
            prior_fps = {canonical_fp(p.get("fingerprint")) for p in prior_records if isinstance(p, dict)}
            carried = {canonical_fp(r.get("fingerprint")) for r in records if isinstance(r, dict)
                       and isinstance(r.get("prior"), dict) and r["prior"].get("status") in ("open", "regressed")}
            for p in prior_records:
                if isinstance(p, dict) and p.get("verdict") in ("confirmed", "needs_validation"):
                    fp = p.get("fingerprint")
                    if canonical_fp(fp) not in carried and canonical_fp(fp) not in resolved_fps:
                        breach(30, "findings.json", f"{fp}: a {p.get('verdict')} record of prior run {prior_run} is neither carried (prior.status open or regressed) nor resolved")
            for fp in resolved_fps - prior_fps:
                breach(31, "findings.json", f"{fp}: resolved, but prior run {prior_run} has no such record")
    elif resolved_fps:
        breach(31, "findings.json", "resolved entries exist, but run.json has no prior_run")

    # resolution.json
    if RESOLUTION in selected and resolution is None:
        breach(40, "resolution.json", "the Resolution domain is selected, but the run has no resolution.json")
    if isinstance(resolution, dict):
        validate_resolution(resolution, records, breach)
    return out


def validate_resolution(resolution, records, breach):
    f = "resolution.json"
    sources = resolution.get("intent_sources")
    if not isinstance(sources, list):
        breach(41, f, "intent_sources is not a list")
        sources = []
    source_ids = set()
    for s in sources:
        if not (isinstance(s, dict) and text(s.get("id")) and text(s.get("ref"))):
            breach(41, f, f"intent source {s!r} needs id and ref")
            continue
        if s["id"] in source_ids:
            breach(41, f, f"intent source id {s['id']!r} is not unique")
        source_ids.add(s["id"])
        if s.get("kind") not in INTENT_SOURCE_KINDS:
            breach(41, f, f"intent source {s['id']}: kind {s.get('kind')!r} is not one of {sorted(INTENT_SOURCE_KINDS)}")
    items = resolution.get("items")
    if not isinstance(items, list):
        breach(42, f, "items is not a list")
        items = []
    by_fp = {r.get("fingerprint"): r for r in records if isinstance(r, dict)}
    item_ids = set()
    for n, it in enumerate(items):
        if not isinstance(it, dict) or not text(it.get("id")):
            breach(42, f, f"item {n} has no id")
            continue
        iid = it["id"]
        if iid in item_ids:
            breach(42, f, f"item id {iid!r} is not unique")
        item_ids.add(iid)
        if it.get("source") not in source_ids:
            breach(42, f, f"item {iid}: source {it.get('source')!r} is not an intent_sources id")
        if not text(it.get("quote")):
            breach(42, f, f"item {iid}: quote is empty")
        if it.get("kind") not in ITEM_KINDS:
            breach(43, f, f"item {iid}: kind {it.get('kind')!r} is not one of {sorted(ITEM_KINDS)}")
        status = it.get("status")
        if status not in ITEM_STATUS:
            breach(44, f, f"item {iid}: status {status!r} is not one of {list(ITEM_STATUS)}")
        ev = it.get("evidence") or []
        if status == "resolved":
            good = isinstance(ev, list) and ev and all(
                isinstance(e, dict) and text(e.get("path")) and isinstance(e.get("line"), int) and text(e.get("quote"))
                for e in ev)
            if not good:
                breach(45, f, f"item {iid}: status resolved needs evidence with path, line and quote")
        if status in ("partly", "not"):
            fps = it.get("fingerprints") or []
            if not isinstance(fps, list) or not fps:
                breach(46, f, f"item {iid}: status {status} needs the fingerprint of a Resolution record")
            for fp in fps if isinstance(fps, list) else []:
                r = by_fp.get(fp)
                if r is None:
                    breach(46, f, f"item {iid}: fingerprint {fp!r} is not a record in findings.json")
                elif r.get("domain") != RESOLUTION or r.get("verdict") not in ("confirmed", "needs_validation"):
                    breach(46, f, f"item {iid}: {fp} is a {r.get('verdict')} record of domain {r.get('domain')!r}; "
                                  "it must be a confirmed or needs_validation Resolution record")
        if status == "unknown" and not text(it.get("missing_fact")):
            breach(47, f, f"item {iid}: status unknown needs missing_fact")


def cmd_validate(run_dir):
    run_dir, run, ledger, findings = load_run(run_dir)
    out = validate(run_dir, run, ledger, findings, load_resolution(run_dir))
    for line in out:
        print(line)
    print("ok" if not out else f"{len(out)} breach(es)")
    return 1 if out else 0


def loc_text(r):
    return ", ".join(f"`{l['path']}:{l['line_start']}-{l['line_end']}`" for l in r.get("location") or [])


def record_block(r):
    lines = [f"#### {r['title']}", "", f"- **Fingerprint:** `{r['fingerprint']}`",
             f"- **Domain / class:** {r['domain']} / `{r['check_class']}`"]
    if r.get("severity"):
        lines.append(f"- **Severity:** {r['severity']} — {r.get('severity_basis', '')}")
    ref = r.get("reference") or {}
    lines.append(f"- **Reference:** {ref.get('kind', '')} `{ref.get('source', '')}` — \"{ref.get('quote', '')}\"")
    lines.append(f"- **Location:** {loc_text(r)}")
    c = r.get("consequence")
    if isinstance(c, dict):
        lines.append(f"- **Consequence:** {c.get('what', '')} — hits {c.get('who', '')}, when {c.get('condition', '')}")
    lines.append(f"- **Description:** {r.get('description', '')}")
    for e in r.get("evidence") or []:
        lines.append(f"- **Evidence:** `{e['path']}:{e['line']}` — `{e['quote']}`")
    if isinstance(r.get("fix"), dict):
        f = r["fix"]
        lines.append(f"- **Fix:** {f.get('change', '')} (invariant: {f.get('invariant', '')}; test: {f.get('test', '')})")
    if r.get("missing_fact"):
        lines.append(f"- **Missing fact:** {r['missing_fact']}")
        lines.append(f"- **Validation plan:** {r['validation_plan']}")
    if r.get("reason"):
        lines.append(f"- **Reason rejected:** {r['reason']}")
    if r.get("note"):
        lines.append(f"- **Note:** {r['note']}")
    p = r.get("prior") or {}
    if p.get("status") in ("open", "regressed"):
        lines.append(f"- **Prior run:** {p['status']} since {p.get('run')}")
    lines.append(f"- **Reviewer / verifier:** {r.get('reviewer')} / {r.get('verifier')}")
    return lines + [""]


def resolution_section(resolution):
    sources = [s for s in resolution.get("intent_sources") or [] if isinstance(s, dict)]
    items = [i for i in resolution.get("items") or [] if isinstance(i, dict)]
    L = ["## Resolution", ""]
    L.append("Intent sources: " + ("; ".join(f"{s.get('id')} {s.get('kind')} `{s.get('ref')}`" for s in sources)
                                   if sources else "none") + ".")
    L.append("Items per status: " + " · ".join(f"{st} {sum(1 for i in items if i.get('status') == st)}"
                                              for st in ITEM_STATUS) + ".")
    L += ["", "| Item | Kind | Status | Source | Support |", "|---|---|---|---|---|"]
    for i in items:
        if i.get("status") == "resolved":
            support = "; ".join(f"`{e.get('path')}:{e.get('line')}`" for e in i.get("evidence") or [] if isinstance(e, dict))
        elif i.get("status") == "unknown":
            support = f"missing: {i.get('missing_fact')}"
        else:
            support = ", ".join(f"`{fp}`" for fp in i.get("fingerprints") or [])
        quote = str(i.get("quote", "")).replace("|", "\\|").replace("\n", " ")
        L.append(f"| {i.get('id')} — {quote} | {i.get('kind')} | {i.get('status')} | {i.get('source')} | {support} |")
    return L + [""]


def render(run, ledger, findings, resolution=None):
    scope = run.get("scope") or {}
    assessment = run.get("assessment", "open")
    assessed = "open — not set" if assessment == "open" else f"{assessment} — set by {run.get('assessed_by')}"
    L = [f"# Code review — {run.get('name', '')}", "",
         f"- **Run:** `{run.get('review_id')}/{run.get('run_id')}`",
         f"- **Scope:** {scope.get('kind')} — base `{scope.get('base')}`, head `{scope.get('head')}`"
         + (f", paths {', '.join(scope.get('paths') or [])}" if scope.get("paths") else ""),
         f"- **Profile:** {run.get('profile')}",
         f"- **Isolation:** {run.get('isolation')}",
         f"- **Run status:** {run.get('run_status')}" + (f" — {run.get('incomplete_reason')}" if run.get("incomplete_reason") else ""),
         f"- **Assessment:** {assessed}", ""]
    units = ledger.get("units") or []
    records = sorted(findings.get("records") or [], key=lambda r: r.get("fingerprint", ""))
    totals = " · ".join(f"{s} {sum(1 for u in units if u.get('status') == s)}" for s in sorted(UNIT_STATUS))
    L += ["## Coverage", "", f"Units per status ({len(units)} in total): {totals}.", "", "| Domain | Units | " + " | ".join(sorted(UNIT_STATUS)) + " |",
          "|---|---|" + "---|" * len(UNIT_STATUS)]
    for d in sorted(run.get("domains_selected") or []):
        du = [u for u in units if u.get("domain") == d]
        L.append(f"| {d} | {len(du)} | " + " | ".join(str(sum(1 for u in du if u.get('status') == s)) for s in sorted(UNIT_STATUS)) + " |")
    reasons = {}
    for u in units:
        if u.get("status") in NEEDS_REASON:
            key = (u.get("domain"), u.get("status"), u.get("reason"))
            reasons[key] = reasons.get(key, 0) + 1
    L.append("")
    if reasons:
        L += ["Units not reviewed, by reason:", ""]
        for (d, s, why), n in sorted(reasons.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
            L.append(f"- {d} · {s} · {n} unit(s): {why}")
        L.append("")
    unavailable = run.get("domains_unavailable") or []
    L.append("Not available in this version: " + (", ".join(unavailable) if unavailable else "none") + ".")
    comps = run.get("companions") or {}
    if any(comps.values()):
        L.append("Companions: " + "; ".join(f"{d}: {', '.join(v)}" for d, v in sorted(comps.items()) if v) + ".")
    bp = run.get("blueprint")
    L.append(f"Blueprint: {bp.get('kind')} `{bp.get('path')}`." if isinstance(bp, dict) else "Blueprint: none.")
    L.append(f"Prior run: `{run.get('prior_run')}`." if run.get("prior_run") else "Prior run: no prior run.")
    L.append("")
    if RESOLUTION in (run.get("domains_selected") or []) and isinstance(resolution, dict):
        L += resolution_section(resolution)
    L += ["## Findings", ""]
    counts = {v: sum(1 for r in records if r.get("verdict") == v) for v in VERDICTS}
    L.append(" · ".join(f"{STATUS_TITLE[v]}: {counts[v]}" for v in VERDICTS))
    L.append("")
    for v in VERDICTS:
        group = [r for r in records if r.get("verdict") == v]
        L += [f"### {STATUS_TITLE[v]} ({v})", ""]
        if not group:
            L += ["None.", ""]
            continue
        if v == "confirmed":
            group.sort(key=lambda r: (SEVERITIES.index(r["severity"]) if r.get("severity") in SEVERITIES else 9, r["fingerprint"]))
        for r in group:
            L += record_block(r)
    resolved = sorted(findings.get("resolved") or [], key=lambda e: e.get("fingerprint", ""))
    L += ["## Resolved since the prior run", ""]
    if resolved:
        for e in resolved:
            L.append(f"- `{e.get('fingerprint')}` (from {e.get('prior_run')}): {e.get('evidence')}")
    else:
        L.append("None.")
    L += ["", "---", "", "Generated by `review_tool.py render` from `run.json`, `coverage-ledger.json`, `findings.json` and, when present, `resolution.json`. Do not edit by hand. The HTML report `review.html` is next to this file."]
    return "\n".join(L) + "\n"


HTML_CSS = """
:root{color-scheme:light;--bg:#eef1f4;--surface:#fff;--surface-2:#f6f8fa;--fg:#18202b;--muted:#5b6676;
--line:#d3dae2;--accent:#0d6f8f;--accent-soft:#0d6f8f1f;--crit:#a3263f;--high:#b8405f;--med:#b06b12;
--low:#56688f;--info:#6f7a88;--ok:#23806f;--warn:#b06b12;--bad:#b8405f;
--sans:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#11151b;--surface:#1a2029;--surface-2:#151a22;
--fg:#e3e8ef;--muted:#96a2b3;--line:#2d3644;--accent:#52b5d6;--accent-soft:#52b5d626;--crit:#f2899f;--high:#ec7a97;
--med:#e2a24a;--low:#8ea0c8;--info:#a3adba;--ok:#4fc0aa;--warn:#e2a24a;--bad:#ec7a97}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 var(--sans)}
main{max-width:1040px;margin:0 auto;padding:28px 20px 48px}
h1{font-size:1.6rem;margin:0 0 4px}h2{font-size:1.2rem;margin:36px 0 12px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:1rem;margin:24px 0 10px}
code{font-family:var(--mono);font-size:.85em;background:var(--surface-2);border:1px solid var(--line);border-radius:4px;padding:0 4px;overflow-wrap:anywhere}
pre{font-family:var(--mono);font-size:.82rem;background:var(--surface-2);border:1px solid var(--line);border-radius:6px;padding:8px 10px;margin:4px 0 0;white-space:pre-wrap;overflow-wrap:anywhere}
a{color:var(--accent)}
.muted{color:var(--muted)}
.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:16px 18px}
.meta{display:grid;grid-template-columns:max-content 1fr;gap:4px 16px;margin:16px 0 0}
.meta dt{color:var(--muted)}.meta dd{margin:0}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:18px 0 0}
.tile{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 14px;text-decoration:none;color:inherit}
.tile .n{font-size:1.7rem;font-weight:650;line-height:1.1}.tile .l{color:var(--muted);font-size:.85rem}
.tile.confirmed .n{color:var(--bad)}.tile.needs_validation .n{color:var(--warn)}
nav.toc{margin:18px 0 0;font-size:.9rem}nav.toc a{margin-right:14px}
table{width:100%;border-collapse:collapse;background:var(--surface);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:.9rem}
th,td{text-align:left;padding:6px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:var(--surface-2);font-weight:600}td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
td.zero{color:var(--muted)}
table.coverage th.grp{text-align:center;border-left:1px solid var(--line)}
table.coverage th[title]{cursor:help;text-decoration:underline dotted var(--muted);text-underline-offset:3px}
table.coverage .gs{border-left:1px solid var(--line)}
table.coverage td.gap{color:var(--bad);font-weight:600}
ul.plain{padding-left:20px;margin:8px 0}
.pill{display:inline-block;font-size:.75rem;font-weight:600;padding:1px 8px;border-radius:999px;border:1px solid currentColor;white-space:nowrap}
.sev-critical{color:var(--crit)}.sev-high{color:var(--high)}.sev-medium{color:var(--med)}.sev-low{color:var(--low)}.sev-info{color:var(--info)}
.st-resolved,.as-approved{color:var(--ok)}.st-partly,.as-changes_requested{color:var(--warn)}.st-not,.as-rejected{color:var(--bad)}.st-unknown,.as-open{color:var(--muted)}
details.rec{background:var(--surface);border:1px solid var(--line);border-left:4px solid var(--line);border-radius:8px;margin:10px 0}
details.rec.v-confirmed{border-left-color:var(--bad)}details.rec.v-needs_validation{border-left-color:var(--warn)}
details.rec>summary{cursor:pointer;padding:10px 14px;display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;list-style-position:outside}
details.rec>summary .t{font-weight:600}
details.rec .body{padding:0 14px 12px}
details.rec dl{display:grid;grid-template-columns:max-content 1fr;gap:6px 14px;margin:0}
details.rec dt{color:var(--muted);font-size:.88rem}details.rec dd{margin:0}
blockquote{margin:4px 0;padding:2px 10px;border-left:3px solid var(--line);color:var(--muted)}
footer{margin-top:40px;color:var(--muted);font-size:.82rem}
@media print{body{background:#fff}details.rec{break-inside:avoid}details.rec:not([open])>.body{display:block}}
"""


def esc(value):
    return html.escape("" if value is None else str(value), quote=True)


def inline(value):
    """Escape text, then turn `code` spans into <code> elements."""
    return re.sub(r"`([^`\n]+)`", r"<code>\1</code>", esc(value))


def code(value):
    return f"<code>{esc(value)}</code>"


def anchor(value):
    return "f-" + slug(str(value))


def html_loc(r):
    return ", ".join(code(f"{l.get('path')}:{l.get('line_start')}-{l.get('line_end')}")
                     for l in r.get("location") or [] if isinstance(l, dict))


def html_record(r, open_):
    v = r.get("verdict", "")
    sev = r.get("severity")
    pill = f'<span class="pill sev-{esc(sev)}">{esc(sev)}</span> ' if sev else ""
    rows = [("Fingerprint", code(r.get("fingerprint"))),
            ("Domain / class", f"{esc(r.get('domain'))} / {code(r.get('check_class'))}")]
    if sev:
        rows.append(("Severity", f"{pill}{inline(r.get('severity_basis', ''))}"))
    ref = r.get("reference") or {}
    rows.append(("Reference", f"{esc(ref.get('kind', ''))} {code(ref.get('source', ''))}"
                              f"<blockquote>{inline(ref.get('quote', ''))}</blockquote>"))
    rows.append(("Location", html_loc(r)))
    c = r.get("consequence")
    if isinstance(c, dict):
        rows.append(("Consequence", f"{inline(c.get('what', ''))}<br><span class=\"muted\">hits</span> "
                                    f"{inline(c.get('who', ''))} <span class=\"muted\">when</span> {inline(c.get('condition', ''))}"))
    rows.append(("Description", inline(r.get("description", ""))))
    ev = [e for e in r.get("evidence") or [] if isinstance(e, dict)]
    if ev:
        rows.append(("Evidence", "".join(f"<div>{code(str(e.get('path')) + ':' + str(e.get('line')))}"
                                         f"<pre>{esc(e.get('quote'))}</pre></div>" for e in ev)))
    if isinstance(r.get("fix"), dict):
        f = r["fix"]
        rows.append(("Fix", f"{inline(f.get('change', ''))}<br><span class=\"muted\">Invariant:</span> "
                            f"{inline(f.get('invariant', ''))}<br><span class=\"muted\">Test:</span> {inline(f.get('test', ''))}"))
    if r.get("missing_fact"):
        rows.append(("Missing fact", inline(r["missing_fact"])))
        rows.append(("Validation plan", inline(r.get("validation_plan"))))
    if r.get("reason"):
        rows.append(("Reason rejected", inline(r["reason"])))
    if r.get("note"):
        rows.append(("Note", inline(r["note"])))
    p = r.get("prior") or {}
    if p.get("status") in ("open", "regressed"):
        rows.append(("Prior run", f"{esc(p['status'])} since {code(p.get('run'))}"))
    rows.append(("Reviewer / verifier", f"{esc(r.get('reviewer'))} / {esc(r.get('verifier'))}"))
    dl = "".join(f"<dt>{k}</dt><dd>{val}</dd>" for k, val in rows)
    return (f'<details class="rec v-{esc(v)}" id="{anchor(r.get("fingerprint"))}"{" open" if open_ else ""}>'
            f'<summary>{pill}<span class="t">{inline(r.get("title"))}</span> '
            f'<span class="muted">{html_loc(r)}</span></summary>'
            f'<div class="body"><dl>{dl}</dl></div></details>')


def html_resolution(resolution):
    sources = [s for s in resolution.get("intent_sources") or [] if isinstance(s, dict)]
    items = [i for i in resolution.get("items") or [] if isinstance(i, dict)]
    H = ['<section id="resolution"><h2>Resolution</h2>']
    H.append("<p>Intent sources: " + ("; ".join(f"{esc(s.get('id'))} {esc(s.get('kind'))} {code(s.get('ref'))}"
                                               for s in sources) if sources else "none") + ".</p>")
    H.append("<p>Items per status: " + " · ".join(
        f'<span class="st-{st}">{st}</span> {sum(1 for i in items if i.get("status") == st)}' for st in ITEM_STATUS) + ".</p>")
    H.append("<table><thead><tr><th>Item</th><th>Kind</th><th>Status</th><th>Source</th><th>Support</th></tr></thead><tbody>")
    for i in items:
        st = i.get("status")
        if st == "resolved":
            support = "; ".join(code(f"{e.get('path')}:{e.get('line')}") for e in i.get("evidence") or [] if isinstance(e, dict))
        elif st == "unknown":
            support = f"missing: {inline(i.get('missing_fact'))}"
        else:
            support = ", ".join(f'<a href="#{anchor(fp)}">{code(fp)}</a>' for fp in i.get("fingerprints") or [])
        H.append(f"<tr><td><strong>{esc(i.get('id'))}</strong> — {inline(i.get('quote', ''))}</td><td>{esc(i.get('kind'))}</td>"
                 f'<td><span class="pill st-{esc(st)}">{esc(st)}</span></td><td>{esc(i.get("source"))}</td><td>{support}</td></tr>')
    H.append("</tbody></table></section>")
    return H


def render_html(run, ledger, findings, resolution=None):
    scope = run.get("scope") or {}
    assessment = run.get("assessment", "open")
    assessed = ("open — not set" if assessment == "open"
                else f"{esc(assessment)} — set by {esc(run.get('assessed_by'))}")
    units = ledger.get("units") or []
    records = sorted(findings.get("records") or [], key=lambda r: r.get("fingerprint", ""))
    counts = {v: sum(1 for r in records if r.get("verdict") == v) for v in VERDICTS}
    statuses = sorted(UNIT_STATUS)
    selected = run.get("domains_selected") or []
    show_res = RESOLUTION in selected and isinstance(resolution, dict)
    name = run.get("name", "")
    scope_txt = (f"{esc(scope.get('kind'))} — base {code(scope.get('base'))}, head {code(scope.get('head'))}"
                 + (", paths " + ", ".join(code(p) for p in scope.get("paths") or []) if scope.get("paths") else ""))
    status_txt = esc(run.get("run_status")) + (f" — {inline(run.get('incomplete_reason'))}" if run.get("incomplete_reason") else "")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Code review — {esc(name)}</title>", f"<style>{HTML_CSS}</style>", "</head>", "<body>", "<main>",
         f'<header class="card"><h1>Code review — {esc(name)}</h1>',
         '<dl class="meta">',
         f"<dt>Run</dt><dd>{code(str(run.get('review_id')) + '/' + str(run.get('run_id')))}</dd>",
         f"<dt>Scope</dt><dd>{scope_txt}</dd>",
         f"<dt>Profile</dt><dd>{esc(run.get('profile'))}</dd>",
         f"<dt>Isolation</dt><dd>{esc(run.get('isolation'))}</dd>",
         f"<dt>Run status</dt><dd>{status_txt}</dd>",
         f'<dt>Assessment</dt><dd><span class="pill as-{esc(assessment)}">{assessed}</span></dd>',
         "</dl></header>", '<div class="tiles">']
    for v in VERDICTS:
        H.append(f'<a class="tile {v}" href="#v-{v}"><div class="n">{counts[v]}</div><div class="l">{STATUS_TITLE[v]}</div></a>')
    gaps = sum(1 for u in units if u.get("status") in ("deferred", "blocked"))
    H.append(f'<a class="tile" href="#coverage"><div class="n">{len(units)}</div><div class="l">Units · {gaps} deferred or blocked</div></a>')
    H.append("</div>")
    toc = [("coverage", "Coverage")] + ([("resolution", "Resolution")] if show_res else []) + \
          [("findings", "Findings"), ("resolved", "Resolved since the prior run")]
    H.append('<nav class="toc">' + "".join(f'<a href="#{a}">{t}</a>' for a, t in toc) + "</nav>")

    # Coverage
    total = {s: sum(1 for u in units if u.get("status") == s) for s in statuses}
    # Columns grouped by what happened to the unit; a status with no unit in any domain is hidden.
    groups = [(g, [s for s in ss if total[s]]) for g, ss in COVERAGE_GROUPS]
    summary = []
    for g, ss in COVERAGE_GROUPS:
        n = sum(total[s] for s in ss)
        shown = [f"{s} {total[s]}" for s in ss if total[s]]
        summary.append(f"{g} {n}" + (f" ({', '.join(shown)})" if shown else ""))
    hidden = [s for _, ss in COVERAGE_GROUPS for s in ss if not total[s]]
    H += ['<section id="coverage"><h2>Coverage</h2>',
          f"<p>{len(units)} units in total: {' · '.join(summary)}.</p>",
          '<table class="coverage"><thead><tr><th rowspan="2">Domain</th><th rowspan="2" class="num">Units</th>'
          + "".join(f'<th colspan="{len(ss)}" class="grp" title="{esc(COVERAGE_GROUP_TIP[g])}">{g}</th>'
                    for g, ss in groups if ss) + "</tr><tr>"
          + "".join(f'<th class="num" title="{esc(UNIT_STATUS_TIP[s])}">{s}</th>' for _, ss in groups for s in ss)
          + "</tr></thead><tbody>"]
    for d in sorted(selected):
        du = [u for u in units if u.get("domain") == d]
        cells = []
        for gi, (_, ss) in enumerate(groups):
            for si, s in enumerate(ss):
                n = sum(1 for u in du if u.get("status") == s)
                cls = "num" + (" zero" if n == 0 else "") + (" gs" if si == 0 else "") + (" gap" if gi == 2 and n else "")
                cells.append(f'<td class="{cls}">{n}</td>')
        H.append(f'<tr><td>{esc(d)}</td><td class="num">{len(du)}</td>{"".join(cells)}</tr>')
    H.append("</tbody></table>")
    if not groups[2][1]:
        H.append('<p class="muted">No gaps: no unit is deferred, blocked or left planned.</p>')
    if hidden:
        H.append(f'<p class="muted">Columns with no units are hidden: {esc(", ".join(hidden))}. '
                 "Hover a column heading for its meaning.</p>")
    reasons = {}
    for u in units:
        if u.get("status") in NEEDS_REASON:
            key = (u.get("domain"), u.get("status"), u.get("reason"))
            reasons[key] = reasons.get(key, 0) + 1
    if reasons:
        H.append("<h3>Units not reviewed, by reason</h3><ul class=\"plain\">")
        for (d, s, why), n in sorted(reasons.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
            H.append(f"<li>{esc(d)} · {esc(s)} · {n} unit(s): {inline(why)}</li>")
        H.append("</ul>")
    unavailable = run.get("domains_unavailable") or []
    H.append('<ul class="plain">')
    H.append("<li>Not available in this version: " + (esc(", ".join(unavailable)) if unavailable else "none") + ".</li>")
    comps = run.get("companions") or {}
    if any(comps.values()):
        H.append("<li>Companions: " + "; ".join(f"{esc(d)}: {esc(', '.join(v))}" for d, v in sorted(comps.items()) if v) + ".</li>")
    bp = run.get("blueprint")
    H.append(f"<li>Blueprint: {esc(bp.get('kind'))} {code(bp.get('path'))}.</li>" if isinstance(bp, dict) else "<li>Blueprint: none.</li>")
    H.append(f"<li>Prior run: {code(run.get('prior_run'))}.</li>" if run.get("prior_run") else "<li>Prior run: no prior run.</li>")
    H.append("</ul></section>")

    if show_res:
        H += html_resolution(resolution)

    # Findings
    H += ['<section id="findings"><h2>Findings</h2>',
          "<p>" + " · ".join(f"{STATUS_TITLE[v]}: {counts[v]}" for v in VERDICTS) + "</p>"]
    for v in VERDICTS:
        group = [r for r in records if r.get("verdict") == v]
        H.append(f'<h3 id="v-{v}">{STATUS_TITLE[v]} ({v})</h3>')
        if not group:
            H.append('<p class="muted">None.</p>')
            continue
        if v == "confirmed":
            group.sort(key=lambda r: (SEVERITIES.index(r["severity"]) if r.get("severity") in SEVERITIES else 9, r["fingerprint"]))
        for r in group:
            H.append(html_record(r, v in ("confirmed", "needs_validation")))
    H.append("</section>")

    resolved = sorted(findings.get("resolved") or [], key=lambda e: e.get("fingerprint", ""))
    H.append('<section id="resolved"><h2>Resolved since the prior run</h2>')
    if resolved:
        H.append('<ul class="plain">' + "".join(
            f"<li>{code(e.get('fingerprint'))} (from {esc(e.get('prior_run'))}): {inline(e.get('evidence'))}</li>"
            for e in resolved) + "</ul>")
    else:
        H.append('<p class="muted">None.</p>')
    H += ["</section>",
          "<footer>Generated by <code>review_tool.py render</code> from <code>run.json</code>, "
          "<code>coverage-ledger.json</code>, <code>findings.json</code> and, when present, "
          "<code>resolution.json</code>. Do not edit by hand. A Markdown version is next to this file: "
          '<a href="review.md">review.md</a>.</footer>',
          "</main>", "</body>", "</html>"]
    return "\n".join(H) + "\n"


def cmd_render(run_dir):
    run_dir, run, ledger, findings = load_run(run_dir)
    resolution = load_resolution(run_dir)
    outputs = (("review.html", render_html(run, ledger, findings, resolution)),
               ("review.md", render(run, ledger, findings, resolution)))
    for name, text in outputs:
        out = run_dir / name
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        print(f"wrote {out}")
    return 0


def slug(fp):
    return re.sub(r"[^A-Za-z0-9._-]+", "-", fp).strip("-")[:120]


def issue_body(run_dir, run, r):
    ref = r.get("reference") or {}
    c = r.get("consequence") or {}
    f = r.get("fix") or {}
    L = [f"[{r['severity']}] {r['title']}", "",
         "## Review finding", "",
         f"- **Severity:** {r['severity']} — {r.get('severity_basis', '')}",
         f"- **Location:** {loc_text(r)}",
         f"- **Reference:** {ref.get('kind', '')} `{ref.get('source', '')}`",
         f"- **Review:** `{(run_dir / 'review.html').as_posix()}` (fingerprint `{r['fingerprint']}`)", "",
         "## Reference", "", ref.get("quote", ""), "",
         "## Consequence", "", f"{c.get('what', '')} — hits {c.get('who', '')}, when {c.get('condition', '')}", "",
         "## Description", "", r.get("description", ""), "",
         "## Evidence", ""]
    for e in r.get("evidence") or []:
        L += [f"`{e['path']}:{e['line']}`", "", "```", e["quote"], "```", ""]
    L += ["## Fix", "", f"- **Invariant:** {f.get('invariant', '')}", f"- **Change:** {f.get('change', '')}",
          f"- **Test:** {f.get('test', '')}", ""]
    return "\n".join(L)


def cmd_issues(run_dir, fps, out_dir):
    run_dir, run, ledger, findings = load_run(run_dir)
    by_fp = {r.get("fingerprint"): r for r in findings.get("records") or [] if isinstance(r, dict)}
    problems = []
    for fp in fps:
        r = by_fp.get(fp)
        if r is None:
            problems.append(f"{fp}: no such record")
        elif r.get("verdict") != "confirmed":
            problems.append(f"{fp}: verdict is {r.get('verdict')}; issues are written only for confirmed records")
    if problems:
        for p in problems:
            print(p)
        return 1
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for fp in fps:
        path = out / (slug(fp) + ".md")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(issue_body(run_dir, run, by_fp[fp]))
        print(f"wrote {path}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="review_tool.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate")
    v.add_argument("run_dir")
    r = sub.add_parser("render")
    r.add_argument("run_dir")
    i = sub.add_parser("issues")
    i.add_argument("run_dir")
    i.add_argument("--fingerprint", action="append", required=True)
    i.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        if args.cmd == "validate":
            return cmd_validate(args.run_dir)
        if args.cmd == "render":
            return cmd_render(args.run_dir)
        return cmd_issues(args.run_dir, args.fingerprint, args.out)
    except InputError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
