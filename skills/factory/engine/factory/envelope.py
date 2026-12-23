"""The shared JSON envelope every connector writes."""
import datetime
import json
import os

SCHEMA_VERSION = "1.1"


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def make(connector, from_, lookback_from, items, unkeyed, status="ok", error=None, extra=None):
    obj = {
        "schemaVersion": SCHEMA_VERSION,
        "connector": connector,
        "readAt": now_iso(),
        "from": from_,
        "lookbackFrom": lookback_from,
        "status": status,
        "error": error,
        "items": items,
        "unkeyed": unkeyed,
    }
    if extra:
        obj.update(extra)
    return obj


def failed(connector, from_, lookback_from, error):
    return make(connector, from_, lookback_from, [], [], status="failed", error=str(error))


def write(path, obj):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
