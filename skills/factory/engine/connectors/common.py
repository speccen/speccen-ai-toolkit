"""CLI helpers shared by the script connectors."""
import argparse
import datetime
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from factory import config, envelope, schema  # noqa: E402


def window(cfg, period_days=None):
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    days = period_days or cfg.get("periodDays", 14)
    from_ = (now - datetime.timedelta(days=days)).isoformat().replace("+00:00", "Z")
    lookback = (now - datetime.timedelta(days=cfg.get("lookbackDays", 90))).isoformat().replace("+00:00", "Z")
    return from_, lookback


def main(connector, collect):
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=f"{connector} connector (read-only)")
    parser.add_argument("--out", default=None)
    parser.add_argument("--period", type=int, default=None, help="days, default from config")
    parser.add_argument("--config", default=None)
    args = parser.parse_args()
    cfg = config.load(args.config)
    from_, lookback = window(cfg, args.period)
    out = args.out or os.path.join(config.data_dir(), f"{connector}.json")
    try:
        obj = collect(cfg, from_, lookback)
    except Exception as exc:  # a failed connector still writes its envelope
        obj = envelope.failed(connector, from_, lookback, exc)
    errors = schema.validate_connector(obj, connector)
    if errors:
        obj = envelope.failed(connector, from_, lookback, "schema: " + "; ".join(errors[:5]))
    envelope.write(out, obj)
    print(f"{connector}: {obj['status']} · {len(obj['items'])} items · {out}")
    return 0 if obj["status"] == "ok" else 1
