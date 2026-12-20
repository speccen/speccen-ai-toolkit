#!/usr/bin/env python3
"""The behaviour layer's view.html: one self-contained page rendered in Python (no JavaScript, no network).

It uses the design tokens of the domain view (render_domain_view.py, loaded by path): the same colours (light
and dark), eyebrow, fact strip, numbered sections and provenance tags, at the full width of the window. One card
per operation, in a responsive grid, with its explanation and its steps as an indented call tree with rule badges;
then the rule tables by kind, each rule with its STE explanation.
"""

import html
import importlib.util
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
KIND_TITLES = {"gate": "Gates", "route": "Routes", "reject": "Rejects", "sequence": "Sequences", "derive": "Derived arguments"}
KIND_ONE = {"gate": "gate", "route": "route", "reject": "reject", "sequence": "sequence", "derive": "derived argument"}


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DOMAIN_VIEW = _load(HERE.parent.parent / "arch-ontology-components-domain" / "scripts" / "render_domain_view.py", "render_domain_view_for_behaviour")
STYLE = DOMAIN_VIEW.STYLE + """
.ops{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,620px),1fr));gap:16px;align-items:start}
.op{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px;display:grid;gap:10px}
ul.tree{margin:0;padding-left:18px;display:grid;gap:3px;font-size:14px}ul.tree ul.tree{margin-top:3px}
.badge{display:inline-block;font-family:var(--mono);font-size:11px;padding:0 6px;margin-left:4px;border-radius:4px;background:var(--new-soft);color:var(--new)}
.where{color:var(--muted);font-family:var(--mono);font-size:12px}
"""
_e = DOMAIN_VIEW._e
_text = DOMAIN_VIEW._text
_tag = DOMAIN_VIEW._tag


def _tree(steps):
    if not steps:
        return ""
    items = []
    for s in steps:
        badges = "".join(f"<span class='badge' title='{_e(rid)}'>{_e(rid)}</span>" for rid in s.get("rules", []))
        where = f"<span class='where'>{_e(s['file'])}:{s['line']}</span>"
        if s.get("to"):
            head = f"calls <code>{_e(s['to'])}</code>{' (cycle)' if s.get('cycle') else ''}"
        elif s.get("method"):
            head = f"runs <code>{_e(s['method'])}</code>"
        elif s.get("exit"):
            head = f"{'throws' if s['exit'] == 'throw' else 'returns'} when <code>{_e(s['condition'])}</code>"
        else:
            head = f"publishes <code>{_e(s['event'])}</code> → <code>{_e(s['handler'])}</code>"
        items.append(f"<li>{head} {where}{badges}{_tree(s.get('steps', []))}</li>")
    return "<ul class='tree'>" + "".join(items) + "</ul>"


def render(model):
    c = model["counts"]
    rules = model["rules"]
    kinds = [(k, t) for k, t in KIND_TITLES.items() if any(r["kind"] == k for r in rules)]
    def fact(n, one, many):
        return f"<span class='fact'><b>{n}</b> {_e(one if n == 1 else many)}</span>"
    facts = [fact(c["rules"], "rule", "rules"), fact(c["operations"], "operation", "operations")]
    facts += [fact(c.get(k, 0), KIND_ONE[k], t.lower()) for k, t in kinds]
    facts.append(fact(len(model["needs_attention"]), "needs attention", "need attention"))
    toc = ["<a href='#operations'>Operations</a>"] + [f"<a href='#{k}'>{_e(t)}</a>" for k, t in kinds]
    if model["needs_attention"]:
        toc.append("<a href='#attention'>Needs attention</a>")
    parts = ["<header class='top'>",
             f"<div class='eyebrow'>speccen · system ontology · behaviour layer · {_e(model['codebase'])}</div>",
             f"<h1>Behaviour — {_e(model['codebase'])}</h1>",
             "<p class='lead'>The integration rules of the codebase: the business rules that control how one component calls "
             "the next. Facts with provenance, each with an explanation in Simplified Technical English.</p>",
             f"<div class='facts'>{''.join(facts)}</div>", f"<nav class='toc'>{''.join(toc)}</nav>", "</header>"]
    n = 1
    parts.append(f"<section id='operations'><div class='secnum'>{n} · OPERATIONS</div><h2>Operations</h2>"
                 "<p class='prose'>Each card shows the steps of one operation. A badge is a rule on that step.</p><div class='ops'>")
    for o in model["operations"]:
        play = len(o["in_play"])
        parts.append(f"<div class=\"op\" id='op-{_e(o['id'])}'><h3>{_e(o['id'])}</h3><p class='prose'>{_text(o['explanation'])}</p>"
                     f"{_tree(o['steps']) or '<p>No component call.</p>'}"
                     f"<p class='where'>{len(o['rules'])} rules · {play} rules and constraints in play</p></div>")
    parts.append("</div></section>")
    for kind, title in kinds:
        n += 1
        parts.append(f"<section id='{kind}'><div class='secnum'>{n} · {_e(title.upper())}</div><h2>{title}</h2>"
                     "<figure><table><thead><tr><th>Rule</th><th>Explanation</th><th>Statement</th><th>Provenance</th>"
                     "<th>Where</th></tr></thead><tbody>")
        for r in (r for r in rules if r["kind"] == kind):
            st = f"<span class='statement'>{_text(r['statement']['text'])}</span>" if r.get("statement") else "—"
            where = "<br>".join(f"<code>{_e(p['file'])}:{p['line']}</code>" for p in r["enforced_at"] if p.get("file"))
            parts.append(f"<tr><td><code>{_e(r['id'])}</code></td><td>{_text(r['explanation'])}</td><td>{st}</td>"
                         f"<td>{_tag(r['provenance'])}</td><td>{where}</td></tr>")
        parts.append("</tbody></table></figure></section>")
    if model["needs_attention"]:
        n += 1
        parts.append(f"<section id='attention'><div class='secnum'>{n} · NEEDS ATTENTION</div><h2>Needs attention</h2>"
                     "<ul class='tight prose'>" + "".join(f"<li>{_text(x)}</li>" for x in model["needs_attention"]) + "</ul></section>")
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>Behaviour — {_e(model['codebase'])}</title><style>{STYLE}</style></head><body><div class='wrap'>"
            + "".join(parts) + "</div></body></html>\n")
