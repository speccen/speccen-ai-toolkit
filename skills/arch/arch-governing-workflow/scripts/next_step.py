#!/usr/bin/env python3
"""Say what is missing, old or open in the architecture analysis of a repository, and the next steps in their order.

    python next_step.py look  --root <repo-root> [--json]
    python next_step.py set   --root <repo-root> --layer <layer> [--codebase <name>] --name <subject> --state <done|open|left out> [--reason <text>]
    python next_step.py close --root <repo-root>

look   writes nothing. It reads the layers, their status (ontology_status.py), settings.json and progress.json. It does not scan the source.
set    writes one subject in progress.json. A subject that is left out needs a reason, and is not proposed again.
close  adds the subjects of the rules layer that are not in progress.json yet, and builds the start page.

Only the files of a layer say that the layer exists or is old. progress.json has what they cannot say:

    {"format": "speccen.architecture.progress/1",
     "subjects": [{"layer": "rules", "codebase": "shop", "name": "Lock of an order", "state": "done"},
                  {"layer": "behaviour", "codebase": "shop", "name": "Behaviour layer", "state": "left out", "reason": "Not needed now"}]}

A new layer is one entry in ORDER. Exit codes: 0 done; 1 failed, nothing is written; 2 usage error. Standard library only.
"""

import argparse
import importlib.util
import json
import os
import pathlib
import sys

ARCH = pathlib.Path(__file__).resolve().parents[2]
SKILLS_FOLDER = ARCH


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


UPDATE = _load(ARCH / "update_architecture.py", "update_architecture_for_next")
START = _load(ARCH / "render_start_page.py", "render_start_page_for_next")
STATUS, SETTINGS, TITLES = UPDATE.STATUS, UPDATE.SETTINGS, UPDATE.TITLES

SCRIPT, READING = "a script, some minutes", "reading together, one session"
# (layer, skill, the layer that has one for each of its names, why it is useful, kind of work), in the order in which one layer reads the other
ORDER = (
    ("data-stores", "arch-ontology-data-store", None, "the tables, columns and keys; the later layers link to them. It needs a connection to the database", SCRIPT),
    ("components", "arch-ontology-components", None, "what each component does and uses; all later layers read it. For more than one codebase, start with the smallest", SCRIPT),
    ("domain", "arch-ontology-components-domain", "components", "the states of the data and who can change them", SCRIPT),
    ("behaviour", "arch-ontology-components-behaviour", "components", "what happens in an operation, and when it stops", SCRIPT),
    ("frontend", "arch-ontology-frontend", None, "which screen uses which backend operation. It needs the installed packages of the Angular project", SCRIPT),
    ("rules", "arch-ontology-rules-reading", "components", "the business rules in plain English, and the places where a comment says something else", READING),
    ("data-meaning", "arch-ontology-data-meaning", "data-stores", "what each table is for, and who owns its content", READING),
    ("system-map", "arch-ontology-system-map", None, "one map of the complete system: its parts, the relations between them and their evidence. It is the first page for a new reader", READING),
)
# (part of the data meaning, its key in the JSON, why it is useful, what a table for later does not have)
PARTS = (("areas", "areas", "its tables have no area and no meaning", "area and meaning"), ("owners", "owner_groups", "no owner is written for its tables", "owner group"),
         ("code lists", "code_lists", "nobody compared its small lists with the enums of the code", ""), ("versions", "versions", "nobody wrote which version, status or date makes a row valid", ""))
SKILL_OF = {layer: skill for layer, skill, *_ in ORDER}


def _key(subject):
    return tuple(" ".join(str(subject.get(k) or "").split()).casefold() for k in ("layer", "codebase", "name"))


def _whole(layer, codebase=None):
    """The subject that stands for a complete layer, so that a person can leave it out."""
    return {"layer": layer, **({"codebase": codebase} if codebase else {}), "name": f"{TITLES[layer]} layer"}


def _command(root, option=""):
    return f'{"python" if os.name == "nt" else "python3"} "{(ARCH / "update_architecture.py").as_posix()}" --root "{pathlib.Path(root).as_posix()}"{option}'


def _settings_steps(root, update, exists):
    """(the steps that an update needs first, True when all layers are built again with them)"""
    step = lambda do, run, for_, why: {"do": do, "run": run, "for": for_, "why": why, "work": SCRIPT if do == "script" else "", "subject": None}
    if isinstance(update, SETTINGS.Wrong):
        return [step("person", "", "settings.json", str(update))], False
    if not exists:
        return [], False
    if update is None:
        return [step("script", _command(root, " --init"), "settings.json", "an update without a person needs this file, and it is not there")], False
    now = SETTINGS.toolkit_version()
    try:
        update.ready()
    except UPDATE.Stop as e:
        todo = UPDATE.missing(root)
        if any(not why for _, _, why in todo):
            return [step("script", _command(root, " --init"), "settings.json", str(e))], False
        return [step("person", "", "settings.json", UPDATE.for_a_person(todo) or str(e))], False
    if now and update.settings.get("toolkit_version") != now:
        return [step("script", _command(root, " --accept-version"), "all layers", f"{SETTINGS.version_text(update.settings)}, and this is {now}")], True
    return [], False


