#!/usr/bin/env python3
"""The C# enums of all codebases of the ontology, for the code lists of the data meaning layer. Also those that the components layer leaves out.

    read(root, onto, names)   -> {name as it was asked: [{"name": full name, "path", "line", "members": [[name, value]]}]}, in the order of the full names;
                                 also for the short name of each of them
    digest(found)             -> one hash over that, for ontology_status.py
    differences(one, other)   -> what `other` has more, less or with another value: ["+ New = 7", "- Closed = 6"]

A name is a short name (`OrderState`), or a longer end of the full name (`Shop.OrderState`). It reads the source folder of each components layer
(sources.json), without the files that this layer leaves out; the complete repository when there is no components layer. A value is a number, the
text of the code when it is a calculation with other members, or None for a member after such a text. Standard library only.
"""

import hashlib
import importlib.util
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SCAN = _load(HERE / "arch-ontology-components" / "scripts" / "scan_csharp.py", "scan_csharp_for_enums")
NUMBER = r"-?(?:0[xX][0-9a-fA-F]+|\d+)"


def _folders(root, onto):
    """[(source folder, the patterns of files that are left out)]"""
    out = []
    for path in sorted((pathlib.Path(onto) / "components").glob("*/sources.json")):
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if doc.get("source_root") and (root / doc["source_root"]).is_dir():
            out.append((root / doc["source_root"], doc.get("exclude") or []))
    return out or [(root, [])]


def _value(text, before):
    """The value of a member. `before` is the value of the member above it: -1 for the first one, None when it is not known."""
    if text is None:
        return None if before is None or isinstance(before, str) else before + 1
    text = " ".join(text.split())
    if re.fullmatch(NUMBER, text):
        return int(text, 0) if not re.fullmatch(r"-?0\d+", text) else int(text)
    shift = re.fullmatch(rf"({NUMBER}) << (\d{{1,2}})", text)
    return int(shift[1], 0) << int(shift[2]) if shift else text


def _members(body):
    out, parts, depth, start = [], [], 0, 0
    for i, c in enumerate(body):
        depth += (c in "([{") - (c in ")]}")
        if c == "," and not depth:
            parts.append(body[start:i])
            start = i + 1
    before = -1
    for part in [*parts, body[start:]]:
        m = re.fullmatch(rf"@?({SCAN.IDENT})\s*(?:=\s*(.+))?", SCAN.ATTRIBUTE_BLOCK.sub("", part).strip(), re.S)
        if m:
            before = _value(m[2], before)
            out.append([m[1], before])
    return out


def _sources(root, folder, exclude, listed):
    """The C# files of a source folder. `listed` has the files of the repository (proof.Reader.files), which is faster than a walk through the folders."""
    try:
        at = folder.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        at = None
    if listed is None or at is None:
        return SCAN.files(folder, "*.cs", exclude)[0]
    start, patterns = "" if at == "." else f"{at}/", [SCAN._pattern(x) for x in exclude]
    rels = [p[len(start):] for p in listed if p.startswith(start) and p.endswith(".cs")]
    return [folder / r for r in rels if not SCAN.SKIP & set(r.split("/")) and not any(x.fullmatch(r) for x in patterns)]


def read(root, onto, names, listed=None):
    root, short = pathlib.Path(root), {n.rpartition(".")[2] for n in names}
    found, seen = [], set()
    if short:
        wanted = re.compile(rf"\benum\s+(?:{'|'.join(map(re.escape, sorted(short)))})\b".encode())
        for folder, exclude in _folders(root, onto):
            for path in _sources(root, folder, exclude, listed):
                at = path.resolve()
                if at in seen or not path.is_file() or not wanted.search(path.read_bytes()):
                    continue
                seen.add(at)
                src = SCAN.Source(folder, path)
                src.struct = re.sub(r"(?m)^[ \t]*#[^\n]*", lambda m: " " * len(m[0]), src.struct)  # `#pragma` can be between the name and the `{`
                spans = SCAN._namespaces(src)
                for m in SCAN.ENUM_DECL.finditer(src.struct):
                    if m["name"] in short:
                        space = SCAN._namespace_at(spans, m.start())
                        try:
                            shown = at.relative_to(root.resolve()).as_posix()
                        except ValueError:  # a repository beside this one
                            shown = None
                        found.append({"name": f"{space}.{m['name']}" if space else m["name"], "path": shown, "line": src.line(m.start("name")),
                                      "members": _members(src.struct[m.end():SCAN.match_brace(src.struct, m.end() - 1)])})
    found.sort(key=lambda e: (e["name"], e["path"] or "", e["line"]))
    return {n: [e for e in found if f".{e['name']}".endswith(f".{n}")] for n in sorted({*names, *short})}


def digest(found):
    return hashlib.sha256(json.dumps(found, sort_keys=True).encode("utf-8")).hexdigest()


def text(member):
    name, value = member
    return name if value is None else f"{name} = {value}"


def differences(one, other):
    a, b = [text(m) for m in one["members"]], [text(m) for m in other["members"]]
    return [f"+ {x}" for x in b if x not in a] + [f"- {x}" for x in a if x not in b]
