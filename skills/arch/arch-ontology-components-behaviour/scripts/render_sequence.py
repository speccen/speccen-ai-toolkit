#!/usr/bin/env python3
"""The sequence diagram of one operation as SVG, from the `flows` of behaviour.json (behaviour_model.py).

    diagram(model, operation, mark, statement) -> the SVG text, or None when the operation has no step

Standard library only; no script in the page. One row for each step, in the order of the code, from top to bottom:

    call     an arrow from the lane of the caller to the lane of the component, with the name of the method
    own      a method of the same class runs; its steps follow on the same lane
    other    a method of another class runs and gets a component; its steps follow on the same lane
    stop     a test, with an arrow to the right, to what the method returns or throws
    caught   an exception that the method catches
    event    a dashed arrow to the lane of the handler

A method is opened at its first place only; a later call of it says that its steps are above. `mark(rule id)` gives
(href, text, css class) of a link to a rule; `statement(rule id)` the sentence that a person or an agent wrote for it.
Each row has `data-` attributes with its facts, for a reader that is a program.
"""

import html
import re

LANE, LEFT, HEAD = 200, 110, 46       # the distance of two lanes, the place of the first one, the height of the names
MONO, SANS, LINE = 7.3, 6.7, 17       # the width of a character of 12 and 13 pixels, the height of a line of text
STOPS = 330                           # the width of the column with what a method returns or throws
STYLE = """
:root{--problem:#d62f0b;--problem-soft:#ffe6df}@media (prefers-color-scheme:dark){:root{--problem:#ff5a36;--problem-soft:#43160c}}
figure.seq{padding:12px 16px;overflow-x:auto}.seq svg{display:block;font-size:13px}
.seq .life{stroke:var(--line);stroke-width:1.5;stroke-dasharray:3 4}.seq .name rect{fill:var(--accent-soft);stroke:var(--accent)}.seq .name text{font-weight:600}
.seq .bar{fill:var(--accent-soft);stroke:var(--accent)}.seq .arrow{stroke:var(--ink);stroke-width:1.6;fill:none}.seq .tip{fill:var(--ink)}
.seq text{paint-order:stroke;stroke:var(--panel);stroke-width:4px;stroke-linejoin:round}.seq .in text,.seq .name text,.seq .pill text{stroke:none}
.seq .code{font-family:var(--mono);font-size:12px}.seq .when{fill:var(--gate-ink,var(--k-gate));font-style:italic}.seq .soft{fill:var(--muted)}
.seq .box{fill:var(--panel);stroke:var(--muted);stroke-width:1.3}.seq .end{fill:var(--sunk);stroke:var(--ink);stroke-width:1.5}.seq .tag{fill:var(--sunk);stroke:var(--line)}
.seq .event .arrow{stroke-dasharray:6 4}.seq .to-end{stroke:var(--ink);stroke-width:1.3}
.seq .problem .arrow{stroke:var(--problem);stroke-width:2.2}.seq .problem .tip{fill:var(--problem)}.seq .alarm{fill:var(--problem-soft);stroke:var(--problem);stroke-width:1.8}.seq .alarm-text{fill:var(--problem);font-weight:600}
.seq .pill rect{stroke:none}.seq .pill text{font-family:var(--mono);font-size:11px}.seq .none rect{fill:none;stroke:var(--muted);stroke-dasharray:3 3}.seq .none text{fill:var(--muted)}
.seq a:hover text{text-decoration:underline}
"""


