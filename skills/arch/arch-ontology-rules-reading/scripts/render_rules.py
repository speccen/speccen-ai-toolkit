#!/usr/bin/env python3
"""The pages of the layer `rules`: rules.md for agents and the git website, view.html for people.

Both have the same content in the same order: how the rules were found and their scope, the differences by conclusion, the closed
keys, and the rules by subject. view.html is one page without a script and without a network, in the design of the domain view.
"""

import html
import importlib.util
import json
import pathlib
import re
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parent.parent
TO_ROOT = "../../../../../"  # from .speccen/architecture/ontology/rules/<codebase>/
CONCLUSIONS = {"code": ("The code is probably wrong", "t-bad"), "comment": ("The comment is wrong or old", "t-new"), "unused": ("The code is not used", "t-off")}
AGAIN = "check again"
HOW = ("An agent read the code and its comments, and wrote each rule and difference with a proof. A script checks at each build that the text of "
       "the proof is in the file. Nobody ran the application. So each rule is inferred, and each difference is a probable one until a person looks at it.")


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


LINKS = _load(ARCH / "ontology_links.py", "ontology_links_for_rules_view")
STYLE = _load(ARCH / "arch-ontology-components-domain" / "scripts" / "render_domain_view.py", "domain_view_for_rules_view").STYLE + """
.t-off{background:var(--sunk);color:var(--muted)}.diff{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--line);border-radius:8px;padding:14px 16px;display:grid;gap:10px;overflow-wrap:anywhere}
.diff.code{border-left-color:var(--bad)}.diff.comment{border-left-color:var(--new)}.diff h3{margin:0}.sides{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:12px}
.sides div{background:var(--sunk);border-radius:6px;padding:8px 12px}.name{display:block;font-size:12px;color:var(--muted)}td.proof{min-width:260px;overflow-wrap:anywhere}
"""


def escape(text):
    return html.escape(str(text), quote=True)


def source_link(proof):
    return f"{TO_ROOT}{urllib.parse.quote(proof['path'], safe='/')}#L{proof['line']}"


def _scope(model):
    return f"Only these subjects were read: {'; '.join(model['subjects'])}." if model["subjects"] else "No subject was read yet."


def _by_conclusion(model):
    return [(k, title, tag, [d for d in model["differences"] if d["conclusion"] == k]) for k, (title, tag) in CONCLUSIONS.items()]


# --- rules.md ---

def _m(text):
    """A text of the agent in Markdown, without a format or a link of its own."""
    return re.sub(r"([\\|\[\]`*~#]|(?<!\w)_|_(?!\w))", r"\\\1", html.escape(str(text), quote=False))


def _md_proof(proof):
    if proof["gone"]:
        return f"**{AGAIN}**: {_m(proof['gone'])}"
    return f"[{_m(proof['path'])}:{proof['line']}]({source_link(proof).replace('(', '%28').replace(')', '%29')})"


def _md_other_rule(rule_id, links, folder):
    if rule_id not in links:
        return f" · rule `{rule_id}`" if rule_id else ""
    layer = links[rule_id][0]
    return f" · rule `{rule_id}` of the [{layer} layer](../../{layer}/{urllib.parse.quote(folder)}/summary.md)"


def markdown(model, links, folder):
    c, name = model["counts"], model["codebase"]
    lines = ["---", 'type: "Summary"', 'kind: "rules"', f"codebase: {json.dumps(name, ensure_ascii=False)}",
             f"description: {json.dumps(f'Rules of {name} in plain English, read from code and comments, and the places where code and comments disagree', ensure_ascii=False)}", "---", "",
             f"# Rules read from code and comments — {_m(name)}", "",
             f"{c['rules']} rules · {c['differences']} differences · {c['closed']} closed · {c['check_again']} to check again. Format `{model['format']}`.", "",
             HOW, "", f"**Scope.** {_m(_scope(model))}", "", "## Differences", "",
             "A difference is a place where a comment or a name says something else than the code does."]
    if not model["differences"]:
        lines += ["", "None."]
    for _, title, _, found in _by_conclusion(model):
        if found:
            lines += ["", f"### {title}"]
        for d in found:
            lines += ["", f"#### <a id=\"{escape(LINKS.anchor('d', d['key']))}\"></a>{_m(d['key'])} — {_m(d['title'])}", "",
                      f"- **Subject:** {_m(d['subject'])}",
                      f"- **The comment or name says:** {_m(d['comment_says'])} ({_md_proof(d['comment_proof'])})",
                      f"- **The code does:** {_m(d['code_does'])} ({_md_proof(d['code_proof'])})",
                      f"- **Effect:** {_m(d['effect'])}"] + ([f"- **Issue:** {_m(d['issue'])}"] if d["issue"] else [])
    if model["closed"]:
        lines += ["", "## Closed", "", "These differences are solved or withdrawn. Their keys are not used again.", ""]
        lines += [f"- <a id=\"{escape(LINKS.anchor('d', x['key']))}\"></a>{_m(x['key'])}: {_m(x['reason'])}" for x in model["closed"]]
    lines += ["", "## Rules"]
    for subject in model["subjects"]:
        lines += ["", f"### {_m(subject)}", ""]
        rules = [r for r in model["rules"] if r["subject"] == subject]
        for r in rules:
            other = _md_other_rule(r["rule_id"], links, folder)
            lines.append(f"- <a id=\"{escape(LINKS.anchor('r', r['id']))}\"></a>{_m(r['text'])} ({_md_proof(r['proof'])}){other}")
        if not rules:
            lines.append("No rule.")
    return "\n".join(lines) + "\n"


