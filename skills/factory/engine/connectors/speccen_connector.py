"""speccen connector: bundles per Jira key, read from the tracked branches via git. Read-only."""
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from connectors import gitcmd, git_connector  # noqa: E402
from factory import envelope, keys  # noqa: E402

PHASES = [  # (number, name as written in STATE.md / log.md)
    (1, "FEATURE ANALYSIS"), (2, "CODE ANALYSIS"), (3, "COMPLIANCE"), (4, "SPECIFICATION"),
    (5, "IMPLEMENTATION"), (6, "CLOSE-OUT"), (7, "RETROSPECTIVE"), (8, "REFERENCE"),
]
BUNDLES = ".speccen/bundles/"
FILES = ("STATE.md", "log.md", "speccen-config.yaml")
LOG_ENTRY = re.compile(r"^- \*\*(\d{1,2}):(\d{2}) — ([^*]+)\*\*")
MODE = re.compile(r"^\s*mode:\s*(gated|autonomous)\b", re.MULTILINE)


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


def parse_log(text):
    """First time each phase appears in log.md, oldest first. log.md times are Brussels local time."""
    first, day = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            try:
                day = datetime.date.fromisoformat(line[3:13])
            except ValueError:
                day = None
            continue
        m = LOG_ENTRY.match(line)
        if day and m:
            number = phase_number(m.group(3))
            if number:
                off = _brussels_offset(day)
                at = f"{day.isoformat()}T{int(m.group(1)):02d}:{m.group(2)}:00{off[:3]}:{off[3:]}"
                if number not in first or at < first[number]:
                    first[number] = at
    return [{"phase": n, "at": first[n]} for n in sorted(first)]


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


def collect(repo, cfg, from_, lookback_from, namespace="refs/remotes/origin", fetch=True):
    if fetch:
        gitcmd.run(repo, "fetch", "--prune", "--quiet", "origin")
    bundles, unkeyed = {}, []
    kp = keys.from_config(cfg)
    for name, _role, _head, ref in git_connector.list_branches(repo, cfg, namespace):
        listing = gitcmd.run(repo, "ls-tree", "-r", ref, "--", ".speccen/")
        files, default_mode = {}, "gated"
        for line in listing.splitlines():
            meta, path = line.split("\t", 1)
            sha = meta.split()[2]
            if path == ".speccen/speccen-config.yaml":
                files[("__default__", "speccen-config.yaml")] = sha
            elif path.startswith(BUNDLES):
                parts = path[len(BUNDLES):].split("/")
                if len(parts) == 2 and parts[1] in FILES:
                    files[(parts[0], parts[1])] = sha
                elif len(parts) >= 2 and parts[1].startswith("phase-07"):
                    files.setdefault((parts[0], "__retro__"), "x")
        blobs = _read_blobs(repo, sorted({s for k, s in files.items() if k[1] != "__retro__"}))
        default_cfg = blobs.get(files.get(("__default__", "speccen-config.yaml")), "")
        m = MODE.search(default_cfg)
        default_mode = m.group(1) if m else default_mode
        for folder in sorted({k[0] for k in files if k[0] != "__default__"}):
            state_text = blobs.get(files.get((folder, "STATE.md")))
            if state_text is None:
                continue
            state = parse_state(state_text)
            m = MODE.search(blobs.get(files.get((folder, "speccen-config.yaml")), ""))
            found = keys.extract_keys(folder.split(".")[0], kp)
            record = {
                "key": found[0] if found else None,
                "bundle": folder,
                "title": folder.split(".", 1)[-1].replace("_", " "),
                "branches": [name],
                "mode": m.group(1) if m else default_mode,
                "phaseHistory": parse_log(blobs.get(files.get((folder, "log.md")), "")),
                "retrospective": (folder, "__retro__") in files or state["phase"] == 7,
                **state,
            }
            current = bundles.get(folder)
            if current is None:
                bundles[folder] = record
            else:
                branches = current["branches"] + [name]
                if record["phase"] > current["phase"]:
                    bundles[folder] = record
                bundles[folder]["branches"] = branches
    items = []
    for record in bundles.values():
        if record["key"]:
            items.append(record)
        else:
            record.pop("key")
            unkeyed.append(record)
    items.sort(key=lambda r: (r["key"], r["bundle"]))
    return envelope.make("speccen", from_, lookback_from, items, unkeyed)


if __name__ == "__main__":
    from connectors import common
    sys.exit(common.main("speccen", lambda cfg, f, lb: collect(cfg["repoPath"], cfg, f, lb)))
