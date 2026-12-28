"""Tests for the roles that a person shows and hides in the view of the components layer.

Run: python -I -m unittest discover -s tests/arch-ontology -p "test_role_visibility.py"
"""

import importlib.util
import json
import pathlib
import shutil
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
_SPEC = importlib.util.spec_from_file_location("components_for_visibility", HERE / "test_components_ontology.py")
_C = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_C)
build, run_view, IDESIGN = _C.build, _C.run_view, _C.IDESIGN


def model(change=lambda doc: None):
    """The model of the fixture with a changed copy of the default taxonomy."""
    doc = json.loads(IDESIGN.read_text(encoding="utf-8"))
    change(doc)
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "taxonomy.json"
        path.write_text(json.dumps(doc), encoding="utf-8")
        return build(taxonomy=path)


def role(name, value):
    return lambda doc: next(r for r in doc["roles"] if r["name"] == name).__setitem__("visible", value)


class TaxonomyTests(unittest.TestCase):
    def test_the_start_value_is_in_the_model(self):
        self.assertEqual(build()["hidden_roles"], [])
        self.assertEqual(model(role("Engine", True))["hidden_roles"], [])
        hidden = model(role("Engine", False))
        self.assertEqual(hidden["hidden_roles"], ["Engine"])
        self.assertEqual({k: v for k, v in hidden.items() if k != "hidden_roles"}, {k: v for k, v in build().items() if k != "hidden_roles"})
        self.assertEqual(model(lambda doc: doc.update(unclassified={"visible": False}))["hidden_roles"], ["unclassified"])

    def test_another_type_is_an_error(self):
        for value in ("no", 0, None, []):
            with self.assertRaisesRegex(ValueError, "role Engine visible must be true or false"):
                model(role("Engine", value))
        for value in (False, {"visible": "no"}, {"hidden": True}):
            with self.assertRaisesRegex(ValueError, "unclassified must be an object"):
                model(lambda doc: doc.update(unclassified=value))
        doc = json.loads(IDESIGN.read_text(encoding="utf-8"))
        doc["roles"][0]["visible"] = "no"
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "taxonomy.json"
            path.write_text(json.dumps(doc), encoding="utf-8")
            self.assertEqual(_C.inspect_components.main([str(_C.FIXTURE / "src"), "--taxonomy", str(path), "--root", tmp]), 2)
            self.assertFalse((pathlib.Path(tmp) / ".speccen").exists())


