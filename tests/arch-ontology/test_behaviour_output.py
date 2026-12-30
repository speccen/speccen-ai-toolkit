"""The size of the behaviour layer, and a new build of only its texts.

Run: python -I -m unittest discover -s tests/arch-ontology -p test_behaviour_output.py
"""

import contextlib
import html
import importlib.util
import io
import json
import pathlib
import re
import tempfile
import unittest
import unittest.mock
import urllib.parse

ARCH = pathlib.Path(__file__).resolve().parents[2] / "skills" / "arch"
VALUE = "Hidden-Value-4711"
NAME = "shop"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


COMMANDS = {"components": load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "components_output"),
            "domain": load(ARCH / "arch-ontology-components-domain" / "scripts" / "inspect_domain.py", "domain_output"),
            "behaviour": load(ARCH / "arch-ontology-components-behaviour" / "scripts" / "inspect_behaviour.py", "behaviour_output")}
MODEL = load(ARCH / "arch-ontology-components-behaviour" / "scripts" / "behaviour_model.py", "behaviour_model_output")
GATES = 60
SOURCE = {
    "Managers/OrderManager.cs": """namespace Shop;
public class OrderManager : IOrderManager
{
    private readonly IPriceEngine _prices;
    private readonly IOrderAccess _orders;
    public OrderManager(IPriceEngine prices, IOrderAccess orders) { _prices = prices; _orders = orders; }
    public async Task Place(Order order)
    {
        if (order.Total > 10) { await _orders.Flag(order.Id); }
        await _prices.Price(order.Id);
        await _orders.Save(order.Id);
        await _prices.Price(order.Id);
    }
    public async Task Change(Order order) { await _prices.Price(order.Id); }
    public async Task Many(Order order)
    {
""" + "".join(f"        if (order.Total > {n}) {{ await _orders.Step{n}(order.Id); }}\n" for n in range(100, 100 + GATES)) + "    }\n}\n",
    "Managers/IOrderManager.cs": "namespace Shop;\npublic interface IOrderManager { Task Place(Order order); Task Change(Order order); Task Many(Order order); }\n",
    "Engines/PriceEngine.cs": """namespace Shop;
public interface IPriceEngine { Task Price(long id); }
public class PriceEngine : IPriceEngine
{
    private readonly IOrderAccess _orders;
    public PriceEngine(IOrderAccess orders) { _orders = orders; }
    public async Task Price(long id) { await _orders.Lines(id); await _orders.Taxes(id); await _orders.Total(id); }
}
""",
    "Access/OrderAccess.cs": "namespace Shop;\npublic interface IOrderAccess { " + (names := " ".join(
        f"Task {n}(long id);" for n in ("Flag", "Save", "Lines", "Taxes", "Total", *(f"Step{n}" for n in range(100, 100 + GATES))))) + " }\npublic class OrderAccess : IOrderAccess\n{\n"
    + names.replace("Task", "    public Task").replace(";", " => Task.CompletedTask;\n") + "}\npublic class Order { public long Id { get; set; } public decimal Total { get; set; } }\n",
    "appsettings.json": json.dumps({"Mail": {"Key": VALUE}, "Space": "Shop.Reporting"}),
    "Reporting/Report.cs": "namespace Shop.Reporting;\npublic class Report { }\n",
}


class Shop:
    def __init__(self, test):
        tmp = tempfile.TemporaryDirectory()
        test.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.source = self.root / "src"
        for rel, text in SOURCE.items():
            path = self.source / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.onto = self.root / ".speccen" / "architecture" / "ontology"
        self.folder = self.onto / "behaviour" / NAME
        for layer in ("components", "domain", "behaviour"):
            self.build(layer)

    def build(self, layer="behaviour", *more, want=0):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = COMMANDS[layer].main([str(self.source), "--name", NAME, "--root", str(self.root), *more])
        assert code == want, f"{layer}: {code}\n{out.getvalue()}{err.getvalue()}"
        return out.getvalue() + err.getvalue()

    def files(self):
        return {p.relative_to(self.onto).as_posix(): p.read_bytes() for p in sorted(self.onto.rglob("*")) if p.is_file()}

    def write(self, name, value):
        (self.folder / name).write_text(json.dumps(value), encoding="utf-8")

    def doc(self):
        return json.loads((self.folder / "behaviour.json").read_text(encoding="utf-8"))


