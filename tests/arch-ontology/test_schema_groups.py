"""Tests for the tables of the components view: one cylinder for each schema, that is closed, focused or open.

Run: python -I -m unittest discover -s tests/arch-ontology -p "test_schema_groups.py"
"""

import importlib.util
import json
import pathlib
import shutil
import unittest

HERE = pathlib.Path(__file__).resolve().parent
_SPEC = importlib.util.spec_from_file_location("components_for_schemas", HERE / "test_components_ontology.py")
_C = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_C)
run_view, run_dom = _C.run_view, _C.run_dom


def shop(links, calls=(), chains=None, components=("OrderManager", "OrderAccess", "StockAccess"), methods=2):
    """The data of a view. A link is (component, schema, table[, provenance[, method]]), a call (from, to) with methods."""
    role = lambda n: "Manager" if n.endswith("Manager") else "ResourceAccess"
    signature = {"text": "void Run()", "parameters": [], "returns": {"models": []}}
    return {"codebase": "shop", "taxonomy": "t", "roles": ["Manager", "ResourceAccess"], "role_styles": {}, "models": [], "model_links": [], "api_links": [],
            "components": [{"name": n, "role": role(n), "operations": [], "contract": [{"name": f"M{i}", "signature": signature} for i in range(methods)]} for n in components],
            "calls": [{"from": a, "to": b, "from_component": a.split(".")[0], "to_component": b.split(".")[0], "provenance": "declared", "allowed": True} for a, b in calls],
            "data_links": [{"component": x[0], "schema": x[1], "table": x[2], "provenance": (x[3:4] or ("declared",))[0], "methods": [(x[4:5] or ("M0",))[0]], "match": "exact"} for x in links],
            "method_chains": chains or {}}


SMALL = [("OrderAccess", "sales", "Orders"), ("OrderAccess", "sales", "Lines", "inferred"), ("StockAccess", "sales", "Lines"), ("StockAccess", "sales", "Stock"),
         ("StockAccess", "ref", "Country"), ("OrderAccess", None, "Loose")]
SHOW = """
const see = (open, focus) => { const g = Model.grouped(graph, { open, focus }), col = g.cols.find((c) => c.group === "tables");
  return { col: col && col.nodes.map((n) => [n.id, n.kind, n.label, n.sub, n.state || ""]), count: col && col.count, edges: g.edges.map((e) => [e.from, e.to, e.prov, e.items.length]).sort(), stand: g.stand }; };
"""


