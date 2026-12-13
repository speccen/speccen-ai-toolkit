"""Offline tests for the Apache Ossie export of arch-ontology-data-store: standard library only.

Run: python -I -m unittest discover -s tests/arch-ontology
"""

import copy
import importlib.util
import json
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "arch" / "arch-ontology-data-store"
FIXTURES = pathlib.Path(__file__).resolve().parent / "fixtures"
OSSIE_SCHEMA = json.loads((FIXTURES / "ossie" / "ossie-schema.json").read_text(encoding="utf-8"))
ANNOTATIONS = {"$schema", "$id", "title", "description", "examples"}


def load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


inspect = load("inspect_datastore")
files = load("ontology_files")
ossie = load("ossie_export")


def fixture():
    return json.loads((FIXTURES / "schema.json").read_text(encoding="utf-8"))


def table(schema, name, columns, pk=None, fks=(), uniques=(), indexes=()):
    t = {"schema": schema, "name": name,
         "columns": [{"name": c, "position": i, "type": "int", "nullable": False} for i, c in enumerate(columns, 1)]}
    if pk:
        t["primary_key"] = {"name": f"PK_{name}", "columns": list(pk)}
    if uniques:
        t["unique_constraints"] = [{"name": f"UQ_{name}_{i}", "columns": list(u)} for i, u in enumerate(uniques)]
    if fks:
        t["foreign_keys"] = [{"name": n, "columns": list(cols), "references": {"schema": rs, "table": rt, "columns": list(rc)},
                              "on_delete": "NO ACTION", "on_update": "NO ACTION", "enforced": True, "trusted": True}
                             for n, cols, rs, rt, rc in fks]
    if indexes:
        t["indexes"] = list(indexes)
    return t


def document(tables, views=(), database="Db", engine="postgresql"):
    return {"format": "speccen.ontology.data-store/1", "engine": engine, "engine_version": "PostgreSQL 17.2",
            "database": database, "source": "catalog metadata only", "counts": {}, "notes": [],
            "tables": list(tables), "views": list(views)}


def check(instance, schema, path="$"):
    """Validate against the subset of JSON Schema the vendored Ossie schema uses; fail loudly on the rest."""
    errors = []
    if "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/"):
            raise AssertionError(f"unsupported $ref {ref}")
        target = OSSIE_SCHEMA
        for part in ref[2:].split("/"):
            target = target[part.replace("~1", "/").replace("~0", "~")]
        return check(instance, target, path)
    known = {"type", "required", "properties", "additionalProperties", "enum", "const", "minItems",
             "uniqueItems", "minLength", "items", "anyOf", "oneOf", "$defs"} | ANNOTATIONS
    unknown = set(schema) - known
    if unknown:
        raise AssertionError(f"schema keyword(s) not supported by the test checker at {path}: {sorted(unknown)}")
    types = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}
    t = schema.get("type")
    if t is not None:
        allowed = t if isinstance(t, list) else [t]
        ok = any((isinstance(instance, (int, float)) and not isinstance(instance, bool)) if a == "number"
                 else (isinstance(instance, int) and not isinstance(instance, bool)) if a == "integer"
                 else isinstance(instance, types[a]) for a in allowed)
        if not ok:
            return [f"{path}: expected {t}, got {type(instance).__name__}"]
    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected {schema['const']!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: {instance!r} not in {schema['enum']}")
    if isinstance(instance, str) and len(instance) < schema.get("minLength", 0):
        errors.append(f"{path}: shorter than {schema['minLength']}")
    if isinstance(instance, list):
        if len(instance) < schema.get("minItems", 0):
            errors.append(f"{path}: fewer than {schema['minItems']} items")
        if schema.get("uniqueItems") and len({json.dumps(i, sort_keys=True) for i in instance}) != len(instance):
            errors.append(f"{path}: items not unique")
        if "items" in schema:
            for i, item in enumerate(instance):
                errors += check(item, schema["items"], f"{path}[{i}]")
    if isinstance(instance, dict):
        for k in schema.get("required", []):
            if k not in instance:
                errors.append(f"{path}: missing {k}")
        props = schema.get("properties", {})
        for k, v in instance.items():
            if k in props:
                errors += check(v, props[k], f"{path}.{k}")
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}: unexpected key {k}")
    for key, need in (("anyOf", 1), ("oneOf", None)):
        if key in schema:
            passing = sum(1 for s in schema[key] if not check(instance, s, path))
            if (key == "anyOf" and passing < 1) or (key == "oneOf" and passing != 1):
                errors.append(f"{path}: {key} matched {passing} subschemas")
    return errors


def by_name(items):
    return {i["name"]: i for i in items}


class WritersTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.onto = self.root / ".speccen" / "architecture" / "ontology"

    def tearDown(self):
        self.tmp.cleanup()

    def test_both_writers_write_ossie_json_and_keep_schema_json(self):
        # 2026-12-13.ossie_export_for_data_store_ontology/T-1
        doc = fixture()
        folder, written = inspect.write_outputs(self.root, doc, {})
        path = folder / "ossie.json"
        self.assertTrue(path.is_file())
        self.assertIn(path, written)
        self.assertEqual((folder / "schema.json").read_text(encoding="utf-8"),
                         json.dumps(fixture(), indent=2, ensure_ascii=False) + "\n")
        path.unlink()
        files.regenerate(self.onto)
        self.assertTrue(path.is_file())

    def test_deterministic_and_leak_checked(self):
        # 2026-12-13.ossie_export_for_data_store_ontology/T-7
        folder, _ = inspect.write_outputs(self.root, fixture(), {})
        self.assertTrue((folder / "ossie.json").is_file(), "no ossie.json written")
        first = (folder / "ossie.json").read_bytes()
        inspect.write_outputs(self.root, fixture(), {})
        self.assertEqual(first, (folder / "ossie.json").read_bytes())
        other = pathlib.Path(tempfile.mkdtemp(dir=self.tmp.name))
        with self.assertRaises(inspect.Fail):
            inspect.write_outputs(other, fixture(), {"Booking": "user id"})
        self.assertEqual(list(other.rglob("ossie.json")), [])

    def test_empty_document_has_no_ossie_json(self):
        # 2026-12-13.ossie_export_for_data_store_ontology/T-8
        empty = inspect.build_document("sqlserver", "SQL Server 15.0", "OntologyFixture", [], [])
        self.assertIsNone(ossie.build(empty))
        folder, _ = inspect.write_outputs(self.root, fixture(), {})
        self.assertTrue((folder / "ossie.json").is_file())
        inspect.write_outputs(self.root, empty, {})
        self.assertFalse((folder / "ossie.json").exists())
        (folder / "ossie.json").write_text("{}", encoding="utf-8")
        files.regenerate(self.onto)
        self.assertFalse((folder / "ossie.json").exists())

    def test_documents_and_generated_pages_name_the_file(self):
        # 2026-12-13.ossie_export_for_data_store_ontology/T-9
        for path in (SKILL / "SKILL.md", ROOT / "README.md",
                     ROOT / "skills" / "sdd" / "sdd-governing-workflow" / "references" / "system-ontology.md"):
            self.assertTrue("ossie.json" in path.read_text(encoding="utf-8"), f"{path.name} does not name ossie.json")
        folder, _ = inspect.write_outputs(self.root, fixture(), {})
        self.assertIn("data-stores/ontology_fixture/ossie.json", (self.onto / "index.md").read_text(encoding="utf-8"))
        self.assertIn("(ossie.json)", (folder / "summary.md").read_text(encoding="utf-8"))


