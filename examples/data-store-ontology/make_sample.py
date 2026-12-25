#!/usr/bin/env python3
"""Build the sample data-store ontology in this folder: an invented event-booking database.

    python -I examples/data-store-ontology/make_sample.py

The database does not exist: this script describes it as arch-ontology-data-store would read it
from a PostgreSQL catalog (4 schemas, 24 tables, 2 views, 34 foreign keys with CASCADE, NO ACTION,
RESTRICT and SET NULL actions, composite keys, a self-reference, checks, unique constraints,
filtered and INCLUDE indexes, a materialized view, and audit columns shared by most tables).
It then writes the ontology with the skill's own code, into ./ontology/ — the same files a real
run writes into .speccen/architecture/ontology/. Rerun it after a change to the viewer or the
page writers; tests/arch-ontology checks that the committed output is current.
"""
import importlib.util
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "skills" / "arch" / "arch-ontology-data-store" / "scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ins, files, view = load("inspect_datastore"), load("ontology_files"), load("render_view")

AUDIT = [("created_at", "timestamp with time zone", False, "now()"), ("created_by", "text", False, None),
         ("updated_at", "timestamp with time zone", True, None), ("updated_by", "text", True, None)]

objs = []


def table(schema, name, cols, pk=None, fks=(), uniques=(), checks=(), indexes=(), rows=0, desc=None, audit=True, kind="table", **flags):
    columns = []
    for i, c in enumerate(list(cols) + (AUDIT if audit and kind == "table" else []), 1):
        n, t, nullable, *rest = c
        col = {"name": n, "position": i, "type": t, "nullable": nullable}
        default = rest[0] if rest else None
        if default == "identity":
            col["identity"] = {"generated": "ALWAYS"}
        elif default:
            col["default"] = default
        if len(rest) > 1 and rest[1]:
            col["description"] = rest[1]
        columns.append(col)
    o = {"schema": schema, "name": name, "kind": kind, "columns": columns, **flags}
    if desc:
        o["description"] = desc
    if kind == "table" or flags.get("materialized"):
        o["row_estimate"] = rows
    if pk:
        o["primary_key"] = {"name": f"{name}_pkey", "columns": list(pk)}
    if uniques:
        o["unique_constraints"] = [{"name": f"{name}_{'_'.join(u)}_key", "columns": list(u)} for u in uniques]
    if fks:
        o["foreign_keys"] = [{
            "name": f"{name}_{'_'.join(cs)}_fkey", "columns": list(cs),
            "references": {"schema": rs, "table": rt, "columns": list(rc)},
            "on_delete": od, "on_update": "NO ACTION", "enforced": True, "trusted": True}
            for cs, rs, rt, rc, od in fks]
    if checks:
        o["check_constraints"] = [{"name": f"{name}_{n}_check", "expression": e, "enforced": True} for n, e in checks]
    if indexes:
        o["indexes"] = [dict(name=n, unique=False, method="btree", **kw) for n, kw in indexes]
    objs.append(o)


ID = ("id", "bigint", False, "identity")
C, NA, SN, R = "CASCADE", "NO ACTION", "SET NULL", "RESTRICT"

# --- core: organisations, places, people
table("core", "organisation", [ID, ("name", "varchar(120)", False), ("vat_number", "varchar(20)", True)],
      pk=["id"], uniques=[["vat_number"]], rows=42, desc="A customer organisation that runs events")
table("core", "location", [ID, ("organisation_id", "bigint", False), ("parent_id", "bigint", True),
      ("name", "varchar(120)", False), ("kind", "varchar(20)", False), ("capacity", "integer", True, None, "Seats or standing places")],
      pk=["id"], fks=[(["organisation_id"], "core", "organisation", ["id"], C), (["parent_id"], "core", "location", ["id"], NA)],
      checks=[("capacity", "(capacity > 0)"), ("kind", "((kind)::text = ANY (ARRAY['site', 'building', 'room', 'zone']))")],
      indexes=[("location_parent_idx", {"columns": ["parent_id"]})], rows=1310, desc="A site, building, room or zone; nested through parent_id")
table("core", "person", [ID, ("given_name", "varchar(80)", False), ("family_name", "varchar(80)", False),
      ("email", "varchar(254)", False), ("phone", "varchar(30)", True)],
      pk=["id"], uniques=[["email"]], rows=58210)
