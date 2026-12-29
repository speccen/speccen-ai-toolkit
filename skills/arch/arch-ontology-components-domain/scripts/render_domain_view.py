#!/usr/bin/env python3
"""The domain layer's view.html: one self-contained page rendered in Python (no JavaScript, no network).

It uses the design of speccen's specification and reference pages: the same colour tokens (light and
dark), an eyebrow and a fact strip, numbered sections, panels for diagrams and tables, and provenance
tags. Per state property, an inline SVG state diagram — the states as boxes in a row, each transition as
a labelled arrow from its source state (or from `*` when the code does not say) — then the rule tables
of every kind, each rule in two columns: its STE sentences and its text in the rule DSL. On a narrow
screen the cells of a rule go below each other.
"""

import html
import importlib.util
import pathlib
import re

KIND_TITLES = {"transition": "Transitions", "invariant": "Cross-field invariants", "side-effect": "Implicit side effects",
               "visibility": "Hidden visibility", "state-dependent": "State-dependent behaviour", "reaction": "Reactions"}
HERE = pathlib.Path(__file__).resolve().parent


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


LINKS = _load(HERE.parent.parent / "ontology_links.py", "ontology_links_for_domain_view")
PROVENANCE_TAG = {"declared": "t-ok", "inferred": "t-chg", "certified": "t-new"}
BOX_W, BOX_H, GAP, TOP = 120, 34, 40, 24

STYLE = """
:root{--bg:#f4f6f8;--panel:#fff;--sunk:#eaeef2;--ink:#17202b;--muted:#5a6574;--line:#c3ccd6;--accent:#0a6c88;--accent-soft:#dcedf2;--new:#b86b00;--new-soft:#fbeed8;--ok:#2c7a4b;--ok-soft:#e1f1e7;--bad:#b1281f;--bad-soft:#f8e1df;
--sans:system-ui,-apple-system,"Segoe UI",sans-serif;--mono:ui-monospace,"Cascadia Mono",Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#0e1319;--panel:#151c25;--sunk:#111820;--ink:#e3e8ee;--muted:#93a0b0;--line:#2f3b49;--accent:#52b6d2;--accent-soft:#11313b;--new:#e2a64a;--new-soft:#2d2213;--ok:#5cc28a;--ok-soft:#12291c;--bad:#f07c72;--bad-soft:#321816;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);font-size:16px;line-height:1.6}
.wrap{width:100%;padding:28px clamp(16px,3vw,48px) 80px}.prose{max-width:none}
header.top{display:grid;gap:12px;padding-bottom:24px;border-bottom:1px solid var(--line)}
.eyebrow{font-family:var(--mono);font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--accent)}
h1{font-size:clamp(28px,5vw,42px);margin:0;line-height:1.15}h2{font-size:26px;margin:0;line-height:1.2}h3{font-size:18px;margin:12px 0 0}
p{margin:0}.lead{font-size:18px;color:var(--muted)}
nav.toc a{margin-right:14px;color:var(--accent);text-decoration:none}nav.toc{font-size:14px;line-height:2}
section{display:grid;gap:16px;padding-top:40px}.secnum{font-family:var(--mono);font-size:12px;color:var(--muted)}
code{font-family:var(--mono);font-size:.86em;background:var(--sunk);padding:1px 5px;border-radius:4px}
.facts{display:flex;flex-wrap:wrap;gap:10px}.fact{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 12px;font-size:14px}.fact b{font-family:var(--mono);color:var(--accent)}
figure{margin:0;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px;overflow-x:auto;display:grid;gap:10px}figcaption{font-size:14px;color:var(--muted)}
.lifecycles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,560px),1fr));gap:16px;align-items:start}
.statement{font-style:italic}.held{color:var(--new)}
table{border-collapse:collapse;width:100%;font-size:14px;background:var(--panel)}th,td{border:1px solid var(--line);padding:6px 9px;text-align:left;vertical-align:top}th{background:var(--sunk)}
tr.group td{background:var(--sunk)}details ul{margin:6px 0 0;padding-left:20px;display:grid;gap:4px}summary{cursor:pointer}
.tag{display:inline-block;font-family:var(--mono);font-size:11px;padding:1px 6px;border-radius:4px}.t-new{background:var(--new-soft);color:var(--new)}.t-chg{background:var(--accent-soft);color:var(--accent)}.t-ok{background:var(--ok-soft);color:var(--ok)}.t-bad{background:var(--bad-soft);color:var(--bad)}
ul.tight{margin:0;padding-left:20px;display:grid;gap:4px}
a{color:var(--accent)}tr:target,figure:target,div:target,li:target{outline:2px solid var(--accent);outline-offset:2px}
pre{margin:0;padding:8px 10px;background:var(--sunk);border-radius:6px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px;line-height:1.5}pre code{background:none;padding:0;font-size:1em}
td .statement{display:block;margin-top:6px}.nodsl{color:var(--muted)}td.ste{min-width:220px}td.dsl{min-width:390px}td.rule{overflow-wrap:anywhere;min-width:150px}
@media (max-width:900px){table,tbody,tr,td{display:block;width:100%}thead{display:none}tr+tr{margin-top:14px}td{border-width:0 1px 1px;min-width:0!important;overflow-wrap:anywhere}figure{grid-template-columns:minmax(0,1fr)}tr td:first-child{border-top-width:1px;background:var(--sunk)}
td[data-label]::before{content:attr(data-label);display:block;font-size:11px;letter-spacing:.04em;text-transform:uppercase;color:var(--muted)}}
.entities{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:12px}
.entities div{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 12px;font-size:14px}
.entities ul{margin:4px 0 0;padding-left:18px}
svg{font-family:var(--sans);font-size:13px}svg text{fill:var(--ink)}svg .state{fill:var(--new-soft);stroke:var(--new);stroke-width:2}svg .star{fill:var(--sunk);stroke:var(--line);stroke-dasharray:4}
svg .arc{fill:none;stroke:var(--muted);stroke-width:1.3}svg .ah{fill:var(--muted)}svg .label{font-family:var(--mono);font-size:11px;fill:var(--muted);paint-order:stroke;stroke:var(--panel);stroke-width:4px;stroke-linejoin:round}
"""