def anchors(text):
    return [html.unescape(x) for x in re.findall(r"""\bid=["']([^"']+)["']""", text)]


class SizeTests(unittest.TestCase):
    def setUp(self):
        self.shop = Shop(self)

    def test_the_file_has_each_list_of_steps_one_time_and_one_record_on_a_line(self):
        text, doc = (self.shop.folder / "behaviour.json").read_text(encoding="utf-8"), self.shop.doc()
        self.assertEqual(doc["format"], "speccen.ontology.behaviour/2")
        self.assertEqual([x["steps_id"] for x in doc["step_lists"]["OrderManager.Place"] if x.get("steps_id")], ["PriceEngine.Price", "PriceEngine.Price"])
        self.assertEqual(sum("PriceEngine.Price->OrderAccess.Taxes" in line and '"steps_id"' not in line for line in text.splitlines() if line.startswith('  "PriceEngine.Price"')), 1)
        lines = text.splitlines()
        for r in doc["rules"]:
            self.assertEqual(sum(line.startswith("  {") and f'"id":{json.dumps(r["id"], ensure_ascii=False)}' in line for line in lines), 1, r["id"])

    def test_reading_the_file_gives_all_facts_back(self):
        full = MODEL.unpack(self.shop.doc())
        place = next(o for o in full["operations"] if o["id"] == "OrderManager.Place")
        self.assertEqual([s["to"] for s in place["steps"]], ["OrderAccess.Flag", "PriceEngine.Price", "OrderAccess.Save", "PriceEngine.Price"])
        self.assertEqual([s["to"] for s in place["steps"][3]["steps"]], ["OrderAccess.Lines", "OrderAccess.Taxes", "OrderAccess.Total"])
        self.assertIn("only when `order.Total > 10` is true", place["explanation"])
        self.assertEqual(MODEL.render(full), (self.shop.folder / "behaviour.json").read_text(encoding="utf-8"))

    def test_a_page_and_the_view_show_shared_steps_one_time_with_a_link(self):
        page = (self.shop.folder / "operations" / "OrderManager.Place.md").read_text(encoding="utf-8")
        steps = page.split("## Steps")[1].split("\n## ")[0]
        self.assertEqual(steps.count("OrderAccess.Taxes`]"), 1)
        self.assertIn("[its steps are above](#s=PriceEngine.Price)", steps)
        self.assertIn("s=PriceEngine.Price", anchors(steps))
        self.assertNotIn("steps are above", (self.shop.folder / "operations" / "OrderManager.Change.md").read_text(encoding="utf-8"))
        view = (self.shop.folder / "view.html").read_text(encoding="utf-8")
        ids = anchors(view)
        self.assertEqual(len(ids), len(set(ids)))
        for link in re.findall(r"""href=["']#([^"']+)["']""", view):
            self.assertIn(urllib.parse.unquote(html.unescape(link)), ids)
        self.assertEqual(len(re.findall(r"""href=["']#s=PriceEngine.Price["']""", view)), 2)
        self.assertNotIn("<script", view)

    def test_a_very_long_operation_refers_to_the_table_of_the_rules(self):
        view = (self.shop.folder / "view.html").read_text(encoding="utf-8")
        self.assertEqual(view.count("OrderManager.Many</code> calls <code>OrderAccess.Step100</code>"), 1)
        self.assertEqual(view.count("OrderManager.Place</code> calls <code>OrderAccess.Flag</code>"), 2)
        page = (self.shop.folder / "operations" / "OrderManager.Many.md").read_text(encoding="utf-8")
        self.assertNotIn("calls `OrderAccess.Step100` only when", page)
        rule = next(r["id"] for r in self.shop.doc()["rules"] if "Step100" in r["id"])
        self.assertIn(f"| `{rule}` |", page)
        self.assertIn("(../summary.md)", page.split("## Rules triggering the behaviour")[1])
        self.assertEqual((self.shop.folder / "summary.md").read_text(encoding="utf-8").count("calls `OrderAccess.Step100` only when"), 1)
        self.assertIn("<b>60</b> <a href='#gate'>", view)