table("core", "membership", [("organisation_id", "bigint", False), ("person_id", "bigint", False), ("role_code", "varchar(20)", False)],
      pk=["organisation_id", "person_id"],
      fks=[(["organisation_id"], "core", "organisation", ["id"], C), (["person_id"], "core", "person", ["id"], C),
           (["role_code"], "core", "role", ["code"], NA)], rows=611)
table("core", "role", [("code", "varchar(20)", False), ("label", "varchar(80)", False)], pk=["code"], rows=6, audit=False,
      desc="Lookup: owner, planner, host, steward, finance, viewer")
table("core", "address", [ID, ("location_id", "bigint", False), ("street", "varchar(120)", False), ("postal_code", "varchar(12)", False),
      ("city", "varchar(80)", False), ("country_code", "char(2)", False)],
      pk=["id"], fks=[(["location_id"], "core", "location", ["id"], C), (["country_code"], "core", "country", ["code"], NA)],
      uniques=[["location_id"]], rows=402)
table("core", "country", [("code", "char(2)", False), ("name", "varchar(80)", False)], pk=["code"], rows=249, audit=False)

# --- events: what happens where
table("events", "event", [ID, ("organisation_id", "bigint", False), ("title", "varchar(200)", False), ("status_code", "varchar(20)", False),
      ("starts_at", "timestamp with time zone", False), ("ends_at", "timestamp with time zone", False)],
      pk=["id"], fks=[(["organisation_id"], "core", "organisation", ["id"], C), (["status_code"], "events", "event_status", ["code"], NA)],
      checks=[("period", "(ends_at > starts_at)")],
      indexes=[("event_upcoming_idx", {"columns": ["starts_at"], "filter": "((status_code)::text = 'published'::text)"})], rows=9877)
table("events", "event_status", [("code", "varchar(20)", False), ("label", "varchar(80)", False), ("rank", "smallint", False)],
      pk=["code"], rows=5, audit=False, desc="Lookup: draft, published, sold_out, cancelled, archived")
table("events", "session", [ID, ("event_id", "bigint", False), ("location_id", "bigint", False), ("title", "varchar(200)", False),
      ("starts_at", "timestamp with time zone", False), ("ends_at", "timestamp with time zone", False)],
      pk=["id"], fks=[(["event_id"], "events", "event", ["id"], C), (["location_id"], "core", "location", ["id"], NA)],
      indexes=[("session_location_time_idx", {"columns": ["location_id", "starts_at"], "descending": ["starts_at"]})], rows=31420)
table("events", "speaker", [("session_id", "bigint", False), ("person_id", "bigint", False), ("is_lead", "boolean", False, "false")],
      pk=["session_id", "person_id"], fks=[(["session_id"], "events", "session", ["id"], C), (["person_id"], "core", "person", ["id"], NA)], rows=18890)
table("events", "seat", [ID, ("location_id", "bigint", False), ("row_label", "varchar(4)", False), ("number", "smallint", False),
      ("accessible", "boolean", False, "false")],
      pk=["id"], fks=[(["location_id"], "core", "location", ["id"], C)], uniques=[["location_id", "row_label", "number"]], rows=120400)
table("events", "ticket_type", [ID, ("event_id", "bigint", False), ("name", "varchar(80)", False), ("price", "numeric(10,2)", False),
      ("quota", "integer", True)],
      pk=["id"], fks=[(["event_id"], "events", "event", ["id"], C)], checks=[("price", "(price >= (0)::numeric)")], rows=24110)
table("events", "upcoming_sessions", [("session_id", "bigint", True), ("event_title", "varchar(200)", True),
      ("location_name", "varchar(120)", True), ("starts_at", "timestamp with time zone", True)], kind="view")

# --- booking: who comes
table("booking", "booking", [ID, ("event_id", "bigint", False), ("person_id", "bigint", False), ("status_code", "varchar(20)", False),
      ("reference", "char(8)", False), ("booked_at", "timestamp with time zone", False, "now()")],
      pk=["id"], fks=[(["event_id"], "events", "event", ["id"], NA), (["person_id"], "core", "person", ["id"], NA),
                      (["status_code"], "booking", "booking_status", ["code"], NA)],
      uniques=[["reference"]], indexes=[("booking_person_idx", {"columns": ["person_id"], "include": ["status_code"]})], rows=402331,
      desc="One person's booking for one event")