@unittest.skipUnless(shutil.which("node"), "node is not on PATH")
class SchemaBoxTests(unittest.TestCase):
    def see(self, data, *states):
        return run_view(data, SHOW + f"console.log(JSON.stringify({json.dumps(states)}.map(([o, f]) => see(o, f))));")

    def test_one_node_for_each_schema(self):
        closed, = self.see(shop(SMALL), ([], []))
        self.assertEqual(closed["col"], [["s:", "schema", "(no schema)", "1 table", "closed"], ["s:ref", "schema", "ref", "1 table", "closed"],
                                         ["s:sales", "schema", "sales", "3 tables", "closed"]])
        self.assertEqual(closed["count"], 5)

    def test_the_tables_of_each_state(self):
        opened, focused, both = self.see(shop(SMALL), (["sales"], []), ([], ["t:sales.Lines"]), (["sales"], ["t:sales.Lines", "t:ref.Country"]))
        tables = lambda x: [(n[0], n[3], n[4]) for n in x["col"]]
        self.assertEqual(tables(opened)[2:], [("s:sales", "3 tables", "open"), ("t:sales.Lines", "exact", ""), ("t:sales.Orders", "exact", ""), ("t:sales.Stock", "exact", "")])
        self.assertEqual(tables(focused)[2:], [("s:sales", "1 of 3 tables", "focused"), ("t:sales.Lines", "exact", "")])
        self.assertEqual(tables(both)[1:4], [("s:ref", "1 of 1 table", "focused"), ("t:ref.Country", "exact", ""), ("s:sales", "3 tables", "open")])

    def test_the_lines_of_each_state(self):
        closed, opened, focused = self.see(shop(SMALL), ([], []), (["sales"], []), ([], ["t:sales.Lines"]))
        rest = [["c:OrderAccess", "s:", "declared", 1], ["c:StockAccess", "s:ref", "declared", 1]]
        self.assertEqual(closed["edges"], sorted(rest + [["c:OrderAccess", "s:sales", "inferred", 2], ["c:StockAccess", "s:sales", "declared", 2]]))
        tables = [["c:OrderAccess", "t:sales.Lines", "inferred", 1], ["c:OrderAccess", "t:sales.Orders", "declared", 1],
                  ["c:StockAccess", "t:sales.Lines", "declared", 1], ["c:StockAccess", "t:sales.Stock", "declared", 1]]
        self.assertEqual(opened["edges"], sorted(rest + tables))
        self.assertEqual(focused["edges"], sorted(rest + [tables[0], tables[2], ["c:OrderAccess", "s:sales", "declared", 1], ["c:StockAccess", "s:sales", "declared", 1]]))
        for x in (closed, opened, focused):
            self.assertEqual(sum(e[3] for e in x["edges"]), len(SMALL))
        self.assertEqual(closed["stand"]["t:sales.Lines"], "s:sales")
        self.assertNotIn("t:sales.Lines", focused["stand"])

    def test_the_title_of_a_line(self):
        many = [("OrderAccess", "sales", f"T{i:02}") for i in range(12)] + [("StockAccess", "ref", "Country", "inferred")]
        got = run_view(shop(many), """
const t = (s) => Model.grouped(graph, s).edges.map(Layout.edgeTitle);
console.log(JSON.stringify([t({ open: [], focus: [] }), t({ open: ["ref"], focus: [] })[1] ]));""")
        self.assertEqual(got[0], ["OrderAccess → sales (declared), 12 tables: T00, T01, T02, T03, T04, T05, T06, T07, T08, T09 and 2 more", "StockAccess → ref (inferred), 1 table: Country"])
        self.assertEqual(got[1], "StockAccess → ref.Country (inferred)")

    def test_a_closed_schema_is_lower_than_the_components(self):
        names = [f"Area{i}Access" for i in range(20)]
        got = run_view(shop([(names[i % 20], "dbo", f"T{i}") for i in range(150)], components=names), """
const g = Model.grouped(graph, { open: [], focus: [] }), bottom = (g) => { const s = Layout.sizes(g, "names"), p = Layout.place(g, s).pos;
  return g.cols.map((c) => Math.max(...c.nodes.map((n) => p[n.id].y + s[n.id].h))); };
console.log(JSON.stringify([bottom(g), bottom(graph)]));""")
        self.assertLess(got[0][1], got[0][0])
        self.assertGreater(got[1][1], got[1][0])

    def test_a_schema_is_a_cylinder_that_says_its_state(self):
        got = run_dom(shop(SMALL), """
const g = Model.grouped(graph, { open: ["ref"], focus: ["t:sales.Lines"] }), sizes = Layout.sizes(g, "names"), placed = Layout.place(g, sizes);
const drawn = Draw.render(document.createElementNS(Core.NS, "svg"), g, sizes, placed, () => {}, data), out = {};
for (const [id, x] of drawn.nodeEls) out[id] = { attrs: x.attrs, tags: walk(x).map((c) => c.tag), text: walk(x).filter((c) => c.tag === "text").map((c) => c.textContent), title: walk(x).filter((c) => c.tag === "title").map((c) => c.textContent) };
const all = walk(drawn.root).filter((c) => classes(c).includes("all")).map((c) => c.attrs);
console.log(JSON.stringify({ out, all, x: Object.fromEntries(Object.entries(placed.pos).map(([k, p]) => [k, p.x])), heads: walk(drawn.root).filter((c) => classes(c).includes("colhead")).map((c) => c.textContent) }));""")
        nodes = got["out"]
        for schema, expanded, arrow in (("s:", "false", "▶"), ("s:ref", "true", "▼"), ("s:sales", "true", "▽")):
            self.assertEqual((nodes[schema]["attrs"].get("role"), nodes[schema]["attrs"].get("aria-expanded")), ("button", expanded))
            self.assertIn("ellipse", nodes[schema]["tags"])
            self.assertNotIn("rect", nodes[schema]["tags"])
            self.assertTrue(nodes[schema]["text"][0].startswith(arrow), nodes[schema]["text"])
        self.assertEqual(nodes["s:sales"]["attrs"]["aria-label"], "schema sales, 1 of 3 tables")
        self.assertIn("this codebase uses", nodes["s:sales"]["title"][-1])
        self.assertNotIn("ellipse", nodes["t:sales.Lines"]["tags"])
        self.assertEqual([(a["role"], a["aria-label"]) for a in got["all"]], [("button", "show all 3 tables of sales")])
        self.assertGreater(got["x"]["t:sales.Lines"], got["x"]["s:sales"])
        self.assertIn("Tables (5)", got["heads"])


