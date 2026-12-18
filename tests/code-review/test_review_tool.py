"""Proof tests for skills/code/code-review/scripts/review_tool.py — standard library only.

Each test comes from a Test Plan row of bundle 2026-12-01.code_review_rigor
(phase-04-specification/phase.md#test-plan) and the record contract in plan steps 2.1 – 2.3.
The tests call the CLI at its boundary: `validate <run-dir>`, `render <run-dir>` and
`issues <run-dir> --fingerprint <fp> --out <dir>`.
"""

import copy
import pathlib
import re
import tempfile
import unittest

from helpers import (
    CLASS_PLAN,
    CLASS_RELIABILITY,
    CLASS_SECURITY,
    PRIOR_RUN_ID,
    REVIEW_TOOL,
    as_resolution,
    base_run,
    make_run,
    run_tool,
    text_of,
)

FP_CONFIRMED = "security.access-control:app/api.py:idor"
FP_NEEDS_VALIDATION = "reliability.swallowed-error:app/client.py:bare-except"
FP_REJECTED = "testing.missing-proof:app/api.py:no-test"
FP_CONSIDER = "resolution.scenario-divergence:app/api.py:naming"
FP_PRIOR_ONLY = "security.access-control:app/admin.py:missing-check"


def breach_lines(output):
    """Lines that report a breach: they start with `V-` (plan step 2.2)."""
    return [line for line in output.splitlines() if line.startswith("V-")]


def record_by_fp(data, fp):
    for rec in data["findings"]["records"]:
        if rec["fingerprint"] == fp:
            return rec
    raise KeyError(fp)


def unit_by_id(data, unit_id):
    for unit in data["ledger"]["units"]:
        if unit["unit_id"] == unit_id:
            return unit
    raise KeyError(unit_id)


class ToolCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self._tmp.cleanup)
        self.tmp = pathlib.Path(self._tmp.name)

    def validate(self, run_dir):
        code, out, err = run_tool(REVIEW_TOOL, "validate", run_dir)
        return code, out + err

    def validate_data(self, data, **kw):
        return self.validate(make_run(self.tmp, data, **kw))


class RunIdTest(ToolCase):
    def test_run_id_differs_from_folder_name(self):
        # 2026-12-01.code_review_rigor/T-2
        data = base_run()
        code, output = self.validate_data(data, run_id="run-20261201T130000Z")
        self.assertEqual(code, 1, output)
        self.assertIn("run_id", output)

    def test_run_id_does_not_match_pattern(self):
        # 2026-12-01.code_review_rigor/T-2
        data = base_run()
        data["run"]["run_id"] = "run-2026-12-01"
        code, output = self.validate_data(data)
        self.assertEqual(code, 1, output)
        self.assertIn("run_id", output)

    def test_matching_run_id_exits_0(self):
        # 2026-12-01.code_review_rigor/T-2
        code, output = self.validate_data(base_run())
        self.assertEqual(code, 0, output)


class LedgerBreachTest(ToolCase):
    def assert_one_breach(self, data, field):
        code, output = self.validate_data(data)
        self.assertEqual(code, 1, output)
        self.assertEqual(len(breach_lines(output)), 1, output)
        self.assertIn(field, output)

    def test_excluded_unit_without_reason(self):
        # 2026-12-01.code_review_rigor/T-3
        data = base_run()
        unit_by_id(data, "u5")["reason"] = None
        self.assert_one_breach(data, "reason")

    def test_check_class_not_in_classes_md(self):
        # 2026-12-01.code_review_rigor/T-3
        data = base_run()
        unit_by_id(data, "u5")["check_class"] = "reliability.no-such-class"
        self.assert_one_breach(data, "check_class")

    def test_unit_domain_not_selected(self):
        # 2026-12-01.code_review_rigor/T-3
        data = base_run()
        # Leave resolution out of the selection: drop its unit and record, then add one
        # excluded resolution unit, so that unit is the only breach.
        data["run"]["domains_selected"] = ["security", "reliability", "testing"]
        data["ledger"]["units"] = [u for u in data["ledger"]["units"] if u["unit_id"] != "u4"]
        data["findings"]["records"] = [r for r in data["findings"]["records"]
                                       if r["fingerprint"] != FP_CONSIDER]
        data["ledger"]["units"].append({
            "unit_id": "u6", "changed_unit": {"path": "docs/guide.md", "symbol": None},
            "domain": "resolution", "check_class": CLASS_PLAN, "status": "not_applicable",
            "reason": "docs/guide.md is not named by any requirement",
            "reviewed_paths": [], "fingerprints": [], "reviewer": None,
        })
        self.assert_one_breach(data, "domain")


