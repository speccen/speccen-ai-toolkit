"""Offline tests for arch-ontology-components and the shared ontology index: standard library only.

Run: python -I -m unittest discover -s tests/arch-ontology
"""

import importlib.util
import json
import pathlib
import re
import shutil
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
ARCH = ROOT / "skills" / "arch"
SKILL = ARCH / "arch-ontology-components"
FIXTURE = pathlib.Path(__file__).resolve().parent / "fixtures" / "components"
IDESIGN = SKILL / "taxonomies" / "idesign.json"
SECRET = "Sup3r-Secret-Value"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


index = load(ARCH / "ontology_index.py", "ontology_index")
scan_mod = load(SKILL / "scripts" / "scan_csharp.py", "scan_csharp")
model_mod = load(SKILL / "scripts" / "component_model.py", "component_model")
inspect_components = load(SKILL / "scripts" / "inspect_components.py", "inspect_components")
view_mod = load(SKILL / "scripts" / "render_view.py", "components_render_view")
datastore = load(ARCH / "arch-ontology-data-store" / "scripts" / "inspect_datastore.py", "inspect_datastore_for_code")


def schema():
    return json.loads((FIXTURE / "schema.json").read_text(encoding="utf-8"))


def build(certified=None, taxonomy=IDESIGN):
    facts = scan_mod.scan(FIXTURE / "src")
    return model_mod.build(facts, model_mod.load_taxonomy(taxonomy), "fixture", schema=schema(), certified=certified)


def component(model, name):
    return next(c for c in model["components"] if c["name"] == name)


class IndexTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.onto = self.root / ".speccen" / "architecture" / "ontology"

    def tearDown(self):
        self.tmp.cleanup()

    def test_index_lists_both_layers_and_keeps_them(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-1
        datastore.write_outputs(self.root, json.loads((ROOT / "tests" / "arch-ontology" / "fixtures" / "schema.json").read_text()), {})
        inspect_components.write_outputs(self.root, build(), set())
        text = (self.onto / "index.md").read_text(encoding="utf-8")
        self.assertIn("## Data stores", text)
        self.assertIn("## Components", text)
        self.assertIn("components/fixture/summary.md", text)
        for word in ("declared", "inferred", "certified"):
            self.assertIn(word, text)
        datastore.write_outputs(self.root, json.loads((ROOT / "tests" / "arch-ontology" / "fixtures" / "schema.json").read_text()), {})
        self.assertIn("components/fixture/summary.md", (self.onto / "index.md").read_text(encoding="utf-8"))

    def test_store_line_counts_layers(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-2
        for name in ("one",):
            (self.onto / "data-stores" / name).mkdir(parents=True)
            (self.onto / "data-stores" / name / "schema.json").write_text("{}")
        (self.onto / "components" / "app").mkdir(parents=True)
        (self.onto / "components" / "app" / "components.json").write_text("{}")
        self.assertEqual(index.store_line(self.onto),
                         "- [System ontology](./architecture/ontology/index.md) — 1 data store, 1 codebase")
        shutil.rmtree(self.onto / "components")
        (self.onto / "data-stores" / "two").mkdir()
        (self.onto / "data-stores" / "two" / "schema.json").write_text("{}")
        self.assertEqual(index.store_line(self.onto),
                         "- [System ontology](./architecture/ontology/index.md) — 2 data stores")


class TaxonomyTests(unittest.TestCase):
    def test_taxonomy_loading(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-3
        tax = model_mod.load_taxonomy(IDESIGN)
        self.assertEqual([r["name"] for r in tax["roles"]], ["ClientApi", "Client", "Manager", "Engine", "ResourceAccess", "Utility", "Generic"])
        with tempfile.TemporaryDirectory() as tmp:
            bad = pathlib.Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"name": "bad", "roles": [
                {"name": "A", "recognise": {"suffixes": ["A"]}, "owns_operations": True, "accesses_data": False,
                 "accesses_external": False, "may_call": ["Nope"]}]}))
            with self.assertRaises(ValueError):
                model_mod.load_taxonomy(bad)
            custom = pathlib.Path(tmp) / "layers.json"
            custom.write_text(json.dumps({"name": "layers", "roles": [
                {"name": "Service", "recognise": {"suffixes": ["Manager", "Engine"]}, "owns_operations": True,
                 "accesses_data": False, "accesses_external": False, "may_call": ["Data"]},
                {"name": "Data", "recognise": {"suffixes": ["Access"], "base_types": ["DbContext"]}, "owns_operations": False,
                 "accesses_data": True, "accesses_external": True, "may_call": []}]}))
            model = build(taxonomy=custom)
        self.assertEqual(component(model, "BookingManager")["role"], "Service")
        self.assertEqual(component(model, "VenueAccess")["role"], "Data")

    def test_classification_of_the_fixture(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-4
        model = build()
        self.assertEqual(component(model, "BookingManager")["role"], "Manager")
        self.assertEqual(component(model, "PricingEngine")["role"], "Engine")
        self.assertEqual(component(model, "VenueAccess")["role"], "ResourceAccess")
        self.assertEqual(component(model, "AppDbContext")["role"], "ResourceAccess")
        self.assertEqual(component(model, "AppDbContext")["role_provenance"], "declared")
        self.assertEqual(component(model, "Odd")["role"], "unclassified")


class ScannerTests(unittest.TestCase):
    def test_types_members_and_registrations(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-5
        facts = scan_mod.scan(FIXTURE / "src")
        manager = facts["types"]["Fixture.Managers.BookingManager"]
        self.assertEqual(manager["namespace"], "Fixture.Managers")
        self.assertEqual(manager["file"], "Managers/BookingManager.cs")
        self.assertEqual(manager["line"], 13)
        self.assertEqual({d["type"] for d in manager["dependencies"]}, {"IPricingEngine", "IVenueAccess", "IAuditEngine", "IPaymentAccess"})
        regs = {(r["service"], r["implementation"]) for r in facts["registrations"]}
        self.assertIn(("IPricingEngine", "PricingEngine"), regs)
        self.assertNotIn(("IAuditEngine", "AuditEngine"), regs)

    def test_ef_core_mappings(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-6
        facts = scan_mod.scan(FIXTURE / "src")
        found = {(m["entity"], m["source"], m["schema"], m["table"]) for m in facts["ef"]["mappings"]}
        self.assertIn(("Venue", "snapshot", "venues", "venue"), found)
        self.assertIn(("Venue", "configuration", "venues", "venue"), found)
        self.assertIn(("Room", "attribute", "venues", "room"), found)
        self.assertIn(("Booking", "fluent", "sales", "Booking"), found)
        snap = next(m for m in facts["ef"]["mappings"] if m["source"] == "snapshot")
        self.assertEqual((snap["file"], snap["line"]), ("Migrations/AppDbContextModelSnapshot.cs", 14))
        self.assertEqual({d["property"] for d in facts["ef"]["dbsets"]}, {"Venues", "Rooms", "Bookings", "Tickets"})

    def test_text_handling(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-15
        facts = scan_mod.scan(FIXTURE / "src")
        names = {t["name"] for t in facts["types"].values()}
        self.assertNotIn("Fake", names)
        self.assertNotIn("Ghost", names)
        self.assertEqual(facts["types"]["Fixture.Engines.PricingEngine"]["namespace"], "Fixture.Engines")
        self.assertEqual(facts["types"]["Fixture.Managers.BookingManager"]["namespace"], "Fixture.Managers")
        engine = facts["types"]["Fixture.Engines.PricingEngine"]
        self.assertEqual({m["name"] for m in engine["methods"] if m["public"]}, {"Price", "Surcharge"})
        self.assertEqual(sum(1 for t in facts["types"].values() if t["name"] == "PricingEngine"), 1)


class ModelTests(unittest.TestCase):
    def test_operations(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-7
        model = build()
        self.assertEqual([o["name"] for o in component(model, "BookingManager")["operations"]], ["Book", "Cancel"])
        self.assertEqual(component(model, "PricingEngine")["operations"], [])

    def test_call_chains(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-8
        model = build()
        calls = {(c["from"], c["to"]): c for c in model["calls"]}
        price = calls[("BookingManager.Book", "PricingEngine.Price")]
        self.assertEqual(price["provenance"], "declared")
        self.assertIn(("PricingEngine.Price", "VenueAccess.Get"), calls)
        audit = calls[("BookingManager.Book", "AuditEngine.Record")]
        self.assertEqual(audit["provenance"], "inferred")
        upward = calls[("AuditEngine.Record", "BookingManager.Book")]
        self.assertFalse(upward["allowed"])
        self.assertTrue(calls[("BookingManager.Book", "VenueAccess.Get")]["allowed"])
        chain = model["chains"]["BookingManager.Book"]
        self.assertIn("VenueAccess.Get", chain["reaches"])
        self.assertIn("PaymentAccess.Charge", chain["reaches"])
        self.assertTrue(chain["cycle"])

    def test_data_links(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-9
        links = {l["entity"]: l for l in build()["data_links"]}
        self.assertEqual((links["Venue"]["schema"], links["Venue"]["table"]), ("venues", "venue"))
        self.assertEqual(links["Venue"]["mapping_provenance"], "declared")
        self.assertEqual(links["Venue"]["match"], "exact")
        self.assertEqual(links["Venue"]["provenance"], "declared")
        self.assertEqual(links["Booking"]["match"], "case-only")
        self.assertEqual(links["Booking"]["provenance"], "inferred")
        self.assertEqual((links["Ticket"]["schema"], links["Ticket"]["table"]), ("app", "Tickets"))
        self.assertEqual(links["Ticket"]["mapping_provenance"], "inferred")
        self.assertEqual(links["Ticket"]["match"], "unmatched")
        self.assertEqual({l["component"] for l in links.values()}, {"VenueAccess"})

    def test_api_links(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-10
        model = build()
        api = next(a for a in model["api_links"] if a["component"] == "PaymentAccess")
        self.assertEqual((api["api"], api["host"], api["provenance"]), ("PaymentClient", "pay.example.com", "declared"))
        text = json.dumps(model)
        self.assertNotIn("pay-sandbox.example.net", text)
        self.assertNotIn("pk_test_9f8e7d6c5b4a", text)


class OutputTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.folder = self.root / ".speccen" / "architecture" / "ontology" / "components" / "fixture"

    def tearDown(self):
        self.tmp.cleanup()

    def test_configuration_values_never_recorded(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-11
        facts = scan_mod.scan(FIXTURE / "src")
        self.assertIn("ConnectionStrings:Main", facts["config"]["keys"])
        self.assertIn(SECRET, " ".join(facts["config"]["values"]))
        model = model_mod.build(facts, model_mod.load_taxonomy(IDESIGN), "fixture", schema=schema())
        self.assertIn("PaymentApi:BaseUrl", model["config_keys"])
        self.assertNotIn(SECRET, json.dumps(model))
        model["components"][0]["note"] = f"planted {SECRET}"
        with self.assertRaises(inspect_components.Fail) as ctx:
            inspect_components.write_outputs(self.root, model, set(facts["config"]["values"]))
        self.assertEqual(ctx.exception.code, 4)
        self.assertFalse(self.folder.exists())

    def test_certification_layout_and_determinism(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-12
        first = build()
        call_id = next(c["id"] for c in first["calls"] if c["from"] == "BookingManager.Book" and c["to"] == "PricingEngine.Price")
        self.folder.mkdir(parents=True)
        certified = {"certified": [call_id, "call:Gone.Away->Nowhere.Else"]}
        (self.folder / "certified.json").write_text(json.dumps(certified, indent=2))
        before = (self.folder / "certified.json").read_bytes()
        model = build(certified=certified)
        call = next(c for c in model["calls"] if c["id"] == call_id)
        self.assertEqual(call["provenance"], "certified")
        self.assertEqual(model["stale_certifications"], ["call:Gone.Away->Nowhere.Else"])
        inspect_components.write_outputs(self.root, model, set())
        outputs = {p.relative_to(self.folder).as_posix(): p.read_bytes() for p in self.folder.rglob("*") if p.is_file()}
        for name in ("components.json", "summary.md", "view.html", "components/BookingManager.md", "components/VenueAccess.md"):
            self.assertIn(name, outputs)
        inspect_components.write_outputs(self.root, build(certified=certified), set())
        again = {p.relative_to(self.folder).as_posix(): p.read_bytes() for p in self.folder.rglob("*") if p.is_file()}
        self.assertEqual(outputs, again)
        self.assertEqual((self.folder / "certified.json").read_bytes(), before)

    def test_view(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-13
        model = build()
        page = view_mod.render(model)
        self.assertIsNone(re.search(r"(src|href)\s*=\s*[\"']https?://", page))
        data = re.search(r'<script type="application/json" id="components-data">(.*?)</script>', page, re.S)
        self.assertIsNotNone(data)
        self.assertNotIn("</", data.group(1))
        parsed = json.loads(data.group(1))
        self.assertEqual(parsed["roles"][:7], ["ClientApi", "Client", "Manager", "Engine", "ResourceAccess", "Utility", "Generic"])
        for js in (SKILL / "viewer").glob("*.js"):
            self.assertNotIn("</script", js.read_text(encoding="utf-8").lower(), js.name)


class DocumentTests(unittest.TestCase):
    def test_documents_and_sample(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-14
        paths = (
            SKILL / "SKILL.md",
            ROOT / "skills" / "sdd" / "sdd-governing-workflow" / "references" / "system-ontology.md",
            ROOT / "skills" / "sdd" / "sdd-governing-workflow" / "references" / "durable-store.md",
            ROOT / "README.md")
        for path in paths:
            self.assertTrue(path.is_file(), f"{path.name} is missing")
            text = path.read_text(encoding="utf-8")
            self.assertTrue("arch-ontology-components" in text or "components layer" in text.lower(), path.name)
        sample = load(ROOT / "examples" / "components-ontology" / "make_sample.py", "components_make_sample")
        committed = ROOT / "examples" / "components-ontology" / "ontology"
        with tempfile.TemporaryDirectory() as tmp:
            sample.build(tmp)
            fresh = {p.relative_to(tmp).as_posix(): p.read_bytes() for p in pathlib.Path(tmp).rglob("*") if p.is_file()}
        have = {p.relative_to(committed).as_posix(): p.read_bytes() for p in committed.rglob("*") if p.is_file()}
        self.assertEqual(sorted(fresh), sorted(have), "rerun examples/components-ontology/make_sample.py")
        for rel in fresh:
            self.assertEqual(fresh[rel], have[rel], f"{rel} is out of date: rerun examples/components-ontology/make_sample.py")


def model(m, name):
    return next(x for x in m["models"] if x["name"] == name)


def prop(mod, name):
    return next(p for p in mod["properties"] if p["name"] == name)


class ModelLayerTests(unittest.TestCase):
    def test_scanner_reads_model_detail(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-16
        facts = scan_mod.scan(FIXTURE / "src")
        dto = facts["types"]["Fixture.Contracts.BookingDto"]
        self.assertEqual(dto["summary"], "A booking as returned to clients.")
        props = {p["name"]: p for p in dto["properties"]}
        ref = props["Reference"]
        self.assertEqual(ref["type"], "string")
        self.assertTrue(ref["required"])
        self.assertEqual([(a["name"], a["arguments"]) for a in ref["attributes"]],
                         [("Required", None), ("MaxLength", "20"), ("JsonPropertyName", '"ref"')])
        self.assertEqual(props["Id"]["accessors"], ["get", "init"])
        self.assertTrue(props["Comment"]["nullable"])
        self.assertEqual(props["Status"]["default"], "BookingStatus.Open")
        self.assertTrue(props["LineCount"]["computed"])
        request = {p["name"]: p for p in facts["types"]["Fixture.Contracts.BookingRequest"]["properties"]}
        self.assertEqual(list(request), ["EventId", "Quantity", "Note"])
        self.assertEqual([(a["name"], a["arguments"]) for a in request["Quantity"]["attributes"]], [("Range", "1, 10")])
        self.assertEqual(request["Note"]["default"], "null")
        status = facts["types"]["Fixture.Contracts.BookingStatus"]
        self.assertEqual(status["kind"], "enum")
        self.assertEqual([(m["name"], m["value"]) for m in status["members"]], [("Open", None), ("Confirmed", "2"), ("Cancelled", "9")])
        self.assertIn({"source": "Venue", "target": "VenueDto", "reverse": True, "file": "Mapping/VenueProfile.cs", "line": 9},
                      facts["object_maps"])

    def test_model_selection(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-17
        m = build()
        names = {x["name"] for x in m["models"]}
        for n in ("BookingRequest", "BookingDto", "BookingLineDto", "BookingStatus", "VenueDto", "Venue", "Room", "Booking", "Ticket"):
            self.assertIn(n, names)
        for n in ("PriceCache", "BookingManager", "IBookingManager", "AppDbContext", "VenueConfiguration", "VenueProfile", "Odd"):
            self.assertNotIn(n, names)
        self.assertNotIn("VenueProfile", {c["name"] for c in m["components"]})
        self.assertEqual(model(m, "BookingDto")["contains"], ["BookingLineDto", "BookingStatus"])

    def test_model_roles(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-18
        m = build()
        self.assertEqual((model(m, "Venue")["role"], model(m, "Venue")["role_provenance"]), ("Entity", "declared"))
        self.assertEqual((model(m, "BookingRequest")["role"], model(m, "BookingRequest")["role_provenance"]), ("Request", "inferred"))
        self.assertEqual(model(m, "BookingDto")["role"], "Contract")
        self.assertEqual(model(m, "BookingStatus")["role"], "Enumeration")
        tax = json.loads(IDESIGN.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            custom = pathlib.Path(tmp) / "t.json"
            tax["model_roles"] = [{"name": "Message", "recognise": {"suffixes": ["Dto", "Request"]}}]
            custom.write_text(json.dumps(tax))
            m2 = build(taxonomy=custom)
            self.assertEqual(model(m2, "BookingDto")["role"], "Message")
            self.assertEqual(model(m2, "Venue")["role"], "unclassified")
            tax["model_roles"] = [{"name": "X", "recognise": {"colour": ["red"]}}]
            custom.write_text(json.dumps(tax))
            with self.assertRaises(ValueError):
                model_mod.load_taxonomy(custom)

    def test_exchanges(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-19
        m = build()
        book = next(o for o in component(m, "BookingManager")["operations"] if o["name"] == "Book")
        self.assertEqual((book["takes"], book["returns"]), (["BookingRequest"], ["BookingDto"]))
        calls = {(c["from"], c["to"]): c for c in m["calls"]}
        price = calls[("BookingManager.Book", "PricingEngine.Price")]
        self.assertEqual((price["takes"], price["returns"]), ([], []))
        self.assertEqual(calls[("BookingManager.Book", "VenueAccess.Get")]["returns"], ["VenueDto"])
        self.assertIn({"method": "BookingManager.Book", "direction": "returns"}, model(m, "BookingDto")["exchanged"])
        self.assertIn({"method": "VenueAccess.Get", "direction": "returns"}, model(m, "VenueDto")["exchanged"])

    def test_model_entity_and_column_links(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-20
        m = build()
        links = {(l["model"], l["entity"]): l for l in m["model_links"]}
        self.assertEqual(links[("VenueDto", "Venue")]["provenance"], "declared")
        self.assertEqual(links[("BookingDto", "Booking")]["provenance"], "inferred")
        self.assertIn("1 of 1", links[("BookingDto", "Booking")]["reason"])
        self.assertNotIn(("BookingLineDto", "Booking"), links)
        venue = model(m, "Venue")
        self.assertEqual((prop(venue, "Capacity")["column"], prop(venue, "Capacity")["column_provenance"]), ("capacity_total", "declared"))
        self.assertEqual((prop(venue, "Name")["column"], prop(venue, "Name")["column_provenance"]), ("name", "inferred"))
        self.assertIsNone(prop(venue, "Rooms").get("column"))
        self.assertEqual((venue["schema"], venue["table"]), ("venues", "venue"))

    def test_model_pages_view_and_leak(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-21
        m = build()
        pages = model_mod.pages(m)
        self.assertIn("models/BookingDto.md", pages)
        text = pages["models/BookingDto.md"]
        self.assertIn("Reference", text)
        self.assertIn("[Required]", text)
        self.assertIn("[MaxLength(20)]", text)
        data = re.search(r'<script type="application/json" id="components-data">(.*?)</script>', view_mod.render(m), re.S)
        self.assertIn("BookingDto", [x["name"] for x in json.loads(data.group(1))["models"]])
        prop(model(m, "BookingDto"), "Comment")["default"] = '"' + SECRET + '"'
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(inspect_components.Fail) as ctx:
                inspect_components.write_outputs(tmp, m, {SECRET})
            self.assertEqual(ctx.exception.code, 4)
            self.assertFalse((pathlib.Path(tmp) / ".speccen").exists())

    def test_models_that_share_a_short_name(self):
        # 2026-12-13.code_layer_of_the_system_ontology/T-22
        m = build()
        names = {x["name"] for x in m["models"]}
        self.assertIn("Fixture.Contracts.ReceiptDto", names)
        self.assertIn("Fixture.Contracts.V2.ReceiptDto", names)
        self.assertNotIn("ReceiptDto", names)
        self.assertIn("BookingDto", names)
        v2 = model(m, "Fixture.Contracts.V2.ReceiptDto")
        self.assertEqual([p["name"] for p in v2["properties"]], ["Reference", "Version"])
        self.assertEqual(v2["exchanged"], [{"method": "PaymentAccess.ReceiptV2", "direction": "returns"}])
        self.assertEqual(model(m, "Fixture.Contracts.ReceiptDto")["exchanged"], [{"method": "PaymentAccess.Receipt", "direction": "returns"}])
        pages = model_mod.pages(m)
        self.assertIn("models/Fixture.Contracts.V2.ReceiptDto.md", pages)
        self.assertIn("models/Fixture.Contracts.ReceiptDto.md", pages)



BUNDLE = "2026-12-13.service_contract_and_navigation_for_the_component_ontology_view"
SAMPLE = ROOT / "examples" / "components-ontology"
SAMPLE_JSON = SAMPLE / "ontology" / "components" / "harbour_events" / "components.json"
VIEW_MODULES = ("core.js", "model.js", "layout.js", "draw.js", "minimap.js", "app.js")


def contract(m, comp):
    return component(m, comp).get("contract") or []


def contract_method(m, comp, name):
    return next((x for x in contract(m, comp) if x.get("name") == name), None)


def run_view(data, body):
    """Run the viewer's pure modules in node with `data` (the model) and return the JSON `body` prints."""
    script = "\n".join((SKILL / "viewer" / js).read_text(encoding="utf-8") for js in ("core.js", "model.js", "layout.js"))
    script += "\nconst data = " + json.dumps(data) + ";\nconst graph = Model.build(data);\n" + body + "\n"
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "run.js"
        path.write_text(script, encoding="utf-8")
        done = __import__("subprocess").run(["node", str(path)], capture_output=True, text=True, encoding="utf-8", timeout=60)
    if done.returncode:
        raise AssertionError("node failed: " + done.stderr.strip()[-2000:])
    return json.loads(done.stdout)


def table_cell(text, first_cell, column):
    """The cell under `column` in the markdown table row whose first cell holds `first_cell`."""
    header = None
    for line in text.splitlines():
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = cells
            continue
        if first_cell in cells[0] and column in header:
            return cells[header.index(column)]
    return None


class ContractTests(unittest.TestCase):
    def test_interface_members_are_scanned(self):
        # 2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/T-1
        types = scan_mod.scan(FIXTURE / "src")["types"]
        manager = types["Fixture.Managers.IBookingManager"]["methods"]
        self.assertEqual([m["name"] for m in manager], ["Book", "Cancel"])
        cancel = next(m for m in manager if m["name"] == "Cancel")
        self.assertEqual([{"type": p.get("type"), "name": p.get("name")} for p in cancel["params"]], [{"type": "int", "name": "bookingId"}])
        self.assertEqual(cancel["returns"], "Task")
        showcase = [m["name"] for m in types["Fixture.Engines.IShowcaseEngine"]["methods"]]
        self.assertEqual(len(showcase), 6)
        self.assertEqual(showcase.count("Run"), 2)
        self.assertEqual(types["Fixture.Engines.IMarkerEngine"]["methods"], [])

    def test_parameters_are_parsed_in_full(self):
        # 2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/T-2
        got = scan_mod.params("params string[] tags, out Fixture.Contracts.BookingDto found, ref int start, int step = 1, "
                              "string? note = null, (int Low, int High) range, [FromBody] Req r")
        by = {p.get("name"): p for p in got}
        self.assertEqual(list(by), ["tags", "found", "start", "step", "note", "range", "r"])
        self.assertEqual((by["tags"].get("type"), by["tags"].get("modifier")), ("string[]", "params"))
        self.assertEqual((by["found"].get("type"), by["found"].get("modifier")), ("Fixture.Contracts.BookingDto", "out"))
        self.assertEqual((by["start"].get("type"), by["start"].get("modifier")), ("int", "ref"))
        self.assertEqual((by["step"].get("type"), by["step"].get("default")), ("int", "1"))
        self.assertEqual((by["note"].get("nullable"), by["note"].get("default")), (True, "null"))
        self.assertEqual(by["range"].get("type"), "(int Low, int High)")
        self.assertEqual(by["r"].get("type"), "Req")

    def test_contract_rule(self):
        # 2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/T-3
        m = build()
        booking = contract(m, "BookingManager")
        self.assertEqual([(x.get("name"), x.get("interface"), x.get("provenance")) for x in booking],
                         [("Book", "IBookingManager", "declared"), ("Cancel", "IBookingManager", "declared")])
        self.assertEqual([x.get("name") for x in contract(m, "PricingEngine")], ["Price"])
        showcase = contract(m, "ShowcaseEngine")
        self.assertEqual(sorted(x.get("name") for x in showcase), ["Count", "First", "Range", "Run", "Run", "Tag", "TryFind"])
        self.assertEqual({x.get("provenance") for x in showcase}, {"declared"})
        self.assertEqual({x.get("interface") for x in showcase}, {"IShowcaseEngine", "IShowcaseBase"})
        self.assertEqual(next(x for x in showcase if x.get("name") == "Count").get("interface"), "IShowcaseBase")
        self.assertNotIn("Dispose", [x.get("name") for x in showcase])
        self.assertNotIn("Helper", [x.get("name") for x in showcase])
        loose = contract(m, "LooseEngine")
        self.assertEqual([(x.get("name"), x.get("interface"), x.get("provenance"), x.get("reason")) for x in loose],
                         [("Round", None, "inferred", "no codebase interface: public methods")])
        self.assertIn("contract", component(m, "MarkerEngine"))
        self.assertEqual(component(m, "MarkerEngine")["contract"], [])

    def test_signature_record(self):
        # 2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/T-4
        m = build()
        cancel = (contract_method(m, "BookingManager", "Cancel") or {}).get("signature") or {}
        self.assertEqual(cancel.get("text"), "Task Cancel(int bookingId)")
        self.assertEqual({k: (cancel.get("returns") or {}).get(k) for k in ("type", "unwrapped", "async")},
                         {"type": "Task", "unwrapped": None, "async": True})
        book = ((contract_method(m, "BookingManager", "Book") or {}).get("signature") or {}).get("returns") or {}
        self.assertEqual(book.get("unwrapped"), "Fixture.Contracts.BookingDto")
        self.assertEqual(book.get("models"), ["BookingDto"])
        find = (contract_method(m, "ShowcaseEngine", "TryFind") or {}).get("signature") or {}
        found = next((p for p in find.get("parameters") or [] if p.get("name") == "found"), {})
        self.assertEqual((found.get("modifier"), found.get("models")), ("out", ["BookingDto"]))
        first = (contract_method(m, "ShowcaseEngine", "First") or {}).get("signature") or {}
        self.assertEqual(first.get("generics"), ["T"])
        rng = (contract_method(m, "ShowcaseEngine", "Range") or {}).get("signature") or {}
        step = next((p for p in rng.get("parameters") or [] if p.get("name") == "step"), {})
        self.assertEqual(step.get("default"), "1")

    def test_operations_and_calls_carry_the_signature(self):
        # 2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/T-5
        m = build()
        cancel = next(o for o in component(m, "BookingManager")["operations"] if o["name"] == "Cancel")
        self.assertEqual((cancel.get("signature") or {}).get("text"), "Task Cancel(int bookingId)")
        self.assertEqual(cancel.get("contract"), "IBookingManager.Cancel")
        self.assertEqual((cancel["takes"], cancel["returns"]), ([], []))
        call = next(c for c in m["calls"] if c["from"] == "BookingManager.Book" and c["to"] == "PricingEngine.Price")
        self.assertEqual((call.get("signature") or {}).get("text"), "decimal Price(int eventId)")

    def test_format_change_is_additive(self):
        # 2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/T-6
        m = build()
        self.assertEqual(m["format"], "speccen.ontology.components/1")
        total = sum(len(c.get("contract") or []) for c in m["components"])
        self.assertGreater(total, 0, "the fixture's components have contract methods")
        self.assertEqual(m["counts"].get("contract_methods"), total)
        comp_keys = {"name", "full_name", "kind", "role", "role_provenance", "role_reason", "file", "line", "dependencies", "operations"}
        op_keys = {"name", "file", "line", "takes", "returns"}
        call_keys = {"id", "from", "to", "from_component", "to_component", "provenance", "reason", "allowed", "takes", "returns"}
        for c in m["components"]:
            self.assertLessEqual(comp_keys, set(c), c["name"])
            for o in c["operations"]:
                self.assertLessEqual(op_keys, set(o), f"{c['name']}.{o['name']}")
        for c in m["calls"]:
            self.assertLessEqual(call_keys, set(c), c["id"])
        ops = {o["name"]: o for o in component(m, "BookingManager")["operations"]}
        self.assertEqual(list(ops), ["Book", "Cancel"])
        self.assertEqual((ops["Book"]["takes"], ops["Book"]["returns"]), (["BookingRequest"], ["BookingDto"]))
        ids = {c["id"] for c in m["calls"]}
        for cid in ("call:BookingManager.Book->PricingEngine.Price", "call:PricingEngine.Price->VenueAccess.Get",
                    "call:BookingManager.Book->AuditEngine.Record", "call:AuditEngine.Record->BookingManager.Book"):
            self.assertIn(cid, ids)

    def test_pages_show_the_contract(self):
        # 2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/T-7
        pages = model_mod.pages(build())
        booking = pages["components/BookingManager.md"]
        self.assertIn("## Service contract", booking)
        self.assertIn("`Task Cancel(int bookingId)`", booking)
        self.assertIn("- Signature:", booking)
        loose = pages["components/LooseEngine.md"]
        self.assertIn("## Service contract", loose)
        self.assertIn("inferred", loose.split("## Service contract", 1)[-1].split("\n## ", 1)[0])
        marker = pages["components/MarkerEngine.md"]
        self.assertIn("## Service contract", marker)
        self.assertIn("None.", marker.split("## Service contract", 1)[-1].split("\n## ", 1)[0])
        self.assertEqual(table_cell(pages["summary.md"], "`BookingManager`", "Contract"), "2")

    def test_view_page(self):
        # 2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/T-8
        m = build()
        page = view_mod.render(m)
        self.assertEqual(tuple(view_mod.MODULES), VIEW_MODULES)
        for js in VIEW_MODULES:
            self.assertIn((SKILL / "viewer" / js).read_text(encoding="utf-8").strip(), page, js)
        for level, label in (("names", "Names"), ("contract", "Contract"), ("signatures", "Signatures")):
            self.assertRegex(page, r'data-level="' + level + r'"[^>]*>\s*' + label + r"\s*<")
        for ident in ("minimap", "pct", "side-toggle"):
            self.assertRegex(page, r'id="' + ident + '"')
        self.assertIsNone(re.search(r"(src|href)\s*=\s*[\"']https?://", page))
        data = re.search(r'<script type="application/json" id="components-data">(.*?)</script>', page, re.S)
        self.assertIsNotNone(data)
        self.assertNotIn("</", data.group(1))
        parsed = json.loads(data.group(1))
        for c in parsed["components"]:
            self.assertIn("contract", c, c["name"])
        booking = next(c for c in parsed["components"] if c["name"] == "BookingManager")
        self.assertIn("Task Cancel(int bookingId)", [(x.get("signature") or {}).get("text") for x in booking["contract"]])

    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_layout_sizes_per_level(self):
        # 2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/T-9
        got = run_view(build(), """
const out = { W: Layout.W, H: Layout.H, ROW: Layout.ROW, MAX: Layout.MAX, ids: [], levels: {} };
for (const col of graph.cols) for (const n of col.nodes) out.ids.push([n.id, n.kind]);
for (const level of ["names", "contract", "signatures"]) out.levels[level] = Layout.sizes(graph, level);
out.cut = Layout.cut("x".repeat(400), Layout.MAX);
console.log(JSON.stringify(out));""")
        names, contract_, sigs = got["levels"]["names"], got["levels"]["contract"], got["levels"]["signatures"]
        comps = [i for i, k in got["ids"] if k == "component"]
        tables = [i for i, k in got["ids"] if k in ("table", "api")]
        self.assertTrue(comps and tables)
        for i in comps:
            self.assertEqual((names.get(i, {}).get("w"), names.get(i, {}).get("h")), (210, 46), i)
        bm = "c:BookingManager"
        self.assertEqual(contract_.get(bm, {}).get("h"), names.get(bm, {}).get("h", 0) + 2 * got["ROW"])
        width = sigs.get("c:ShowcaseEngine", {}).get("w", 0)
        self.assertGreater(width, 210)
        self.assertLessEqual(width, 460)
        self.assertTrue(got["cut"].endswith("…"), got["cut"][-10:])
        self.assertLess(len(got["cut"]), 400)
        for i in tables:
            self.assertIn(i, names)
            self.assertEqual({k: names[i][k] for k in ("w", "h")}, {k: contract_.get(i, {}).get(k) for k in ("w", "h")}, i)
            self.assertEqual({k: names[i][k] for k in ("w", "h")}, {k: sigs.get(i, {}).get(k) for k in ("w", "h")}, i)

    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_trace_marks_and_minimap_bounds(self):
        # 2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/T-10
        got = run_view(build(), """
const boxes = Layout.sizes(graph, "signatures");
const ids = [];
for (const col of graph.cols) for (const n of col.nodes) ids.push(n.id);
console.log(JSON.stringify({ ids, boxes, placed: Layout.place(graph, boxes), marks: Layout.marks(data, "BookingManager.Book") }));""")
        methods = got["marks"].get("methods", [])
        self.assertIn("PricingEngine.Price", methods)
        self.assertIn("VenueAccess.Get", methods)
        pos, b = got["placed"]["pos"], got["placed"]["bounds"]
        self.assertEqual(sorted(pos), sorted(got["ids"]))
        for i in got["ids"]:
            p, box = pos[i], got["boxes"][i]
            self.assertGreaterEqual(p["x"], b["x"], i)
            self.assertGreaterEqual(p["y"], b["y"], i)
            self.assertLessEqual(p["x"] + box["w"], b["x"] + b["w"], i)
            self.assertLessEqual(p["y"] + box["h"], b["y"] + b["h"], i)

    def test_documents_and_sample(self):
        # 2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/T-11
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("service contract", skill.lower())
        self.assertIn("Signatures", skill)
        self.assertIn("minimap", skill.lower())
        sample = json.loads(SAMPLE_JSON.read_text(encoding="utf-8"))
        self.assertEqual(((contract_method(sample, "BookingManager", "Cancel") or {}).get("signature") or {}).get("text"),
                         "Task Cancel(long bookingId)")
        declared = [c["name"] for c in sample["components"]
                    if c.get("contract") and {x.get("provenance") for x in c["contract"]} == {"declared"}]
        self.assertEqual(len(declared), 16, declared)
        ctrl = contract(sample, "BookingsController")
        self.assertEqual(sorted(x.get("name") for x in ctrl), ["CheckIn", "Delete", "Post"])
        self.assertEqual({x.get("provenance") for x in ctrl}, {"inferred"})
        self.assertIn("contract", component(sample, "HarbourDbContext"))
        self.assertEqual(component(sample, "HarbourDbContext")["contract"], [])
        maker = load(SAMPLE / "make_sample.py", "components_make_sample_contract")
        with tempfile.TemporaryDirectory() as tmp:
            maker.build(tmp)
            fresh = (pathlib.Path(tmp) / "components" / "harbour_events" / "components.json").read_bytes()
        self.assertEqual(fresh, SAMPLE_JSON.read_bytes(), "rerun examples/components-ontology/make_sample.py")


DESIGN = "2026-12-14.design_language_for_the_component_ontology_view"
LAYOUT_SNAPSHOT = FIXTURE / "layout_snapshot.json"


def layout_of(m):
    """Sizes, positions and bounds of every node at the three detail levels, from the viewer's pure modules."""
    return run_view(m, """
const out = {};
for (const level of ["names", "contract", "signatures"]) { const s = Layout.sizes(graph, level); const p = Layout.place(graph, s);
  out[level] = { boxes: Object.fromEntries(Object.entries(s).map(([k, v]) => [k, { w: v.w, h: v.h }])), pos: p.pos, bounds: p.bounds }; }
console.log(JSON.stringify(out));""")


class DesignLanguageSafetyNet(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_layout_is_unchanged(self):
        # 2026-12-14.design_language_for_the_component_ontology_view/T-1
        want = json.loads(LAYOUT_SNAPSHOT.read_text(encoding="utf-8"))
        got = layout_of(build())
        for level in ("names", "contract", "signatures"):
            self.assertEqual(got[level]["boxes"], want[level]["boxes"], level)
            self.assertEqual(got[level]["pos"], want[level]["pos"], level)
            self.assertEqual(got[level]["bounds"], want[level]["bounds"], level)


ROLE_ORDER = ["ClientApi", "Client", "Manager", "Engine", "ResourceAccess", "Utility", "Generic"]
ROLE_FILLS = ["#ED7D31", "#70AD47", "#FFC000", "#FFC000", "#ADB9CA", "#7030A0", "#7F6000"]
DATA_FILL = "#4472C4"
MODEL_KEYS = ("format", "codebase", "source", "taxonomy", "taxonomy_description", "data_store", "engine", "roles", "may_call",
              "counts", "model_roles", "components", "models", "model_links", "calls", "chains", "data_links", "api_links",
              "unresolved", "config_keys", "stale_certifications")

FAKE_DOM = r"""
class FakeStyle {
  constructor() { this.props = {}; }
  setProperty(k, v) { this.props[k] = v; }
  getPropertyValue(k) { return this.props[k] === undefined ? "" : this.props[k]; }
  removeProperty(k) { delete this.props[k]; }
}
class FakeEl {
  constructor(tag) { this.tag = tag; this.attrs = {}; this.children = []; this.style = new FakeStyle(); this.text = null; this.dataset = {}; }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; }
  appendChild(c) { this.children.push(c); return c; }
  addEventListener() {}
  set textContent(v) { this.children = []; this.text = v; }
  get textContent() { return this.text == null ? "" : String(this.text); }
}
const document = { createElementNS: (ns, tag) => new FakeEl(tag), createElement: (tag) => new FakeEl(tag) };
function walk(el, out) { out = out || []; out.push(el); for (const c of el.children) walk(c, out); return out; }
function classes(el) { return (el.attrs["class"] || "").split(/\s+/).filter(Boolean); }
"""


def run_dom(data, body):
    """Run the viewer's drawing modules in node on a small fake DOM with `data` (the model); return the JSON `body` prints."""
    script = FAKE_DOM + "\n".join((SKILL / "viewer" / js).read_text(encoding="utf-8")
                                  for js in ("core.js", "model.js", "layout.js", "draw.js", "minimap.js"))
    script += "\nconst data = " + json.dumps(data) + ";\nconst graph = Model.build(data);\n" + body + "\n"
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "run.js"
        path.write_text(script, encoding="utf-8")
        done = __import__("subprocess").run(["node", str(path)], capture_output=True, text=True, encoding="utf-8", timeout=60)
    if done.returncode:
        raise AssertionError("node failed: " + done.stderr.strip()[-2000:])
    return json.loads(done.stdout)


# Draw.render with the model as the sixth argument; per node id: kind, classes, style properties and child shapes.
DRAW_GROUPS = """
const sizes = Layout.sizes(graph, "names");
const placed = Layout.place(graph, sizes);
const svg = document.createElementNS(Core.NS, "svg");
const drawn = Draw.render(svg, graph, sizes, placed, () => {}, data);
const kinds = {};
for (const col of graph.cols) for (const n of col.nodes) kinds[n.id] = n.kind;
const out = {};
for (const [id, g] of drawn.nodeEls) out[id] = { kind: kinds[id], classes: classes(g), props: g.style.props,
  children: g.children.map((c) => ({ tag: c.tag, classes: classes(c) })) };
console.log(JSON.stringify(out));"""


def plain_taxonomy(folder):
    """A copy of the default taxonomy with no style on any role."""
    doc = json.loads(IDESIGN.read_text(encoding="utf-8"))
    for role in doc["roles"]:
        role.pop("style", None)
    path = pathlib.Path(folder) / "plain.json"
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


class DesignLanguageTests(unittest.TestCase):
    def test_role_styles_are_validated(self):
        # 2026-12-14.design_language_for_the_component_ontology_view/T-2
        base = json.loads(IDESIGN.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            def taxonomy_with(style):
                doc = json.loads(json.dumps(base))
                doc["roles"][0]["style"] = style
                path = pathlib.Path(tmp) / "styled.json"
                path.write_text(json.dumps(doc), encoding="utf-8")
                return path
            loaded = model_mod.load_taxonomy(taxonomy_with({"fill": "#FFC000"}))
            self.assertEqual(loaded["roles"][0].get("style"), {"fill": "#FFC000"})
            for bad in ("red", {}, {"fill": "red"}, {"fill": "#FFF"}, {"fill": "#12345G"},
                        {"fill": "#FFC000", "stroke": "#000000"}, {"fill": "</style>"}, {"fill": "#FFC000\n"}):
                with self.subTest(style=bad):
                    with self.assertRaises(ValueError):
                        model_mod.load_taxonomy(taxonomy_with(bad))
            out = pathlib.Path(tmp) / "out"
            out.mkdir()
            bad_file = taxonomy_with({"fill": "</style>"})
            code = inspect_components.main([str(FIXTURE / "src"), "--taxonomy", str(bad_file), "--root", str(out), "--name", "fixture"])
            self.assertEqual(code, 2, "an invalid style must stop the run with exit code 2")
            self.assertFalse((out / ".speccen").exists(), "an invalid style must write nothing")

    def test_model_carries_role_styles(self):
        # 2026-12-14.design_language_for_the_component_ontology_view/T-3
        m = build()
        styles = m.get("role_styles")
        self.assertIsInstance(styles, dict, "components.json has no role_styles object")
        self.assertEqual(list(styles), ROLE_ORDER)
        self.assertEqual(list(styles.values()), [{"fill": f} for f in ROLE_FILLS])
        self.assertEqual(m["format"], "speccen.ontology.components/1")
        for key in MODEL_KEYS:
            self.assertIn(key, m, key)
        with tempfile.TemporaryDirectory() as tmp:
            plain = build(taxonomy=plain_taxonomy(tmp))
        self.assertEqual(plain.get("role_styles"), {})
        self.assertEqual(plain["format"], "speccen.ontology.components/1")
        for key in MODEL_KEYS:
            self.assertIn(key, plain, key)

    def test_default_taxonomy_covers_the_legend(self):
        # 2026-12-14.design_language_for_the_component_ontology_view/T-4
        tax = model_mod.load_taxonomy(IDESIGN)
        self.assertEqual([r["name"] for r in tax["roles"]], ROLE_ORDER)
        self.assertEqual([(r.get("style") or {}).get("fill") for r in tax["roles"]], ROLE_FILLS)

        def kind_of(name, file, namespace):
            return model_mod.classify({"name": name, "bases": [], "file": file, "namespace": namespace, "kind": "class"}, tax)[0]
        self.assertEqual(kind_of("BookingsController", "src/Clients/BookingsController.cs", "Harbour.Clients"), "ClientApi")
        self.assertEqual(kind_of("TicketsEndpoint", "src/Api/TicketsEndpoint.cs", "Harbour.Api"), "ClientApi")
        self.assertEqual(kind_of("NotifyFunction", "src/Clients/NotifyFunction.cs", "Harbour.Clients"), "Client")
        facts = scan_mod.scan(FIXTURE / "src")
        m = model_mod.build(facts, tax, "fixture", schema=schema(),
                            classification={"Fixture.Data.Odd": {"role": "Generic", "reason": "test"}})
        self.assertEqual(component(m, "Odd")["role"], "Generic")
        self.assertIn("Generic", m["may_call"].get("Manager", []))
        self.assertIn("Generic", m["may_call"].get("Engine", []))
        for c in m["calls"]:
            if c["to_component"] == "Odd" and component(m, c["from_component"])["role"] in ("Manager", "Engine"):
                self.assertIs(c["allowed"], True, c["id"])

    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_boxes_show_their_role_colour(self):
        # 2026-12-14.design_language_for_the_component_ontology_view/T-5
        got = run_dom(build(), """
const inks = { light: Layout.ink("#FFC000"), dark: Layout.ink("#7030A0") };
""" + DRAW_GROUPS.replace("console.log(JSON.stringify(out));", "console.log(JSON.stringify({ inks, groups: out }));"))
        self.assertEqual(got["inks"]["light"], "#000000")
        self.assertEqual(got["inks"]["dark"], "#FFFFFF")
        manager = got["groups"].get("c:BookingManager") or {}
        self.assertIn("styled", manager.get("classes", []))
        self.assertEqual(manager.get("props", {}).get("--role-fill"), "#FFC000")
        self.assertEqual(manager.get("props", {}).get("--role-ink"), "#000000")
        odd = got["groups"].get("c:Odd") or {}
        self.assertTrue(odd, "the unclassified Odd box is drawn")
        self.assertNotIn("--role-fill", odd.get("props", {}))
        with tempfile.TemporaryDirectory() as tmp:
            plain = run_dom(build(taxonomy=plain_taxonomy(tmp)), DRAW_GROUPS)
        for nid, g in plain.items():
            self.assertNotIn("styled", g["classes"], nid)

    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_tables_are_rectangles(self):
        # 2026-12-14.design_language_for_the_component_ontology_view/T-6
        looks = """
const looks = {};
for (const col of graph.cols) for (const n of col.nodes) if (n.kind === "table") looks[n.id] = Layout.look(n, data);
console.log(JSON.stringify({ looks }));"""
        with tempfile.TemporaryDirectory() as tmp:
            plain_model = build(taxonomy=plain_taxonomy(tmp))
        for label, m in (("default", build()), ("no styles", plain_model)):
            got = run_dom(m, looks)
            self.assertTrue(got["looks"], "the fixture has tables")
            for nid, lk in got["looks"].items():
                self.assertEqual({"fill": lk.get("fill"), "shape": lk.get("shape")}, {"fill": DATA_FILL, "shape": "box"},
                                 f"{label}: {nid}")
        groups = run_dom(build(), DRAW_GROUPS)
        tables = {nid: g for nid, g in groups.items() if g["kind"] == "table"}
        self.assertTrue(tables)
        for nid, g in tables.items():
            tags = [c["tag"] for c in g["children"]]
            self.assertIn("rect", tags, nid)
            self.assertNotIn("path", tags, nid)

    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_role_legend(self):
        # 2026-12-14.design_language_for_the_component_ontology_view/T-7
        body = "console.log(JSON.stringify(Layout.legend(data)));"
        want = [{"label": r, "fill": f, "shape": "box"} for r, f in zip(ROLE_ORDER, ROLE_FILLS)]
        # 2026-12-28: every role has a switch, also one without a colour, and the external APIs have one too
        rest = [{"label": "unclassified", "fill": None, "shape": "box"}, {"label": "Tables", "fill": DATA_FILL, "shape": "box"}, {"label": "External APIs", "fill": None, "shape": "box"}]
        want += rest
        got = [{k: e.get(k) for k in ("label", "fill", "shape")} for e in run_dom(build(), body)]
        self.assertEqual(got, want)
        with tempfile.TemporaryDirectory() as tmp:
            plain = run_dom(build(taxonomy=plain_taxonomy(tmp)), body)
        self.assertEqual([{k: e.get(k) for k in ("label", "fill", "shape")} for e in plain],
                         [{"label": r, "fill": None, "shape": "box"} for r in ROLE_ORDER] + rest)

    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_minimap_shows_the_colours(self):
        # 2026-12-14.design_language_for_the_component_ontology_view/T-8
        got = run_dom(build(), """
const sizes = Layout.sizes(graph, "names");
const placed = Layout.place(graph, sizes);
const looks = {}, kinds = {};
for (const col of graph.cols) for (const n of col.nodes) { looks[n.id] = Layout.look(n, data); kinds[n.id] = n.kind; }
const host = document.createElement("div");
const mini = Minimap.create(host, () => {});
mini.draw(placed.pos, sizes, placed.bounds, null, looks);
const rects = walk(host).filter((e) => e.tag === "rect" && classes(e).includes("mm-t"));
const out = {};
for (const id in placed.pos) {
  const r = rects.find((e) => e.attrs.x === String(placed.pos[id].x) && e.attrs.y === String(placed.pos[id].y));
  out[id] = { kind: kinds[id], found: !!r, fill: r && r.style.fill !== undefined ? r.style.fill : null };
}
console.log(JSON.stringify(out));""")
        manager = got.get("c:BookingManager") or {}
        self.assertTrue(manager.get("found"), "no minimap rectangle for BookingManager")
        self.assertEqual(manager.get("fill"), "#FFC000")
        tables = [v for v in got.values() if v["kind"] == "table"]
        self.assertTrue(tables)
        self.assertEqual(tables[0]["fill"], DATA_FILL)
        odd = got.get("c:Odd") or {}
        self.assertTrue(odd.get("found"), "no minimap rectangle for Odd")
        self.assertFalse(odd.get("fill"), "the unclassified Odd rectangle has a fill")

    def test_view_page_is_safe_and_has_the_legend(self):
        # 2026-12-14.design_language_for_the_component_ontology_view/T-9
        page = view_mod.render(build())
        self.assertTrue('id="role-legend"' in page, 'view.html has no id="role-legend"')
        self.assertIsNone(re.search(r"(src|href)\s*=\s*[\"']https?://", page))
        data = re.search(r'<script type="application/json" id="components-data">(.*?)</script>', page, re.S)
        self.assertIsNotNone(data)
        self.assertNotIn("</", data.group(1))
        parsed = json.loads(data.group(1))
        self.assertIn("role_styles", parsed)

    def test_documents_and_sample_are_current(self):
        # 2026-12-14.design_language_for_the_component_ontology_view/T-10
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for word in ("style", "role_styles", "ClientApi", "Generic", "`#4472C4`"):
            self.assertTrue(word in skill, f"SKILL.md does not name {word}")
        sample = json.loads(SAMPLE_JSON.read_text(encoding="utf-8"))
        self.assertEqual(component(sample, "BookingsController")["role"], "ClientApi")
        self.assertEqual(component(sample, "EventsController")["role"], "ClientApi")
        styles = sample.get("role_styles")
        self.assertIsInstance(styles, dict, "the sample has no role_styles object")
        self.assertEqual(len(styles), 7)
        maker = load(SAMPLE / "make_sample.py", "components_make_sample_design")
        with tempfile.TemporaryDirectory() as tmp:
            maker.build(tmp)
            fresh = (pathlib.Path(tmp) / "components" / "harbour_events" / "components.json").read_bytes()
        self.assertEqual(fresh, SAMPLE_JSON.read_bytes(), "rerun examples/components-ontology/make_sample.py")


class ContractSidebarTests(unittest.TestCase):
    def test_method_chains_for_every_contract_method(self):
        # 2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view/T-1
        m = build()
        mc = m.get("method_chains")
        self.assertIsInstance(mc, dict)
        want = sorted({f"{c['name']}.{e['name']}" for c in m["components"] for e in c["contract"]}
                      | {f"{c['name']}.{o['name']}" for c in m["components"] for o in c["operations"]})
        self.assertEqual(len(want), 17)
        self.assertEqual(sorted(mc), want)
        self.assertIn("ShowcaseEngine.Run", mc)
        self.assertIn("Odd.Touch", mc)
        self.assertFalse([k for k in mc if k.startswith("MarkerEngine.")])
        price = mc["PricingEngine.Price"]
        self.assertEqual(price["reaches"], ["VenueAccess.Get"])
        self.assertEqual(price["tables"], ["venues.room", "venues.venue"])
        self.assertFalse(price["cycle"])
        self.assertEqual(mc["VenueAccess.Get"]["reaches"], [])
        self.assertTrue(mc["AuditEngine.Record"]["cycle"])
        for entry in mc.values():
            self.assertEqual(set(entry), {"reaches", "cycle", "tables", "apis"})
        self.assertEqual(mc["BookingManager.Book"], m["chains"]["BookingManager.Book"])
        self.assertEqual(sorted(m["chains"]), ["BookingManager.Book", "BookingManager.Cancel"])
        self.assertEqual(m["format"], "speccen.ontology.components/1")
        for key in MODEL_KEYS:
            self.assertIn(key, m, key)

    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_sidebar_lists_every_contract(self):
        # 2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view/T-2
        m = build()
        got = run_view(m, """
const named = JSON.parse(JSON.stringify(data));
named.components.find((c) => c.name === "MarkerEngine").name = "Marker<b>Engine";
console.log(JSON.stringify({ all: Layout.contractList(data, ""), html: Layout.paneHtml(data, ""),
  price: Layout.contractList(data, "price"), run: Layout.contractList(data, "run"),
  escaped: Layout.paneHtml(named, "") }));""")
        roles = [s["role"] for s in got["all"]]
        self.assertEqual(roles, [r for r in m["roles"] if any(c["role"] == r for c in m["components"])])
        self.assertEqual(roles[-1], "unclassified")
        comps = {c["name"]: c for s in got["all"] for c in s["components"]}
        self.assertEqual(sorted(comps), sorted(c["name"] for c in m["components"]))
        show = comps["ShowcaseEngine"]["methods"]
        self.assertEqual(len(show), 7)
        self.assertEqual([x["key"] for x in show].count("ShowcaseEngine.Run"), 2)
        self.assertEqual(comps["MarkerEngine"]["methods"], [])
        html = got["html"]
        self.assertIn('data-op="VenueAccess.Get"', html)
        self.assertIn("no contract methods", html)
        self.assertEqual(html.count("<details"), len(m["components"]))
        self.assertEqual(html.count("<details"), len(re.findall(r"<details[^>]*\bopen\b", html)))
        self.assertNotIn("Operations", html)
        price = [c for s in got["price"] for c in s["components"]]
        self.assertEqual([c["name"] for c in price], ["PricingEngine"])
        self.assertEqual([x["name"] for x in price[0]["methods"] if x["hit"]], ["Price"])
        run = [c for s in got["run"] for c in s["components"]]
        self.assertEqual([c["name"] for c in run], ["ShowcaseEngine"])
        self.assertEqual([x["key"] for x in run[0]["methods"] if x["hit"]], ["ShowcaseEngine.Run", "ShowcaseEngine.Run"])
        self.assertNotIn("Marker<b>Engine", got["escaped"])
        self.assertIn("Marker&lt;b&gt;Engine", got["escaped"])

    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_any_method_can_be_traced(self):
        # 2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view/T-3
        got = run_view(build(), """
const old = JSON.parse(JSON.stringify(data));
delete old.method_chains;
console.log(JSON.stringify({ price: Layout.marks(data, "PricingEngine.Price"), get: Layout.marks(data, "VenueAccess.Get"),
  unknown: Layout.marks(data, "Nobody.Nothing"), oldBook: Layout.marks(old, "BookingManager.Book"),
  oldPrice: Layout.marks(old, "PricingEngine.Price") }));""")
        price = got["price"]
        for node in ("c:PricingEngine", "c:VenueAccess", "t:venues.room", "t:venues.venue"):
            self.assertIn(node, price["nodes"])
        self.assertEqual(sorted(price["methods"]), ["PricingEngine.Price", "VenueAccess.Get"])
        self.assertEqual(got["get"]["methods"], ["VenueAccess.Get"])
        self.assertIn("c:VenueAccess", got["get"]["nodes"])
        self.assertIn("VenueAccess.Get", got["oldBook"]["methods"])
        for empty in ("oldPrice", "unknown"):
            self.assertEqual(got[empty], {"nodes": [], "edges": [], "methods": []}, empty)

    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_consumers_of_a_component(self):
        # 2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view/T-4
        got = run_view(build(), """
const out = {};
for (const n of ["PricingEngine", "VenueAccess", "BookingManager", "MarkerEngine", "Nobody"]) out[n] = Layout.consumers(data, n);
out.drawn = graph.edges.map((e) => e.from + ">" + e.to);
console.log(JSON.stringify(out));""")
        self.assertEqual(got["PricingEngine"], {"nodes": ["c:BookingManager"], "edges": ["c:BookingManager>c:PricingEngine"]})
        self.assertEqual(got["VenueAccess"]["nodes"], ["c:BookingManager", "c:PricingEngine"])
        self.assertEqual(got["BookingManager"]["nodes"], ["c:AuditEngine"])
        for none in ("MarkerEngine", "Nobody"):
            self.assertEqual(got[none], {"nodes": [], "edges": []}, none)
        for name in ("PricingEngine", "VenueAccess", "BookingManager"):
            for edge in got[name]["edges"]:
                self.assertIn(edge, got["drawn"], edge)

    def test_documents_page_and_sample(self):
        # 2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view/T-5
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("method_chains", skill)
        self.assertRegex(skill, r"(?i)sidebar lists the service contract")
        page = view_mod.render(build())
        self.assertIn("Click a method to trace it", page)
        self.assertNotIn("Click an operation", page)
        sample = json.loads(SAMPLE_JSON.read_text(encoding="utf-8"))
        mc = sample.get("method_chains") or {}
        self.assertEqual(len(mc), 48)
        self.assertLessEqual({"BookingAccess.AssignSeats", "EventAccess.FreeSeats"},
                             set((mc.get("SeatingEngine.Assign") or {}).get("reaches", [])))
        maker = load(SAMPLE / "make_sample.py", "components_make_sample_sidebar")
        committed = SAMPLE / "ontology"
        with tempfile.TemporaryDirectory() as tmp:
            maker.build(tmp)
            fresh = {p.relative_to(tmp).as_posix(): p.read_bytes() for p in pathlib.Path(tmp).rglob("*") if p.is_file()}
        have = {p.relative_to(committed).as_posix(): p.read_bytes() for p in committed.rglob("*") if p.is_file()}
        self.assertEqual(sorted(fresh), sorted(have))
        for rel in fresh:
            self.assertEqual(fresh[rel], have[rel], f"{rel} is out of date: rerun examples/components-ontology/make_sample.py")


if __name__ == "__main__":
    unittest.main()
