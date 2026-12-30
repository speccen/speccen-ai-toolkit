#!/usr/bin/env python3
"""The behaviour layer's view.html: one self-contained page rendered in Python (no JavaScript, no network).

It uses the design tokens of the domain view (render_domain_view.py, loaded by path), at the full width of the
window. An operation index, then one card per operation: its sequence diagram (render_sequence.py), the business
sentences of its rules, the state changes of its steps, one line per rule, the entry checks, the steps as a call tree, and the rules and constraints in
play. Then the rule tables by kind, each rule in two columns: STE and the rule DSL. Every name links to the view of the layer that owns it (ontology_links.py),
but only when that view exists: `targets` maps a layer to the relative path of its view.
"""

import importlib.util
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
KIND_TITLES = {"gate": "Gates", "route": "Routes", "reject": "Rejects", "sequence": "Sequences", "derive": "Derived arguments",
               "failure": "Failures", "permission": "Permissions"}
KIND_ONE = {"gate": "gate", "route": "route", "reject": "reject", "sequence": "sequence", "derive": "derived argument",
            "failure": "failure", "permission": "permission"}
KIND_MARK = {"gate": "gate", "route": "route", "reject": "reject", "sequence": "sequence", "derive": "derive", "failure": "failure", "permission": "permission"}


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DOMAIN_VIEW = _load(HERE.parent.parent / "arch-ontology-components-domain" / "scripts" / "render_domain_view.py", "render_domain_view_for_behaviour")
LINKS = _load(HERE.parent.parent / "ontology_links.py", "ontology_links_for_behaviour_view")
SEQUENCE = _load(HERE / "render_sequence.py", "render_sequence_for_behaviour_view")
MODEL = _load(HERE / "behaviour_model.py", "behaviour_model_for_behaviour_view")
STYLE = DOMAIN_VIEW.STYLE + SEQUENCE.STYLE + "".join(f".seq .k-{k} rect{{fill:var(--k-{k}-soft)}}.seq .k-{k} text{{fill:var(--k-{k})}}" for k in KIND_TITLES) + """
:root{--k-gate:#1f5fbf;--k-gate-soft:#e0eafa;--k-route:#7340b0;--k-route-soft:#eee4f8;--k-reject:#b1281f;--k-reject-soft:#f8e1df;
--k-sequence:#0b7a75;--k-sequence-soft:#dcf1ef;--k-derive:#9a6100;--k-derive-soft:#fbeed8;--k-failure:#b8146b;--k-failure-soft:#fbe0ee;--k-permission:#4a5768;--k-permission-soft:#e4e8ee;--k-state:#2c7a4b;--k-state-soft:#e1f1e7}
@media (prefers-color-scheme:dark){:root{--k-gate:#7fb0f5;--k-gate-soft:#15263d;--k-route:#c39cf0;--k-route-soft:#271a38;--k-reject:#f07c72;--k-reject-soft:#321816;
--k-sequence:#5fd0c8;--k-sequence-soft:#10302e;--k-derive:#e2a64a;--k-derive-soft:#2d2213;--k-failure:#ff7dbb;--k-failure-soft:#3a1229;--k-permission:#aab8ca;--k-permission-soft:#232b36;--k-state:#5cc28a;--k-state-soft:#12291c}}
a{color:var(--accent)}a.plain{color:inherit;text-decoration:none}a.plain:hover{text-decoration:underline}
.legend{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:13px;color:var(--muted)}
.mark{display:inline-block;font-family:var(--mono);font-size:11px;padding:0 6px;border-radius:4px;text-decoration:none;white-space:nowrap}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-left:3px;vertical-align:middle}
.k-gate{background:var(--k-gate-soft);color:var(--k-gate)}.dot.k-gate{background:var(--k-gate)}
.k-route{background:var(--k-route-soft);color:var(--k-route)}.dot.k-route{background:var(--k-route)}
.k-reject{background:var(--k-reject-soft);color:var(--k-reject)}.dot.k-reject{background:var(--k-reject)}
.k-sequence{background:var(--k-sequence-soft);color:var(--k-sequence)}.dot.k-sequence{background:var(--k-sequence)}
.k-derive{background:var(--k-derive-soft);color:var(--k-derive)}.dot.k-derive{background:var(--k-derive)}
.k-failure{background:var(--k-failure-soft);color:var(--k-failure)}.dot.k-failure{background:var(--k-failure)}
.k-permission{background:var(--k-permission-soft);color:var(--k-permission)}.dot.k-permission{background:var(--k-permission)}
.k-state{background:var(--k-state-soft);color:var(--k-state)}.dot.k-state{background:var(--k-state)}
.index{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:12px}
.index div{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 12px;font-size:14px}
.index ul{margin:4px 0 0;padding-left:18px}
.ops{display:grid;grid-template-columns:minmax(0,1fr);gap:16px;align-items:start}
.op{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px;display:grid;grid-template-columns:minmax(0,1fr);gap:8px;scroll-margin-top:12px}
.op:target,tr:target,figure:target,div:target{outline:2px solid var(--accent);outline-offset:2px}
.op h3{margin:0}.op h4{margin:6px 0 0;font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}
.oplinks{font-size:13px;color:var(--muted)}.oplinks a{margin-right:10px}
.op ul{margin:0;padding-left:18px;display:grid;gap:3px;font-size:14px}
ul.tree ul.tree{margin-top:3px}.chg{font-size:13px;margin-left:4px}
.src{color:var(--muted);font-size:11px;cursor:help;margin-left:4px}
.reach{font-size:13px;color:var(--muted)}
td code.rid{display:block;margin-top:4px;color:var(--muted);font-size:11px;word-break:break-all}
"""
_e = DOMAIN_VIEW._e
_text = DOMAIN_VIEW._text
_tag = DOMAIN_VIEW._tag
_two_columns = DOMAIN_VIEW._two_columns