class QuickCoarseningTest(ToolCase):
    def coarse(self, profile):
        data = base_run(profile=profile)
        for unit in data["ledger"]["units"]:
            unit["check_class"] = "*"
        return data

    def test_star_class_accepted_in_quick(self):
        # 2026-12-01.code_review_rigor/T-4
        code, output = self.validate_data(self.coarse("quick"))
        self.assertEqual(code, 0, output)

    def test_star_class_rejected_in_standard(self):
        # 2026-12-01.code_review_rigor/T-4
        code, output = self.validate_data(self.coarse("standard"))
        self.assertEqual(code, 1, output)
        self.assertIn("check_class", output)


class VerdictContractTest(ToolCase):
    def test_verdict_breaches_name_the_fingerprint(self):
        # 2026-12-01.code_review_rigor/T-5
        def add(field, value):
            return lambda rec: rec.__setitem__(field, value)

        def drop(field):
            return lambda rec: rec.pop(field, None)

        cases = [
            ("severity on needs_validation", FP_NEEDS_VALIDATION, add("severity", "high")),
            ("severity on consider", FP_CONSIDER, add("severity", "low")),
            ("severity on rejected", FP_REJECTED, add("severity", "medium")),
            ("confirmed without consequence", FP_CONFIRMED, drop("consequence")),
            ("confirmed without fix", FP_CONFIRMED, drop("fix")),
            ("needs_validation without missing_fact", FP_NEEDS_VALIDATION, drop("missing_fact")),
            ("needs_validation without validation_plan", FP_NEEDS_VALIDATION, drop("validation_plan")),
            ("rejected without reason", FP_REJECTED, drop("reason")),
        ]
        for name, fp, change in cases:
            with self.subTest(case=name):
                data = base_run()
                change(record_by_fp(data, fp))
                case_tmp = self.tmp / re.sub(r"\W+", "_", name)
                code, output = self.validate(make_run(case_tmp, data))
                self.assertEqual(code, 1, output)
                self.assertIn(fp, output)


class CompleteValidRunTest(ToolCase):
    def test_one_record_of_each_verdict_exits_0(self):
        # 2026-12-01.code_review_rigor/T-6
        data = base_run()
        verdicts = sorted(r["verdict"] for r in data["findings"]["records"])
        self.assertEqual(verdicts, ["confirmed", "consider", "needs_validation", "rejected"])
        code, output = self.validate_data(data)
        self.assertEqual(code, 0, output)
        self.assertEqual(breach_lines(output), [], output)


class RecordLinksTest(ToolCase):
    def test_duplicate_fingerprint(self):
        # 2026-12-01.code_review_rigor/T-7
        data = base_run()
        record_by_fp(data, FP_CONSIDER)["fingerprint"] = FP_REJECTED
        code, output = self.validate_data(data)
        self.assertEqual(code, 1, output)
        self.assertIn(FP_REJECTED, output)

    def test_record_unit_ids_name_no_unit(self):
        # 2026-12-01.code_review_rigor/T-7
        data = base_run()
        record_by_fp(data, FP_CONSIDER)["unit_ids"] = ["u4", "u99"]
        code, output = self.validate_data(data)
        self.assertEqual(code, 1, output)
        self.assertIn("u99", output)

    def test_candidate_unit_without_record(self):
        # 2026-12-01.code_review_rigor/T-7
        data = base_run()
        data["findings"]["records"] = [r for r in data["findings"]["records"]
                                       if r["fingerprint"] != FP_REJECTED]
        code, output = self.validate_data(data)
        self.assertEqual(code, 1, output)
        self.assertIn("u3", output)

    def test_complete_run_with_planned_unit(self):
        # 2026-12-01.code_review_rigor/T-7
        data = base_run()
        self.assertEqual(data["run"]["run_status"], "complete")
        unit = unit_by_id(data, "u5")
        unit["status"] = "planned"
        unit["reason"] = None
        code, output = self.validate_data(data)
        self.assertEqual(code, 1, output)
        self.assertTrue("planned" in output or "run_status" in output, output)


