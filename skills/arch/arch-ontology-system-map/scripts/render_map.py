#!/usr/bin/env python3
"""The pages of the system map: system-map.md for agents and the git website, system-map.html for people, and system-map.jsonld.

Below that, both pages have the modules of each large codebase (modules.py). The pages have the same content: the parts by type, all relations with their evidence, what a person must confirm, and what to check again.
system-map.html is one file without a network. Each picture has at most MOST_IN_PICTURE nodes; the rest of the page has all of them.
"""

import importlib.util
import json
import pathlib
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parent.parent
TO_ROOT = "../../../../"  # from .speccen/architecture/ontology/system-map/
AGAIN = "check again"
FROM_DOCUMENT = "documented, not found in the code"
MOST_IN_PICTURE, IN_A_ROW = 30, 6
# The rows of the picture, from the top to the bottom
ROWS = (("person",), ("application", "module"), ("service", "job", "pipeline"), ("library", "cache", "queue"), ("storage", "database"), ("external system",))
TYPES = [t for row in ROWS for t in row]
MANY = {"person": "People", "application": "Applications", "module": "Modules", "service": "Services", "job": "Jobs", "pipeline": "Pipelines", "library": "Libraries", "cache": "Caches",
        "queue": "Queues", "storage": "File storage", "database": "Databases", "external system": "External systems"}
WIDTH, HEIGHT, GAP_X, GAP_Y, EDGE = 184, 56, 34, 74, 24
HOW = ("A person and an agent wrote this map in model.txt. A script checks at each build that the text of each evidence is in its file. It adds no part and no relation. "
       "Nobody ran the system: data of a running environment is not in the map.")


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RULES = _load(ARCH / "arch-ontology-rules-reading" / "scripts" / "render_rules.py", "render_rules_for_map")
MODULES = _load(HERE / "modules.py", "modules_for_map")
_e, _m = RULES.escape, RULES._m
STYLE = RULES.STYLE + """
.board{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:16px;align-items:start}.board figure{padding:8px}.picture{display:block;width:100%;min-width:760px;height:auto}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px;font-size:14px;display:grid;gap:10px;overflow-wrap:anywhere;max-height:80vh;overflow:auto}
@media(max-width:1000px){.board{grid-template-columns:minmax(0,1fr)}}
.picture a{cursor:pointer}.picture rect{stroke:var(--line);stroke-width:1.4;fill:var(--sunk)}.picture .active rect{fill:var(--ok-soft);stroke:var(--ok)}.picture .replaced rect{fill:var(--new-soft);stroke:var(--new)}
.picture .new rect{fill:var(--accent-soft);stroke:var(--accent)}.picture .planned rect{fill:var(--panel);stroke-dasharray:4 4}.picture .open rect{stroke-dasharray:2 3}.picture .again rect{stroke:var(--bad);stroke-width:2.6}
.picture .name{font-weight:600;font-size:14px}.picture .what{font-size:11.5px;fill:var(--muted)}.picture a:focus{outline:none}.picture a:focus-visible rect,.picture .chosen rect{stroke-width:3.4}
.line{fill:none;stroke:var(--muted);stroke-width:1.4}.line.branch{stroke-dasharray:12 4}.line.document{stroke-dasharray:4 4}.line.gone{stroke:var(--bad)}.line.hot{stroke-width:2.8;stroke:var(--ink)}.dim{opacity:.13}
.keys{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:13px}.keys span{display:inline-flex;align-items:center;gap:6px}.keys i{width:16px;height:12px;border:1.4px solid var(--line);border-radius:3px;background:var(--sunk)}.keys svg{width:34px;height:8px}
.keys .active{background:var(--ok-soft);border-color:var(--ok)}.keys .replaced{background:var(--new-soft);border-color:var(--new)}.keys .new{background:var(--accent-soft);border-color:var(--accent)}.keys .planned{background:var(--panel);border-style:dashed}.keys .open{border-style:dotted}.keys .again{border:2.4px solid var(--bad)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,400px),1fr));gap:14px}.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px;display:grid;gap:8px;align-content:start;font-size:14px;overflow-wrap:anywhere}
.panel .card{border:0;padding:0}.card h4,.panel h4{margin:0;font-size:16px}.card dl,.panel dl{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;margin:0}dt{color:var(--muted)}dd{margin:0}.card ul,.panel ul{margin:0;padding-left:18px;display:grid;gap:4px}td.proof{min-width:220px}
section[id^='modules=']{overflow-wrap:anywhere}
"""