def label(rule_id):
    """The human label of a rule: its kind and the subject of its id, without the hash."""
    kind, rest = rule_id.split(":", 1)
    subject = rest.split("#")[0].replace("->", " → ").replace("=>", " ⇒ ").replace("@", " at ")
    return f"{KIND_ONE.get(kind, kind).capitalize()}: {subject}"


def _subject_label(rule_id):
    return rule_id.split(":", 1)[1].split("#")[0].replace("->", " → ").replace("=>", " ⇒ ").replace("@", " at ")


class _Ctx:
    def __init__(self, model, targets):
        self.model = model
        self.targets = targets or {}
        self.by_id = {r["id"]: r for r in model["rules"]}
        self.twice = MODEL.twice([o["steps"] for o in model["operations"]])  # the lists of steps that the page needs more than one time
        self.shown, self.card = {}, None  # {the id of a list: the operation that shows it}, the operation of this card

    def out(self, inner, layer, key, element_id, cls=None):
        """`inner` as a link to an element of another layer's view, or as it is when that view does not exist."""
        path = self.targets.get(layer)
        if not path:
            return inner
        c = f" class='{cls}'" if cls else ""
        return f"<a{c} href=\"{_e(LINKS.href(path, key, element_id))}\">{inner}</a>"

    def mark(self, rid):
        kind = rid.split(":", 1)[0]
        return (f"<a class=\"mark k-{kind}\" href=\"{_e(LINKS.href('', 'r', rid))}\" title=\"{_e(rid)}\">"
                f"{_e(KIND_MARK.get(kind, kind))}</a>")

    def rule_link(self, rid):
        return f"<a class='plain' href=\"{_e(LINKS.href('', 'r', rid))}\" title=\"{_e(rid)}\">{_e(_subject_label(rid))}</a>"

    def component(self, name):
        return self.out(f"<code>{_e(name)}</code>", "components", "c", name)

    def method(self, qualified):
        comp, _, member = qualified.partition(".")
        inner = f"<code>{_e(comp)}</code>.<code>{_e(member)}</code>" if member else f"<code>{_e(comp)}</code>"
        return self.out(inner, "components", "c", comp, cls="plain")

    def domain_rule(self, rid, text):
        return self.out(text, "domain", "r", rid)

    def table(self, name):
        if name not in self.targets.get("tables", ()):
            return f"<code>{_e(name)}</code>"
        return self.out(f"<code>{_e(name)}</code>", "data-store", "t", name)