class ModelTests(unittest.TestCase):
    def test_valid_against_the_pinned_schema(self):
        # 2026-12-13.ossie_export_for_data_store_ontology/T-2
        model = ossie.build(fixture())
        self.assertEqual(model["version"], "0.3.0.dev0")
        self.assertEqual(check(model, OSSIE_SCHEMA), [])
        datasets = by_name(model["datasets"])
        fields = {d: {f["name"] for f in ds.get("fields", [])} for d, ds in datasets.items()}
        for ds in model["datasets"]:
            for key in [ds.get("primary_key", [])] + ds.get("unique_keys", []):
                self.assertTrue(set(key) <= fields[ds["name"]], (ds["name"], key))
        for r in model.get("relationships", []):
            self.assertIn(r["from"], datasets)
            self.assertIn(r["to"], datasets)
            self.assertTrue(set(r["from_columns"]) <= fields[r["from"]], r["name"])
            self.assertTrue(set(r["to_columns"]) <= fields[r["to"]], r["name"])

    def test_datasets_fields_and_types(self):
        # 2026-12-13.ossie_export_for_data_store_ontology/T-3
        model = ossie.build(fixture())
        datasets = by_name(model["datasets"])
        self.assertEqual(sorted(datasets), ["dbo_Room", "dbo_Venue", "sales_Booking", "sales_OpenBookings"])
        venue = datasets["dbo_Venue"]
        self.assertEqual(venue["source"], "OntologyFixture.dbo.Venue")
        columns = [c["name"] for t in fixture()["tables"] if t["name"] == "Venue" for c in sorted(t["columns"], key=lambda c: c["position"])]
        self.assertEqual([f["name"] for f in venue["fields"]], columns)
        for f in venue["fields"]:
            self.assertEqual(f["expression"], {"sql": f["name"]})
        vf = by_name(venue["fields"])
        self.assertEqual(vf["Price"]["datatype"], "Decimal")
        self.assertNotIn("datatype", vf["Name"])
        self.assertEqual(by_name(datasets["sales_Booking"]["fields"])["StartsAt"]["datatype"], "DateTimeTz")
        self.assertEqual([f["name"] for f in datasets["sales_OpenBookings"]["fields"]], ["BookingId", "VenueName", "StartsAt"])

    def test_declared_keys_only(self):
        # 2026-12-13.ossie_export_for_data_store_ontology/T-4
        doc = fixture()
        venue = next(t for t in doc["tables"] if t["name"] == "Venue")
        venue["indexes"] = [
            {"name": "UX_Venue_Name_open", "unique": True, "method": "nonclustered", "columns": ["Name"], "filter": "([Capacity]>(0))"},
            {"name": "UX_Venue_Id", "unique": True, "method": "nonclustered", "columns": ["VenueId"]},
        ]
        datasets = by_name(ossie.build(doc)["datasets"])
        self.assertEqual(datasets["dbo_Venue"]["primary_key"], ["VenueId"])
        self.assertEqual(datasets["dbo_Venue"]["unique_keys"], [["Code"]])
        self.assertEqual(datasets["dbo_Room"]["primary_key"], ["VenueId", "RoomNo"])
        self.assertNotIn("primary_key", datasets["sales_OpenBookings"])
        self.assertNotIn("unique_keys", datasets["sales_OpenBookings"])

    def test_relationships_from_declared_foreign_keys(self):
        # 2026-12-13.ossie_export_for_data_store_ontology/T-5
        model = ossie.build(fixture())
        rels = model["relationships"]
        self.assertEqual(len(rels), 3)
        self.assertEqual({r["cardinality"] for r in rels}, {"ManyToOne"})
        composite = next(r for r in rels if r["from"] == "sales_Booking" and r["to"] == "dbo_Room")
        self.assertEqual((composite["from_columns"], composite["to_columns"]), (["VenueId", "RoomNo"], ["VenueId", "RoomNo"]))
        doc = fixture()
        doc["tables"].append(table("dbo", "VenueDetail", ["VenueId", "Notes"], pk=["VenueId"],
                                   fks=[("FK_VenueDetail_Venue", ["VenueId"], "dbo", "Venue", ["VenueId"])]))
        booking = next(t for t in doc["tables"] if t["name"] == "Booking")
        booking["foreign_keys"].append({"name": "FK_Booking_Missing", "columns": ["BookingId"],
                                        "references": {"schema": "ext", "table": "Missing", "columns": ["Id"]},
                                        "on_delete": "NO ACTION", "on_update": "NO ACTION", "enforced": True, "trusted": True})
        model = ossie.build(doc)
        rels = model["relationships"]
        self.assertEqual(len(rels), 4)
        detail = next(r for r in rels if r["from"] == "dbo_VenueDetail")
        self.assertEqual(detail["cardinality"], "OneToOne")
        self.assertFalse(any(r["to"] not in by_name(model["datasets"]) for r in rels))
        self.assertIn("1 foreign key", model["description"])

    def test_unique_names(self):
        # 2026-12-13.ossie_export_for_data_store_ontology/T-6
        doc = document([
            table("s_x", "T", ["Id"]),
            table("s", "x_T", ["Id", "ID"]),
            table("s", "p", ["Id"], pk=["Id"]),
            table("s", "a_b", ["Id"], fks=[("c", ["Id"], "s", "p", ["Id"])]),
            table("s", "a", ["Id"], fks=[("b_c", ["Id"], "s", "p", ["Id"])]),
        ])
        model = ossie.build(doc)
        sources = {d["source"]: d["name"] for d in model["datasets"]}
        self.assertEqual(sources["Db.s.x_T"], "s_x_T")
        self.assertEqual(sources["Db.s_x.T"], "s_x_T_2")
        fields = by_name(model["datasets"])["s_x_T"]["fields"]
        self.assertEqual([f["name"] for f in fields], ["Id", "ID_2"])
        self.assertEqual(fields[1]["expression"]["sql"], '"ID"')
        rels = {r["from"]: r["name"] for r in model["relationships"]}
        self.assertEqual(rels["s_a"], "s_a_b_c")
        self.assertEqual(rels["s_a_b"], "s_a_b_c_2")
        self.assertEqual(ossie.build(copy.deepcopy(doc)), model)


class TypeMapTests(unittest.TestCase):
    def test_type_maps(self):
        # 2026-12-13.ossie_export_for_data_store_ontology/T-10
        cases = {
            "sqlserver": {"int": "Integer", "bigint": "Integer", "decimal(10,2)": "Decimal", "money": "Decimal",
                          "float(24)": "Float", "bit": "Boolean", "nvarchar(max)": "String", "datetime2(7)": "DateTime",
                          "datetimeoffset(0)": "DateTimeTz", "timestamp": "Opaque", "uniqueidentifier": "Opaque",
                          "dbo.ShortName": None},
            "postgresql": {"integer": "Integer", "numeric(12,2)": "Decimal", "double precision": "Float",
                           "boolean": "Boolean", "character varying(20)": "String", "text": "String",
                           "timestamp with time zone": "DateTimeTz", "timestamp without time zone": "DateTime",
                           "time without time zone": "Time", "uuid": "Opaque", "jsonb": "Opaque", "integer[]": "Opaque",
                           "my_enum": None, "public.my_enum": None},
        }
        for engine, types in cases.items():
            for text, expected in types.items():
                self.assertEqual(ossie.datatype(engine, text), expected, f"{engine} {text}")


if __name__ == "__main__":
    unittest.main()