# --- the texts that both pages have ---

def _names(model):
    return {n["id"]: n["label"] for n in model["nodes"]}


def lifecycle(n):
    return (n["lifecycle"] or "") + (", " if n["lifecycle"] and "lifecycle" in n["to_confirm"] else "") + ("to confirm" if "lifecycle" in n["to_confirm"] else "")


def owner(n):
    return (n["owner"] or "") + (", " if n["owner"] and "owner" in n["to_confirm"] else "") + ("to confirm" if "owner" in n["to_confirm"] else "") or "—"


def sentence(r, names):
    return f"{names[r['source']]} {'is ' if r['verb'] == 'part of' else ''}{r['verb']} {names[r['target']]}"


def _source_link(e):
    return f"{TO_ROOT}{urllib.parse.quote(e['path'], safe='/')}#L{e['line']}"


def _confirm(model):
    return [(n, " and ".join(f"the {x}" for x in n["to_confirm"])) for n in model["nodes"] if n["to_confirm"]]


def _again(model, names):
    return [(n["label"], n["evidence"]) for n in model["nodes"] if n["evidence"].get("gone")] + [(sentence(r, names), r["evidence"]) for r in model["relations"] if r["evidence"].get("gone")]


def _branches(model):
    names = model["branches"]
    return f"Some evidence is on another branch, and not on this one: {', '.join(names)}." if names else ""


# --- system-map.md ---

def _md_code(text):
    return "`" + str(text).replace("`", "'").replace("|", "\\|") + "`"


def _md_evidence(e, relation=False):
    if e["kind"] == "document":
        return f"{_m(e['title'])} ({FROM_DOCUMENT})" if relation else f"{_m(e['title'])} (document)"
    where = f" on the branch {_md_code(e['branch'])}" if e["kind"] == "branch" else ""
    if e["gone"]:
        return f"**{AGAIN}**: {_m(e['gone'])}"
    place = f"{_m(e['path'])}:{e['line']}"
    return f"{place}{where}" if where else f"[{place}]({_source_link(e).replace('(', '%28').replace(')', '%29')})"


def markdown(model, pages, lineage=False):
    c, names = model["counts"], _names(model)
    lines = ["---", 'type: "Summary"', 'kind: "system-map"', f"description: {json.dumps('Map of ' + model['system'] + ': its parts, and the relations between them with their evidence', ensure_ascii=False)}", "---", "",
             f"# System map — {_m(model['system'])}", "",
             f"{c['nodes']} parts · {c['relations']} relations: {c['from_code']} from the code, {c['from_branch']} from another branch, {c['from_document']} only from a document · {c['to_confirm']} to confirm · "
             f"{c['check_again']} to check again. Format `{model['format']}`. For people: `system-map.html`.", "", HOW] + (["", _m(_branches(model))] if model["branches"] else []) + (["", "Which component uses which table, directly or through a cache: [lineage](lineage.md)."] if lineage else []) + ["", "## Parts"]
    for kind in TYPES:
        mine = [n for n in model["nodes"] if n["type"] == kind]
        if mine:
            lines += ["", f"### {MANY[kind]}", "", "| Name | Technology | Lifecycle | Hosting | Owner | What it does | Evidence |", "|---|---|---|---|---|---|---|"]
        for n in mine:
            page = pages.get(n["layer"], {}).get("summary")
            label = f"[{_m(n['label'])}]({urllib.parse.quote(page, safe='/')})" if page else _m(n["label"])
            lines.append(f"| <a id=\"{_e(n['anchor'])}\"></a>{label} | {_m(n['technology'] or '—')} | {_m(lifecycle(n))} | {_m(n['hosting'] or '—')} | {_m(owner(n))} | {_m(n['description'])} | {_md_evidence(n['evidence'])} |")
    lines += ["", "## Relations", "", "| From | Relation | To | Detail | Through | Evidence |", "|---|---|---|---|---|---|"]
    for r in model["relations"]:
        lines.append(f"| {_m(names[r['source']])} | {r['verb']} | {_m(names[r['target']])} | {_m(r['detail'] or '—')} | {_m(names[r['via']]) if r['via'] else '—'} | {_md_evidence(r['evidence'], True)} |")
    for one in model["modules"]:
        lines += modules_markdown(one)
    lines += ["", "## To confirm", ""] + ([f"- {_m(n['label'])}: {what}" for n, what in _confirm(model)] or ["Nothing."])
    lines += ["", "## To check again", ""] + ([f"- {_m(what)}: {_m(e['gone'])}" for what, e in _again(model, names)] or ["Nothing."])
    return "\n".join(lines) + "\n"