def _e(text):
    return html.escape(str(text), quote=True)


def _text(text):
    """Escaped text with `code` spans rendered as <code>…</code>; no backtick is left."""
    return re.sub(r"`([^`]*)`", r"<code>\1</code>", _e(text)).replace("`", "")


def _tag(provenance):
    return f"<span class='tag {PROVENANCE_TAG.get(provenance, 't-bad')}'>{_e(provenance)}</span>"


def _default_groups(rules):
    """Database-default side effects grouped by property or column name; only groups of two or more."""
    groups = {}
    for r in rules:
        if r["kind"] == "side-effect" and r["id"].endswith("@default"):
            name = r["id"].split(":", 1)[1].rsplit("@", 1)[0].split(".", 1)[-1]
            groups.setdefault(name, []).append(r)
    return {name: rs for name, rs in groups.items() if len(rs) >= 2}


def _where(points):
    return "; ".join(f"{p['file']}:{p['line']}" if p["source"] == "code" else f"{p['table']} {p['constraint']}" for p in points)


def _id(key, element_id):
    return f"id=\"{_e(LINKS.anchor(key, element_id))}\""


def _operations(r, targets):
    """The operations a rule names, linked to the behaviour view when it exists, else to the components view."""
    ops = [g["ref"] for g in r["governs"] if g["type"] == "operation"]
    path = (targets or {}).get("behaviour") or (targets or {}).get("components")
    if not path:
        return "<br>".join(f"<code>{_e(o)}</code>" for o in ops) or "—"
    return "<br>".join(f"<a href=\"{_e(LINKS.href(path, 'o', o))}\"><code>{_e(o)}</code></a>" for o in ops) or "—"


def _dsl(r):
    """The DSL text of a rule, or why it has none. A model from before the DSL has neither."""
    if r.get("dsl"):
        return f"<pre><code>{_e(r['dsl'])}</code></pre>"
    return f"<span class='nodsl'>No DSL text. {_text(r['dsl_gap'])}</span>" if r.get("dsl_gap") else "—"


def _two_columns(r):
    """The two cells that say what a rule means: for people in STE, and formally in the DSL."""
    st = f"<span class='statement'>{_text(r['statement']['text'])}</span>" if r.get("statement") else ""
    return (f"<td data-label=\"Simplified Technical English\" class='ste'>{_text(r.get('explanation', ''))}{st}</td>"
            f"<td data-label=\"DSL\" class='dsl'>{_dsl(r)}</td>")