# --- view.html ---

def _proof(proof):
    if proof["gone"]:
        return f"<span class='tag t-new'>{AGAIN}</span> {escape(proof['gone'])}"
    return f"<a href=\"{escape(source_link(proof))}\"><code>{escape(proof['path'])}:{proof['line']}</code></a>"


def _id(key, element_id):
    return f'id="{escape(LINKS.anchor(key, element_id))}"'


def _difference(d, tag):
    issue = f" <span class='tag t-chg'>issue {escape(d['issue'])}</span>" if d["issue"] else ""
    return (f"<div class='diff {d['conclusion']}' {_id('d', d['key'])}><h3>{escape(d['key'])} — {escape(d['title'])}</h3>"
            f"<p><span class='tag {tag}'>{d['conclusion']}</span>{issue} {escape(d['subject'])}</p><div class='sides'>"
            f"<div><span class='name'>The comment or name says</span>{escape(d['comment_says'])}<br>{_proof(d['comment_proof'])}</div>"
            f"<div><span class='name'>The code does</span>{escape(d['code_does'])}<br>{_proof(d['code_proof'])}</div></div>"
            f"<p><span class='name'>Effect</span>{escape(d['effect'])}</p></div>")


def _other_rule(r, links):
    if not r["rule_id"]:
        return "—"
    layer, link = links.get(r["rule_id"], (None, None))
    code = f"<code>{escape(r['rule_id'])}</code>"
    return (f"<a href=\"{escape(link)}\">{code}</a>" if link else code) + (f"<br>{layer} layer" if layer else "")


def view(model, links, targets):
    c, name = model["counts"], escape(model["codebase"])
    groups = [g for g in _by_conclusion(model) if g[3]]
    toc = [f"<a href='#{k}'>{title} ({len(found)})</a>" for k, title, _, found in groups]
    toc += (["<a href='#closed'>Closed</a>"] if model["closed"] else []) + ["<a href='#rules'>Rules</a>"]
    others = [(n, targets[k]) for n, k in (("Components", "components"), ("Domain", "domain"), ("Behaviour", "behaviour"), ("Data store", "data-store")) if k in targets]
    if others:
        toc.append(" · Other layers: " + " · ".join(f"<a href=\"{escape(path)}\">{n}</a>" for n, path in others))
    facts = [(c["subjects"], "subjects"), (c["rules"], "rules"), (c["differences"], "differences"), (c["closed"], "closed"), (c["check_again"], "to check again")]
    parts = ["<header class='top'>", f"<div class='eyebrow'>speccen · system ontology · rules layer · {name}</div>", f"<h1>Rules — {name}</h1>",
             f"<p class='lead'>The rules of the codebase in plain English, and the places where a comment and the code disagree.</p>",
             f"<div class='facts'>{''.join(f'<span class=fact><b>{n}</b> {t}</span>' for n, t in facts)}</div>",
             f"<p>{escape(HOW)}</p><p><b>Scope.</b> {escape(_scope(model))}</p>", f"<nav class='toc'>{''.join(toc)}</nav>", "</header>"]
    number = 0
    for k, title, tag, found in groups:
        number += 1
        parts.append(f"<section id='{k}'><div class='secnum'>{number} · DIFFERENCES</div><h2>{title}</h2>" + "".join(_difference(d, tag) for d in found) + "</section>")
    if model["closed"]:
        number += 1
        parts.append(f"<section id='closed'><div class='secnum'>{number} · CLOSED</div><h2>Closed</h2><p>These differences are solved or withdrawn. Their keys are not used again.</p><ul class='tight'>"
                     + "".join(f"<li {_id('d', x['key'])}><b>{escape(x['key'])}</b>: {escape(x['reason'])}</li>" for x in model["closed"]) + "</ul></section>")
    number += 1
    parts.append(f"<section id='rules'><div class='secnum'>{number} · RULES</div><h2>Rules</h2>")
    for subject in model["subjects"]:
        rows = "".join(f"<tr {_id('r', r['id'])}><td>{escape(r['text'])}</td><td class='proof' data-label=\"Proof\">{_proof(r['proof'])}</td>"
                       f"<td class='rule' data-label=\"Rule of another layer\">{_other_rule(r, links)}</td></tr>" for r in model["rules"] if r["subject"] == subject)
        parts.append(f"<h3>{escape(subject)}</h3>" + (f"<figure><table><thead><tr><th>Rule</th><th>Proof</th><th>Rule of another layer</th></tr></thead><tbody>{rows}</tbody></table></figure>"
                                                       if rows else "<p>No rule.</p>"))
    parts.append("</section>")
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>Rules — {name}</title><style>{STYLE}</style></head><body><div class='wrap'>" + "".join(parts) + "</div></body></html>\n")
