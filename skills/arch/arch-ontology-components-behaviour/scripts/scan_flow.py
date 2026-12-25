#!/usr/bin/env python3
"""The flow of a C# method for a sequence diagram: its steps in the order in which they run, as far as the text shows it.

Standard library only. scan_behaviour.py loads this file and gives it its own text helpers. A step has `line`, `when`
(the conditions around and before it) and, in a loop, `repeats`. The kinds:

    call     `<receiver>.<Member>(…)` on a field, a dependency or a parameter; `lazy` for `<receiver>.Value.<Member>(…)`
    own      a call of a method of the same class
    given    a call of another method that gets a field, a dependency or a parameter as an argument
    stop     the method ends here: an `if` whose block ends with `return` or `throw`, or `<Type>Exception.ThrowIf…(…)`
    caught   a `catch` clause; the steps of its block follow
    raise    `Publish(new <Event>(…))` and the like, as scan_domain.py reads them

A condition is {"text", "is": true or false}, {"text", "values": […]} for a `switch`, {"caught": <type>}, or
{"unsure": <why the code does not show it>}. The model (behaviour_model.py) decides which steps are about components.
"""

import re

LAZY = re.compile(r"^\s*Lazy\s*<\s*(.+?)\s*>\s*\??\s*$", re.S)
THROW_IF = re.compile(r"(?<![\w.])(?:\w+\s*\.\s*)*(?P<type>\w*Exception)\s*\.\s*ThrowIf\w*\s*(?:<[^>()]*>)?\s*\(")
GIVEN = re.compile(r"^\s*(?:\w+\s*:(?!:)\s*)?(?:this\s*\.\s*)?(?P<name>[A-Za-z_]\w*)(?P<lazy>\s*\.\s*Value)?\s*!?\s*$")
INVOKED = re.compile(r"(?P<name>[A-Za-z_]\w*)\s*(?:<[^<>();{}]*(?:<[^<>();{}]*>)?[^<>();{}]*>)?\s*\(")
CLASS_OF = re.compile(r"(?:^|[^\w.])(?:\w+\s*\.\s*)*(?P<class>[A-Za-z_]\w*)\s*\.\s*$")


def inner_type(text):
    """(the type without `Lazy<…>`, whether it is lazy)."""
    m = LAZY.match(text or "")
    return (m[1], True) if m else (text, False)


def conditions(path):
    """The conditions of a path (csharp_path.py) in the form of a step."""
    out = []
    for x in path:
        if x.get("gap"):
            return [{"unsure": x["gap"]}]
        if "terms" in x:
            out += [{"text": text, "is": not negated} for negated, text in x["terms"]]
        elif "switch" in x:
            out.append({"text": x["switch"], "values": x["labels"]})
        elif "exit" in x:
            out.append({"text": x["text"], "is": False})
    return out


