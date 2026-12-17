#!/usr/bin/env python3
"""code-review record tool — standard library only.

Commands:

  validate <run-dir>                   check run.json, coverage-ledger.json, findings.json and,
                                       when present, resolution.json against references/RECORDS.md
  render   <run-dir>                   write <run-dir>/review.md from those files
  issues   <run-dir> --fingerprint <fp> [--fingerprint <fp> ...] --out <dir>
                                       write one issue body file per confirmed record

Exit code 0 when there is no breach, 1 when there is one, 2 on a usage or input error.
"""

import argparse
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
    L += ["", "---", "", "Generated by `review_tool.py render` from `run.json`, `coverage-ledger.json`, `findings.json` and, when present, `resolution.json`. Do not edit by hand."]
    return "\n".join(L) + "\n"


def cmd_render(run_dir):
    run_dir, run, ledger, findings = load_run(run_dir)
    out = run_dir / "review.md"
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render(run, ledger, findings, load_resolution(run_dir)))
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
         f"- **Review:** `{(run_dir / 'review.md').as_posix()}` (fingerprint `{r['fingerprint']}`)", "",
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
