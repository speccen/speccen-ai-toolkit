#!/usr/bin/env python3
"""The flow of a C# method for a sequence diagram: its steps in the order in which they run, as far as the text shows it.

Standard library only. scan_behaviour.py loads this file and gives it its own text helpers. A step has `line`, `when`
(the conditions around and before it) and, in a loop, `repeats`. The kinds:

    call     `<receiver>.<Member>(…)` on a field, a dependency or a parameter; `lazy` for `<receiver>.Value.<Member>(…)`;
             `handed` when the method itself is an argument, as in `ids.Select(_mail.Send)`
    own      a call of a method of the same class or of a base class; `base` when the code has `base.`
    given    a call of another method that gets a field, a dependency or a parameter as an argument
    stop     the method ends here: an `if` whose block ends with `return` or `throw`, or `<Type>Exception.ThrowIf…(…)`
    caught   a `catch` clause; the steps of its block follow
    raise    `Publish(new <Event>(…))` and the like, as scan_domain.py reads them

A condition is {"text", "is": true or false}, {"text", "values": […]} for a `switch`, {"caught": <type>, "filter"}, or
{"unsure": <why the code does not show it>}. The model (behaviour_model.py) decides which steps are about components.
"""

import re

THROW_IF = re.compile(r"(?<![\w.])(?:\w+\s*\.\s*)*(?P<type>\w*Exception)\s*\.\s*ThrowIf\w*\s*(?:<[^>()]*>)?\s*\(")
GIVEN = re.compile(r"^\s*(?:\w+\s*:(?!:)\s*)?(?:this\s*\.\s*)?(?P<name>[A-Za-z_]\w*)(?P<lazy>\s*\.\s*Value)?\s*!?\s*$")
INVOKED = re.compile(r"(?P<name>[A-Za-z_]\w*)\s*(?:<[^<>();{}]*(?:<[^<>();{}]*>)?[^<>();{}]*>)?\s*\(")
BEFORE_CALL = {"return", "await", "throw", "in", "else", "do", "when", "select", "where", "orderby", "by", "on", "equals"}  # another word can be a type
NO_CALL = re.compile(r"\b(?:new|is|not|case|and|or)\s+(?:\w+\s*\.\s*)*$")  # `new Order(`, and the pattern `is Order(var id)`
TYPED = r"(?:<[^>()]*>|<[^<>()]*(?:<[^<>()]*(?:<[^<>()]*>[^<>()]*)*>[^<>()]*)*>)?"  # type arguments, three levels
AS_VALUE = r"(?=\s*[,);}\]:])"  # after the name of a method that is a value, and no call
CLASS_OF = re.compile(r"(?:^|[^\w.])(?:\w+\s*\.\s*)*(?P<class>[A-Za-z_]\w*)\s*\.\s*$")


def with_parts(struct, code, span):
    """The structure of a method in which the code inside `$"…{code}…"` is visible too; each offset stays."""
    out = list(struct[slice(*span)])
    for text in re.compile(r'(?:\$@?|@\$)"((?:[^"\\]|\\.)*)"').finditer(code, *span):
        for part in re.compile(r"(?<!\{)\{([^{}]+)\}(?!\})").finditer(code, *text.span(1)):
            seen = re.sub(r"'(?:\\[^']+|[^'\\])'", lambda x: "'" + " " * (len(x[0]) - 2) + "'", part[1])  # a bracket as a character
            out[part.start(1) - span[0]:part.end(1) - span[0]] = seen
    return struct[:span[0]] + "".join(out) + struct[span[1]:]


def conditions(path):
    """The conditions of a path (csharp_path.py) in the form of a step."""
    out = []
    for x in path:
        if x.get("gap"):
            moved = "lambda" in x["gap"] or "local function" in x["gap"]  # then the code can run at another moment
            return [{"unsure": x["gap"], **({"place": True} if moved else {})}]
        if "terms" in x:
            out += [{"text": text, "is": not negated} for negated, text in x["terms"]]
        elif "switch" in x:
            out.append({"text": x["switch"], "values": x["labels"]})
        elif "exit" in x:
            out.append({"text": x["text"], "is": False})
    return out