# --- the picture ---

def place(column, row):
    """The left upper corner of a box."""
    return float(EDGE + (column - 1) * (WIDTH + GAP_X)), float(EDGE + (row - 1) * (HEIGHT + GAP_Y))


def lines_of(model):
    """{(from, to): its relations}. A relation through a queue goes to the queue and from the queue to the target."""
    out = {}
    for r in model["relations"]:
        for a, b in ([(r["source"], r["via"]), (r["via"], r["target"])] if r["via"] else [(r["source"], r["target"])]):
            out.setdefault((a, b), []).append(r)
    return out


def _shown(model, lines):
    """The nodes of the picture: those with a place of the person, then those with the most lines."""
    if len(model["nodes"]) <= MOST_IN_PICTURE:
        return model["nodes"]
    many = {n["id"]: sum(n["id"] in ends for ends in lines) for n in model["nodes"]}
    best = sorted(model["nodes"], key=lambda n: (not n["at"], -many[n["id"]]))[:MOST_IN_PICTURE]
    keep = {n["id"] for n in best}
    return [n for n in model["nodes"] if n["id"] in keep]


def layout(nodes, lines, groups=None):
    """{id: (column, row)}. A row has one group: of types, or one of `groups`, which are lists of ids; in a row, a node is near the nodes that it has a line with."""
    near = {n["id"]: set() for n in nodes}
    for a, b in lines:
        if a in near and b in near:
            near[a].add(b)
            near[b].add(a)
    rows = []
    for mine in groups or [[n["id"] for n in nodes if n["type"] in kinds and not n["at"]] for kinds in ROWS]:
        rows += [mine[i:i + IN_A_ROW] for i in range(0, len(mine), IN_A_ROW)]
    wide = max([len(r) for r in rows] or [1])
    fixed = {n["id"]: tuple(n["at"]) for n in nodes if n["at"]}
    taken = set(fixed.values())

    def places():
        out = dict(fixed)
        for y, row in enumerate(rows, 1):
            x = 1 + (wide - len(row)) // 2
            for id_ in row:
                while (x, y) in taken:
                    x += 1
                out[id_] = (x, y)
                x += 1
        return out

    for turn in range(4):
        for row in rows if turn % 2 == 0 else reversed(rows):
            now = places()
            row.sort(key=lambda id_: sum(now[o][0] for o in near[id_]) / len(near[id_]) if near[id_] else now[id_][0])
    return places()


def _short(text, most):
    return text if len(text) <= most else text[:most - 1].rstrip() + "…"


def _box_class(n):
    life = "outside" if n["type"] in ("person", "external system") and n["lifecycle"] in ("active", None) else {"being replaced": "replaced", None: "open"}.get(n["lifecycle"], n["lifecycle"])
    return life + (" open" if "lifecycle" in n["to_confirm"] and life != "open" else "") + (" again" if n["evidence"].get("gone") else "")