class UnreadableInputTest(ToolCase):
    def test_missing_findings_exits_2(self):
        # 2026-12-01.code_review_rigor/T-8
        data = base_run()
        data["findings"] = None
        run_dir = make_run(self.tmp, data)
        self.assertFalse((run_dir / "findings.json").exists())
        code, output = self.validate(run_dir)
        self.assertEqual(code, 2, output)

    def test_findings_not_json_exits_2(self):
        # 2026-12-01.code_review_rigor/T-8
        run_dir = make_run(self.tmp, base_run())
        (run_dir / "findings.json").write_text('{"records": [ not json', encoding="utf-8")
        code, output = self.validate(run_dir)
        self.assertEqual(code, 2, output)


REASON_DOCS = "documentation only; it has no failure path"
REASON_VENDOR = "vendor/lib.js is third-party code outside the change"


def render_run():
    """base_run with three excluded units: two not_applicable (one reason), one out_of_scope."""
    data = base_run()
    units = data["ledger"]["units"]
    unit_by_id(data, "u5")["reason"] = REASON_DOCS
    units.append({
        "unit_id": "u6", "changed_unit": {"path": "docs/guide.md", "symbol": None},
        "domain": "reliability", "check_class": CLASS_RELIABILITY, "status": "not_applicable",
        "reason": REASON_DOCS, "reviewed_paths": [], "fingerprints": [], "reviewer": None,
    })
    units.append({
        "unit_id": "u7", "changed_unit": {"path": "vendor/lib.js", "symbol": None},
        "domain": "security", "check_class": CLASS_SECURITY, "status": "out_of_scope",
        "reason": REASON_VENDOR, "reviewed_paths": [], "fingerprints": [], "reviewer": None,
    })
    return data


def section_under_heading(text, heading_re):
    """Text from the first heading matching heading_re to the next heading of the same or a
    higher level; None when there is no such heading."""
    lines = text.split("\n")
    out, level = None, None
    for line in lines:
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if out is None:
            if m and re.search(heading_re, m.group(2), re.I):
                out, level = [line], len(m.group(1))
        else:
            if m and len(m.group(1)) <= level:
                break
            out.append(line)
    return None if out is None else "\n".join(out)


def has_line(text, *patterns):
    return any(all(re.search(p, line, re.I) for p in patterns) for line in text.split("\n"))