def _entry_model(r):
    return r.get("model") or r["id"].split(":", 1)[1].split("@")[0].split(".")[0]


def _is_entry(r):
    return r["kind"] == "reject" and bool(r.get("attribute") or r.get("validator"))


def _changes(ctx, s):
    out = []
    for ch in s.get("state_changes", []):
        if ch["kind"] == "transition":
            inner = f"sets <code>{_e(ch['property'])}</code> → <code>{_e(ch['value'])}</code>"
        else:
            inner = f"raises <code>{_e(ch['event'])}</code>"
        out.append(f"<span class='chg'><span class='mark k-state'>state</span> {ctx.domain_rule(ch['rule'], inner)}</span>")
    return "".join(out)


def _shared(ctx, s):
    """(the attribute of the item, the text after it) of a step whose steps the page has one time, at its first place."""
    at = s.get("steps_id")
    if at not in ctx.twice:
        return "", None
    if at not in ctx.shown:
        ctx.shown[at] = ctx.card
        return f" id=\"{_e(LINKS.anchor('s', at))}\"", None
    where = "above" if ctx.shown[at] == ctx.card else f"in {_e(ctx.shown[at])}"
    return "", f" <a class='plain' href=\"{_e(LINKS.href('', 's', at))}\">its steps are {where}</a>"


def _tree(ctx, steps):
    if not steps:
        return ""
    items = []
    for s in steps:
        marks = "".join(ctx.mark(rid) for rid in s.get("rules", []))
        src = f"<span class='src' title=\"{_e(s['file'])}:{s['line']}\">source</span>"
        extra = ""
        if s.get("to"):
            head = f"calls {ctx.method(s['to'])}{' (cycle)' if s.get('cycle') else ''}"
        elif s.get("method"):
            head = f"runs <code>{_e(s['method'])}</code>"
        elif s.get("exit"):
            head = f"{'throws' if s['exit'] == 'throw' else 'returns'} when <code>{_e(s['condition'])}</code>"
            stops = [x for rid in s.get("rules", []) for x in ctx.by_id.get(rid, {}).get("stops", [])]
            if stops:
                extra = (f"<details><summary>stops {len(stops)} later {'call' if len(stops) == 1 else 'calls'}</summary><ul>"
                         + "".join(f"<li>{ctx.method(x)}</li>" for x in stops) + "</ul></details>")
        else:
            head = f"publishes <code>{_e(s['event'])}</code> → {ctx.method(s['handler'])}"
        item, link = _shared(ctx, s)
        items.append(f"<li{item}>{head} {marks}{_changes(ctx, s)}{src}{extra}{' (its steps are above)' if s.get('repeated') else ''}{_tree(ctx, s.get('steps', [])) if link is None else link}</li>")
    return "<ul class='tree'>" + "".join(items) + "</ul>"


def _all_steps(steps):
    for s in steps:
        yield s
        yield from _all_steps(s.get("steps", []))