def _line_class(relations):
    kinds = {r["evidence"]["kind"] for r in relations}
    return next(k for k in ("code", "branch", "document") if k in kinds) + (" gone" if any(r["evidence"].get("gone") for r in relations) else "")


def picture(model, key="", rows=None):
    """(the SVG, how many nodes it has). `key` makes its ids different from those of another picture; `rows` gives the groups for the shown ids."""
    lines = lines_of(model)
    nodes = _shown(model, lines)
    at, names = layout(nodes, lines, rows([n["id"] for n in nodes], [p for p in lines]) if rows else None), _names(model)
    corner = {id_: place(*p) for id_, p in at.items()}
    drawn = [(a, b) for a, b in lines if a in at and b in at]

    def sides(a, b):
        (xa, ya), (xb, yb) = at[a], at[b]
        if ya == yb:
            return ("bottom", "bottom") if abs(xa - xb) > 1 else ("right", "left") if xa < xb else ("left", "right")
        return ("bottom", "top") if ya < yb else ("top", "bottom")

    ends = {}  # the lines at one side of a box, each at its own point
    for a, b in drawn:
        for own, other, side in zip((a, b), (b, a), sides(a, b)):
            ends.setdefault((own, side), []).append((at[other], (a, b)))

    def point(id_, side, line):
        here = sorted(ends[id_, side], key=lambda x: ((x[0][1], x[0][0]) if side in ("left", "right") else x[0], x[1]))
        part = ([x[1] for x in here].index(line) + 1) / (len(here) + 1)
        x, y = corner[id_]
        return {"top": (x + WIDTH * part, y), "bottom": (x + WIDTH * part, y + HEIGHT), "left": (x, y + HEIGHT * part), "right": (x + WIDTH, y + HEIGHT * part)}[side]

    away = {"top": (0, -1), "bottom": (0, 1), "left": (-1, 0), "right": (1, 0)}
    parts = [f"<defs><marker id='arrow{key}' viewBox='0 0 8 8' refX='8' refY='4' markerWidth='7' markerHeight='7' orient='auto'><path d='M0 0L8 4L0 8z' fill='context-stroke'/></marker></defs>"]
    for a, b in drawn:
        side_a, side_b = sides(a, b)
        (xa, ya), (xb, yb) = point(a, side_a, (a, b)), point(b, side_b, (a, b))
        bend = max(18.0, min(120.0, (abs(xa - xb) + abs(ya - yb)) * .3)) if side_a not in ("bottom",) or side_b != "bottom" else 44.0
        ca, cb = away[side_a], away[side_b]
        says = "; ".join(dict.fromkeys(sentence(r, names) + (f" ({r['detail']})" if r["detail"] else "") + (f", through {names[r['via']]}" if r["via"] else "") for r in lines[a, b]))
        parts.append(f"<path class='line {_line_class(lines[a, b])}' data-from='{_e(a)}' data-to='{_e(b)}' marker-end='url(#arrow{key})' d='M{xa:.1f} {ya:.1f}C{xa + ca[0] * bend:.1f} {ya + ca[1] * bend:.1f} "
                     f"{xb + cb[0] * bend:.1f} {yb + cb[1] * bend:.1f} {xb:.1f} {yb:.1f}'><title>{_e(says)}</title></path>")
    for n in nodes:
        x, y = corner[n["id"]]
        parts.append(f"<a href='#{_e(n['anchor'])}'><g class='{_box_class(n)}' data-node='{_e(n['id'])}' data-x='{x:.1f}' data-y='{y:.1f}'><title>{_e(n['label'])}: {_e(n['description'])}</title>"
                     f"<rect x='{x:.1f}' y='{y:.1f}' width='{WIDTH}' height='{HEIGHT}' rx='7'/><text class='name' x='{x + 11:.1f}' y='{y + 24:.1f}'>{_e(n.get('short') or _short(n['label'], 23))}</text>"
                     f"<text class='what' x='{x + 11:.1f}' y='{y + 42:.1f}'>{_e(n.get('what') or _short(n['type'] + (' · ' + n['technology'] if n['technology'] else ''), 30))}</text></g></a>")
    far = [max([p[i] for p in at.values()] or [1]) for i in (0, 1)]
    right, bottom = place(far[0], far[1])
    return (f"<svg class='picture' role='group' aria-label='{_e(model.get('title') or 'The parts of the system and their relations')}' viewBox='0 0 {right + WIDTH + EDGE:.0f} {bottom + HEIGHT + EDGE + 20:.0f}'>" + "".join(parts) + "</svg>", len(nodes))