def _row(r, targets=None):
    return (f"<tr {_id('r', r['id'])}><td><code>{_e(r['id'])}</code></td>{_two_columns(r)}"
            f"<td data-label=\"Operations\">{_operations(r, targets)}</td><td data-label=\"Provenance\">{_tag(r['provenance'])}</td>"
            f"<td data-label=\"Where\">{_e(_where(r['enforced_at']))}</td></tr>")


def _entity_of(rule):
    return re.split(r"[.@#]", rule["id"].split(":", 1)[1], maxsplit=1)[0]


def _entities(model, targets):
    names = sorted({p["entity"] for p in model["state_properties"]} | {_entity_of(r) for r in model["rules"]})
    comp = (targets or {}).get("components")
    parts = []
    for e in names:
        title = f"<a href=\"{_e(LINKS.href(comp, 'm', e))}\"><code>{_e(e)}</code></a>" if comp else f"<code>{_e(e)}</code>"
        items = "".join(f"<li><a href=\"{_e(LINKS.href('', 'r', r['id']))}\">{_e(r['kind'])}</a> <code>{_e(r['id'].split(':', 1)[1])}</code></li>"
                        for r in model["rules"] if _entity_of(r) == e)
        parts.append(f"<div {_id('e', e)}><b>{title}</b><ul>{items}</ul></div>")
    return "<div class='entities'>" + "".join(parts) + "</div>"


def _diagram(lifecycle, transitions):
    states = [s["value"] for s in lifecycle["states"]]
    for t in transitions:
        if t["value"] not in states:
            states.append(t["value"])
    any_star = any(not t.get("from") for t in transitions)
    nodes = (["*"] if any_star else []) + states
    x = {n: 20 + i * (BOX_W + GAP) for i, n in enumerate(nodes)}
    width = 40 + len(nodes) * (BOX_W + GAP)
    arcs = []
    for t in transitions:
        for f in (t.get("from") or ["*"]):
            if f in x:
                arcs.append((f, t["value"], t["id"].split("@", 1)[1]))
    height = TOP + BOX_H + 30 + 22 * len(arcs)
    marker = "ah-" + re.sub(r"[^A-Za-z0-9]+", "-", lifecycle["id"])
    out = [f'<svg data-lifecycle="{_e(lifecycle["id"])}" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
           f'role="img" aria-label="{_e(lifecycle["id"])}">',
           f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
           '<path class="ah" d="M0 0 L10 5 L0 10 z"/></marker></defs>']
    for n in nodes:
        cls = "star" if n == "*" else "state"
        out.append(f'<rect class="{cls}" x="{x[n]}" y="{TOP}" width="{BOX_W}" height="{BOX_H}" rx="6"/>'
                   f'<text x="{x[n] + BOX_W / 2}" y="{TOP + 22}" text-anchor="middle">{_e(n)}</text>')
    for i, (f, to, where) in enumerate(arcs):
        y = TOP + BOX_H + 18 + 22 * i
        x1, x2 = x[f] + BOX_W / 2, x[to] + BOX_W / 2
        out.append(f'<path class="arc" d="M{x1} {TOP + BOX_H} V{y} H{x2} V{TOP + BOX_H + 2}" marker-end="url(#{marker})"/>'
                   f'<text class="label" x="{min(x1, x2) + 6}" y="{y - 4}">{_e(where)}</text>')
    out.append("</svg>")
    return "".join(out)