CHAIN = shop([("OrderAccess", "dbo", "Orders"), ("OrderAccess", "dbo", "Lines", "declared", "M1"), ("StockAccess", "dbo", "Stock", "declared", "M1"), ("StockAccess", "ref", "Country")]
             + [("StockAccess", "dbo", f"Other{i}") for i in range(3)],
             calls=[("OrderManager.M0", "OrderAccess.M0"), ("OrderAccess.M0", "StockAccess.M1")],
             chains={"OrderManager.M0": {"reaches": ["OrderAccess.M0", "StockAccess.M1"], "cycle": False, "tables": ["dbo.Orders", "dbo.Stock"], "apis": []}})


@unittest.skipUnless(shutil.which("node"), "node is not on PATH")
class StateTests(unittest.TestCase):
    def test_a_press_on_a_schema(self):
        got = run_view(CHAIN, """
const s = (open, focus) => ({ open, focus }), t = ["t:dbo.Orders", "t:ref.Country"];
console.log(JSON.stringify([Model.press(graph, s([], []), "dbo"), Model.press(graph, s(["ref", "dbo"], t), "dbo"), Model.press(graph, s(["ref"], t), "dbo"),
  Model.openSchema(s(["ref"], t), "dbo"), Model.openSchema(s(["dbo"], []), "dbo"), Model.schemas(graph)]));""")
        both, ref = ["t:dbo.Orders", "t:ref.Country"], ["t:ref.Country"]
        self.assertEqual(got, [{"open": ["dbo"], "focus": []}, {"open": ["ref"], "focus": ref}, {"open": ["ref"], "focus": ref},
                               {"open": ["ref", "dbo"], "focus": both}, {"open": ["dbo"], "focus": []}, ["dbo", "ref"]])

    def test_what_a_selection_focuses(self):
        data = {**CHAIN, "models": [{"name": "OrderDto", "entity": False}, {"name": "Order", "entity": True, "schema": "dbo", "table": "Orders"}],
                "model_links": [{"model": "OrderDto", "entity": "Order"}]}
        got = run_view(data, """
const f = (x) => Model.concerns(data, x).sort();
console.log(JSON.stringify([f({ sel: "c:OrderAccess" }), f({ sel: "c:OrderManager" }), f({ op: "OrderManager.M0" }), f({ sel: "t:dbo.Stock" }), f({ sel: "a:mail" }), f({ model: "OrderDto" }), f({ model: "Order" }), f({})]));""")
        self.assertEqual(got, [["t:dbo.Lines", "t:dbo.Orders"], [], ["t:dbo.Orders", "t:dbo.Stock"], ["t:dbo.Stock"], [], ["t:dbo.Orders"], ["t:dbo.Orders"], []])

    def test_the_marks_of_a_selection(self):
        got = run_view(CHAIN, """
const at = (open, x) => { const g = Model.grouped(graph, { open, focus: open === null ? [] : Model.concerns(data, x) }); return Layout.marked(data, g, x); };
const none = (x) => Layout.marked(data, Model.grouped(graph, { open: [], focus: [] }), x);
console.log(JSON.stringify({ comp: at([], { sel: "c:OrderAccess" }), open: at(["dbo"], { sel: "c:OrderAccess" }), closed: none({ sel: "c:OrderAccess" }), table: at([], { sel: "t:dbo.Stock" }),
  trace: at([], { op: "OrderManager.M0" }), alone: at([], { sel: "c:OrderManager" }) }));""")
        used = {"nodes": ["c:OrderManager", "s:dbo", "t:dbo.Lines", "t:dbo.Orders"],
                "edges": ["c:OrderAccess>t:dbo.Lines", "c:OrderAccess>t:dbo.Orders", "c:OrderManager>c:OrderAccess"]}
        self.assertEqual(got["comp"], used)
        self.assertEqual(got["open"], used)
        self.assertEqual(got["closed"], {"nodes": ["c:OrderManager", "s:dbo"], "edges": ["c:OrderAccess>s:dbo", "c:OrderManager>c:OrderAccess"]})
        self.assertEqual(got["table"], {"nodes": ["c:StockAccess", "s:dbo"], "edges": ["c:StockAccess>t:dbo.Stock"]})
        self.assertEqual(got["trace"], {"nodes": ["c:OrderAccess", "c:OrderManager", "c:StockAccess", "s:dbo", "t:dbo.Orders", "t:dbo.Stock"],
                                        "edges": ["c:OrderAccess>c:StockAccess", "c:OrderAccess>t:dbo.Orders", "c:OrderManager>c:OrderAccess", "c:StockAccess>t:dbo.Stock"]})
        self.assertEqual(got["alone"], {"nodes": [], "edges": []})

    def test_a_selected_component_among_141_tables(self):
        links = [("OrderAccess", "dbo", f"T{i}") for i in range(3)] + [("StockAccess", "dbo", f"T{i}") for i in range(141)]
        got = run_view(shop(links), SHOW + """
const focus = Model.concerns(data, { sel: "c:OrderAccess" });
console.log(JSON.stringify([see([], focus), see(["dbo"], focus), see([], [])]));""")
        focused, opened, closed = got
        self.assertEqual([n[3] for n in focused["col"]], ["3 of 141 tables"] + ["exact"] * 3)
        self.assertEqual([e for e in focused["edges"] if e[1] == "s:dbo"], [["c:StockAccess", "s:dbo", "declared", 138]])
        self.assertEqual(len([e for e in focused["edges"] if e[0] == "c:OrderAccess"]), 3)
        self.assertEqual((len(opened["col"]), len(closed["col"])), (142, 1))

    def test_the_tables_of_a_selection_come_in_sight_with_its_box(self):
        got = run_view(CHAIN, """
const stage = { w: 1000, h: 600 }, box = { x: 300, y: 400, w: 200, h: 100 }, table = { x: 900, y: 50, w: 200, h: 50 }, far = { x: 900, y: 5000, w: 200, h: 50 };
console.log(JSON.stringify([Layout.around(box, [table], stage, 0.5), Layout.around(box, [table, far], stage, 0.5), Layout.around(box, [], stage, 0.5)]));""")
        self.assertEqual(got[0], {"x": 300, "y": 50, "w": 800, "h": 450})
        self.assertEqual(got[1], {"x": 300, "y": 400, "w": 800, "h": 100})  # too high for the stage: the box alone decides
        self.assertEqual(got[2], {"x": 300, "y": 400, "w": 200, "h": 100})

    def test_the_view_does_not_jump(self):
        got = run_view(CHAIN, """
const v = { x: 100, y: -200, k: 0.5 }, stage = { w: 1000, h: 600 }, box = { w: 200, h: 60 };
console.log(JSON.stringify([Layout.keep(v, stage, { x: 400, y: 900 }, { x: 400, y: 500 }, box), Layout.keep(v, stage, null, { x: 400, y: 900 }, box),
  Layout.keep(v, stage, null, { x: 400, y: 9000 }, box), Layout.keep(v, stage, null, { x: 3000, y: 100 }, box),
  Layout.keep(v, stage, null, { x: 400, y: 0 }, { w: 200, h: 5000 })]));""")
        self.assertEqual(got[0], {"x": 100, "y": 0, "k": 0.5})  # the box stays at the same place on the screen
        self.assertEqual(got[1], {"x": 100, "y": -200, "k": 0.5})  # it is in sight already
        self.assertEqual(got[2], {"x": 100, "y": 600 - 20 - 9060 * 0.5, "k": 0.5})  # moved only as far as necessary
        self.assertEqual(got[3], {"x": 1000 - 20 - 3200 * 0.5, "y": 20 - 100 * 0.5, "k": 0.5})
        self.assertEqual(got[4], {"x": 100, "y": -200, "k": 0.5})  # larger than the stage, and it fills the stage already