@unittest.skipUnless(shutil.which("node"), "node is not on PATH")
class ViewTests(unittest.TestCase):
    def test_a_hidden_group_leaves_no_box_no_edge_and_no_gap(self):
        got = run_view(build(), """
const see = (hidden) => { const g = Model.shown(graph, hidden), p = Layout.place(g, Layout.sizes(g, "names"));
  return { cols: p.cols, ids: Object.keys(p.pos), edges: g.edges.map((e) => [e.from, e.to]), w: p.bounds.w, h: p.bounds.h }; };
console.log(JSON.stringify({ all: see([]), engine: see(["role:Engine"]), tables: see(["tables"]), none: see(Layout.legend(data).map((e) => e.group)) }));""")
        everything, less = got["all"], got["engine"]
        self.assertIn("Engine", [c["title"] for c in everything["cols"]])
        engines = {f"c:{c['name']}" for c in build()["components"] if c["role"] == "Engine"}
        self.assertEqual([c["title"] for c in less["cols"]], [c["title"] for c in everything["cols"] if c["title"] != "Engine"])
        self.assertEqual(set(less["ids"]), set(everything["ids"]) - engines)
        self.assertEqual(less["edges"], [e for e in everything["edges"] if not engines & set(e)])
        self.assertLess(len(less["edges"]), len(everything["edges"]))
        self.assertEqual([c["x"] for c in less["cols"]], [c["x"] for c in everything["cols"]][:-1])
        self.assertLess(less["w"], everything["w"])
        self.assertFalse([i for i in got["tables"]["ids"] if i.startswith("t:")])
        self.assertEqual((got["none"]["ids"], got["none"]["edges"]), ([], []))

    def test_the_legend_has_every_group_with_its_count(self):
        m = build()
        got = run_view(m, "console.log(JSON.stringify(Layout.legend(data)));")
        want = [(f"role:{r}", r, sum(c["role"] == r for c in m["components"])) for r in m["roles"]]
        self.assertIn("unclassified", m["roles"])
        self.assertEqual([(e["group"], e["label"], e["count"]) for e in got[:-2]], want)
        self.assertEqual([(e["group"], e["label"]) for e in got[-2:]], [("tables", "Tables"), ("apis", "External APIs")])
        self.assertEqual([e["count"] for e in got[-2:]], [len({(d["schema"], d["table"]) for d in m["data_links"]}), len({a["api"] for a in m["api_links"]})])

    def test_what_is_hidden_first(self):
        body = """
const old = { ...data }; delete old.hidden_roles;
console.log(JSON.stringify({ start: Model.firstHidden(data, null), old: Model.firstHidden(old, null), kept: Model.firstHidden(data, ["tables"]),
  all: Model.firstHidden(data, []), gone: Model.firstHidden(data, ["role:Gone", "tables"]), wrong: Model.firstHidden(data, "x"), oldGraph: Model.build(old).cols.length === graph.cols.length }));"""
        self.assertEqual(run_view(model(role("Engine", False)), body),
                         {"start": ["role:Engine"], "old": [], "kept": ["tables"], "all": [], "gone": ["tables"], "wrong": ["role:Engine"], "oldGraph": True})

    def test_the_search_finds_a_hidden_component(self):
        got = run_view(build(), """
console.log(JSON.stringify({ list: Layout.contractList(data, "", ["role:Engine"]).map((s) => s.role), found: Layout.contractList(data, "showcaseengine", ["role:Engine"]),
  html: Layout.paneHtml(data, "showcaseengine", ["role:Engine"]), group: ["c:ShowcaseEngine", "t:dbo.x", "a:mail", "c:None"].map((id) => Model.groupOf(data, id)) }));""")
        self.assertNotIn("Engine", got["list"])
        self.assertIn("Manager", got["list"])
        self.assertEqual([(s["role"], s["hidden"], [c["name"] for c in s["components"]]) for s in got["found"]], [("Engine", True, ["ShowcaseEngine"])])
        self.assertIn("Engine (hidden)", got["html"])
        self.assertEqual(got["group"], ["role:Engine", "tables", "apis", None])

    def test_a_trace_counts_its_hidden_steps(self):
        m = build()
        op = max(m["method_chains"], key=lambda k: (len(m["method_chains"][k]["reaches"]), len(m["method_chains"][k]["tables"]), k))
        chain, role_of = m["method_chains"][op], {c["name"]: c["role"] for c in m["components"]}
        reached = role_of[chain["reaches"][0].split(".")[0]]
        got = run_view(m, f"const op = {json.dumps(op)}, role = {json.dumps('role:' + reached)};" + """
console.log(JSON.stringify([[], [role], [role, "tables"], ["role:Client"]].map((h) => Layout.hiddenSteps(data, op, h))));""")
        n = sum(role_of[x.split(".")[0]] == reached for x in chain["reaches"])
        self.assertTrue(n and chain["tables"], op)
        self.assertEqual(got, [{"count": 0, "groups": []}, {"count": n, "groups": [reached]},
                               {"count": n + len(chain["tables"]), "groups": [reached, "Tables"]}, {"count": 0, "groups": []}])

    def test_a_large_codebase_with_few_visible_roles_is_readable(self):
        m = build()
        one = next(c for c in m["components"] if c["role"] == "Manager")
        roles = ["Manager"] * 8 + ["Engine"] * 7 + ["ResourceAccess"] * 7 + ["Support"] * 878
        m.update(roles=["Manager", "Engine", "ResourceAccess", "Support"], calls=[], data_links=[], api_links=[], hidden_roles=["Support"],
                 components=[{**one, "name": f"C{i}", "role": r, "contract": one["contract"][:4]} for i, r in enumerate(roles)])
        m = {k: m[k] for k in ("roles", "components", "calls", "data_links", "api_links", "hidden_roles", "role_styles")}
        got = run_view(m, """
const g = Model.shown(graph, Model.firstHidden(data, null));
console.log(JSON.stringify({ titles: g.cols.map((c) => c.title), b: Layout.place(g, Layout.sizes(g, "contract")).bounds, count: Layout.legend(data).map((e) => e.count) }));""")
        self.assertEqual(got["titles"], ["Manager", "Engine", "ResourceAccess"])
        self.assertEqual(got["count"], [8, 7, 7, 878, 0])
        self.assertGreater(min(1300 / got["b"]["w"], 850 / got["b"]["h"]), 0.6)


class PageTests(unittest.TestCase):
    def test_the_page_has_the_switches(self):
        page = _C.view_mod.render(build())
        self.assertIn('id="show-all"', page)
        self.assertIn('id="role-legend" role="group"', page)


if __name__ == "__main__":
    unittest.main()