class RenderTest(ToolCase):
    def test_render_writes_coverage_statement_and_records(self):
        # 2026-12-01.code_review_rigor/T-9
        data = render_run()
        run_dir = make_run(self.tmp, data)
        before = sorted(p.name for p in run_dir.iterdir())
        code, out, err = run_tool(REVIEW_TOOL, "render", run_dir)
        self.assertEqual(code, 0, out + err)
        review = run_dir / "review.md"
        self.assertTrue(review.exists(), "render did not write review.md")
        self.assertTrue((run_dir / "review.html").exists(), "render did not write review.html")
        self.assertEqual(sorted(p.name for p in run_dir.iterdir()), sorted(before + ["review.html", "review.md"]),
                         "render writes only review.html and review.md")
        text = text_of(review)

        for domain in data["run"]["domains_selected"]:
            self.assertIn(domain, text, f"selected domain {domain}")
        # units per status: 4 candidate, 2 not_applicable, 1 out_of_scope
        self.assertTrue(has_line(text, r"candidate", r"\b4\b"), "count of candidate units")
        self.assertTrue(has_line(text, r"not[_ ]applicable", r"\b2\b"), "count of not_applicable units")
        self.assertTrue(has_line(text, r"out[_ ]of[_ ]scope", r"\b1\b"), "count of out_of_scope units")
        # each exclusion reason, counted
        self.assertTrue(has_line(text, re.escape(REASON_DOCS), r"\b2\b"), "exclusion reason counted")
        self.assertTrue(has_line(text, re.escape(REASON_VENDOR), r"\b1\b"), "exclusion reason counted")
        # domains not available in this version
        self.assertTrue(has_line(text, r"not available in this version", r"conventions",
                                 r"code[-_ ]quality"),
                        "'not available in this version' line with conventions and code quality")
        self.assertIn("subagents", text, "isolation")
        self.assertIn("no prior run", text)
        self.assertIn("open — not set", text)

        verdict_headings = {
            "confirmed": r"\bconfirmed\b",
            "needs_validation": r"needs[_ ]validation",
            "rejected": r"\brejected\b",
            "consider": r"\bconsider\b",
        }
        for rec in data["findings"]["records"]:
            with self.subTest(verdict=rec["verdict"]):
                section = section_under_heading(text, verdict_headings[rec["verdict"]])
                self.assertIsNotNone(section, f"no heading for verdict {rec['verdict']}")
                self.assertIn(rec["title"], section)

    def test_two_renders_are_byte_identical(self):
        # 2026-12-01.code_review_rigor/T-9
        run_dir = make_run(self.tmp, render_run())
        review = run_dir / "review.md"
        code, out, err = run_tool(REVIEW_TOOL, "render", run_dir)
        self.assertEqual(code, 0, out + err)
        self.assertTrue(review.exists(), "render did not write review.md")
        first = review.read_bytes()
        code, out, err = run_tool(REVIEW_TOOL, "render", run_dir)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(review.read_bytes(), first)
        self.assertNotIn(b"\r\n", first, "review.md uses \\n line ends")

    def test_html_report_is_deterministic_self_contained_and_escaped(self):
        data = render_run()
        rec = data["findings"]["records"][0]
        rec["title"] = "<script>alert(1)</script> & `x`"
        run_dir = make_run(self.tmp, data)
        page = run_dir / "review.html"
        code, out, err = run_tool(REVIEW_TOOL, "render", run_dir)
        self.assertEqual(code, 0, out + err)
        first = page.read_bytes()
        code, out, err = run_tool(REVIEW_TOOL, "render", run_dir)
        self.assertEqual(page.read_bytes(), first, "two renders of review.html are byte-identical")
        self.assertNotIn(b"\r\n", first)
        text = first.decode("utf-8")
        self.assertTrue(text.startswith("<!DOCTYPE html>"))
        self.assertNotIn("<script", text, "no scripts, and record text is escaped")
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt; &amp; <code>x</code>", text)
        self.assertNotRegex(text, r"(src|href)=\"(https?:)?//", "no external assets")
        self.assertIn('href="review.md"', text, "links to the Markdown version")
        for sid in ("coverage", "findings", "resolved"):
            self.assertIn(f'id="{sid}"', text)
        for r in data["findings"]["records"]:
            if r is not rec:
                self.assertIn(r["title"].replace("&", "&amp;"), text)
        self.assertIn("open — not set", text)

    def test_html_coverage_columns_grouped_and_empty_ones_hidden(self):
        data = render_run()  # units: candidate, not_applicable, out_of_scope only
        run_dir = make_run(self.tmp, data)
        code, out, err = run_tool(REVIEW_TOOL, "render", run_dir)
        self.assertEqual(code, 0, out + err)
        text = (run_dir / "review.html").read_text(encoding="utf-8")
        table = text.split('<table class="coverage">', 1)[1].split("</table>", 1)[0]
        head = table.split("</thead>", 1)[0]
        heads = re.findall(r'<th class="num" title="[^"]*">([a-z_]+)</th>', head)
        self.assertEqual(heads, ["candidate", "not_applicable", "out_of_scope"], "grouped order, empty hidden")
        self.assertIn(">Reviewed</th>", head)
        self.assertIn(">Skipped</th>", head)
        self.assertNotIn(">Gaps</th>", head, "a group with no units is hidden")
        self.assertIn("No gaps", text)
        self.assertIn("hidden: covered, deferred, blocked, planned", text)
        md = (run_dir / "review.md").read_text(encoding="utf-8")
        for s in ("blocked", "covered", "deferred", "planned"):
            self.assertIn(f"| {s} ", md.split("## Coverage", 1)[1].split("\n\n", 3)[2], "review.md keeps all columns")


class IndependenceTest(ToolCase):
    def test_verifier_equals_reviewer(self):
        # 2026-12-01.code_review_rigor/T-11
        data = base_run()
        rec = record_by_fp(data, FP_CONFIRMED)
        rec["verifier"] = rec["reviewer"]
        code, output = self.validate_data(data)
        self.assertEqual(code, 1, output)
        self.assertIn(FP_CONFIRMED, output)

    def test_isolation_outside_enum(self):
        # 2026-12-01.code_review_rigor/T-11
        data = base_run()
        data["run"]["isolation"] = "partial"
        code, output = self.validate_data(data)
        self.assertEqual(code, 1, output)
        self.assertIn("isolation", output)