# --- system-map.html ---

def _evidence(e, relation=False):
    if e["kind"] == "document":
        return _e(e["title"]) + (f" <span class='tag t-off'>{FROM_DOCUMENT}</span>" if relation else " <span class='tag t-off'>document</span>")
    if e["gone"]:
        return f"<span class='tag t-bad'>{AGAIN}</span> {_e(e['gone'])}"
    place_ = f"<code>{_e(e['path'])}:{e['line']}</code>"
    return f"{place_} on the branch <code>{_e(e['branch'])}</code>" if e["kind"] == "branch" else f"<a href=\"{_e(_source_link(e))}\">{place_}</a>"


def _card(n, model, names, pages):
    tag = {"active": "t-ok", "being replaced": "t-new", "new": "t-chg"}.get(n["lifecycle"], "t-off")
    link = lambda id_: f"<a href='#n={id_}'>{_e(names[id_])}</a>"
    own = []
    for r in model["relations"]:
        if n["id"] in (r["source"], r["target"], r["via"]):
            own.append(f"<li>{link(r['source'])} {'is ' if r['verb'] == 'part of' else ''}<b>{r['verb']}</b> {link(r['target'])}" + (f": {_e(r['detail'])}" if r["detail"] else "")
                       + (f", through {link(r['via'])}" if r["via"] else "") + f"<br>{_evidence(r['evidence'], True)}</li>")
    page = pages.get(n["layer"], {})
    page = page.get("view") or page.get("summary")
    facts = (("Technology", _e(n["technology"] or "—")), ("Hosting", _e(n["hosting"] or "—")), ("Owner", _e(owner(n))), ("Evidence", _evidence(n["evidence"]))) + (
        (("Details", f"<a href=\"{_e(urllib.parse.quote(page, safe='/'))}\">{'Tables' if n['layer'].startswith('data-stores/') else 'Components'}</a>"),) if page else ())
    return (f"<div class='card' id=\"{_e(n['anchor'])}\"><h4>{_e(n['label'])}</h4><p><span class='tag t-off'>{n['type']}</span> <span class='tag {tag}'>{_e(lifecycle(n))}</span></p><p>{_e(n['description'])}</p>"
            f"<dl>{''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in facts)}</dl><ul>{''.join(own)}</ul></div>")


def _keys(model):
    used = {c for n in model["nodes"] for c in _box_class(n).split()}
    boxes = [("active", "active"), ("replaced", "being replaced"), ("new", "new"), ("planned", "planned"), ("outside", "person or external system"), ("open", "lifecycle to confirm"), ("again", "check again")]
    kinds = {k for r in model["relations"] for k in _line_class([r]).split()}
    lines = [("code", "found in the code"), ("branch", "on another branch"), ("document", FROM_DOCUMENT), ("gone", "evidence is gone")]
    return ("<div class='keys'>" + "".join(f"<span><i class='{k}'></i>{text}</span>" for k, text in boxes if k in used)
            + "".join(f"<span><svg viewBox='0 0 34 8' aria-hidden='true'><path class='line {k}' d='M0 4H34'/></svg>{text}</span>" for k, text in lines if k in kinds) + "</div>")