def _angular(root):
    """True when the repository has an Angular project."""
    return any(p.endswith("angular.json") and "node_modules/" not in p for p in STATUS.PROOF.Reader(root).files())


def look(root):
    """{"layers", "subjects", "left_out", "not_installed", "next"}; `next` has the steps in order: {"do": script, skill or person, "run", "for", "why", "work", "subject"}."""
    root = pathlib.Path(root)
    arch = root / ".speccen" / "architecture"
    onto = arch / "ontology"
    subjects = START.read_progress(arch)
    left_out = {_key(s) for s in subjects if s["state"] == "left out"}
    try:
        settings = SETTINGS.read(root)
        update = UPDATE.Update(root, settings, None) if settings else None
    except SETTINGS.Wrong as e:
        update = e
    known = update if isinstance(update, UPDATE.Update) else UPDATE.Update(root, {"data_stores": [], "codebases": []}, None)
    names = {layer: known.names(layer) for layer in SKILL_OF}
    status = STATUS.check(root, known.old()) if onto.is_dir() else {"layers": [], "next": []}
    not_installed = [s for s in SKILL_OF.values() if not (SKILLS_FOLDER / s / "SKILL.md").is_file()]

    steps, all_again = _settings_steps(root, update, names["data-stores"] or names["components"])

    def add(layer, for_, why, work, subject):
        if SKILL_OF.get(layer) not in not_installed and (subject is None or _key(subject) not in left_out):
            skill = SKILL_OF.get(layer)
            steps.append({"do": "skill" if skill else "person", "run": f"/speccen:{skill}" if skill else "", "for": for_, "why": why, "work": work, "subject": subject})

    old = [s for s in status["next"] if s["why"] not in (STATUS.GONE, STATUS.MARKED)]
    changed = [f"{r['layer']} {r['name']}: {r['result']}" for r in status["layers"] if r["layer"] != "data-stores" and r["result"] != STATUS.CURRENT]
    if all_again and changed:
        steps[-1]["why"] += f". Also old: {', '.join(changed)}"
    if old and not all_again:
        steps.append({"do": "script", "run": _command(root), "for": ", ".join(f"{UPDATE.LAYER_OF[s['skill']]} {s['name']}" for s in old),
                      "why": "; ".join(dict.fromkeys(f"{UPDATE.LAYER_OF[s['skill']]} {s['name']}: {s['why']}" for s in old)), "work": SCRIPT, "subject": None})
    for r in status["layers"]:
        if r["marks"]:
            n = len(r["marks"])
            add(r["layer"], f"{r['layer']} {r['name']}", f"{n} {'line has' if n == 1 else 'lines have'} the mark \"check again\": the tables changed", READING, None)
        if r["gone"]:
            n = len(r["gone"])
            add(r["layer"], f"{r['layer']} {r['name']}", f"{n} {'proof is' if n == 1 else 'proofs are'} gone: read the code of these {'parts and relations' if r['layer'] == 'system-map' else 'rules'} again", READING, None)
    names = {layer: [*own, *(r["name"] for r in status["layers"] if r["layer"] == layer and r["result"] == STATUS.NOT_BUILT)] for layer, own in names.items()}
    for layer, _, each, why, work in ORDER:
        if not each and not names[layer] and (layer != "frontend" or names["components"] and _angular(root)):
            add(layer, TITLES[layer].lower(), why, work, _whole(layer))
        for codebase in names[each] if each else ():
            if codebase not in names[layer]:
                add(layer, f"{layer} {codebase}", why, work, _whole(layer, codebase))
    for name in names["data-meaning"]:
        doc = known.doc("data-meaning", name)
        for part, key, missing, what in PARTS if doc else ():
            later = len(doc["later"].get(part, ()))
            if doc.get(key) is None or later:
                add("data-meaning", f"{part} of {name}", missing if doc.get(key) is None else f"{later} of {doc['counts']['tables']} tables {'has' if later == 1 else 'have'} no {what} yet", READING,
                    {"layer": "data-meaning", "codebase": name, "name": f"The {part} of the tables"})
    for s in subjects:
        if s["state"] == "open":
            add(s["layer"], ", ".join(str(x) for x in (s["name"], s.get("codebase")) if x), "this subject is open in progress.json", READING, {k: s[k] for k in ("layer", "codebase", "name") if s.get(k)})
    for layer in ("components", "domain", "behaviour"):
        for name in names[layer]:
            doc = known.doc(layer, name)
            gone = doc.get("stale_certifications") or doc.get("stale") or []
            if gone:
                steps.append({"do": "person", "run": "", "for": f"certified.json of {layer} {name}", "why": f"{len(gone)} certified {'id is' if len(gone) == 1 else 'ids are'} no longer in the code",
                              "work": "", "subject": None})
    for layer in ("domain", "behaviour"):
        for name in names[layer]:
            rules = known.doc(layer, name).get("rules", [])
            without = sum(not r.get("statement") for r in rules)
            if without:
                add(layer, f"sentences for {layer} {name}", f"{without} of {len(rules)} rules have no sentence that says what they mean", READING,
                    {"layer": layer, "codebase": name, "name": "Sentences for the rules"})
    return {"layers": [{k: r[k] for k in ("layer", "name", "result", "reasons", "files", "gone", "marks")} for r in status["layers"]], "subjects": subjects,
            "left_out": [s for s in subjects if s["state"] == "left out"], "not_installed": not_installed, "next": steps}


