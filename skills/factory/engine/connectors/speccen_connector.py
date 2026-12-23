"""speccen connector: bundles per Jira key, read from the tracked branches via git. Read-only."""
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from connectors import gitcmd, git_connector  # noqa: E402
from factory import envelope, keys, modes  # noqa: E402

PHASES = [  # (number, name as written in STATE.md / log.md)
    (1, "FEATURE ANALYSIS"), (2, "CODE ANALYSIS"), (3, "COMPLIANCE"), (4, "SPECIFICATION"),
    (5, "IMPLEMENTATION"), (6, "CLOSE-OUT"), (7, "RETROSPECTIVE"), (8, "REFERENCE"),
]
BUNDLES = ".speccen/bundles/"
FILES = ("STATE.md", "log.md", "speccen-config.yaml")
LOG_ENTRY = re.compile(r"^- \*\*(\d{1,2}):(\d{2})( UTC)?(?: — ([^*]+)|\b[^*]*)\*\*")
IDLE_LIMIT = 30  # minutes: a longer pause between two log entries is idle time


def phase_number(text):
    upper = (text or "").upper()
    for number, name in PHASES:
        if name in upper:
            return number
    return None


def parse_state(text):
    fields = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 2 and cells[0] not in ("Field", "---"):
            fields[cells[0]] = cells[1]
    pending = fields.get("Pending Architect Action")
    return {
        "phase": phase_number(fields.get("Current Phase")) or 0,
        "phaseName": fields.get("Current Phase", ""),
        "phaseStatus": fields.get("Phase Status", ""),
        "lastUpdated": fields.get("Last Updated"),
        "pendingArchitectAction": None if not pending or pending.lower().startswith("none") else pending,
    }


def _brussels_offset(day):
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime(day.year, day.month, day.day, 12, tzinfo=ZoneInfo("Europe/Brussels")).strftime("%z")
    except Exception:
        return "+0100"


def _log_entries(text):
    """(time, phase label or None) of each timed entry, in the order of log.md.

    The times are Brussels local time. Older logs have entries marked UTC or with a start and an end, without a label.
    """
    day = None
    for line in text.splitlines():
        if line.startswith("## "):
            try:
                day = datetime.date.fromisoformat(line[3:13])
            except ValueError:
                day = None
            continue
        m = LOG_ENTRY.match(line)
        if day and m:
            off = "+0000" if m.group(3) else _brussels_offset(day)
            yield f"{day.isoformat()}T{int(m.group(1)):02d}:{m.group(2)}:00{off[:3]}:{off[3:]}", m.group(4)


def parse_log(text):
    """First time each phase appears in log.md, oldest first."""
    first = {}
    for at, label in _log_entries(text):
        number = phase_number(label)
        if number and (number not in first or at < first[number]):
            first[number] = at
    return [{"phase": n, "at": first[n]} for n in sorted(first)]


def idle_limit(cfg):
    """(minutes, ignored): `ignored` is the config's own value, as JSON, when that is not a positive number."""
    value = cfg.get("idleLimitMinutes")
    if value is None:
        return IDLE_LIMIT, None
    if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0:
        return value, None
    return IDLE_LIMIT, json.dumps(value)


def measure_time(text, limit):
    """The time a run took, from all timed entries of its log.md, whatever their order.

    An interval of at most `limit` minutes between two entries is active time, a longer one is idle time; with fewer
    than two entries nothing is measured. `stretches` says when the run was active; an entry with a longer pause on
    both sides is a stretch without length.
    """
    times = sorted(datetime.datetime.fromisoformat(at) for at, _ in _log_entries(text))
    active, idle, stretches = 0, 0, []
    for before, at in zip([None] + times, times):
        minutes = (at - before).total_seconds() / 60 if before else None
        if before and minutes <= limit:
            active += minutes
            stretches[-1]["to"] = at.isoformat()
        else:
            idle += minutes or 0
            stretches.append({"from": at.isoformat(), "to": at.isoformat()})
    measured = len(times) > 1
    return {"activeMinutes": int(active) if measured else None, "idleMinutes": int(idle) if measured else None,
            "stretches": stretches}


def _read_blobs(repo, shas):
    """Read many blobs with one `git cat-file --batch` call."""
    if not shas:
        return {}
    out = gitcmd.run(repo, "cat-file", "--batch", input_text="\n".join(shas) + "\n")
    blobs, pos = {}, 0
    data = out.encode("utf-8")
    while pos < len(data):
        nl = data.index(b"\n", pos)
        header = data[pos:nl].decode().split()
        pos = nl + 1
        if len(header) < 3:
            continue
        size = int(header[2])
        blobs[header[0]] = data[pos:pos + size].decode("utf-8", errors="replace")
        pos += size + 1
    return blobs