def view(model, pages, lineage=False):
    c, names, title = model["counts"], _names(model), _e(model["system"])
    svg, shown = picture(model)
    facts = [(c["nodes"], "parts"), (c["relations"], "relations"), (c["from_code"], "from the code"), (c["from_branch"], "from another branch"), (c["from_document"], "only from a document"),
             (c["to_confirm"], "to confirm"), (c["check_again"], "to check again")]
    rest = "" if shown == c["nodes"] else f"<p>The picture has {shown} of {c['nodes']} parts: those with the most relations. The rest of this page has all parts.</p>"
    confirm, again = _confirm(model), _again(model, names)
    toc = [("map", "Picture"), ("parts", "Parts"), ("relations", "Relations")] + [(f"modules={_e(one['codebase'])}", f"Modules of {_e(one['codebase'])}") for one in model["modules"]] + ([("confirm", "To confirm")] if confirm else []) + ([("again", "To check again")] if again else [])
    out = ["<header class='top'><div class='eyebrow'>speccen · system ontology · system map</div>", f"<h1>System map — {title}</h1><p class='lead'>The parts of the complete system, and how they work together.</p>",
           f"<div class='facts'>{''.join(f'<span class=fact><b>{n}</b> {what}</span>' for n, what in facts if n)}</div><p>{_e(HOW)}</p>" + (f"<p>{_e(_branches(model))}</p>" if model["branches"] else ""),
           f"<nav class='toc'>{''.join(f'<a href=\'#{k}\'>{what}</a>' for k, what in toc)}{'<a href="lineage.md">Lineage: which component uses which table</a>' if lineage else ''}</nav></header>",
           f"<section id='map'><h2>Picture</h2>{rest}{_keys(model)}<div class='board'><figure>{svg}</figure><aside class='panel'><p>Click a part to see what it does, its relations and their evidence. A line can pass behind a part; after a click, only the lines of that part stay clear.</p></aside></div></section>",
           "<section id='parts'><h2>Parts</h2>"]
    for kind in TYPES:
        mine = [n for n in model["nodes"] if n["type"] == kind]
        if mine:
            out.append(f"<h3>{MANY[kind]}</h3><div class='cards'>{''.join(_card(n, model, names, pages) for n in mine)}</div>")
    rows = "".join(f"<tr id='l={r['id']}'><td><a href='#n={r['source']}'>{_e(names[r['source']])}</a></td><td data-label='Relation'>{r['verb']}</td><td data-label='To'><a href='#n={r['target']}'>{_e(names[r['target']])}</a></td>"
                   f"<td data-label='Detail'>{_e(r['detail'] or '—')}</td><td data-label='Through'>{_e(names[r['via']]) if r['via'] else '—'}</td><td class='proof' data-label='Evidence'>{_evidence(r['evidence'], True)}</td></tr>"
                   for r in model["relations"])
    out.append(f"</section><section id='relations'><h2>Relations</h2><figure><table><thead><tr><th>From</th><th>Relation</th><th>To</th><th>Detail</th><th>Through</th><th>Evidence</th></tr></thead><tbody>{rows}</tbody></table></figure></section>")
    out += [modules_view(one, pages.get("components/" + one["codebase"], {}).get("view")) for one in model["modules"]]
    if confirm:
        out.append("<section id='confirm'><h2>To confirm</h2><p>A person must confirm these points.</p><ul class='tight'>" + "".join(f"<li><a href='#n={n['id']}'>{_e(n['label'])}</a>: {what}</li>" for n, what in confirm) + "</ul></section>")
    if again:
        out.append("<section id='again'><h2>To check again</h2><p>The evidence is gone: read the source again.</p><ul class='tight'>" + "".join(f"<li>{_e(what)}: {_e(e['gone'])}</li>" for what, e in again) + "</ul></section>")
    script = (HERE.parent / "viewer" / "map.js").read_text(encoding="utf-8").replace("\r\n", "\n")
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>System map — {title}</title><style>{STYLE}</style></head><body><div class='wrap'>" + "".join(out) + f"</div><script>{script}</script></body></html>\n")


# --- the modules of a codebase, on both pages ---

HOW_MODULES = ("A module is a project (.csproj) that has a component. A script makes this from the components layer: the calls between the components of two modules, and the tables that they use. "
               "A call that goes through a message, an event or reflection is not there. The references are those of the project file: they say what a module can use.")