def prior_run_data():
    """A prior run with two confirmed records: FP_CONFIRMED and FP_PRIOR_ONLY."""
    prior = base_run()
    prior["run"]["run_id"] = PRIOR_RUN_ID
    first = copy.deepcopy(record_by_fp(prior, FP_CONFIRMED))
    second = copy.deepcopy(first)
    second["fingerprint"] = FP_PRIOR_ONLY
    second["title"] = "Admin route skips the role check"
    second["location"] = [{"path": "app/admin.py", "line_start": 30, "line_end": 32}]
    second["evidence"] = [{"path": "app/admin.py", "line": 31, "quote": "def delete_user(uid):"}]
    prior["findings"]["records"] = [
        first, second,
        record_by_fp(prior, FP_REJECTED),
        record_by_fp(prior, FP_CONSIDER),
    ]
    u1 = unit_by_id(prior, "u1")
    u1["fingerprints"] = [FP_CONFIRMED, FP_PRIOR_ONLY]
    u2 = unit_by_id(prior, "u2")
    u2["status"] = "covered"
    u2["fingerprints"] = []
    return prior


def rerun_data():
    """The current run: prior_run set, FP_CONFIRMED carried with prior.status open."""
    data = base_run()
    data["run"]["prior_run"] = PRIOR_RUN_ID
    record_by_fp(data, FP_CONFIRMED)["prior"] = {"run": PRIOR_RUN_ID, "status": "open"}
    return data


class ReRunTest(ToolCase):
    def test_prior_confirmed_neither_carried_nor_resolved(self):
        # 2026-12-01.code_review_rigor/T-14
        make_run(self.tmp, prior_run_data())
        code, output = self.validate(make_run(self.tmp, rerun_data()))
        self.assertEqual(code, 1, output)
        self.assertIn(FP_PRIOR_ONLY, output)

    def test_complete_rerun_exits_0(self):
        # 2026-12-01.code_review_rigor/T-15
        make_run(self.tmp, prior_run_data())
        data = rerun_data()
        data["findings"]["resolved"] = [{
            "fingerprint": FP_PRIOR_ONLY,
            "prior_run": PRIOR_RUN_ID,
            "evidence": [{"path": "app/admin.py", "line": 31,
                          "quote": "require_role(user, 'admin')"}],
        }]
        code, output = self.validate(make_run(self.tmp, data))
        self.assertEqual(code, 0, output)


TRICKY_TITLE = "Order `id` leaks $TENANT data via \"raw\" and 'quoted' paths"
TRICKY_CHANGE = "replace `query(f\"... {id}\")` with `query(\"... ?\", id)`; never echo $(whoami)"


class IssuesTest(ToolCase):
    def issue_run(self):
        data = base_run()
        rec = record_by_fp(data, FP_CONFIRMED)
        rec["title"] = TRICKY_TITLE
        rec["fix"]["change"] = TRICKY_CHANGE
        run_dir = make_run(self.tmp, data)
        (run_dir / "review.md").write_text("# placeholder\n", encoding="utf-8")
        return data, run_dir

    def test_confirmed_record_gives_one_body_file(self):
        # 2026-12-01.code_review_rigor/T-16
        data, run_dir = self.issue_run()
        rec = record_by_fp(data, FP_CONFIRMED)
        before = sorted(p.name for p in run_dir.iterdir())
        out_dir = self.tmp / "bodies"
        code, out, err = run_tool(REVIEW_TOOL, "issues", run_dir, "--fingerprint", FP_CONFIRMED,
                                  "--out", out_dir)
        self.assertEqual(code, 0, out + err)
        self.assertTrue(out_dir.is_dir(), "no output folder")
        files = sorted(out_dir.iterdir())
        self.assertEqual(len(files), 1, files)
        self.assertEqual(files[0].suffix, ".md")
        self.assertEqual(sorted(p.name for p in run_dir.iterdir()), before,
                         "issues writes only the body files")
        body = files[0].read_bytes().decode("utf-8")

        self.assertIn(f"[{rec['severity']}] {TRICKY_TITLE}", body, "title line with severity")
        self.assertIn("app/api.py", body, "location")
        self.assertIn(rec["reference"]["source"], body, "reference")
        self.assertIn(rec["reference"]["quote"], body, "reference quote")
        for key in ("who", "what", "condition"):
            self.assertIn(rec["consequence"][key], body, f"consequence {key}")
        self.assertIn(rec["evidence"][0]["quote"], body, "evidence")
        self.assertIn(rec["fix"]["invariant"], body, "fix invariant")
        self.assertIn(TRICKY_CHANGE, body, "fix change, byte for byte")
        self.assertIn(rec["fix"]["test"], body, "fix test")
        self.assertIn("review.html", body, "path of review.html")

    def test_needs_validation_record_exits_1_and_writes_nothing(self):
        # 2026-12-01.code_review_rigor/T-16
        _, run_dir = self.issue_run()
        before = sorted(p.name for p in run_dir.iterdir())
        out_dir = self.tmp / "bodies"
        code, out, err = run_tool(REVIEW_TOOL, "issues", run_dir, "--fingerprint",
                                  FP_NEEDS_VALIDATION, "--out", out_dir)
        self.assertEqual(code, 1, out + err)
        written = sorted(out_dir.iterdir()) if out_dir.exists() else []
        self.assertEqual(written, [], "no body file for a record that is not confirmed")
        self.assertEqual(sorted(p.name for p in run_dir.iterdir()), before)


