#!/usr/bin/env python3
"""The domain layer's view.html: one self-contained page rendered in Python (no JavaScript, no network).

Per state property, an inline SVG state diagram — the states as boxes in a row, each transition as a
labelled arrow from its source state (or from `*` when the code does not say) — followed by the rule
tables of every kind.
"""

import html
import re

KIND_TITLES = {"transition": "Transitions", "invariant": "Cross-field invariants", "side-effect": "Implicit side effects",
               "visibility": "Hidden visibility", "state-dependent": "State-dependent behaviour", "reaction": "Reactions"}
BOX_W, BOX_H, GAP, TOP = 120, 34, 40, 60


def _e(text):
    return html.escape(str(text), quote=True)


def _text(text):
    """Escaped text with `code` spans rendered as <code>…</code>; no backtick is left."""
    return re.sub(r"`([^`]*)`", r"<code>\1</code>", _e(text)).replace("`", "")


def _default_groups(rules):
    """Database-default side effects grouped by property or column name; only groups of two or more."""
    groups = {}
    for r in rules:
        if r["kind"] == "side-effect" and r["id"].endswith("@default"):
            name = r["id"].split(":", 1)[1].rsplit("@", 1)[0].split(".", 1)[-1]
            groups.setdefault(name, []).append(r)
    return {name: rs for name, rs in groups.items() if len(rs) >= 2}


def _row(r):
    st = r["statement"]["text"] if r["statement"] else ""
    return (f"<tr><td><code>{_e(r['id'])}</code></td><td>{_text(r.get('explanation', ''))}</td><td>{_text(st)}</td><td>{_e(r['provenance'])}</td>"
            f"<td>{_e(_where(r['enforced_at']))}</td></tr>")


def _where(points):
    return "; ".join(f"{p['file']}:{p['line']}" if p["source"] == "code" else f"{p['table']} {p['constraint']}" for p in points)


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
    height = TOP + BOX_H + 40 + 22 * len(arcs)
    out = [f'<svg data-lifecycle="{_e(lifecycle["id"])}" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
           f'role="img" aria-label="{_e(lifecycle["id"])}">',
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
           '<path d="M0 0 L10 5 L0 10 z"/></marker></defs>']
    for n in nodes:
        cls = "star" if n == "*" else "state"
        out.append(f'<rect class="{cls}" x="{x[n]}" y="{TOP}" width="{BOX_W}" height="{BOX_H}" rx="6"/>'
                   f'<text x="{x[n] + BOX_W / 2}" y="{TOP + 22}" text-anchor="middle">{_e(n)}</text>')
    for i, (f, to, where) in enumerate(arcs):
        y = TOP + BOX_H + 18 + 22 * i
        x1, x2 = x[f] + BOX_W / 2, x[to] + BOX_W / 2
        out.append(f'<path class="arc" d="M{x1} {TOP + BOX_H} V{y} H{x2} V{TOP + BOX_H + 2}" marker-end="url(#arrow)"/>'
                   f'<text class="label" x="{min(x1, x2) + 6}" y="{y - 4}">{_e(where)}</text>')
    out.append("</svg>")
    return "".join(out)


def render(model):
    rules = model["rules"]
    by_id = {r["id"]: r for r in rules}
    parts = [f"<h1>Domain — {_e(model['codebase'])}</h1>",
             f"<p>{model['counts']['rules']} rules on {model['counts']['state_properties']} state properties. "
             "Solid boxes are states; an arrow is a transition, labelled with the method that writes it; "
             "<code>*</code> means the code does not say the source state.</p>"]
    for lc in (r for r in rules if r["kind"] == "lifecycle"):
        ts = [by_id[t] for t in lc["transitions"] if t in by_id]
        parts.append(f"<section><h2>{_e(lc['id'].split(':', 1)[1])}</h2>")
        parts.append(f"<p>{_text(lc.get('explanation', ''))}</p>")
        if lc.get("statement"):
            parts.append(f"<p><em>{_text(lc['statement']['text'])}</em> ({_e(lc['statement']['provenance'])})</p>")
        parts.append(_diagram(lc, ts) + "</section>")
    for kind, title in KIND_TITLES.items():
        rs = [r for r in rules if r["kind"] == kind]
        if not rs:
            continue
        parts.append(f"<h2>{title}</h2><table><thead><tr><th>Rule</th><th>Explanation</th><th>Statement</th><th>Provenance</th><th>Where</th></tr></thead><tbody>")
        groups = _default_groups(rs) if kind == "side-effect" else {}
        grouped = {r["id"] for g in groups.values() for r in g}
        for r in rs:
            if r["id"] not in grouped:
                parts.append(_row(r))
        for name, g in sorted(groups.items()):
            provenance = ", ".join(sorted({r["provenance"] for r in g}))
            items = "".join(f"<li><code>{_e(r['id'])}</code> — {_text(r.get('explanation', ''))}</li>" for r in g)
            parts.append(f"<tr class='group'><td colspan='3'><details><summary>database default of <code>{_e(name)}</code> on "
                         f"{len(g)} entities</summary><ul>{items}</ul></details></td><td>{_e(provenance)}</td>"
                         f"<td>{len(g)} tables</td></tr>")
        parts.append("</tbody></table>")
    if model["needs_attention"]:
        parts.append("<h2>Needs attention</h2><ul>" + "".join(f"<li>{_text(n)}</li>" for n in model["needs_attention"]) + "</ul>")
    style = ("body{font-family:system-ui,sans-serif;margin:2em;color:#222}table{border-collapse:collapse;margin:1em 0;font-size:.9em}"
             "th,td{border:1px solid #ccc;padding:.3em .5em;text-align:left;vertical-align:top}th{background:#f2f2f2}"
             "rect.state{fill:#FFC000;stroke:#7F6000}rect.star{fill:#eee;stroke:#999;stroke-dasharray:4}"
             "svg text{font-size:12px}path.arc{fill:none;stroke:#333}text.label{fill:#555;font-size:11px}"
             ".held{color:#7F6000}section{margin:1.5em 0;overflow-x:auto}tr.group td{background:#fafafa}details ul{margin:.4em 0}")
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<title>Domain — {_e(model['codebase'])}</title><style>{style}</style></head><body>"
            + "".join(parts) + "</body></html>\n")
