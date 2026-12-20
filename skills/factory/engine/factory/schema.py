"""A small validator for the subset of JSON Schema the contract uses:
type, required, properties, items, enum, pattern. Stdlib only."""
import json
import os
import re

SCHEMA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "schemas")

_TYPES = {
    "object": dict, "array": list, "string": str, "boolean": bool,
    "integer": int, "number": (int, float), "null": type(None),
}


def load(name):
    with open(os.path.join(SCHEMA_DIR, name + ".schema.json"), encoding="utf-8") as f:
        return json.load(f)


def _type_ok(value, wanted):
    wanted = wanted if isinstance(wanted, list) else [wanted]
    for t in wanted:
        py = _TYPES[t]
        if t in ("integer", "number") and isinstance(value, bool):
            continue
        if isinstance(value, py):
            return True
    return False


def validate(obj, schema, path="$"):
    """Return a list of error strings; empty means valid."""
    errors = []
    if "type" in schema and not _type_ok(obj, schema["type"]):
        return [f"{path}: expected {schema['type']}, got {type(obj).__name__}"]
    if "enum" in schema and obj not in schema["enum"]:
        errors.append(f"{path}: must be one of {schema['enum']}")
    if "pattern" in schema and isinstance(obj, str) and not re.search(schema["pattern"], obj):
        errors.append(f"{path}: does not match {schema['pattern']}")
    if isinstance(obj, dict):
        for name in schema.get("required", []):
            if name not in obj:
                errors.append(f"{path}.{name}: required")
        for name, sub in schema.get("properties", {}).items():
            if name in obj:
                errors.extend(validate(obj[name], sub, f"{path}.{name}"))
    if isinstance(obj, list) and "items" in schema:
        for i, item in enumerate(obj):
            errors.extend(validate(item, schema["items"], f"{path}[{i}]"))
    return errors


def validate_connector(obj, connector):
    """Envelope + connector-specific schema."""
    errors = validate(obj, load("envelope"))
    if not errors and obj.get("status") == "ok":
        errors.extend(validate(obj, load(connector)))
    return errors