# --- Bundle 2026-12-17.code_review_conventions_and_resolution_domains ------------------------------

BUNDLE2 = "2026-12-17.code_review_conventions_and_resolution_domains"
FP_RES_CONFIRMED = "resolution.fix-symptom-only:app/cart.py:lowercase"


def confirmed_resolution_record():
    """A confirmed Resolution record on ledger unit u4."""
    data = as_resolution(base_run())
    rec = copy.deepcopy(record_by_fp(data, FP_CONFIRMED))
    rec.update({
        "fingerprint": FP_RES_CONFIRMED, "domain": "resolution", "check_class": "resolution.fix-symptom-only",
        "title": "add_coupon still applies a lowercase code twice", "unit_ids": ["u4"],
        "reviewer": "reviewer-resolution", "verifier": "verifier-resolution",
        "reference": {"kind": "requirement", "source": "issues/42.md", "quote": "applies once"},
        "location": [{"path": "app/cart.py", "line_start": 20, "line_end": 24}],
        "evidence": [{"path": "app/cart.py", "line": 21, "quote": "self.coupons.append(code)"}],
    })
    return rec


def resolution_with_confirmed():
    """as_resolution(base_run()) plus a confirmed Resolution record named by unit u4."""
    data = as_resolution(base_run())
    data["findings"]["records"].append(confirmed_resolution_record())
    unit_by_id(data, "u4")["fingerprints"].append(FP_RES_CONFIRMED)
    return data


class PatternCapTest(ToolCase):
    def test_pattern_reference_above_low_is_a_breach(self):
        # 2026-12-17.code_review_conventions_and_resolution_domains/T-3
        data = as_resolution(base_run())
        rec = record_by_fp(data, FP_CONFIRMED)
        rec["reference"] = {"kind": "pattern", "source": "app/handlers/a.py:3, app/handlers/b.py:3",
                            "quote": "@validated"}
        rec["severity"] = "medium"
        code, output = self.validate_data(data)
        self.assertEqual(code, 1, output)
        self.assertTrue(any(l.startswith("V-28") and FP_CONFIRMED in l for l in breach_lines(output)),
                        f"a V-28 line naming {FP_CONFIRMED}: {output}")
        rec["severity"] = "low"
        code, output = self.validate_data(data, review_id="2026-12-01.second")
        self.assertEqual(code, 0, output)


OLD_FP = "plan-conformance.scenario-divergence:app/api.py:x"
NEW_FP = "resolution.scenario-divergence:app/api.py:x"