def render(model, targets=None):
    targets = targets or {}
    rules = model["rules"]
    by_id = {r["id"]: r for r in rules}
    c = model["counts"]
    lifecycles = [r for r in rules if r["kind"] == "lifecycle"]
    kinds = [(k, t) for k, t in KIND_TITLES.items() if any(r["kind"] == k for r in rules)]
    facts = [f"<span class='fact'><b>{c['rules']}</b> rules</span>",
             f"<span class='fact'><b>{c['state_properties']}</b> state properties</span>",
             f"<span class='fact'><b>{len(lifecycles)}</b> lifecycles</span>"]
    facts += [f"<span class='fact'><b>{c.get(k, 0)}</b> {_e(t.lower())}</span>" for k, t in kinds]
    facts.append(f"<span class='fact'><b>{len(model['needs_attention'])}</b> need attention</span>")
    toc = ["<a href='#entities'>Entities</a>", "<a href='#lifecycles'>Lifecycles</a>"] + [f"<a href='#{k}'>{_e(t)}</a>" for k, t in kinds]
    layers = [(n, l) for n, l in (("Components", "components"), ("Behaviour", "behaviour"), ("Data store", "data-store"), ("Rules", "rules")) if l in targets]
    if layers:
        toc.append(" · Other layers: " + " · ".join(f"<a href=\"{_e(targets[l])}\">{n}</a>" for n, l in layers))
    if model["needs_attention"]:
        toc.append("<a href='#attention'>Needs attention</a>")
    parts = ["<header class='top'>",
             f"<div class='eyebrow'>speccen · system ontology · domain layer · {_e(model['codebase'])}</div>",
             f"<h1>Domain — {_e(model['codebase'])}</h1>",
             "<p class='lead'>The state rules of the codebase: facts with provenance, each in Simplified Technical English "
             "and in the rule DSL. A statement in italics is the agent's sentence about what the rule means.</p>",
             f"<div class='facts'>{''.join(facts)}</div>",
             f"<nav class='toc'>{''.join(toc)}</nav>", "</header>"]
    n = 1
    parts.append(f"<section id='entities'><div class='secnum'>{n} · ENTITIES</div><h2>Entities</h2>"
                 "<p class='prose'>Every entity with its state rules. Select an entity to open its model in the components view.</p>"
                 + _entities(model, targets) + "</section>")
    n += 1
    parts.append(f"<section id='lifecycles'><div class='secnum'>{n} · LIFECYCLES</div><h2>Lifecycles</h2>"
                 "<p class='prose'>A highlighted box is a state. An arrow is a transition, labelled with the method that "
                 "writes it. <code>*</code> means the code does not say the source state.</p><div class='lifecycles'>")
    for lc in lifecycles:
        ts = [by_id[t] for t in lc["transitions"] if t in by_id]
        parts.append(f"<figure {_id('r', lc['id'])}><h3>{_e(lc['id'].split(':', 1)[1])} {_tag(lc['provenance'])}</h3>")
        parts.append(f"<p class='prose'>{_text(lc.get('explanation', ''))}</p>")
        if lc.get("statement"):
            parts.append(f"<p class='prose statement'>{_text(lc['statement']['text'])} {_tag(lc['statement']['provenance'])}</p>")
        if lc.get("dsl") or lc.get("dsl_gap"):
            parts.append(_dsl(lc))
        parts.append(_diagram(lc, ts) + "</figure>")
    parts.append("</div></section>")
    for kind, title in kinds:
        n += 1
        rs = [r for r in rules if r["kind"] == kind]
        parts.append(f"<section id='{kind}'><div class='secnum'>{n} · {_e(title.upper())}</div><h2>{title}</h2>"
                     "<figure><table><thead><tr><th>Rule</th><th>Simplified Technical English</th><th>DSL</th><th>Operations</th><th>Provenance</th>"
                     "<th>Where</th></tr></thead><tbody>")
        groups = _default_groups(rs) if kind == "side-effect" else {}
        grouped = {r["id"] for g in groups.values() for r in g}
        for r in rs:
            if r["id"] not in grouped:
                parts.append(_row(r, targets))
        for name, g in sorted(groups.items()):
            provenance = sorted({r["provenance"] for r in g})
            items = "".join(f"<li {_id('r', r['id'])}><code>{_e(r['id'])}</code> — {_text(r.get('explanation', ''))}"
                            f"{_dsl(r) if r.get('dsl') or r.get('dsl_gap') else ''}</li>" for r in g)
            parts.append(f"<tr class='group'><td colspan='4'><details><summary>database default of <code>{_e(name)}</code> on "
                         f"{len(g)} entities</summary><ul>{items}</ul></details></td><td>{''.join(_tag(p) for p in provenance)}</td>"
                         f"<td>{len(g)} tables</td></tr>")
        parts.append("</tbody></table></figure></section>")
    if model["needs_attention"]:
        n += 1
        parts.append(f"<section id='attention'><div class='secnum'>{n} · NEEDS ATTENTION</div><h2>Needs attention</h2>"
                     "<ul class='tight prose'>" + "".join(f"<li>{_text(x)}</li>" for x in model["needs_attention"]) + "</ul></section>")
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>Domain — {_e(model['codebase'])}</title><style>{STYLE}</style></head><body><div class='wrap'>"
            + "".join(parts) + "</div></body></html>\n")