class Flow:
    """The steps of one method. `tools` has the helpers of scan_behaviour.py: CS, DOM, sites, squash."""

    def __init__(self, src, meth, name, receivers, own, types, work, tools):
        self.name, self.types = name, types
        self.src, self.s, self.span, self.tools, self.meth = src, with_parts(src.struct, src.code, meth["span"]), meth["span"], tools, meth
        self.params = {p["name"]: p.get("type") or "" for p in meth["params"]}
        self.body = tools.DOM.Body(src, self.span, work)
        # what can be a component: a field, a dependency or a parameter whose type is in the source
        known = {**{k: v for k, v in self.params.items() if k not in receivers}, **receivers}
        self.typed = {}
        for name, text in known.items():
            inside = tools.CS.dependency_type(text) or ""
            if tools.DOM._short(inside.rstrip("?")) in types:
                self.typed[name] = (tools.DOM._short(inside.rstrip("?")), inside != text)
        self.given_types = {k: v for k, v in known.items() if k in self.typed}
        self.known = known
        self.own = own
        self.inherited = set()  # the methods of the base classes
        todo = list(types.get(self.name, {}).get("bases", []))
        for base in todo:
            found = types.get(base)
            if found and found["kind"] != "interface" and base != self.name:
                self.inherited |= {m["name"] for m in found["methods"]}
                todo += [b for b in found["bases"] if b not in todo]

    def _is_the_member(self, name, at, mine):
        """Whether a name at an offset is the field, dependency or parameter, and not a variable that hides it."""
        return mine or not any(a <= at < b for a, b in self.hidden[name])

    def steps(self, exits, chains, tries, raises):
        tools, s, code = self.tools, self.s, self.src.code
        if not self.typed and not self.own and not self.inherited and not raises and not exits and not chains and not THROW_IF.search(s, *self.span):
            return []
        self.hidden = {k: tools.CS.another_object(s, self.span, self.params, k, v) for k, v in self.given_types.items()}
        self.values = tools.CS.lazy_values(s, self.span, self.given_types, self.params)
        names = "|".join(map(re.escape, sorted({*self.own, *self.inherited}))) or "-"
        self.local = {m[1] for m in re.compile(rf"(?<![\w.])({names})\s*{TYPED}\s*\(").finditer(s, *self.span) if self._declares(m.start(), m.end() - 1)}  # a local function hides the method
        found, closed = [], set()  # the closing brackets of the calls that are steps already
        for x in tools.sites(self.src, self.span, {k: v for k, v in self.given_types.items() if not self.typed[k][1]}, self.own, self.params):
            closed.add(x["close"])
            if x["receiver"]:
                found.append((x["close"], x["start"], {"kind": "call", "type": x["receiver_type"], "member": x["member"], "count": len(x["args"]), "line": x["line"]}))
            elif (x["member"] not in self.local or s.startswith("this", x["start"])) and not NO_CALL.search(s[self.span[0]:x["start"]]):
                found.append((x["close"], x["start"], {"kind": "own", "member": x["member"], "count": len(x["args"]), "line": x["line"]}))
        found += self._other_forms(closed) + self._own_calls(closed) + self._given(closed) + self._handed()
        stops = self._stops(exits, chains, tries)
        covered = {x["leaves"] for x in stops}
        for x in stops:
            clause = self._clause(x["leaves"], tries)
            found.append((x["end"], x["at"], {**{k: v for k, v in x.items() if k in ("kind", "ends", "value", "condition", "line")}, **({"clause": clause[1]["line"]} if clause else {})}))
        for t in tries:
            for c in t["catches"]:
                does = c["does"] or {}
                found.append((c["start"], t["try"][0], {"kind": "caught", "exception": c["type"], "ignored": does.get("does") == "ignore", "line": c["line"],
                                                                 **({"filter": c["filter"]} if c.get("filter") else {})}))
        for r in raises:
            at = re.compile(rf"\bnew\s+(?:\w+\s*\.\s*)*{re.escape(r['event'])}\b").search(s, max(self.src.lines[r["line"] - 1], self.span[0]), self.span[1])
            if at:
                found.append((at.end(), at.start(), {"kind": "raise", "event": r["event"], "line": r["line"]}))
        out = []
        for _, at, step in sorted(found, key=lambda x: (x[0], x[1])):
            step["when"] = self._when(at, covered, tries)
            maybe = step.pop("maybe", None)
            if maybe and not any(x.get("unsure") for x in step["when"]):
                step["when"].append({"text": f"{maybe} != null", "is": True})
            loops = self.body.repeats(at) + self._head_of_a_loop(at)
            if loops:
                step["repeats"] = loops
            out.append(step)
        return out

    def _when(self, at, covered, tries):
        """The conditions of a place. In a `catch` block: those of the `try`, the exception, and those in the block."""
        inside = self._clause(at, tries)
        if not inside:
            return conditions(self.body.path(at, covered))
        start, c, t = inside
        around = self._when(t["try"][0], covered, [x for x in tries if x is not t])
        return [*around, {"caught": c["type"] or "an exception", **({"filter": c["filter"]} if c.get("filter") else {})}, *conditions(self.body.path(at, covered, start + 1))]

    @staticmethod
    def _clause(at, tries):
        """(offset, `catch` clause, `try`) of the innermost `catch` block around a place, or None."""
        return max(((c["start"], c, t) for t in tries for c in t["catches"] if c["start"] <= at < c["end"]), key=lambda x: x[0], default=None)

    def _head_of_a_loop(self, at):
        """The loop whose test has the place: `while (await _x.More())` runs the call again and again."""
        for m in re.compile(r"\bwhile\s*\(").finditer(self.s, *self.span):
            close = self.tools.CS.match_paren(self.s, m.end() - 1)
            if m.end() <= at < close:
                return ["while " + self.tools.squash(self.src.code[m.end() - 1:close + 1])]
        return []

    def _components(self, call):
        """The uses of a component, with a `!`, a `?` and a `.Value` where the code can have them; `call` ends the pattern."""
        names = "|".join(map(re.escape, [*self.typed, *(v["name"] for v in self.values)])) or "-"
        for m in re.compile(rf"(?<![\w.])(?P<this>(?:this|base)\s*\.\s*)?(?P<recv>{names})(?P<q1>\s*[?!])?(?P<value>\s*\.\s*Value\b(?P<q2>\s*[?!])?)?\s*\.\s*(?P<member>[A-Za-z_]\w*){call}").finditer(self.s, *self.span):
            held = None if m["this"] else self.tools.CS.lazy_value_at(self.values, m["recv"], m.start())
            if held and not m["value"]:  # `var engine = _engine.Value; engine.Price(…)`
                yield m, {"kind": "call", "type": self.typed[held["member"]][0], "member": m["member"], "line": self.src.line(m.start("member")),
                          "lazy": True, **({"maybe": m["recv"]} if "?" in (m["q1"] or "") else {})}
            elif not held and m["recv"] in self.typed and bool(m["value"]) == self.typed[m["recv"]][1] and self._is_the_member(m["recv"], m.start(), m["this"]):
                nulls = m["recv"] if "?" in (m["q1"] or "") else m["recv"] + ".Value" if "?" in (m["q2"] or "") else None
                yield m, {"kind": "call", "type": self.typed[m["recv"]][0], "member": m["member"], "line": self.src.line(m.start("member")),
                          **({"lazy": True} if m["value"] else {}), **({"maybe": nulls} if nulls else {})}

    def _other_forms(self, closed):
        """The calls that `sites` does not have: through `Lazy<T>.Value`, and with `?.`."""
        out = []
        for m, step in self._components(rf"\s*{TYPED}\s*\("):
            close = self.tools.CS.match_paren(self.s, m.end() - 1)
            if close not in closed:
                closed.add(close)
                out.append((close, m.start(), {**step, "count": len(self.tools.DOM._parts(self.s, m.end(), close))}))
        return out

    def _is_a_value(self, m):
        """Whether a name without a bracket is at a place for a value: an argument, in a list, or after `return`, `=`, `=>`, `?` or `:`."""
        before = self.s[self.span[0]:m.start()].rstrip()
        if self.s[m.end():].lstrip().startswith(":"):  # the first part of `a ? b : c`, and not the name of an argument
            return before.endswith("?")
        return bool(re.search(r"(?:[(,=?:\[{]|=>|\breturn)$", before)) and not re.search(r"(?:[=!-]=|\b(?:nameof|typeof|default)\s*\()$", before)

    def _handed(self):
        """A method of a component, or of the class itself, as a value: `ids.Select(_mail.Send)`. Another method runs it."""
        out = []
        names = "|".join(map(re.escape, sorted({*self.own, *self.inherited} - self.local - set(self.known)))) or "-"
        for m in re.compile(rf"(?<![\w.])(?:this\s*\.\s*)?(?P<name>{names}){AS_VALUE}").finditer(self.s, *self.span):
            if self._is_a_value(m) and not re.search(rf"(?:(?!\breturn\b)\b\w+|(?<!=)>|\]|(?<!\?)\?)\s+{m['name']}\s*(?:=(?!=)|[;,)]|\bin\b)", self.s[slice(*self.span)]):  # a variable with the name
                out.append((m.end() - 1, m.start("name"), {"kind": "own", "member": m["name"], "count": None, "line": self.src.line(m.start("name")), "handed": True}))
        for m, step in self._components(AS_VALUE):
            if self._is_a_value(m) and any(x["name"] == m["member"] for x in self.types.get(step["type"], {}).get("methods", [])):
                out.append((m.end() - 1, m.start(), {**step, "count": None, "handed": True}))
        return out

    def _own_calls(self, closed):
        """The calls that `sites` does not have: with `this.` or `base.`, and of a method of a base class."""
        out, s = [], self.s
        names = "|".join(map(re.escape, sorted({*self.own, *self.inherited}))) or "-"
        low, high = self.tools.arity(self.meth["params"])
        for m in re.compile(rf"(?<![\w.])(?:(?P<on>this|base)\s*\.\s*)?(?P<name>{names})\s*{TYPED}\s*\(").finditer(s, *self.span):
            close, name = self.tools.CS.match_paren(s, m.end() - 1), m["name"]
            count = len(self.tools.DOM._parts(s, m.end(), close))
            itself = name == self.meth["name"] and m["on"] != "base" and low <= count and (high is None or count <= high)
            if close not in closed and not itself and (m["on"] or name not in self.local and not NO_CALL.search(s[self.span[0]:m.start()])):
                closed.add(close)
                out.append((close, m.start(), {"kind": "own", "member": name, "count": count, "line": self.src.line(m.start("name")), **({"base": True} if m["on"] == "base" else {})}))
        return out

    def _declares(self, at, bracket):
        """Whether a name and a bracket declare a local function: a body follows the parameters, and a type is before the name."""
        if not re.compile(r"\s*(?:\{|=>|where\s+\w+\s*:)").match(self.s, self.tools.CS.match_paren(self.s, bracket) + 1):
            return False
        before = self.s[self.span[0]:at]
        word = re.search(r"(\w+)\s*$", before)
        if word:
            return word[1] not in BEFORE_CALL
        return bool(re.search(r"(?:(?<![=\s])>|(?<![?\s])\?|\]|\))\s*$", before))  # `Task<int> Log(`, `int? Log(`; not `=> Log(`, `?? Log(`, `a ? Log(`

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
            typed = self.known.get(owner["class"]) if owner else None
            out.append((close, start, {"kind": "given", "class": owner["class"] if owner else None, "member": m["name"], "gives": gives, "count": len(parts),
                                       **({"on": self.tools.DOM._short((self.tools.CS.dependency_type(typed) or "").rstrip("?"))} if typed else {}),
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

        def add(ends, value, condition, line, leaves, at, end=None):
            end = end or (self.body.leaves(leaves) or (0, 0, leaves))[2]  # a call in the value runs before the method ends
            value = None if ends == "return" and value == "break" else value  # `yield break`
            if leaves not in seen and not self.body.inner(leaves):  # a `return` in a lambda does not end the method
                seen.add(leaves)
                out.append({"kind": "stop", "ends": ends, "value": value, "condition": condition, "line": line, "leaves": leaves, "at": at, "end": end})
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
            add("throw", m["type"], self.tools.squash(self.src.code[m.start():close + 1]), self.src.line(m.start()), m.start(), m.start(), close)
        return out