def _in_play(ctx, o):
    dom = [p for p in o["in_play"] if p["layer"] == "domain"]
    store = [p for p in o["in_play"] if p["layer"] == "data-store"]
    if not dom and not store:
        return ""
    parts = [f"<h4>In play: {len(dom)} domain {'rule' if len(dom) == 1 else 'rules'}, {len(store)} data-store "
             f"{'constraint' if len(store) == 1 else 'constraints'}</h4><ul>"]
    defaults = [p for p in dom if p["id"].endswith("@default")]
    for p in dom:
        if p in defaults:
            continue
        inner = f"<code>{_e(_subject_label(p['id']))}</code>"
        parts.append(f"<li><span class='mark k-state'>{_e(p['kind'])}</span> {ctx.domain_rule(p['id'], inner)} "
                     f"<span class='reach'>— {_e(p['reason'])} ({_e(p['provenance'])})</span></li>")
    if defaults:
        names = sorted({p["id"].split(":", 1)[1].rsplit("@", 1)[0].split(".", 1)[-1] for p in defaults})
        items = "".join(f"<li>{ctx.domain_rule(p['id'], '<code>' + _e(_subject_label(p['id'])) + '</code>')}</li>" for p in defaults)
        parts.append(f"<li><details><summary>{len(defaults)} database {'default' if len(defaults) == 1 else 'defaults'}: "
                     f"{', '.join('<code>' + _e(n) + '</code>' for n in names)}</summary><ul>{items}</ul></details></li>")
    for p in store:
        parts.append(f"<li>{ctx.table(p['table'])} {_e(p['kind'])} <code>{_e(p['constraint'])}</code>: <code>{_e(p['text'])}</code></li>")
    parts.append("</ul>")
    return "".join(parts)


def _diagram(ctx, o):
    """The sequence diagram of an operation, or a sentence when the scan found no step."""
    def mark(rid):
        kind = rid.split(":", 1)[0]
        return LINKS.href("", "r", rid), KIND_MARK.get(kind, kind), f"k-{kind}"

    svg = SEQUENCE.diagram(ctx.model, o, mark, lambda rid: ((ctx.by_id.get(rid) or {}).get("statement") or {}).get("text"))
    if not svg:
        return "<h4>Sequence</h4><p class='reach'>The scan found no step for this operation. The code can have a call in a form that the scan does not read.</p>"
    return f"<h4>Sequence</h4><figure class=\"seq\" data-operation=\"{_e(o['id'])}\">{svg}</figure>"


def _card(ctx, o):
    ctx.card = o["id"]
    rules = [ctx.by_id[i] for i in o["rules"] if i in ctx.by_id]
    entry = [r for r in rules if _is_entry(r)]
    other = [r for r in rules if not _is_entry(r)]
    links = [ctx.out("call chain", "components", "o", o["id"]), ctx.out(f"component {_e(o['component'])}", "components", "c", o["component"])]
    links = [x for x in links if x.startswith("<a")]
    parts = [f"<div class=\"op\" id=\"{_e(LINKS.anchor('o', o['id']))}\"><h3>{_e(o['id'])}</h3>"]
    if links:
        parts.append(f"<div class='oplinks'>{''.join(links)}</div>")
    statements = [r["statement"]["text"] for r in rules if r.get("statement")]
    if statements:
        parts.append(f"<p class='prose statement'>{' '.join(_text(s) for s in statements)}</p>")
    parts.append(_diagram(ctx, o))
    changes, seen = [], set()
    for s in _all_steps(o["steps"]):
        for ch in s.get("state_changes", []):
            key = (ch["rule"],)
            if key in seen:
                continue
            seen.add(key)
            if ch["kind"] == "transition":
                inner = f"Sets <code>{_e(ch['property'])}</code> to <code>{_e(ch['value'])}</code>"
            else:
                inner = f"Raises <code>{_e(ch['event'])}</code> when <code>{_e(ch['property'])}</code> becomes <code>{_e(ch['value'])}</code>"
            changes.append(f"<li><span class='mark k-state'>state</span> {ctx.domain_rule(ch['rule'], inner)}</li>")
    if changes:
        parts.append("<h4>State changes</h4><ul>" + "".join(changes) + "</ul>")
    parts.append("<h4>Rules</h4>")
    if len(rules) > MODEL.MANY_RULES:
        kinds = [(k, sum(r["kind"] == k for r in rules)) for k in KIND_TITLES]
        parts.append(f"<p class='reach'>{len(rules)} rules control this operation. The marks at the steps are links to them, and the tables below explain them: "
                     + ", ".join(f"<b>{n}</b> <a href='#{k}'>{_e(KIND_TITLES[k].lower())}</a>" for k, n in kinds if n) + ".</p>")
        entry = []
    elif other:
        parts.append("<ul>" + "".join(f"<li>{ctx.mark(r['id'])} {ctx.rule_link(r['id'])} — {_text(r['explanation'])}</li>" for r in other) + "</ul>")
    else:
        parts.append("<p class='reach'>No integration rule controls the calls of this operation.</p>")
    if entry:
        parts.append("<h4>Entry checks</h4><ul>" + "".join(
            f"<li>{ctx.mark(r['id'])} {ctx.rule_link(r['id'])} on {ctx.out('<code>' + _e(_entry_model(r)) + '</code>', 'components', 'm', _entry_model(r))}"
            f" — {_text(r['explanation'])}</li>" for r in entry) + "</ul>")
    calls = {s["to"] for s in _all_steps(o["steps"]) if s.get("to")}
    tables = ", ".join(ctx.table(t) for t in o["tables"]) or "none"
    parts.append(f"<h4>Steps</h4><p class='reach'>Reaches {len(calls)} component {'method' if len(calls) == 1 else 'methods'}; tables: {tables}.</p>")
    parts.append(_tree(ctx, o["steps"]) or "<p>No component call.</p>")
    parts.append(_in_play(ctx, o))
    parts.append("</div>")
    return "".join(parts)


