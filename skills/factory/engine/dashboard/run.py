"""Build the dashboard: validate the four connector JSON files, combine, render. No network, no git."""
import argparse
import datetime
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dashboard import combine, render  # noqa: E402
from factory import config, envelope, schema  # noqa: E402

CONNECTORS = ("jira", "git", "speccen", "azdo")


def load_data(data_dir, now, max_age_hours):
    """{connector: envelope or None}, plus the reasons a source is stale."""
    data, reasons = {}, {}
    for name in CONNECTORS:
        path = os.path.join(data_dir, f"{name}.json")
        if not os.path.exists(path):
            data[name], reasons[name] = None, "missing"
            continue
        try:
            obj = envelope.read(path)
        except ValueError as exc:
            data[name], reasons[name] = None, f"not valid JSON: {exc}"
            continue
        errors = schema.validate_connector(obj, name)
        read_at = combine.parse_time(obj.get("readAt"))
        if errors:
            data[name], reasons[name] = None, "schema: " + "; ".join(errors[:3])
        elif obj["status"] != "ok":
            data[name], reasons[name] = None, f"failed: {obj.get('error')}"
        elif not read_at or now - read_at > datetime.timedelta(hours=max_age_hours):
            data[name], reasons[name] = None, f"older than {max_age_hours} h"
        else:
            data[name] = obj
    return data, reasons


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Build the Software Factory Dashboard")
    parser.add_argument("--data", default=None, help="default: data/ next to the config")
    parser.add_argument("--out", default=None, help="default: dashboard/ next to the config")
    parser.add_argument("--period", type=int, default=None, help="days (default from config)")
    parser.add_argument("--max-age", type=float, default=6.0, help="hours before a data set is stale")
    parser.add_argument("--config", default=None)
    args = parser.parse_args(argv)
    cfg = config.load(args.config)
    args.data = args.data or config.data_dir()
    args.out = args.out or config.dashboard_dir()
    if args.period:
        cfg["periodDays"] = args.period
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    data, reasons = load_data(args.data, now, args.max_age)
    snapshot = combine.combine(data, cfg, now)
    snapshot["staleReasons"] = reasons
    errors = schema.validate(snapshot, schema.load("snapshot"))
    if errors:
        print("snapshot invalid: " + "; ".join(errors[:5]))
        return 2
    os.makedirs(args.out, exist_ok=True)
    envelope.write(os.path.join(args.out, "snapshot.json"), snapshot)
    with open(os.path.join(args.out, "index.html"), "w", encoding="utf-8") as f:
        f.write(render.render(snapshot))
    k = snapshot["kpis"]
    print(f"dashboard: backlog {k['backlog']} · iteration {k['iteration']} · released {k['released']} · "
          f"on PRD {k['onPrd']} · needs team {len(snapshot['needsTeam'])} · stale {reasons or 'none'}")
    print(os.path.join(args.out, "index.html"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
