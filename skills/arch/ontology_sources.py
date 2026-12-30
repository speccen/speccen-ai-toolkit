#!/usr/bin/env python3
"""What a layer of the system ontology was built from: `sources.json`, beside the main file of each layer that is read from code.

    record(layer, onto, name, root, ...) -> the record; the command makes it before it writes the layer
    text(record, main)                   -> the content of sources.json, with the hash of the layer's main file
    changes(record, ...)                 -> what is not the same now (ontology_status.py)

The file has only hashes, and paths of the repository. It has no content of a file, and no hash of a settings file: only `*.cs` files
count as source, and the `*.ts` and `*.html` files of a frontend (frontend_files.py). Each hash is over the content with LF line ends, so a checkout with CRLF gives the same hash. A path that is
also a configuration value is there as the hash of the path. Standard library only.

    {"format": "speccen.ontology.sources/1",
     "output_sha256": the main file of this layer, for example components.json,
     "source_root": the source folder, relative to the root of the repository; null when it is in neither this repository nor one beside it,
     "exclude": the patterns of files that are left out,
     "source_sha256": one hash over the sorted list of path and hash of each source file, "source_files": how many,
     "files": {path: hash}, in the components and the frontend layer only; the later layers of a codebase read the same files,
     "layers": {the main file of a layer that this layer read: hash, or null when it was not there},
     "inputs": {a file of a person or an agent beside the main file: hash, or null when it was not there},
     "enums_sha256": one hash over the enums that the code lists of the data meaning layer name,
     "routes_sha256": one hash over the routes of the controller actions that the frontend layer compares with (backend_routes.py),
     "taxonomy": {"path", "sha256"} of an own taxonomy file in this repository or one beside it}
"""

import hashlib
import importlib.util
import json
import os
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
FORMAT = "speccen.ontology.sources/1"
FILE = "sources.json"
# What each layer reads beside the source. The names of the layers and their main files are those of ontology_index.LAYERS.
READS = {
    "components": {"layers": (), "inputs": ("certified.json", "classification.json"), "store": True, "source": True},
    "domain": {"layers": ("components",), "inputs": ("certified.json", "proposals.json"), "store": True, "source": True},
    "behaviour": {"layers": ("components", "domain"), "inputs": ("certified.json", "proposals.json"), "store": True, "source": True},
    "frontend": {"layers": ("components",), "inputs": (), "store": False, "source": True},
    "rules": {"layers": ("domain", "behaviour"), "inputs": ("rules.txt",), "store": False, "source": False},
    "data-meaning": {"layers": ("data-stores",), "inputs": ("areas.txt", "owners.txt", "codelists.txt", "notes.txt", "versions.txt", "codelist-values.json"), "store": False, "source": False},
    "system-map": {"layers": ("components",), "inputs": ("model.txt", "caches.txt"), "store": False, "source": False},
}


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SCAN = _load(HERE / "arch-ontology-components" / "scripts" / "scan_csharp.py", "scan_csharp_for_sources")
FRONTEND = _load(HERE / "frontend_files.py", "frontend_files_for_sources")
LISTED = ("components", "frontend")  # these layers store the hash of each file


def sha(data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def file_sha(path):
    path = pathlib.Path(path)
    return sha(path.read_bytes()) if path.is_file() else None


def source_files(source, exclude=(), layer=None):
    """{path from the source folder: hash} of the files that the scanners read, in one order on each platform."""
    source = pathlib.Path(source)
    if layer == "frontend":
        settings = FRONTEND.settings(source)
        return {p: file_sha(at) for p, at in FRONTEND.files(source, exclude).items() if p not in settings}
    return dict(sorted((p.relative_to(source).as_posix(), file_sha(p)) for p in SCAN.files(source, "*.cs", exclude)[0] if p.is_file()))


def digest(files):
    return hashlib.sha256("".join(f"{p}\0{h}\n" for p, h in sorted(files.items())).encode("utf-8")).hexdigest()


def key(path):
    """The key of a path that is also a configuration value."""
    return "sha256:" + hashlib.sha256(path.encode("utf-8")).hexdigest()


def _from_root(path, root):
    """The path from the root of the repository, also in a repository beside it; None for another place: its path says how
    a computer is set up."""
    try:
        rel = pathlib.Path(os.path.relpath(pathlib.Path(path).resolve(), pathlib.Path(root).resolve())).as_posix()
    except ValueError:  # another drive
        return None
    return None if rel == ".." or rel.startswith("../..") else rel


def record(layer, onto, name, root, source=None, exclude=(), store=None, taxonomy=None, hidden=lambda text: False, more=None):
    """`name` is the folder of the codebase; `more` has the files of other layers, for a layer that reads each codebase or a data store; `hidden` says that a text has a configuration value."""
    onto, reads, out = pathlib.Path(onto), READS[layer], {"format": FORMAT}
    if reads["source"]:
        files, at = source_files(source, exclude, layer), _from_root(source, root)
        out |= {"source_root": None if at is None or hidden(at) else at, "exclude": list(exclude), "source_sha256": digest(files), "source_files": len(files)}
        if layer in LISTED:
            out["files"] = {key(p) if hidden(p) else p: h for p, h in files.items()}
    mains = [f"{x}/{name}/{x}.json" for x in reads["layers"]] + ([f"data-stores/{store}/schema.json"] if reads["store"] and store else [])
    out["layers"] = {m: file_sha(onto / m) for m in (mains if more is None else more)}
    out["inputs"] = {i: file_sha(onto / layer / name / i) for i in reads["inputs"]}
    if taxonomy:
        at = _from_root(taxonomy, root)
        if at:
            out["taxonomy"] = {"path": key(at) if hidden(at) else at, "sha256": file_sha(taxonomy)}
    return out


def text(record, main):
    """The content of sources.json. `main` is the content of the layer's main file: a later change of only one of the two files shows."""
    return json.dumps({"format": FORMAT, "output_sha256": sha(main.encode("utf-8")), **record}, indent=1, ensure_ascii=False) + "\n"