@unittest.skipUnless(shutil.which("node"), "node is not on PATH")
class SidebarTests(unittest.TestCase):
    def test_the_tables_are_listed_per_schema(self):
        got = run_view(shop(SMALL), """
const l = (q, h) => Layout.tableGroups(data, q, h).map((g) => [g.schema, g.label, g.hidden, g.tables.map((t) => [t.key, t.name])]);
console.log(JSON.stringify({ all: l("", []), found: l("LIN", []), schema: l("ref", []), off: l("", ["tables"]), offFound: l("lin", ["tables"]), html: Layout.tablesHtml(data, "", []), hits: Layout.tablesHtml(data, "lin", ["tables"]) }));""")
        self.assertEqual(got["all"], [["", "(no schema)", False, [["Loose", "Loose"]]], ["ref", "ref", False, [["ref.Country", "Country"]]],
                                      ["sales", "sales", False, [["sales.Lines", "Lines"], ["sales.Orders", "Orders"], ["sales.Stock", "Stock"]]]])
        self.assertEqual(got["found"], [["sales", "sales", False, [["sales.Lines", "Lines"]]]])
        self.assertEqual([g[0] for g in got["schema"]], ["ref"])
        self.assertEqual((got["off"], got["offFound"][0][2]), ([], True))
        self.assertIn('data-t="sales.Lines"', got["html"])
        self.assertNotIn("<details class=\"comp\" open", got["html"])
        self.assertIn("<details class=\"comp\" open", got["hits"])
        self.assertIn("Tables (hidden)", got["hits"])

    def test_names_from_the_code_are_escaped(self):
        html = run_view(shop([("OrderAccess", "<b>", "<i>\"")]), 'console.log(JSON.stringify(Layout.tablesHtml(data, "", [])));')
        self.assertNotIn("<b>", html)
        self.assertNotIn("<i>", html)

    def test_the_open_schemas_are_kept(self):
        got = run_view(shop(SMALL), """
console.log(JSON.stringify([null, ["sales"], ["gone", "sales", ""], "sales", [3]].map((kept) => Model.firstOpen(graph, kept))));""")
        self.assertEqual(got, [[], ["sales"], ["", "sales"], [], []])

    def test_tables_switched_off(self):
        got = run_view(CHAIN, """
const g = Model.grouped(Model.shown(graph, ["tables"]), { open: ["dbo"], focus: ["t:dbo.Orders"] });
console.log(JSON.stringify({ cols: g.cols.map((c) => c.group), edges: g.edges.length, stand: g.stand, legend: Layout.legend(data).find((e) => e.group === "tables").count, group: Model.groupOf(data, "s:dbo"),
  steps: [[], ["tables"]].map((h) => Layout.hiddenSteps(data, "OrderManager.M0", h).count), marks: Layout.marked(data, g, { sel: "c:OrderAccess" }).nodes }));""")
        self.assertEqual(got["cols"], ["role:Manager", "role:ResourceAccess"])
        self.assertEqual((got["edges"], got["stand"], got["legend"], got["group"], got["steps"]), (2, {}, 7, "tables", [0, 2]))
        self.assertIn("c:OrderManager", got["marks"])

    def test_a_hidden_role_keeps_the_schema_and_its_count(self):
        got = run_view(CHAIN, SHOW + """
const g = Model.grouped(Model.shown(graph, ["role:ResourceAccess"]), { open: [], focus: [] });
console.log(JSON.stringify([g.cols.find((c) => c.group === "tables").nodes.map((n) => n.sub), see([], []).col.map((n) => n[3]), g.edges.length]));""")
        self.assertEqual(got, [["6 tables", "1 table"], ["6 tables", "1 table"], 0])


class PageTests(unittest.TestCase):
    def test_the_page_opens_and_closes_all_schemas_and_can_be_read_aloud(self):
        page = _C.view_mod.render(_C.build())
        for name in ("schemas-open", "schemas-close"):
            self.assertIn(f'id="{name}" type="button"', page)
        self.assertNotIn('role="img"', page)  # then a screen reader would not reach the boxes


if __name__ == "__main__":
    unittest.main()