class Flow:
    """The steps of one method. `tools` has the helpers of scan_behaviour.py: CS, DOM, sites, squash."""

    def __init__(self, src, meth, receivers, own, types, work, tools):
        self.src, self.s, self.span, self.tools, self.meth = src, src.struct, meth["span"], tools, meth
        self.params = {p["name"]: p.get("type") or "" for p in meth["params"]}
        self.body = tools.DOM.Body(src, self.span, work)
        # what can be a component: a field, a dependency or a parameter whose type is in the source
        known = {**{k: v for k, v in self.params.items() if k not in receivers}, **receivers}
        self.typed = {}
        for name, text in known.items():
            inside, lazy = inner_type(text)
            if tools.DOM._short((inside or "").rstrip("?")) in types:
                self.typed[name] = (tools.DOM._short(inside.rstrip("?")), lazy)
        self.given_types = {k: v for k, v in known.items() if k in self.typed}
        self.own = own

    def _is_the_member(self, name, at, mine):
        """Whether a name at an offset is the field, dependency or parameter, and not a variable that hides it."""
        return mine or not any(a <= at < b for a, b in self.hidden[name])

    def steps(self, exits, chains, tries, raises):
        tools, s, code = self.tools, self.s, self.src.code
        if not self.typed and not self.own and not raises and not exits and not chains and not THROW_IF.search(s, *self.span):
            return []
        self.hidden = {k: tools.CS.another_object(s, self.span, self.params, k, v) for k, v in self.given_types.items()}
        found, closed = [], set()  # the closing brackets of the calls that are steps already
        for x in tools.sites(self.src, self.span, {k: v for k, v in self.given_types.items() if not self.typed[k][1]}, self.own, self.params):
            closed.add(x["close"])
            if x["receiver"]:
                found.append((x["close"], x["start"], {"kind": "call", "type": x["receiver_type"], "member": x["member"], "count": len(x["args"]), "line": x["line"]}))
            else:
                found.append((x["close"], x["start"], {"kind": "own", "member": x["member"], "count": len(x["args"]), "line": x["line"]}))
        found += self._lazy(closed) + self._given(closed)
        stops = self._stops(exits, chains, tries)
        covered = {x["leaves"] for x in stops}
        found += [(x["leaves"], x["at"], {k: v for k, v in x.items() if k in ("kind", "ends", "value", "condition", "line")}) for x in stops]
        for t in tries:
            for c in t["catches"]:
                does = c["does"] or {}
                found.append((c["start"], t["try"][0], {"kind": "caught", "exception": c["type"], "ignored": does.get("does") == "ignore", "line": c["line"]}))
        for r in raises:
            at = re.compile(rf"\bnew\s+(?:\w+\s*\.\s*)*{re.escape(r['event'])}\b").search(s, max(self.src.lines[r["line"] - 1], self.span[0]), self.span[1])
            if at:
                found.append((at.end(), at.start(), {"kind": "raise", "event": r["event"], "line": r["line"]}))
        out = []
        for _, at, step in sorted(found, key=lambda x: (x[0], x[1])):
            step["when"] = self._when(at, covered, tries)
            loops = self.body.repeats(at)
            if loops:
                step["repeats"] = loops
            out.append(step)
        return out

    def _when(self, at, covered, tries):
        """The conditions of a place. In a `catch` block: those of the `try`, the exception, and those in the block."""
        inside = max(((c["start"], c, t) for t in tries for c in t["catches"] if c["start"] <= at < c["end"]), key=lambda x: x[0], default=None)
        if not inside:
            return conditions(self.body.path(at, covered))
        start, c, t = inside
        around = self._when(t["try"][0], covered, [x for x in tries if x is not t])
        return [*around, {"caught": c["type"] or "an exception"}, *conditions(self.body.path(at, covered, start + 1))]

    def _lazy(self, closed):
        out, s, code = [], self.s, self.src.code
        names = "|".join(re.escape(k) for k, (_, lazy) in self.typed.items() if lazy)
        for m in re.compile(rf"(?<![\w.])(?P<this>this\s*\.\s*)?(?P<recv>{names})\s*\.\s*Value\s*!?\s*\.\s*(?P<member>[A-Za-z_]\w*)\s*(?:<[^>()]*>)?\s*\(").finditer(s, *self.span) if names else ():
            if self._is_the_member(m["recv"], m.start(), m["this"]):
                close = self.tools.CS.match_paren(s, m.end() - 1)
                closed.add(close)
                out.append((close, m.start(), {"kind": "call", "type": self.typed[m["recv"]][0], "member": m["member"], "lazy": True,
                                               "count": len(self.tools.DOM._parts(s, m.end(), close)), "line": self.src.line(m.start("member"))}))
        return out

    def _given(self, closed):
        """The calls that give a component to another method. The call of a constructor is not one: it only keeps the object."""
        out, s = [], self.s
        words = self.tools.DOM.KEYWORDS | self.tools.CS.KEYWORDS | {"nameof", "typeof", "sizeof", "default", "when", "not", "and", "or"}
        for m in INVOKED.finditer(s, *self.span) if self.typed else ():
            before = s[max(self.span[0], m.start() - 300):m.start()]
            if m["name"] in words or (m["name"] in self.own or m["name"] == self.meth["name"]) and not before.rstrip().endswith("."):
                continue
            if re.search(r"\bnew\s+(?:\w+\s*\.\s*)*$", before):
                continue
            close = self.tools.CS.match_paren(s, m.end() - 1)
            parts = self.tools.DOM._parts(s, m.end(), close) if close not in closed else []
            gives = {}
            for i, (at, text) in enumerate(parts):
                g = GIVEN.match(text)
                if g and g["name"] in self.typed and bool(g["lazy"]) == self.typed[g["name"]][1] and self._is_the_member(g["name"], at + g.start("name"), "this" in text):
                    gives[str(i)] = self.typed[g["name"]][0]
            if not gives:
                continue
            owner = CLASS_OF.search(before)
            start = m.start() - (len(before) - owner.start("class")) if owner else m.start()
            out.append((close, start, {"kind": "given", "class": owner["class"] if owner else None, "member": m["name"], "gives": gives, "count": len(parts),
                                       "line": self.src.line(m.start("name"))}))
        return out

    def _ends(self, leaves):
        """(return or throw, the value or the type) of a statement that leaves; `again` for an exception that goes on."""
        word, at, end = leaves
        text = self.tools.squash(self.src.code[at + len(word):end - 1])
        if word == "return":
            return word, text or None
        made = re.match(r"new\s+([\w.]+)", text)
        return word, made[1].split(".")[-1] if made else text or None

    def _stops(self, exits, chains, tries):
        """`leaves` is the offset of the statement that ends the method, `at` the place with the conditions of the test."""
        out, seen, s = [], set(), self.s

        def add(ends, value, condition, line, leaves, at):
            if leaves not in seen and not self.body.inner(leaves):  # a `return` in a lambda does not end the method
                seen.add(leaves)
                out.append({"kind": "stop", "ends": ends, "value": value, "condition": condition, "line": line, "leaves": leaves, "at": at})
        for x in exits:
            add(x["kind"], x["throws"] or (None if x["returns"] == "nothing" else x["returns"]), x["condition"], x["line"], x["leaves"], x["offset"])
        for c in chains:
            for b in c["branches"] if c["kind"] == "if" else ():
                leaves = self.body.leaves(b["start"])
                if leaves:
                    word, value = self._ends(leaves)
                    last = b["when"] == "else"
                    add(word, value, None if last else b["when"], b["line"], leaves[1], leaves[1] if last else b["at"])
        for t in tries:
            for c in t["catches"]:
                leaves = self.body.leaves(c["start"])
                if leaves:
                    word, value = self._ends(leaves)
                    caught = re.search(r"\bcatch\s*\(\s*[\w.<>]+\s+(\w+)\s*\)\s*(?:when\s*\(.*\)\s*)?$", s[max(0, c["start"] - 400):c["start"]], re.S)
                    if word == "throw" and (value is None or caught and caught[1] == value):
                        word, value = "again", None
                    add(word, value, None, self.src.line(leaves[1]), leaves[1], leaves[1])
        for m in THROW_IF.finditer(s, *self.span):
            close = self.tools.CS.match_paren(s, m.end() - 1)
            add("throw", m["type"], self.tools.squash(self.src.code[m.start():close + 1]), self.src.line(m.start()), m.start(), m.start())
        return out