table("booking", "booking_status", [("code", "varchar(20)", False), ("label", "varchar(80)", False)], pk=["code"], rows=4, audit=False)
table("booking", "booking_line", [ID, ("booking_id", "bigint", False), ("ticket_type_id", "bigint", False), ("quantity", "smallint", False),
      ("unit_price", "numeric(10,2)", False)],
      pk=["id"], fks=[(["booking_id"], "booking", "booking", ["id"], C), (["ticket_type_id"], "events", "ticket_type", ["id"], R)],
      checks=[("quantity", "(quantity > 0)")], rows=455002)
table("booking", "seat_assignment", [("booking_line_id", "bigint", False), ("seat_id", "bigint", False), ("session_id", "bigint", False)],
      pk=["booking_line_id", "seat_id"],
      fks=[(["booking_line_id"], "booking", "booking_line", ["id"], C), (["seat_id"], "events", "seat", ["id"], NA),
           (["session_id"], "events", "session", ["id"], NA)],
      uniques=[["seat_id", "session_id"]], rows=380119)
table("booking", "check_in", [ID, ("booking_id", "bigint", False), ("session_id", "bigint", False), ("scanned_at", "timestamp with time zone", False),
      ("scanned_by", "bigint", True)],
      pk=["id"], fks=[(["booking_id"], "booking", "booking", ["id"], C), (["session_id"], "events", "session", ["id"], NA),
                      (["scanned_by"], "core", "person", ["id"], SN)], rows=290447)
table("booking", "waitlist_entry", [ID, ("event_id", "bigint", False), ("person_id", "bigint", False), ("position", "integer", False)],
      pk=["id"], fks=[(["event_id"], "events", "event", ["id"], C), (["person_id"], "core", "person", ["id"], C)],
      uniques=[["event_id", "person_id"]], rows=12004)
table("booking", "daily_bookings", [("day", "date", True), ("event_id", "bigint", True), ("bookings", "bigint", True)],
      kind="view", materialized=True, rows=88200)

# --- billing: money
table("billing", "invoice", [ID, ("organisation_id", "bigint", True), ("booking_id", "bigint", True), ("number", "varchar(20)", False),
      ("issued_on", "date", False), ("total", "numeric(12,2)", False)],
      pk=["id"], fks=[(["organisation_id"], "core", "organisation", ["id"], NA), (["booking_id"], "booking", "booking", ["id"], NA)],
      uniques=[["number"]], checks=[("party", "((organisation_id IS NOT NULL) OR (booking_id IS NOT NULL))")], rows=301877)
table("billing", "invoice_line", [("invoice_id", "bigint", False), ("line_no", "smallint", False), ("description", "varchar(200)", False),
      ("amount", "numeric(12,2)", False), ("vat_rate", "numeric(4,2)", False)],
      pk=["invoice_id", "line_no"], fks=[(["invoice_id"], "billing", "invoice", ["id"], C)], rows=640220)
table("billing", "payment", [ID, ("invoice_id", "bigint", False), ("method_code", "varchar(20)", False), ("amount", "numeric(12,2)", False),
      ("paid_at", "timestamp with time zone", False), ("provider_ref", "varchar(64)", True)],
      pk=["id"], fks=[(["invoice_id"], "billing", "invoice", ["id"], R), (["method_code"], "billing", "payment_method", ["code"], NA)],
      uniques=[["provider_ref"]], rows=297003)
table("billing", "payment_method", [("code", "varchar(20)", False), ("label", "varchar(80)", False)], pk=["code"], rows=5, audit=False)
table("billing", "refund", [ID, ("payment_id", "bigint", False), ("amount", "numeric(12,2)", False), ("reason", "text", True)],
      pk=["id"], fks=[(["payment_id"], "billing", "payment", ["id"], R)], checks=[("amount", "(amount > (0)::numeric)")], rows=4110)


def build(out):
    """Write the sample ontology under `out` and return the data store's folder."""
    doc = ins.build_document("postgresql", "PostgreSQL 17.2", "harbour_events", ins.normalise(objs), [])
    folder = pathlib.Path(out) / "data-stores" / files.snake(doc["database"])
    (folder / "tables").mkdir(parents=True, exist_ok=True)
    (folder / "schema.json").write_bytes((json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    files.regenerate(out)          # summary, table pages and index, from schema.json
    view.write_view(folder)        # view.html
    return folder


if __name__ == "__main__":
    print(build(HERE / "ontology") / "view.html")