class TextsOnlyTests(unittest.TestCase):
    def setUp(self):
        self.shop = Shop(self)
        self.ids = [r["id"] for r in self.shop.doc()["rules"]]

    def same_as_a_full_run(self):
        read, original = [], pathlib.Path.read_text

        def seen(path, *args, **kwargs):
            read.append(path.suffix)
            return original(path, *args, **kwargs)
        with unittest.mock.patch.object(pathlib.Path, "read_text", seen):
            self.shop.build("behaviour", "--texts-only")
        self.assertNotIn(".cs", read)
        fast = self.shop.files()
        self.shop.build()
        full = self.shop.files()
        self.assertEqual([k for k in full if full[k] != fast.get(k)] + [k for k in fast if k not in full], [])
        return full

    def test_new_and_removed_sentences_give_the_same_files_as_a_full_run(self):
        self.shop.write("proposals.json", {"statements": {self.ids[0]: "A person checks each large order.", self.ids[1]: f"It uses {VALUE} here.", "gate:Gone->Rule#1": "An old one."}})
        self.shop.write("certified.json", {"certified": [self.ids[0], self.ids[2], "gate:Gone->Rule#2"]})
        full = self.same_as_a_full_run()
        page = full[f"behaviour/{NAME}/summary.md"].decode()
        self.assertIn("gate:Gone->Rule#1", page)
        self.assertIn("configuration_value_left_out", page)
        self.assertNotIn(VALUE.encode(), b"".join(v for k, v in full.items() if not k.endswith("proposals.json")))
        self.shop.write("proposals.json", {"statements": {self.ids[3]: "Another sentence."}})
        self.shop.write("certified.json", {"certified": []})
        full = self.same_as_a_full_run()
        self.assertNotIn(b"certified\"", full[f"behaviour/{NAME}/behaviour.json"].replace(b'"certified":[]', b""))
        self.assertNotIn(b"configuration_value_left_out", full[f"behaviour/{NAME}/behaviour.json"])

    def test_it_stops_and_changes_nothing_when_another_layer_changed(self):
        for change in ("components", "domain", "format", "other build", "nothing yet"):
            with self.subTest(change):
                path = {"components": self.shop.onto / "components" / NAME / "components.json", "domain": self.shop.onto / "domain" / NAME / "domain.json"}.get(
                    change, self.shop.folder / ("behaviour.json"))
                old = path.read_bytes()
                if change == "nothing yet":
                    path.unlink()
                else:
                    path.write_bytes(old.replace(b"behaviour/2", b"behaviour/1") if change == "format" else old.rstrip() + b"\n\n")
                before = self.shop.files()
                self.shop.build("behaviour", "--texts-only", want=2)
                self.assertEqual(self.shop.files(), before)
                path.write_bytes(old)

    def test_a_changed_data_store_stops_it_too(self):
        store = self.shop.onto / "data-stores" / "shopdb" / "schema.json"
        store.parent.mkdir(parents=True)
        schema = (pathlib.Path(__file__).resolve().parent / "fixtures" / "behaviour" / "schema.json").read_bytes()
        store.write_bytes(schema)
        self.shop.build("behaviour", "--data-store", "shopdb")
        self.shop.build("behaviour", "--data-store", "shopdb", "--texts-only")
        store.write_bytes(schema + b"\n\n")
        self.assertIn("shopdb", self.shop.build("behaviour", "--data-store", "shopdb", "--texts-only", want=2))


if __name__ == "__main__":
    unittest.main()