def _e(text):
    # XML has no place for the other control characters
    return html.escape(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", str(text)), quote=True)


def _wrap(text, width, most=3):
    """The lines of a text, each of at most `width` characters; the last one ends with `…` when there is more."""
    out, rest = [], " ".join(str(text).split())
    while rest:
        if len(rest) <= width:
            out.append(rest)
            break
        if len(out) == most - 1:
            out.append(rest[:width - 1].rstrip() + "…")
            break
        cut = max(rest.rfind(c, 0, width) for c in " .,(")
        cut = cut + 1 if cut > width // 3 else width
        out.append(rest[:cut].rstrip())
        rest = rest[cut:].lstrip()
    return out


def when_text(conditions):
    """The conditions of a step in words."""
    if not conditions:
        return ""
    unsure = next((x for x in conditions if x.get("unsure")), None)
    caught = [f"when {x['caught']} occurs" + (f" and {x['filter']}" if x.get("filter") else "") for x in conditions if x.get("caught")]
    parts = []
    for x in conditions:
        if x.get("values"):
            parts.append(f"{x['text']} is {' or '.join(x['values'])}")
        elif "is" in x:
            parts.append(x["text"] if x["is"] else f"not ({x['text']})")
    if unsure:
        what = "the place in the order and the condition are" if unsure.get("place") else "the condition is"
        return ", and ".join([*caught, f"{what} not certain: {unsure['unsure']}"])
    return ", and ".join([*caught, *(["only when " + " and ".join(parts)] if parts else [])])


class _Drawing:
    def __init__(self, model, operation, mark, statement):
        self.flows, self.operation, self.mark, self.statement = model.get("flows", {}), operation, mark, statement
        self.lanes, self.rows, self.bars, self.opened = [operation["component"]], [], [], set()
        self.tests = set()  # the lanes with a stop: its box needs room at the left of the last column
        self._find_lanes(operation["flow"], set(), self.lanes[0])
        self.right = max([LEFT + 560, LEFT + LANE * (len(self.lanes) - 1) + 60, *(self.x(lane) + 360 for lane in self.tests)])
        self.width = self.right + STOPS
        self.y = HEAD + 26

    def _find_lanes(self, flows, seen, lane):
        """The lanes in the order in which the components come in."""
        for key in flows:
            if key in seen:
                continue
            seen.add(key)
            for s in self.flows.get(key, {}).get("steps", []):
                name = s["to"].split(".", 1)[0] if s["kind"] == "call" else s["handler"].split(".", 1)[0] if s["kind"] == "event" else None
                if name and name not in self.lanes:
                    self.lanes.append(name)
                if s["kind"] == "stop":
                    self.tests.add(lane)
                self._find_lanes(s.get("opens", []), seen, name or lane)

    def x(self, lane):
        return LEFT + LANE * self.lanes.index(lane)

    # ------------------------------------------------------------------------------------------ parts of a row

    def _text(self, x, y, lines, cls):
        return "".join(f'<text class="{cls}" x="{x:g}" y="{y + i * LINE:g}">{_e(line)}</text>' for i, line in enumerate(lines))

    def _pills(self, x, y, rules, none=False):
        """The links to the rules of a step, side by side; (SVG, width)."""
        out, at = [], x
        shown = [self.mark(r) for r in rules] + ([(None, "no rule", "none")] if none and not rules else [])
        for href, text, cls in shown:
            w = len(text) * 6.7 + 12
            pill = f'<g class="pill {cls}"><rect x="{at:g}" y="{y - 12:g}" width="{w:g}" height="16" rx="4"/><text x="{at + 6:g}" y="{y:g}">{_e(text)}</text></g>'
            out.append(f'<a href="{_e(href)}">{pill}</a>' if href else pill)
            at += w + 5
        return "".join(out), at - x

    def _above(self, x, step):
        """The condition and the loop of a step, above it."""
        out, room = "", max(int((self.width - x - 10) / SANS), 30)
        for text, cls in ((when_text(step["when"]), "when"), ("repeats: " + ", ".join(step["repeats"]) if step.get("repeats") else "", "soft")):
            if text:
                lines = _wrap(text, room)
                out += self._text(x, self.y + 12, lines, cls)
                self.y += LINE * len(lines)
        return out

    def _row(self, step, kind, body, source, problem=False, title="", **data):
        facts = {**data, "when": when_text(step["when"]), "repeats": ", ".join(step.get("repeats", [])), "line": f"{source}:{step['line']}"}
        attributes = "".join(f' data-{k}="{_e(v)}"' for k, v in facts.items() if v)
        self.rows.append(f'<g class="row {kind}{" problem" if problem else ""}"{attributes}><title>{_e(title + " — " if title else "")}{_e(source)}:{step["line"]}</title>{body}</g>')

    def _arrow(self, a, b, y):
        """An arrow between two lanes, or a small loop on one lane; (SVG, the height that it needs)."""
        if a == b:
            return f'<path class="arrow" d="M{a + 5:g},{y:g} h34 v16 h-27"/><path class="tip" d="M{a + 5:g},{y + 16:g} l9,-4.5 v9 z"/>', 16
        side = 1 if b > a else -1
        end = b - 5 * side
        return f'<path class="arrow" d="M{a + 5 * side:g},{y:g} H{end - 7 * side:g}"/><path class="tip" d="M{end:g},{y:g} l{-9 * side},-4.5 v9 z"/>', 0

    # ------------------------------------------------------------------------------------------ the rows

    def walk(self, flows, lane, shift=0):
        """The rows of some flows on a lane; `shift` is the place of the bar of a method that runs in another one."""
        for key in flows:
            self.opened.add(key)
            flow = self.flows.get(key, {"steps": [], "file": "", "method": key})
            top, x = self.y, self.x(lane) + shift
            place = len(self.bars)
            self.bars.append("")
            for step in flow["steps"]:
                getattr(self, "_" + step["kind"])(step, lane, x, shift, flow)
            if self.y > top:
                self.bars[place] = f'<rect class="bar" x="{x - 5:g}" y="{top - 4:g}" width="10" height="{self.y - top - 2:g}" rx="2"/>'

    def _inside(self, step, lane, shift):
        """The steps of the method that a step runs. They are in the diagram one time."""
        new = [k for k in step["opens"] if k not in self.opened]
        if new:
            self.walk(new, lane, shift)

    def _note(self, step):
        """What the diagram says about the steps of the called method."""
        if step.get("unsure"):
            return step["unsure"]
        return "its steps are above" if any(k in self.opened and self.flows.get(k, {}).get("steps") for k in step["opens"]) else ""

    def _call(self, step, lane, x, shift, flow):
        target, member = step["to"].split(".", 1)
        self._message(step, "call", x, target, member, self._note(step), flow, any(r in self.lost for r in step["rules"]), **{"from": lane, "to": target, "method": member})
        self._inside(step, target, 0)

    def _event(self, step, lane, x, shift, flow):
        target = step["handler"].split(".", 1)[0]
        self._message(step, "event", x, target, f"event {step['event']}", self._note(step), flow, False, **{"from": lane, "to": target, "event": step["event"]})
        self._inside(step, target, 0)

    def _message(self, step, kind, x, target, label, note, flow, problem, **data):
        to = self.x(target)
        left = min(x, to) + 12
        body = self._above(left, step)
        lines = _wrap(label, max(int((self.width - left - 260) / MONO), 24), 2)
        y = self.y + 13 + LINE * (len(lines) - 1)
        body += self._text(left, self.y + 13, lines, "code")
        at = left + len(lines[-1]) * MONO + 10
        if step.get("handed"):
            note = "; ".join(x for x in ("another method runs it", note) if x)
        if step.get("record") is False:
            note = "; ".join(x for x in (note, "not in the components layer") if x)
        pills, w = self._pills(at, y, step["rules"])
        body += pills
        if note:
            body += self._text(at + w + 4, y, [f"({note})"], "soft")
        arrow, more = self._arrow(x, to, y + 9)
        body += arrow
        self.y = y + 9 + more + 13
        if problem:
            text = "The fault is ignored. The method goes on."
            w = len(text) * SANS + 24
            body += f'<g class="in"><rect class="alarm" x="{left:g}" y="{self.y - 4:g}" width="{w:g}" height="24" rx="5"/>' + self._text(left + 12, self.y + 13, [text], "alarm-text") + "</g>"
            self.y += 32
        self._row(step, kind, body, flow["file"], problem, **data)

    def _tag(self, step, kind, x, text, note, flow, **data):
        body = self._above(x + 12, step)
        lines = _wrap(text, max(int((self.width - x - 280) / MONO), 24), 2)
        w = max(map(len, lines)) * MONO + 20
        body += f'<g class="in"><rect class="tag" x="{x + 10:g}" y="{self.y:g}" width="{w:g}" height="{LINE * len(lines) + 7:g}" rx="5"/>' + self._text(x + 20, self.y + 15, lines, "code") + "</g>"
        if note:
            body += self._text(x + w + 20, self.y + 15, _wrap(f"({note})", max(int((self.width - x - w - 24) / SANS), 24), 2), "soft")
        self.y += LINE * max(len(lines), 2 if note and len(note) * SANS > self.width - x - w - 24 else 1) + 17
        self._row(step, kind, body, flow["file"], **data)

    def _own(self, step, lane, x, shift, flow):
        self._tag(step, "own", x, f"runs {step['method'].split('.', 1)[1] if step['method'].split('.', 1)[0] == flow['method'].split('.', 1)[0] else step['method']}", self._note(step), flow, method=step["method"])
        self._inside(step, lane, shift + 12)

    def _other(self, step, lane, x, shift, flow):
        self._tag(step, "other", x, f"runs {step['method']} with {', '.join(step['gives'])}", self._note(step), flow, method=step["method"])
        self._inside(step, lane, shift + 12)

    def _caught(self, step, lane, x, shift, flow):
        body = self._above(x + 12, step)
        text = f"{step['exception'] or 'any exception'} is caught" + (" and ignored" if step["ignored"] else "")
        lines = _wrap(text + (f", only when {step['filter']}" if step.get("filter") else ""), 70)
        w = max(map(len, lines)) * SANS + 26
        body += (f'<g class="in"><rect class="{"alarm" if step["ignored"] else "tag"}" x="{x + 10:g}" y="{self.y:g}" width="{w:g}" height="{LINE * len(lines) + 7:g}" rx="12"/>'
                 + self._text(x + 22, self.y + 16, lines, "alarm-text" if step["ignored"] else "") + "</g>")
        body += self._pills(x + w + 18, self.y + 16, step["rules"])[0]
        self.y += LINE * len(lines) + 19
        self._row(step, "caught", body, flow["file"], step["ignored"], exception=step["exception"] or "")

    def _stop(self, step, lane, x, shift, flow):
        body = self._above(x + 12, step)
        value = " " + step["value"] if step["value"] else ""
        ends = {"throw": "throws" + (value or " an exception"), "return": "returns" + value, "again": "throws the exception again"}[step["ends"]]
        said = step["condition"] and next((t for t in map(self.statement, step["rules"]) if t), None)
        test = said or step["condition"]
        end = _wrap(ends, 40, 4)
        inside = flow["method"] != self.operation["id"]
        who = _wrap(flow["method"] + " stops" if inside else "The operation stops", 42, 2)
        room = int((self.right - x - 60) / (SANS if said else MONO))
        lines = _wrap(test, min(max(room, 20), 70)) if test else []
        pills, wide = self._pills(x + 24, self.y + 16 + LINE * len(lines), step["rules"], none=True)
        w = max([len(line) * (SANS if said else MONO) for line in lines] + [wide]) + 32
        h, tall = LINE * (len(lines) + 1) + 9, LINE * (len(end) + len(who)) + 11
        middle = self.y + max(h, tall) / 2
        top, low = middle - h / 2, middle - tall / 2
        pills, _ = self._pills(x + 24, top + 16 + LINE * len(lines), step["rules"], none=True)
        a, b = x + 8, x + 8 + w
        shape = f"M{a + 10:g},{top:g} H{b - 10:g} L{b:g},{middle:g} L{b - 10:g},{top + h:g} H{a + 10:g} L{a:g},{middle:g} Z" if test else f"M{a:g},{top:g} H{b:g} V{top + h:g} H{a:g} Z"
        body += f'<path class="to-end" d="M{b:g},{middle:g} H{self.right - 4:g}"/><path class="tip" d="M{self.right + 4:g},{middle:g} l-9,-4.5 v9 z"/>'
        body += f'<g class="in"><path class="box" d="{shape}"/>' + self._text(x + 24, top + 16, lines, "" if said else "code") + pills + "</g>"
        if test:
            body += self._text(min(b + 8, self.right - 30), middle - 5, ["when it throws" if ".ThrowIf" in step["condition"] else "yes"], "soft")
        body += (f'<g class="in"><rect class="end" x="{self.right + 4:g}" y="{low:g}" width="{STOPS - 14}" height="{tall:g}" rx="12"/>'
                 + self._text(self.right + 18, low + 17, who, "soft") + self._text(self.right + 18, low + 17 + LINE * len(who), end, "code") + "</g>")
        self.y += max(h, tall) + 12
        self._row(step, "stop", body, flow["file"], title=step["condition"] or "", **{"in": flow["method"], "condition": step["condition"] or "", "ends": ends})

    def svg(self, lost):
        self.lost = lost
        self.walk(self.operation["flow"], self.lanes[0])
        if not self.rows:
            return None
        height = self.y + 14
        names = []
        for lane in self.lanes:
            x, lines = self.x(lane), _wrap(lane, 23, 2)
            names.append(f'<g class="lane" data-name="{_e(lane)}"><path class="life" d="M{x},{HEAD} V{height - 6:g}"/><g class="name"><rect x="{x - 92}" y="4" width="184" height="{HEAD - 6}" rx="6"/>'
                         + "".join(f'<text text-anchor="middle" x="{x}" y="{(30 if len(lines) == 1 else 22) + i * 16}">{_e(line)}</text>' for i, line in enumerate(lines)) + f"<title>{_e(lane)}</title></g></g>")
        return (f'<svg role="img" aria-label="Sequence diagram of {_e(self.operation["id"])}" width="{self.width:g}" height="{height:g}" '
                f'viewBox="0 0 {self.width:g} {height:g}">' + "".join(names) + "".join(self.bars) + "".join(self.rows) + "</svg>")


def diagram(model, operation, mark, statement):
    """The SVG of an operation, or None when its flow has no step."""
    if not any(model.get("flows", {}).get(k, {}).get("steps") for k in operation.get("flow", [])):
        return None
    lost = {r["id"] for r in model["rules"] if r["kind"] == "failure" and r.get("does") == "ignore" and r.get("on") == "fault"}
    return _Drawing(model, operation, mark, statement).svg(lost)