class FingerprintMappingTest(ToolCase):
    def prior(self):
        prior = as_resolution(base_run())
        prior["run"]["run_id"] = PRIOR_RUN_ID
        rec = copy.deepcopy(record_by_fp(prior, FP_CONFIRMED))
        rec.update({"fingerprint": OLD_FP, "domain": "plan-conformance",
                    "check_class": "plan-conformance.scenario-divergence"})
        prior["findings"]["records"] = [rec]
        make_run(self.tmp, prior)

    def current(self, carry):
        data = as_resolution(base_run())
        data["run"]["prior_run"] = PRIOR_RUN_ID
        if carry:
            rec = copy.deepcopy(record_by_fp(data, FP_CONFIRMED))
            rec.update({"fingerprint": NEW_FP, "domain": "resolution",
                        "check_class": "resolution.scenario-divergence", "unit_ids": ["u4"],
                        "reviewer": "reviewer-resolution", "verifier": "verifier-resolution",
                        "prior": {"run": PRIOR_RUN_ID, "status": "open"}})
            data["findings"]["records"].append(rec)
            unit_by_id(data, "u4")["fingerprints"].append(NEW_FP)
        return data

    def test_old_fingerprint_carried_under_new_prefix(self):
        # 2026-12-17.code_review_conventions_and_resolution_domains/T-5
        self.prior()
        code, output = self.validate_data(self.current(carry=True))
        self.assertEqual(code, 0, output)

    def test_old_fingerprint_resolved_under_new_prefix(self):
        # 2026-12-17.code_review_conventions_and_resolution_domains/T-5
        self.prior()
        data = self.current(carry=False)
        data["findings"]["resolved"] = [{"fingerprint": NEW_FP, "prior_run": PRIOR_RUN_ID,
                                         "evidence": [{"path": "app/api.py", "line": 11, "quote": "fixed"}]}]
        code, output = self.validate_data(data)
        self.assertEqual(code, 0, output)

    def test_old_fingerprint_dropped_is_a_breach(self):
        # 2026-12-17.code_review_conventions_and_resolution_domains/T-5
        self.prior()
        code, output = self.validate_data(self.current(carry=False))
        self.assertEqual(code, 1, output)
        self.assertTrue(any(l.startswith("V-30") for l in breach_lines(output)), output)


class ResolutionFileMissingTest(ToolCase):
    def test_missing_file_when_selected_is_v40(self):
        # 2026-12-17.code_review_conventions_and_resolution_domains/T-7
        data = as_resolution(base_run())
        data["resolution"] = None
        code, output = self.validate_data(data)
        self.assertEqual(code, 1, output)
        self.assertTrue(any(l.startswith("V-40") for l in breach_lines(output)), output)

    def test_no_file_needed_when_not_selected(self):
        # 2026-12-17.code_review_conventions_and_resolution_domains/T-7
        data = as_resolution(base_run())
        data["resolution"] = None
        data["run"]["domains_selected"].remove("resolution")
        data["ledger"]["units"] = [u for u in data["ledger"]["units"] if u["domain"] != "resolution"]
        data["findings"]["records"] = [r for r in data["findings"]["records"] if r["domain"] != "resolution"]
        code, output = self.validate_data(data)
        self.assertEqual(code, 0, output)


class ResolutionItemRulesTest(ToolCase):
    def check(self, rule, mutate, review_id):
        data = as_resolution(base_run())
        mutate(data["resolution"])
        code, output = self.validate_data(data, review_id=review_id)
        self.assertEqual(code, 1, output)
        self.assertTrue(any(l.startswith(rule) for l in breach_lines(output)), f"{rule}: {output}")

    def test_each_item_rule(self):
        # 2026-12-17.code_review_conventions_and_resolution_domains/T-8
        def source_kind(r): r["intent_sources"][0]["kind"] = "slack"
        def dup_id(r): r["items"].append(copy.deepcopy(r["items"][0]))
        def bad_source(r): r["items"][0]["source"] = "S-9"
        def kind(r): r["items"][0]["kind"] = "chore"
        def status(r): r["items"][0]["status"] = "maybe"
        def no_evidence(r): r["items"][0]["evidence"] = []
        def unknown_no_fact(r): r["items"][0].update({"status": "unknown", "evidence": [], "missing_fact": None})
        cases = [("V-41", source_kind), ("V-42", dup_id), ("V-42", bad_source), ("V-43", kind),
                 ("V-44", status), ("V-45", no_evidence), ("V-47", unknown_no_fact)]
        for i, (rule, mutate) in enumerate(cases):
            with self.subTest(rule=rule, case=mutate.__name__):
                self.check(rule, mutate, f"2026-12-01.case_{i}")