def _index(ctx, model):
    by_comp = {}
    for o in model["operations"]:
        by_comp.setdefault(o["component"], []).append(o)
    parts = []
    for comp in sorted(by_comp):
        items = []
        for o in by_comp[comp]:
            kinds = sorted({i.split(":", 1)[0] for i in o["rules"]})
            dots = "".join(f"<span class='dot k-{k}' title='{_e(KIND_ONE.get(k, k))}'></span>" for k in kinds)
            n = sum(len(s.get("state_changes", [])) for s in _all_steps(o["steps"]))
            state = f" <span class='dot k-state' title='state changes'></span><small>{n}</small>" if n else ""
            items.append(f"<li><a href=\"{_e(LINKS.href('', 'o', o['id']))}\">{_e(o['id'].split('.', 1)[1])}</a>{dots}{state}</li>")
        parts.append(f"<div><b>{ctx.component(comp)}</b><ul>{''.join(items)}</ul></div>")
    return "<div class='index'>" + "".join(parts) + "</div>"


def render(model, targets=None):
    MODEL.name_lists(model["operations"])
    ctx = _Ctx(model, targets)
    c = model["counts"]
    rules = model["rules"]
    kinds = [(k, t) for k, t in KIND_TITLES.items() if any(r["kind"] == k for r in rules)]

    def fact(n, one, many):
        return f"<span class='fact'><b>{n}</b> {_e(one if n == 1 else many)}</span>"
    facts = [fact(c["rules"], "rule", "rules"), fact(c["operations"], "operation", "operations")]
    facts += [fact(c.get(k, 0), KIND_ONE[k], t.lower()) for k, t in kinds]
    facts.append(fact(len(model["needs_attention"]), "needs attention", "need attention"))
    legend = ["<span>Kinds:</span>"] + [f"<span class='mark k-{k}'>{_e(KIND_MARK[k])}</span> {_e(KIND_ONE[k])}" for k, _ in kinds]
    legend.append("<span class='mark k-state'>state</span> state change or domain rule")
    toc = ["<a href='#index'>Operation index</a>", "<a href='#operations'>Operations</a>"] + [f"<a href='#{k}'>{_e(t)}</a>" for k, t in kinds]
    if model["needs_attention"]:
        toc.append("<a href='#attention'>Needs attention</a>")
    layers = [(n, l) for n, l in (("Components", "components"), ("Domain", "domain"), ("Data store", "data-store"), ("Rules", "rules")) if l in ctx.targets]
    other = (" · Other layers: " + " · ".join(f"<a href=\"{_e(ctx.targets[l])}\">{n}</a>" for n, l in layers)) if layers else ""
    parts = ["<header class='top'>",
             f"<div class='eyebrow'>speccen · system ontology · behaviour layer · {_e(model['codebase'])}</div>",
             f"<h1>Behaviour — {_e(model['codebase'])}</h1>",
             "<p class='lead'>How each operation behaves: the business rules that control how one component calls the next, "
             "and the states that the calls change. The diagram of an operation reads from top to bottom: an arrow is a call, a box with a point on each side is a test, "
             "and the column on the right shows where a method stops. A red box is a problem: a fault that nobody looks at. The tables give each rule in Simplified Technical English and in the rule DSL. Select a name to open it in the view of its own layer.</p>",
             f"<div class='facts'>{''.join(facts)}</div>", f"<div class=\"legend\">{''.join(legend)}</div>",
             f"<nav class='toc'>{''.join(toc)}{other}</nav>", "</header>"]
    n = 1
    parts.append(f"<section id=\"index\"><div class='secnum'>{n} · OPERATION INDEX</div><h2>Operation index</h2>"
                 "<p class='prose'>Every operation by its component. A dot is a kind of rule on the operation. "
                 "Use the browser's find to search the page.</p>" + _index(ctx, model) + "</section>")
    n += 1
    parts.append(f"<section id=\"operations\"><div class='secnum'>{n} · OPERATIONS</div><h2>Operations</h2><div class='ops'>")
    parts += [_card(ctx, o) for o in model["operations"]]
    parts.append("</div></section>")
    for kind, title in kinds:
        n += 1
        parts.append(f"<section id='{kind}'><div class='secnum'>{n} · {_e(title.upper())}</div><h2>{title}</h2>"
                     "<figure><table><thead><tr><th>Rule</th><th>Simplified Technical English</th><th>DSL</th><th>Operations</th>"
                     "<th>Depends on</th><th>Provenance</th><th>Where</th></tr></thead><tbody>")
        for r in (r for r in rules if r["kind"] == kind):
            ops = [g["ref"] for g in r["governs"] if g["type"] == "operation"]
            op_links = "<br>".join(f"<a href=\"{_e(LINKS.href('', 'o', op))}\">{_e(op)}</a>" for op in ops) or "—"
            deps = "<br>".join(ctx.domain_rule(l["id"], f"<code>{_e(_subject_label(l['id']))}</code>") + f" {_tag(l['provenance'])}"
                               for l in r.get("links") or []) or "—"
            where = [f"<code>{_e(p['file'])}:{p['line']}</code>" for p in r["enforced_at"] if p.get("file")]
            where_html = (f"<details><summary>{len(where)} {'place' if len(where) == 1 else 'places'}</summary>{'<br>'.join(where)}</details>"
                          if where else "—")
            parts.append(f"<tr id=\"{_e(LINKS.anchor('r', r['id']))}\"><td class='rule'><span class='mark k-{kind}'>{_e(KIND_MARK[kind])}</span> "
                         f"{_e(_subject_label(r['id']))}<code class='rid'>{_e(r['id'])}</code></td>{_two_columns(r)}"
                         f"<td data-label=\"Operations\">{op_links}</td><td data-label=\"Depends on\">{deps}</td>"
                         f"<td data-label=\"Provenance\">{_tag(r['provenance'])}</td><td data-label=\"Where\">{where_html}</td></tr>")
        parts.append("</tbody></table></figure></section>")
    if model["needs_attention"]:
        n += 1
        parts.append(f"<section id='attention'><div class='secnum'>{n} · NEEDS ATTENTION</div><h2>Needs attention</h2>"
                     "<ul class='tight prose'>" + "".join(f"<li>{_text(x)}</li>" for x in model["needs_attention"]) + "</ul></section>")
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>Behaviour — {_e(model['codebase'])}</title><style>{STYLE}</style></head><body><div class='wrap'>"
            + "".join(parts) + "</div></body></html>\n")