NO_DATABASE = "database not known"


def _uses(one, name):
    """What a module does with a database; with the name of the database when the codebase uses more than one."""
    data = [r for r in one["relations"] if r["target"] is None]
    many = len({r["data_store"] for r in data}) > 1
    return "; ".join(f"{r['verb']} {r['count']} {'table' if r['count'] == 1 else 'tables'}" + ((f" of {_m(r['data_store'])}" if r["data_store"] else f" ({NO_DATABASE})") if many else "") for r in data if r["source"] == name)


def modules_markdown(one):
    lines = ["", f"## Modules of {_m(one['codebase'])}", "", HOW_MODULES + " The number after a module is the number of different calls to it.", "",
             "| Module | Components | Calls | Database | References |", "|---|---:|---|---|---|"]
    for m in one["modules"]:
        calls = [f"{_m(r['target'])} ({r['count']})" for r in one["relations"] if r["source"] == m["name"] and r["target"]]
        lines.append(f"| {_m(m['name'])} | {m['components']} | {', '.join(calls) or '—'} | {_uses(one, m['name']) or '—'} | {', '.join(map(_m, m['references'])) or '—'} |")
    return lines


def _end(text, most):
    """The end of a long project name says more than its start."""
    return text if len(text) <= most else "…" + text[-(most - 1):]


def modules_view(one, view_page):
    """The section of one codebase."""
    codebase = one["codebase"]
    end = lambda r: r["target"] or ("database", r["data_store"])  # a database is ("database", its name or None)
    anchor = lambda name: f"m={codebase}={name if isinstance(name, str) else '=' + (name[1] or '')}"
    name_of = lambda name: name if isinstance(name, str) else name[1] or NO_DATABASE
    id_of = lambda name: name if isinstance(name, str) else f"database={name[1] or ''}"
    link = lambda name: f"<a href='#{_e(anchor(name))}'>{_e(name_of(name))}</a>"
    box = lambda name, what: {"id": id_of(name), "label": name_of(name), "short": _end(name_of(name), 23), "what": what, "anchor": anchor(name), "type": "module", "technology": None, "lifecycle": "module", "description": what,
                                  "to_confirm": [], "at": None, "evidence": {"kind": "code"}}
    parts = lambda n: f"{n} {'component' if n == 1 else 'components'}"
    related = {x for r in one["relations"] for x in (r["source"], end(r))}
    databases = sorted((x for x in related if not isinstance(x, str)), key=lambda x: (x[1] is None, x[1] or ""))
    nodes = [box(m["name"], parts(m["components"])) for m in one["modules"] if m["name"] in related] + [box(d, "database") for d in databases]
    model = {"title": f"The modules of {codebase} and their relations", "nodes": nodes,
             "relations": [{"source": r["source"], "verb": r["verb"], "target": id_of(end(r)), "detail": str(r["count"]) + (" calls" if r["target"] and r["count"] != 1 else " call" if r["target"] else " tables" if r["count"] != 1 else " table"),
                            "via": None, "evidence": {"kind": "code"}} for r in one["relations"]]}

    def rows(ids, pairs):
        below = [id_of(d) for d in databases if id_of(d) in ids]
        return MODULES.rows([i for i in ids if i not in below], pairs) + ([below] if below else [])

    svg, shown = picture(model, f"-{codebase}", rows)
    cards = []
    for name, facts, refers in [(m["name"], parts(m["components"]), m["references"]) for m in one["modules"]] + [(d, "The tables of the database" if d[1] else "Tables that are in no data store, or in more than one. The lineage names them.", []) for d in databases]:
        own = "".join(f"<li>{link(r['source'])} <b>{r['verb']}</b> {link(end(r))}: {r['count']}<br><a href=\"{_e(_source_link(r))}\"><code>{_e(r['path'])}:{r['line']}</code></a></li>"
                      for r in one["relations"] if name in (r["source"], end(r)))
        cards.append(f"<div class='card' id='{_e(anchor(name))}'><h4>{_e(name_of(name))}</h4><p>{facts}</p>" + (f"<ul>{own}</ul>" if own else "<p>No call is known.</p>") + (f"<p>References: {', '.join(map(link, refers))}</p>" if refers else "") + "</div>")
    without = [m["name"] for m in one["modules"] if m["name"] not in related]
    notes = ([f"The picture has {shown} of {len(nodes)} boxes: those with the most relations. The cards below have all modules."] if shown < len(nodes) else []) + (
        [f"{len(without)} {'module has' if len(without) == 1 else 'modules have'} no known call or table, and {'is' if len(without) == 1 else 'are'} not in the picture. "
         f"{'Its name is' if len(without) == 1 else 'Their names are'} below it."] if without else []) + (
        [f"{parts(one['without_project'])} {'is' if one['without_project'] == 1 else 'are'} in no project."] if one["without_project"] else [])
    details = f" <a href=\"{_e(urllib.parse.quote(view_page, safe='/'))}\">Its components</a>." if view_page else ""
    return (f"<section id='modules={_e(codebase)}'><h2>Modules of {_e(codebase)}</h2><p>{HOW_MODULES}{details}</p>{''.join(f'<p>{_e(x)}</p>' for x in notes)}<div class='board'><figure>{svg}</figure>"
            f"<aside class='panel'><p>Click a module to see its relations, each with its number and its first place in the code, and its references.</p></aside></div>"
            + (f"<details><summary>Modules without a known call or table</summary><p>{_e(', '.join(without))}</p></details>" if without else "")
            + f"<details><summary>All modules</summary><div class='cards'>{''.join(cards)}</div></details></section>")


