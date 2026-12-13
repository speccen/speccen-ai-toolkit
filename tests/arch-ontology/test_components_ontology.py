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
        self.assertEqual([r["name"] for r in tax["roles"]], ["Client", "Manager", "Engine", "ResourceAccess", "Utility"])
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
        self.assertEqual(parsed["roles"][:5], ["Client", "Manager", "Engine", "ResourceAccess", "Utility"])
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


if __name__ == "__main__":
    unittest.main()
