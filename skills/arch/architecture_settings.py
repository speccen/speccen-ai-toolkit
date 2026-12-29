#!/usr/bin/env python3
"""What an update without a person must know: `.speccen/architecture/settings.json` (update_architecture.py reads it).

    {"format": "speccen.architecture.settings/1",
     "toolkit_version": the version that built the layers,
     "data_stores": [{"name", "engine", "connection_env": the NAME of the variable with the connection string, never its value; or null}],
     "codebases": [{"name", "source", "exclude", "taxonomy", "data_store"}]}

`name` of a data store is its folder; paths start at the root of the repository. The build scripts add an entry that is missing. They never
change an entry or the version: from then on the file belongs to the person. Standard library only.
"""

import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
FORMAT = "speccen.architecture.settings/1"
ENGINES = ("sqlserver", "postgresql")


class Wrong(Exception):
    """The settings cannot be used. The message has no value of the file: a person can put a connection string in the wrong place."""


def path(root):
    return pathlib.Path(root) / ".speccen" / "architecture" / "settings.json"


def toolkit_version():
    """The version of this toolkit, or None when the skills are installed without the plugin file."""
    try:
        return json.loads((HERE.parents[1] / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("version")
    except (OSError, ValueError):
        return None


def slug(name):
    """The folder of a codebase, as the build scripts make it."""
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")


def _text(entry, key, what, empty=False):
    value = entry.get(key)
    if not (empty and value is None) and (not isinstance(value, str) or not value.strip()):
        raise Wrong(f"settings.json: `{key}` of {what} must be a text" + (" or null" if empty else ""))


def read(root):
    """The settings, or None when there is no file."""
    file = path(root)
    if not file.is_file():
        return None
    try:
        doc = json.loads(file.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        raise Wrong(f"settings.json is not valid JSON (line {getattr(e, 'lineno', '?')})")
    if not isinstance(doc, dict) or doc.get("format") != FORMAT:
        raise Wrong(f"settings.json does not have the format {FORMAT}")
    for key in ("data_stores", "codebases"):
        if not isinstance(doc.setdefault(key, []), list) or not all(isinstance(x, dict) for x in doc[key]):
            raise Wrong(f"settings.json: `{key}` must be a list of objects")
        for n, x in enumerate(doc[key], 1):
            _text(x, "name", f"number {n} in `{key}`")
        names = [slug(x["name"]) for x in doc[key]]
        if len(set(names)) < len(names) or "" in names:
            raise Wrong(f"settings.json: two entries in `{key}` have the same name, or a name gives no folder")
    for n, x in enumerate(doc["data_stores"], 1):
        if x.get("engine") not in ENGINES:
            raise Wrong(f"settings.json: `engine` of data store number {n} must be one of {', '.join(ENGINES)}")
        if x.get("connection_env") is not None and not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", str(x["connection_env"])):
            raise Wrong(f"settings.json: `connection_env` of data store number {n} must be the name of an environment variable, never a connection string")
    for n, x in enumerate(doc["codebases"], 1):
        _text(x, "source", f"codebase number {n}")
        for key in ("taxonomy", "data_store"):
            _text(x, key, f"codebase number {n}", empty=True)
        if not isinstance(x.setdefault("exclude", []), list) or not all(isinstance(p, str) and p for p in x["exclude"]):
            raise Wrong(f"settings.json: `exclude` of codebase number {n} must be a list of patterns")
    return doc


def write(root, doc):
    path(root).write_bytes((json.dumps(doc, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))


def _add(root, key, entry):
    """Add the entry when there is none with this name. Returns the entry that is in the file."""
    doc = read(root) or {"format": FORMAT, "toolkit_version": toolkit_version(), "data_stores": [], "codebases": []}
    have = next((x for x in doc[key] if slug(x["name"]) == slug(entry["name"])), None)
    if have is None:
        doc[key].append(entry)
        write(root, doc)
    return have or entry


def codebase(name, sources, taxonomy=False):
    """The entry of a codebase, from the record of its components layer (sources.json). `taxonomy`: it was built with an own taxonomy file."""
    if not sources.get("source_root"):
        raise Wrong(f"{name} is not in settings.json: its source folder is outside this repository, or its name is a configuration value. Add it by hand for an update")
    own = (sources.get("taxonomy") or {}).get("path")
    if taxonomy and not own:
        raise Wrong(f"{name} is not in settings.json: its taxonomy file is outside this repository, or its name is a configuration value. Add it by hand for an update")
    stores = [m.split("/")[1] for m in sources.get("layers", {}) if m.startswith("data-stores/")]
    return {"name": name, "source": sources["source_root"], "exclude": list(sources.get("exclude") or []), "taxonomy": own, "data_store": stores[0] if stores else None}


def differs(entry, sources):
    """The settings of a codebase that are not those of its last build."""
    try:
        built = codebase(entry["name"], sources)
    except Wrong:
        return ["source"]  # the place is not stored, so nobody can say that it is the same
    norm = lambda key, x: pathlib.PurePosixPath(x.replace("\\", "/")).as_posix() if key in ("source", "taxonomy") and x else x
    return [k for k in ("source", "exclude", "taxonomy", "data_store") if norm(k, entry.get(k)) != norm(k, built[k])
            and not (k == "data_store" and entry.get(k) is None)]  # null: the build takes the only store that there is


def after_build(root, name=None, sources=None, taxonomy=False, store=None):
    """The build scripts call this at their end. Returns warnings; the layer is written, so nothing here stops the build."""
    out = []
    try:
        if sources:
            entry = _add(root, "codebases", codebase(name, sources, taxonomy))
            other = differs(entry, sources)
            if other:
                out.append(f"settings.json has another value for {', '.join(other)} of {name}; the next update uses that one")
        if store:
            _add(root, "data_stores", {**store, "connection_env": store.get("connection_env")})
        doc = read(root)
        now = toolkit_version()
        if doc and now and doc.get("toolkit_version") != now:
            out.append(f"settings.json is for toolkit version {doc.get('toolkit_version')}, and this is {now}; `update_architecture.py --accept-version` builds all layers with this version")
    except (Wrong, OSError) as e:
        out.append(str(e) if isinstance(e, Wrong) else "settings.json could not be written")
    return out