def _read_bundles(repo, tree, kp, limit, only=None):
    """{folder: record} of the bundles in `tree`, a branch or a commit; `only` limits them to these folders."""
    listing = gitcmd.run(repo, "ls-tree", "-r", tree, "--", ".speccen/")
    files = {}
    for line in listing.splitlines():
        meta, path = line.split("\t", 1)
        sha = meta.split()[2]
        if path == ".speccen/speccen-config.yaml":
            files[("__default__", "speccen-config.yaml")] = sha
        elif path.startswith(BUNDLES):
            parts = path[len(BUNDLES):].split("/")
            if only is not None and parts[0] not in only:
                continue
            if len(parts) == 2 and parts[1] in FILES:
                files[(parts[0], parts[1])] = sha
            elif len(parts) >= 2 and parts[1].startswith("phase-07"):
                files.setdefault((parts[0], "__retro__"), "x")
    blobs = _read_blobs(repo, sorted({s for k, s in files.items() if k[1] != "__retro__"}))
    project_config = blobs.get(files.get(("__default__", "speccen-config.yaml")), "")
    records = {}
    for folder in sorted({k[0] for k in files if k[0] != "__default__"}):
        state_text = blobs.get(files.get((folder, "STATE.md")))
        if state_text is None:
            continue
        state = parse_state(state_text)
        bundle_config = blobs.get(files.get((folder, "speccen-config.yaml")), "")
        log_text = blobs.get(files.get((folder, "log.md")), "")
        found = keys.extract_keys(folder.split(".")[0], kp)
        records[folder] = {
            "key": found[0] if found else None,
            "bundle": folder,
            "title": folder.split(".", 1)[-1].replace("_", " "),
            "branches": [],
            "mode": modes.resolve(bundle_config, project_config),
            "phaseHistory": parse_log(log_text),
            "time": measure_time(log_text, limit),
            "retrospective": (folder, "__retro__") in files or state["phase"] == 7,
            **state,
        }
    return records


def _removed_bundles(repo, refs, since, kp, limit):
    """{folder: record} of the bundles deleted from one of these branches after `since`, each in its last version.

    A renamed bundle is not a deleted one.
    """
    if not refs:
        return {}
    out = gitcmd.run(repo, "log", "--stdin", "--full-history", "-M", "--diff-filter=D", "--name-only", "--format=%H",
                     f"--since={since}", "--", f":(glob){BUNDLES}*/log.md", input_text="\n".join(refs) + "\n")
    deleted, commit = {}, None
    for line in out.splitlines():  # newest commit first, each followed by the logs it deleted
        if line.startswith(BUNDLES):
            deleted.setdefault(line[len(BUNDLES):].split("/")[0], commit)
        elif line:
            commit = line
    found = {}
    for commit in set(deleted.values()):
        found.update(_read_bundles(repo, f"{commit}^", kp, limit, {f for f, c in deleted.items() if c == commit}))
    return found


def _longest(*times):
    """Of the times of one bundle in several versions, the one from the most complete log."""
    return max(times, key=lambda time: (time["activeMinutes"] or 0) + (time["idleMinutes"] or 0))


def collect(repo, cfg, from_, lookback_from, namespace="refs/remotes/origin", fetch=True):
    if fetch:
        gitcmd.run(repo, "fetch", "--prune", "--quiet", "origin")
    bundles, unkeyed, refs = {}, [], []
    kp = keys.from_config(cfg)
    limit, ignored = idle_limit(cfg)
    for name, _role, _head, ref in git_connector.list_branches(repo, cfg, namespace):
        refs.append(ref)
        for folder, record in _read_bundles(repo, ref, kp, limit).items():
            record["branches"] = [name]
            current = bundles.get(folder)
            if current is None:
                bundles[folder] = record
            else:
                shared = {"branches": current["branches"] + [name], "time": _longest(current["time"], record["time"])}
                if record["phase"] > current["phase"]:
                    bundles[folder] = record
                bundles[folder].update(shared)
    removed = []
    for folder, record in sorted(_removed_bundles(repo, refs, lookback_from, kp, limit).items()):
        if folder in bundles:  # another branch still has it, maybe in an older version
            bundles[folder]["time"] = _longest(bundles[folder]["time"], record["time"])
        else:
            removed.append(record)
    items = []
    for record in bundles.values():
        if record["key"]:
            items.append(record)
        else:
            record.pop("key")
            unkeyed.append(record)
    items.sort(key=lambda r: (r["key"], r["bundle"]))
    return envelope.make("speccen", from_, lookback_from, items, unkeyed,
                         extra={"removed": removed, "idleLimitMinutes": limit, "idleLimitIgnored": ignored})


if __name__ == "__main__":
    from connectors import common
    sys.exit(common.main("speccen", lambda cfg, f, lb: collect(cfg["repoPath"], cfg, f, lb)))