class ResolutionLinksTest(ToolCase):
    def check(self, item, expect, review_id):
        data = resolution_with_confirmed()
        data["resolution"]["items"].append(item)
        code, output = self.validate_data(data, review_id=review_id)
        if expect == 0:
            self.assertEqual(code, 0, output)
        else:
            self.assertEqual(code, 1, output)
            self.assertTrue(any(l.startswith("V-46") for l in breach_lines(output)), output)

    def item(self, status, fps):
        return {"id": "I-2", "source": "S-1", "quote": "the coupon applies once", "kind": "fix",
                "status": status, "evidence": [], "fingerprints": fps, "missing_fact": None}

    def test_partly_and_not_need_a_resolution_record(self):
        # 2026-12-17.code_review_conventions_and_resolution_domains/T-9
        self.check(self.item("partly", []), 1, "2026-12-01.link_10")
        self.check(self.item("not", [FP_CONSIDER.replace("plan-conformance", "resolution")]), 1, "2026-12-01.link_11")
        self.check(self.item("not", [FP_CONFIRMED]), 1, "2026-12-01.link_12")
        self.check(self.item("partly", [FP_RES_CONFIRMED]), 0, "2026-12-01.link_13")


class ResolutionValidTest(ToolCase):
    def test_one_item_of_each_status_exits_0(self):
        # 2026-12-17.code_review_conventions_and_resolution_domains/T-10
        data = resolution_with_confirmed()
        items = data["resolution"]["items"]
        items.append({"id": "I-2", "source": "S-1", "quote": "the coupon applies once", "kind": "fix",
                      "status": "partly", "evidence": [], "fingerprints": [FP_RES_CONFIRMED], "missing_fact": None})
        items.append({"id": "I-3", "source": "S-1", "quote": "the error names the code", "kind": "fix",
                      "status": "not", "evidence": [], "fingerprints": [FP_RES_CONFIRMED], "missing_fact": None})
        items.append({"id": "I-4", "source": "S-1", "quote": "a scheduler retries daily", "kind": "feature",
                      "status": "unknown", "evidence": [], "fingerprints": [],
                      "missing_fact": "the scheduler configuration is outside the repository"})
        code, output = self.validate_data(data)
        self.assertEqual(code, 0, output)


class ResolutionRenderTest(ToolCase):
    def render(self, data, review_id):
        run_dir = make_run(self.tmp, data, review_id=review_id or "2026-12-01.sample_change")
        code, out, err = run_tool(REVIEW_TOOL, "render", run_dir)
        self.assertEqual(code, 0, out + err)
        return run_dir, text_of(run_dir / "review.md")

    def test_resolution_section_between_coverage_and_findings(self):
        # 2026-12-17.code_review_conventions_and_resolution_domains/T-11
        data = resolution_with_confirmed()
        data["resolution"]["items"].append(
            {"id": "I-2", "source": "S-1", "quote": "the coupon applies once", "kind": "fix",
             "status": "partly", "evidence": [], "fingerprints": [FP_RES_CONFIRMED], "missing_fact": None})
        run_dir, text = self.render(data, None)
        headings = [l for l in text.split("\n") if l.startswith("## ")]
        self.assertIn("## Resolution", headings, headings)
        self.assertLess(headings.index("## Coverage"), headings.index("## Resolution"))
        self.assertLess(headings.index("## Resolution"), headings.index("## Findings"))
        sec = text.split("## Resolution", 1)[1].split("\n## ", 1)[0]
        self.assertTrue(has_line(sec, r"\bI-1\b", r"\bresolved\b"), sec)
        self.assertTrue(has_line(sec, r"\bI-2\b", r"\bpartly\b", re.escape(FP_RES_CONFIRMED)), sec)
        first = (run_dir / "review.md").read_bytes()
        code, out, err = run_tool(REVIEW_TOOL, "render", run_dir)
        self.assertEqual((run_dir / "review.md").read_bytes(), first, "two renders are byte-identical")

    def test_no_resolution_section_when_not_selected(self):
        # 2026-12-17.code_review_conventions_and_resolution_domains/T-11
        data = as_resolution(base_run())
        data["resolution"] = None
        data["run"]["domains_selected"].remove("resolution")
        data["ledger"]["units"] = [u for u in data["ledger"]["units"] if u["domain"] != "resolution"]
        data["findings"]["records"] = [r for r in data["findings"]["records"] if r["domain"] != "resolution"]
        _, text = self.render(data, "2026-12-01.no_resolution")
        self.assertNotIn("## Resolution", text)


if __name__ == "__main__":
    unittest.main()