def render(doc):
    lines = ["Layers:"] + ([f"  {r['layer']} {r['name']}: " + ("not checked: that needs a connection to the database" if r["layer"] == "data-stores" else r["result"] + (f" ({len(r['gone'])} {'proof' if len(r['gone']) == 1 else 'proofs'} gone)" if r["gone"] else "")) for r in doc["layers"]] or ["  there is no layer yet"])
    states = [s for s in doc["subjects"] if s["state"] != "left out"]
    label = lambda s: " ".join(str(x) for x in (s["layer"], s.get("codebase")) if x) + f": {s['name']}"
    if states:
        lines += ["", "Subjects:"] + [f"  {s['state']}: {label(s)}" for s in states]
    if doc["left_out"]:
        lines += ["", "Left out:"] + [f"  {label(s)} ({s['reason']})" for s in doc["left_out"]]
    if doc["not_installed"]:
        lines += ["", "Not installed: " + ", ".join(doc["not_installed"])]
    lines += ["", "Next steps, the first one first:"] if doc["next"] else ["", "All is up to date, and nothing is open."]
    for n, s in enumerate(doc["next"], 1):
        lines.append(f"  {n}. {s['for']}: {s['why']}" + (f" [{s['work']}]" if s["work"] else ""))
        lines.append(f"     {s['do']}: {s['run'] or 'correct this file; only a person decides'}")
        if s["subject"]:
            lines.append("     to leave it out: " + " ".join(f'--{k} "{v}"' for k, v in s["subject"].items()))
    return "\n".join(lines)


def put(root, subjects):
    """Write these subjects in progress.json: each one in its place, or at the end."""
    arch = pathlib.Path(root) / ".speccen" / "architecture"
    path = arch / "progress.json"
    have = START.read_progress(arch)  # it refuses a file that it cannot read
    doc = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"format": START.PROGRESS_FORMAT}
    for new in subjects:
        at = next((n for n, s in enumerate(have) if _key(s) == _key(new)), None)
        have = have + [new] if at is None else have[:at] + [new] + have[at + 1:]
    text = (json.dumps({**doc, "subjects": have}, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    if not path.exists() or path.read_bytes().replace(b"\r\n", b"\n") != text:
        arch.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text)


def close(root):
    root = pathlib.Path(root)
    onto = root / ".speccen" / "architecture" / "ontology"
    known = {_key(s) for s in START.read_progress(onto.parent)}
    found = [{"layer": "rules", "codebase": f.parent.name, "name": name, "state": "done"} for f in sorted((onto / "rules").glob("*/rules.json"))
             for name in (STATUS._json(f) or {}).get("subjects", [])]
    new = [s for s in found if _key(s) not in known]
    if new:
        put(root, new)
    if not list(onto.glob("*/*/*.json")) and not (onto / "system-map" / "system-map.json").is_file():
        return ["There is no layer yet, so there is no start page."]
    return [str(START.build(root)), UPDATE.INDEX.store_line(onto)]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Say what is missing, old or open in the architecture analysis, and the next steps.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("look", "set", "close"):
        commands.add_parser(name).add_argument("--root", required=True, help="the root of the repository")
    commands.choices["look"].add_argument("--json", action="store_true", help="print JSON")
    for name, need in (("--layer", True), ("--codebase", False), ("--name", True), ("--reason", False)):
        commands.choices["set"].add_argument(name, required=need)
    commands.choices["set"].add_argument("--state", required=True, choices=START.STATES)
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        return e.code or 0
    try:
        if not pathlib.Path(args.root).is_dir():
            print(f"error: {args.root} is not a folder", file=sys.stderr)
            return 2
        if args.command == "look":
            doc = look(args.root)
            out = json.dumps(doc, indent=1) if args.json else render(doc)
        elif args.command == "close":
            out = "\n".join(close(args.root))
        else:
            if args.state == "left out" and not (args.reason or "").strip():
                print("error: a subject that is left out needs a --reason", file=sys.stderr)
                return 2
            subject = {"layer": args.layer, "codebase": args.codebase, "name": " ".join(args.name.split()), "state": args.state, "reason": args.reason if args.state == "left out" else None}
            put(args.root, [{k: v for k, v in subject.items() if v}])
            out = f"{subject['name']}: {args.state}"
    except (START.Fail, SETTINGS.Wrong, UPDATE.Stop, STATUS.Usage) as e:
        UPDATE._print(f"error: {e}", sys.stderr)
        return 1
    except OSError as e:
        UPDATE._print(f"error: {e.strerror or type(e).__name__}: {e.filename or ''}", sys.stderr)
        return 1
    UPDATE._print(out)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure") and not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")  # an agent copies the last line of `close` to a file
    sys.exit(main())
