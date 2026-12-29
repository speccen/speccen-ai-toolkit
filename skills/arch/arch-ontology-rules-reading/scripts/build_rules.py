#!/usr/bin/env python3
"""Check the rules that an agent wrote after it read a codebase, and make their pages.

    python build_rules.py <codebase> [--root <repo-root>] [--update]

Reads <repo-root>/.speccen/architecture/ontology/rules/<codebase>/rules.txt, finds the line of each proof (skills/arch/proof.py),
and writes next to it:
    rules.json    the rules and differences (format speccen.ontology.rules-reading/1)
    rules.md      the same for agents and for the git website
    view.html     the same for people
    sources.json  the hashes of what was read, for ontology_status.py
and rewrites the ontology's index.md with every layer. It never writes rules.txt, and never runs or changes the source.

With --update, a rule or difference whose proof is gone stays, with the mark "check again".

Exit codes: 0 written, 1 errors in rules.txt or a proof that is gone (nothing is written), 2 usage error or no rules.txt,
3 written, with at least one mark "check again" (only with --update), 4 a configuration value would have been written.
"""

import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parent.parent
FORMAT = "speccen.ontology.rules-reading/1"
CONCLUSIONS = ("code", "comment", "unused")
FORMS = {"rule": "rule | <what the code does> | <proof>",
         "diff": "diff | <key> | <title> | <conclusion> | <the comment or name says> | <the code does> | <effect> | <proof of the comment> | <proof of the code>",
         "closed": "closed | <key> | <reason>"}
LAST_PART = {"rule": "rule", "diff": "issue"}  # the name of the optional last part


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PROOF = _load(ARCH / "proof.py", "proof_for_rules")
VALUES = _load(ARCH / "config_values.py", "config_values_for_rules")
INDEX = _load(ARCH / "ontology_index.py", "ontology_index_for_rules")
SETTINGS = _load(ARCH / "architecture_settings.py", "architecture_settings_for_rules")
LINKS = _load(ARCH / "ontology_links.py", "ontology_links_for_rules")
SOURCES = _load(ARCH / "ontology_sources.py", "ontology_sources_for_rules")
COMPONENTS = _load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_for_rules")
SCAN = _load(ARCH / "arch-ontology-components" / "scripts" / "scan_csharp.py", "scan_csharp_for_rules")
RENDER = _load(HERE / "render_rules.py", "render_rules")


class Fail(Exception):
    """The build stops. `problems` is the list for the person or the agent; no file changed."""

    def __init__(self, problems, code=1):
        super().__init__("\n".join(problems))
        self.problems, self.code = problems, code


# --- rules.txt ---

def _record(line):
    """(kind, its parts, its optional last part or None) of a line. ValueError says what is wrong with it."""
    if line == "##" or line.startswith("## "):
        name = " ".join(line[2:].split())
        if not name:
            raise ValueError("a subject has a name: `## <subject>`")
        return "subject", [name], None
    kind, *parts = (" ".join(p.split()) for p in line.split(" | "))
    if kind not in FORMS:
        raise ValueError("unknown line; a line starts with `## `, `rule | `, `diff | ` or `closed | `")
    count, last = FORMS[kind].count(" | "), None
    if kind in LAST_PART and len(parts) == count + 1:
        name, _, last = parts.pop().partition(": ")
        if name != LAST_PART[kind] or not last or " " in last:
            raise ValueError(f"the last part of a `{kind}` line has the form `{LAST_PART[kind]}: <{'id' if kind == 'rule' else 'key'}>`")
    if len(parts) != count:
        raise ValueError(f"{len(parts) + 1} parts and not {count + 1}; the form is `{FORMS[kind]}`, and a text has no ` | `")
    if not all(parts):
        raise ValueError("a part is empty")
    if kind != "rule" and " " in parts[0]:
        raise ValueError("a key has no space")
    if kind == "diff" and parts[2] not in CONCLUSIONS:
        raise ValueError(f"unknown conclusion; use {', '.join(CONCLUSIONS)}")
    return kind, parts, last


def _records(text):
    """(line number, the record or its ValueError) for each line that is not empty."""
    for n, line in enumerate(re.split(r"\r\n|\n|\r", text), 1):
        if line.strip():
            try:
                yield n, _record(line.strip())
            except ValueError as e:
                yield n, e


