#!/usr/bin/env python3
"""Write view.html of the frontend layer: one page for people, without a server or a library. Standard library only.

It has five parts: the numbers, the picture from page to backend, a card for each page, the search for a unit with its neighbours, and what needs
attention. The look is the one of the start page (skills/arch/start-page/). A component that only reaches an API call through a central service "can start"
it: the page never says that it does."""

import html
import importlib.util
import json
import pathlib
import re
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parent.parent
VIEWER, LOOK = HERE.parent / "viewer", ARCH / "start-page"
TO_ROOT = "../" * 5  # from .speccen/architecture/ontology/frontend/<name>/
NO_PAGE = "Not on a page of its own"
NO_ACTION = "No controller action found"
MOST = 6  # lines of a list before "show all"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RENDER = _load(HERE / "render_frontend.py", "render_frontend_for_view")
LINKS = _load(ARCH / "ontology_links.py", "ontology_links_for_frontend")


def _e(text):
    return html.escape(str(text))


def _asset(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def page_list(model):
    """[the path of each page with a component]"""
    return list(dict.fromkeys(r["path"] for r in model["routes"] if r["component"]))


def flow(model):
    """(pages, central services, lines). A line is (page, central service or -1, API call), each as a number. A unit that is on no page, such as the frame of
    the app, belongs to the last "page"."""
    pages, on = page_list(model), {u["name"]: u["routes"] for u in model["units"]}
    hubs = sorted({s["through"] for c in model["api_calls"] for s in c["started_by"] if s["through"]})
    lines = set()
    for n, c in enumerate(model["api_calls"]):
        for s in c["started_by"]:
            hub = hubs.index(s["through"]) if s["through"] else -1
            lines |= {(pages.index(p), hub, n) for p in on.get(s["unit"], ()) if p in pages} or {(len(pages), hub, n)}
    return pages + ([NO_PAGE] if any(p == len(pages) for p, _, _ in lines) else []), hubs, sorted(lines)


def _short(address):
    parts = [p for p in address.split("/") if p]
    return ("…/" if len(parts) > 2 else "") + "/".join(parts[-2:]) or address


class Places:
    """The links of this page: to the code, and to an operation in the page of its layer."""

    def __init__(self, onto, source):
        self.onto, self.source, self.known = pathlib.Path(onto), source, {}

    def code(self, file, line, backend=False):
        if not backend and self.source is None:
            return None
        path = file if backend or self.source == "." else f"{self.source}/{file}"
        return f"{TO_ROOT}{urllib.parse.quote(path)}#L{line}"

    def _views(self, codebase):
        if codebase not in self.known:
            targets = LINKS.view_targets(self.onto, codebase, None)
            text = (self.onto / "behaviour" / codebase / "view.html").read_text(encoding="utf-8") if "behaviour" in targets else ""
            ids = {html.unescape(a or b) for a, b in re.findall(r"""\bid=(?:"([^"]*)"|'([^']*)')""", text)}
            self.known[codebase] = targets, ids
        return self.known[codebase]

    def operation(self, o):
        targets, ids = self._views(o["codebase"])
        if LINKS.anchor("o", o["operation"]) in ids:
            return LINKS.href(targets["behaviour"], "o", o["operation"])
        return self.controller(o)

    def controller(self, o):
        targets, _ = self._views(o["codebase"])
        return LINKS.href(targets["components"], "c", o["operation"].rpartition(".")[0]) if "components" in targets else self.code(o["file"], o["line"], True)


def _a(text, href):
    return f'<a href="{_e(href)}">{_e(text)}</a>' if href else _e(text)


def _unit(name):
    return _a(name, LINKS.href("", "u", name))


def _list(items):
    """A list of HTML texts; the rest of a long one is closed."""
    rows = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    if len(items) <= MOST + 1:
        return rows(items)
    return rows(items[:MOST]) + f"<details><summary>{len(items) - MOST} more</summary>{rows(items[MOST:])}</details>"


def _node(id_, colour, label, small="", look=""):
    return (f'<li><button type="button" class="node{look}" data-id="{id_}" aria-pressed="false" style="--c:var(--{colour})">{_e(label)}'
            + (f"<small>{_e(small)}</small>" if small else "") + "</button></li>")


def view(model, onto, source):
    """The page. `source` is the folder of the frontend from the root of the repository, or None when it is outside."""
    at, c, name = Places(onto, source), model["counts"], model["frontend"]
    pages, hubs, lines = flow(model)
    calls, units = model["api_calls"], model["units"]
    number = {u["name"]: n for n, u in enumerate(units)}
    components = {p: list(dict.fromkeys(r["component"] for r in model["routes"] if r["path"] == p and r["component"])) for p in pages}
    anchor = lambda p: LINKS.anchor("p", p)
    controllers = sorted({(o["codebase"], o["operation"].rpartition(".")[0]) for x in calls for o in x["operations"]})
    many = len({cb for cb, _ in controllers}) > 1
    loose = any(not x["operations"] for x in calls)
    to = [sorted({controllers.index((o["codebase"], o["operation"].rpartition(".")[0])) for o in x["operations"]}) or [len(controllers)] for x in calls]
    title = lambda x: " or ".join(o["operation"] for o in x["operations"]) or f"{x['method']} {x['address']}"

    # what the script needs
    nodes = {f"p{n}": {"title": p, "links": [["its card", LINKS.href("", "p", p)]] if p in components and components[p] else []} for n, p in enumerate(pages)}
    for n, h in enumerate(hubs):
        nodes[f"h{n}"] = {"title": h, "links": [["the service", LINKS.href("", "u", h.rpartition(".")[0])]] if h.rpartition(".")[0] in number else []}
    for n, x in enumerate(calls):
        nodes[f"c{n}"] = {"title": title(x), "links": [[o["operation"] if len(x["operations"]) > 1 else "the operation", at.operation(o)] for o in x["operations"]] + [["the call in the frontend", at.code(x["file"], x["line"])]]}
    first = {(o["codebase"], o["operation"].rpartition(".")[0]): o for x in calls for o in x["operations"]}
    for n, k in enumerate(controllers):
        nodes[f"k{n}"] = {"title": k[1], "links": [["the controller", at.controller(first[k])]]}
    if loose:
        nodes[f"k{len(controllers)}"] = {"title": NO_ACTION, "links": [["what needs attention", "#attention"]]}
    starts, through = {}, {}
    for n, x in enumerate(calls):
        for s in x["started_by"]:
            if s["through"]:
                own = through.setdefault(s["unit"], {})
                own[hubs.index(s["through"])] = own.get(hubs.index(s["through"]), 0) + 1
            else:
                starts.setdefault(s["unit"], []).append(n)
    ids = lambda names: sorted({number[x] for x in names if x in number})
    data = {"pages": pages, "hubs": hubs, "lines": lines, "calls": [{"to": x} for x in to], "nodes": nodes, "units": [
        {"name": u["name"], "kind": u["kind"], "feature": u["feature"], "at": f"{u['file'].rpartition('/')[2]}:{u['line']}", "href": at.code(u["file"], u["line"]), "shows": ids(x["unit"] for x in u["uses"]),
         "opens": ids(x["unit"] for x in u["opens"]), "injects": ids(u["injects"]), "other": u["injects_other"], "pages": [pages.index(p) for p in u["routes"] if p in pages],
         "starts": starts.get(u["name"], []), "through": through.get(u["name"], {})} for u in units]}

    # the picture
    order = sorted(range(len(calls)), key=lambda n: (to[n], title(calls[n]), calls[n]["address"], n))
    small = lambda x: "No unit found that starts it" if not x["started_by"] else "" if any(not s["through"] for s in x["started_by"]) else "Only through a central service"
    left = [_node(f"p{n}", "s4", p, ", ".join(components[p]) or "The frame of the app, dialogs and services") for n, p in enumerate(pages)]
    middle = [_node(f"h{n}", "mute", h, f"A central service: can start {len({x for _, hub, x in lines if hub == n})} API calls", " none") for n, h in enumerate(hubs)]
    middle += [_node(f"c{n}", "s1", f"{calls[n]['method']} {_short(calls[n]['address'])}", small(calls[n]), "" if calls[n]["started_by"] else " none") for n in order]
    right = [_node(f"k{n}", "s2", k, cb if many else "") for n, (cb, k) in enumerate(controllers)] + ([_node(f"k{len(controllers)}", "s8", NO_ACTION, "", " none")] if loose else [])
    hint = "Click a page or a controller to see its API calls."
    picture = (f'<p id="chosen" data-start="{_e(hint)}">{_e(hint)}</p><div class="flow"><svg aria-hidden="true"></svg>'
               + "".join(f"<div><h3>{head}</h3><ul>{''.join(rows)}</ul></div>" for head, rows in (("Pages", left), ("Central services and API calls", middle), ("Controllers", right)))
               + '</div><ul class="leg"><li>Solid line: a component of the page starts an API call to this controller</li><li>Dashed line: it can start it through a central service; only the running program knows which one it starts</li></ul>'
               if calls else "<p>No API call was found.</p>")

    # the cards of the pages
    by_name, cards = {u["name"]: u for u in units}, []
    for n, p in enumerate(pages):
        own, guards = components[p], list(dict.fromkeys(g for r in model["routes"] if r["path"] == p and r["component"] for g in r["guards"]))
        direct = list(dict.fromkeys(x for page, hub, x in lines if page == n and hub < 0))
        soft = {hub: len({x for page, h, x in lines if page == n and h == hub}) for hub in range(len(hubs))}
        near = list(dict.fromkeys(x["unit"] for one in own for x in [*by_name.get(one, {}).get("uses", ()), *by_name.get(one, {}).get("opens", ())] if by_name[x["unit"]]["kind"] == "component"))
        every = sum(p in u["routes"] and u["kind"] == "component" and u["name"] not in own for u in units)
        out = f'<article class="page"{f" id={chr(34)}{_e(anchor(p))}{chr(34)}" if own else ""}><h3>{_e(p)}</h3><p>' + (", ".join(map(_unit, own)) or "Components that no route shows: the frame of the app, dialogs and services.")
        out += "".join(f' <span class="guard">guard {_unit(g) if g in number else _e(g)}</span>' for g in guards) + "</p>"
        if near:
            out += f"<h4>Shows{f' ({every} components, also through other ones)' if every > len(near) else ''}</h4>" + _list([_unit(x) for x in near])
        out += "<h4>Starts</h4>" + _list([_a(title(calls[x]), at.operation(calls[x]["operations"][0]) if calls[x]["operations"] else at.code(calls[x]["file"], calls[x]["line"])) for x in direct]) if direct else ""
        out += "".join(f'<p class="soft-text">Can start {count} API calls through {_e(hubs[hub])}</p>' for hub, count in soft.items() if count)
        out += "" if direct or any(soft.values()) else '<p class="soft-text">No API call was found for this page.</p>'
        cards.append(out + "</article>")
    redirects = [f"{_e(r['path'])} goes to {_e(r['redirect'] or '/')}" for r in model["routes"] if r["redirect"] is not None and not r["component"]]

    # what needs attention
    points = []
    for kind, head in RENDER.ATTENTION:
        mine = [x for x in model["needs_attention"] if x["kind"] == kind]
        if mine:
            points.append(f'<div class="why"><h4>{_e(head)}: {len(mine)}</h4>' + _list([_e(x["text"]) + (f" ({_a(x['file'].rpartition('/')[2] + ':' + str(x['line']), at.code(x['file'], x['line']))})" if x["file"] else "") for x in mine]) + "</div>")
    tiles = [(c["components"], "components", "s4", "units"), (c["services"], "services", "s2", "units"), (len(page_list(model)), "pages", "s4", "pages"), (c["api_calls"], "API calls", "s1", "flow"),
             (c["matched_calls"], "with one controller action", "s6", "flow"), (c["needs_attention"], "points that need attention", "s8" if c["needs_attention"] else "s6", "attention")]
    parts = (("flow", "From page to backend", "Which page uses which part of the backend. The link from an API call to a controller comes from the route.", picture),
             ("pages", "Pages", "Each page with its component, its guard, what it shows and which backend operations it starts.", f'<div class="pages">{"".join(cards)}</div>' + (f"<p>{'; '.join(redirects)}.</p>" if redirects else "")),
             ("units", "Who uses what", "Search a component, a service or another unit. Click a neighbour to go to it.",
              '<input id="find" type="search" autocomplete="off" aria-label="Search a unit" placeholder="Name of a component or service"><div id="hits"></div><div id="near"></div>'
              '<noscript><p>This part needs JavaScript. <a href="summary.md">summary.md</a> has the same facts.</p></noscript>'),
             ("attention", "Needs attention", "Facts, and no verdict: each of these can be correct.", "".join(points) or "<p>Nothing.</p>"))
    script = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Frontend {_e(name)}</title>
<style>
{_asset(LOOK / "start.css")}{_asset(VIEWER / "frontend.css")}</style>
</head>
<body>
<header><div class="w"><div class="t"><h1>Frontend {_e(name)}</h1><button id="theme" type="button">Theme: system</button></div>
<p class="sub">The pages of this {_e(model["framework"])} app, what they show, and the backend operations that they use.</p>
<nav>{"".join(f'<a href="#{id_}">{head}</a>' for id_, head, _, _ in parts)}</nav></div></header>
<main><div class="w"><section class="tiles" id="numbers">{"".join(f'<a class="tile" href="#{to_}" style="--c:var(--{colour})"><b>{n:,}</b> {label}</a>' for n, label, colour, to_ in tiles)}</section>
{"".join(f'<section class="p" id="{id_}"><h2>{head}</h2><p>{intro}</p>{body}</section>' + chr(10) for id_, head, intro, body in parts)}
<p class="foot">Made by <code>/speccen:arch-ontology-frontend</code> from the source. The same facts for an agent: summary.md, api-calls.md and features/.</p>
</div></main>
<script type="application/json" id="data">{script}</script>
<script>
{_asset(VIEWER / "frontend.js")}{_asset(LOOK / "theme.js")}</script>
</body>
</html>
"""


def dynamic(page):
    """The page without its own style and script: the part that comes from the source."""
    return re.sub(r"<style>.*?</style>|<script>.*?</script>", "", page, flags=re.DOTALL)