# --- system-map.jsonld ---

def _word(text):
    """"external system" is ExternalSystem"""
    return "".join(w.capitalize() for w in text.split())


def _property(verb):
    return "partOf" if verb == "part of" else verb


def linked_data(model):
    verbs = list(dict.fromkeys(_property(r["verb"]) for r in model["relations"]))
    reference = {k: {"@id": f"v:{k}", "@type": "@id"} for k in ["source", "target", "via", *verbs]}
    context = {"rdfs": "http://www.w3.org/2000/01/rdf-schema#", "dct": "http://purl.org/dc/terms/", "v": "urn:speccen:system-map:", "node": "urn:speccen:system-map:node:", "relation": "urn:speccen:system-map:relation:",
               "label": "rdfs:label", "description": "dct:description", **{k: f"v:{k}" for k in ("technology", "lifecycle", "hosting", "owner", "toConfirm", "verb", "detail", "basis", "evidence", "gone")}, **reference}

    def basis(e):
        text = f"document: {e['title']}" if e["kind"] == "document" else (f"branch {e['branch']}: " if e["kind"] == "branch" else "") + e["proof"]
        return {"basis": e["kind"], "evidence": text, **({"gone": e["gone"]} if e.get("gone") else {})}

    graph = []
    for n in model["nodes"]:
        out = {"@id": f"node:{n['id']}", "@type": f"v:{_word(n['type'])}", "label": n["label"], "description": n["description"],
               **{k: n[k] for k in ("technology", "lifecycle", "hosting", "owner") if n[k]}, **({"toConfirm": n["to_confirm"]} if n["to_confirm"] else {}), **basis(n["evidence"])}
        for r in model["relations"]:
            if r["source"] == n["id"]:
                have = out.setdefault(_property(r["verb"]), [])
                if f"node:{r['target']}" not in have:
                    have.append(f"node:{r['target']}")
        graph.append(out)
    for r in model["relations"]:
        graph.append({"@id": f"relation:{r['id']}", "@type": "v:Relation", "source": f"node:{r['source']}", "verb": r["verb"], "target": f"node:{r['target']}", **({"detail": r["detail"]} if r["detail"] else {}),
                      **({"via": f"node:{r['via']}"} if r["via"] else {}), **basis(r["evidence"])})
    return json.dumps({"@context": context, "@graph": graph}, indent=1, ensure_ascii=False) + "\n"