def _read(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as e:
        raise Fail([f"{path} cannot be read as UTF-8: {e}"], 2)


def _keys_of_others(folder):
    """{key: "its codebase and line"} for the differences and the closed keys of all other codebases."""
    out = {}
    for path in sorted(folder.parent.glob("*/rules.txt")):
        if path.parent.name != folder.name:
            for n, record in _records(_read(path)):
                if not isinstance(record, ValueError) and record[0] in ("diff", "closed"):
                    out.setdefault(record[1][0].casefold(), f"{path.parent.name}/rules.txt:{n}" + (", closed" if record[0] == "closed" else ""))
    return out


def read_rules(text, others, reader, known_rules, update):
    """(the content of rules.json without its head, the problems, the warnings). A problem is (line, text)."""
    subjects, rules, differences, closed, problems, warnings, keys, ids = [], [], [], [], [], [], {}, set()
    subject = None

    def proof(n, text, which):
        out = {"proof": text, "path": text.partition(" ~ ")[0].strip(), "line": None, "gone": None}
        try:
            hit = reader.find(text)
        except PROOF.Wrong as e:
            problems.append((n, f"{which}: {e}"))
            return out
        if hit["gone"] and not update:
            problems.append((n, f"{which} is gone: {hit['gone']}"))
        if hit["warning"]:
            warnings.append((n, f"{which}: {hit['warning']}"))
        return {**out, **{k: hit[k] for k in ("path", "line", "gone")}}

    for n, record in _records(text):
        if isinstance(record, ValueError):
            problems.append((n, str(record)))
            continue
        kind, parts, last = record
        if kind == "subject":
            subject = parts[0]
            if subject not in subjects:
                subjects.append(subject)
            continue
        if kind != "closed" and subject is None:
            problems.append((n, "a rule or a difference is below a subject: `## <subject>`"))
        if kind == "rule":
            rule_id = "read:" + hashlib.sha1(f"{subject}\n{parts[0]}".encode("utf-8")).hexdigest()[:8]
            if rule_id in ids:
                problems.append((n, "this subject has the same rule two times"))
            ids.add(rule_id)
            if last and last not in known_rules:
                warnings.append((n, f"the rule `{last}` is not in the domain or behaviour layer of this codebase"))
            rules.append({"id": rule_id, "subject": subject, "text": parts[0], "provenance": "inferred", "rule_id": last, "proof": proof(n, parts[1], "the proof")})
            continue
        key = parts[0]
        earlier = keys.get(key.casefold()) or others.get(key.casefold())
        if earlier:
            problems.append((n, f"the key {key} is used before ({earlier}); a key is never used again"))
        keys.setdefault(key.casefold(), f"rules.txt:{n}" + (", closed" if kind == "closed" else ""))
        if kind == "closed":
            closed.append({"key": key, "reason": parts[1]})
            continue
        differences.append({"key": key, "subject": subject, **dict(zip(("title", "conclusion", "comment_says", "code_does", "effect"), parts[1:6])),
                            "issue": last, "provenance": "inferred", "comment_proof": proof(n, parts[6], "the proof of the comment"),
                            "code_proof": proof(n, parts[7], "the proof of the code")})
    counts = {"subjects": len(subjects), "rules": len(rules), "differences": len(differences),
              **{c: sum(d["conclusion"] == c for d in differences) for c in CONCLUSIONS}, "closed": len(closed),
              "check_again": sum(bool(r["proof"]["gone"]) for r in rules) + sum(bool(d["comment_proof"]["gone"] or d["code_proof"]["gone"]) for d in differences)}
    return {"counts": counts, "subjects": subjects, "rules": rules, "differences": differences, "closed": closed}, problems, warnings


# --- configuration values: the rule of the other layers, without a scan of the code ---

def _walk(root):
    for folder, names, files in os.walk(root):
        names[:] = sorted(n for n in names if n not in SCAN.SKIP)
        yield pathlib.Path(folder), files


def _settings_values(root):
    out = {"keys": [], "values": []}
    for folder, files in _walk(root):
        for name in files:
            if re.fullmatch(r"appsettings.*\.json", name, re.IGNORECASE):
                try:
                    SCAN._config(json.loads((folder / name).read_text(encoding="utf-8-sig")), "", out)
                except (OSError, ValueError):
                    continue
    return set(out["values"])


def _code_names(root):
    """The folders and the declared namespaces: public facts of the code."""
    root, out = root.resolve(), {root.resolve().name}
    for folder, files in _walk(root):
        out |= set(folder.relative_to(root).parts)
        for name in files:
            if name.endswith(".cs"):
                out |= set(re.findall(r"^\s*namespace\s+([\w.]+)", (folder / name).read_text(encoding="utf-8-sig", errors="replace"), re.MULTILINE))
    return out


def _secrets(root, text):
    """The values that no output can have. The code is read only when a value looks like one of its names."""
    values = _settings_values(root)
    secrets = COMPONENTS.secret_fragments(values)
    return COMPONENTS.secret_fragments(values, _code_names(root)) if VALUES.found(text, secrets) else secrets


# --- the layer ---

def _json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except ValueError as e:
        raise Fail([f"{path} is not valid JSON ({e}); build that layer again"], 2)


def _rule_links(onto, codebase, targets):
    """{the id of a domain or behaviour rule: (its layer, a link to its place in the view or None)}"""
    out = {}
    for layer in ("domain", "behaviour"):
        doc = _json(onto / layer / codebase / f"{layer}.json")
        view = (onto / layer / codebase / "view.html").read_text(encoding="utf-8") if layer in targets else ""
        for r in doc.get("rules", []):
            here = f'id="{RENDER.escape(LINKS.anchor("r", r["id"]))}"' in view
            out.setdefault(r["id"], (layer, LINKS.href(targets[layer], "r", r["id"]) if here else None))
    return out


def write_layer(onto, name, root, update=False, settings=None):
    """Check rules/<name>/rules.txt and write the layer. Returns (the model, the warnings, the written paths).
    `root` is where a proof path starts; `settings` is the folder with the appsettings files, the root when it is not given."""
    onto, root = pathlib.Path(onto), pathlib.Path(root)
    folder = onto / "rules" / name
    source = folder / "rules.txt"
    if name in ("", ".", "..") or re.search(r"[/\\]", name) or not source.is_file():
        raise Fail([f"there is no {source}; write the rules first"], 2)
    text = _read(source)
    secrets = _secrets(pathlib.Path(settings) if settings else root, f"{text}\n{name}")
    if VALUES.found(text, secrets):
        lines = [f"rules.txt:{n}" for n, line in enumerate(re.split(r"\r\n|\n|\r", text), 1) if VALUES.found(line, secrets)]
        raise Fail([f"{x}: this line has a configuration value; write what it is, and not the value" for x in lines]
                   or ["rules.txt: a text over more than one line is a configuration value"], 4)
    components = _json(onto / "components" / name / "components.json")
    targets = LINKS.view_targets(onto, name, components.get("data_store"))
    targets.pop("rules", None)
    links = _rule_links(onto, name, targets)
    content, problems, warnings = read_rules(text, _keys_of_others(folder), PROOF.Reader(root), links, update)
    warnings = [f"rules.txt:{n}: {x}" for n, x in warnings]
    if problems:
        raise Fail([f"rules.txt:{n}: {x}" for n, x in sorted(problems)])
    model = {"format": FORMAT, "codebase": components.get("codebase") or name, **content}
    files = {"rules.json": json.dumps(model, indent=1, ensure_ascii=False) + "\n", "rules.md": RENDER.markdown(model, links, name), "view.html": RENDER.view(model, links, targets)}
    for file, out in files.items():
        if VALUES.found(VALUES.without_own_paths(out, (name, components.get("data_store"))), secrets):
            raise Fail([f"{file} would contain a configuration value; nothing was written"], 4)
    files["sources.json"] = SOURCES.text(SOURCES.record("rules", onto, name, root), files["rules.json"])
    for file, out in files.items():
        (folder / file).write_bytes(out.encode("utf-8"))  # the same bytes on each computer
    (onto / "index.md").write_bytes(INDEX.build_index(onto).encode("utf-8"))
    return model, warnings, [folder / f for f in files] + [onto / "index.md"]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check rules.txt of a codebase and write rules.json, rules.md and view.html.")
    parser.add_argument("codebase", help="the name of the folder under .speccen/architecture/ontology/rules/")
    parser.add_argument("--root", default=".", help="the root of the repository (default: this folder)")
    parser.add_argument("--update", action="store_true", help='keep a rule whose proof is gone, with the mark "check again"')
    parser.add_argument("--ontology", help="for update_architecture.py: read and write the layers in this folder, and not in the root")
    args = parser.parse_args(argv)
    onto = pathlib.Path(args.ontology or pathlib.Path(args.root) / ".speccen" / "architecture" / "ontology")
    try:
        model, warnings, written = write_layer(onto, args.codebase, args.root, args.update)
    except Fail as e:
        print(f"error: nothing was written, {len(e.problems)} to correct" if e.code == 1 else "error: nothing was written", file=sys.stderr)
        print("\n".join(e.problems), file=sys.stderr)
        return e.code
    for x in warnings + ([] if args.ontology else SETTINGS.after_build(args.root)):
        print(f"warning: {x}", file=sys.stderr)
    c = model["counts"]
    print(f"{model['codebase']}: {c['subjects']} subjects, {c['rules']} rules, {c['differences']} differences ({', '.join(f'{c[k]} {k}' for k in CONCLUSIONS)}), "
          f"{c['closed']} closed, {c['check_again']} to check again")
    for path in written:
        print(path)
    print(INDEX.store_line(onto))
    return 3 if c["check_again"] else 0


if __name__ == "__main__":
    sys.exit(main())
