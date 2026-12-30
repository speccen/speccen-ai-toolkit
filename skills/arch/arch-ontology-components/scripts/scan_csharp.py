#!/usr/bin/env python3
"""Read the facts of a C# codebase from its source text — without building it.

    python scan_csharp.py <source-folder>      print the facts as JSON (configuration values left out)

Standard library only. The scanner is a text reader, not a compiler: it finds what a pattern
states with certainty and leaves the rest out, so a fact it reports is `declared` at its
`file:line`. Facts:

  types          namespace, kind, name, file, line, base list, partial parts merged, methods
                 (name, line, public, body span), dependencies (constructor and primary-constructor
                 parameters), fields (name → type) and calls in each method (receiver, member, line)
  registrations  AddScoped / AddTransient / AddSingleton <Service, Implementation>, AddDbContext<T>
  http_clients   AddHttpClient("name" | <T> | <I, C>) with a literal BaseAddress, CreateClient("name")
  ef             DbContext classes, also when they derive from another context of the source, with their
                 base contexts and interfaces; DbSet<T> properties, HasDefaultSchema, and table mappings
                 (ToTable or ToView) from the model snapshot, Fluent Entity<T>(), IEntityTypeConfiguration<T>,
                 [Table] and the source's own attributes that derive from TableAttribute; `gaps` has each
                 attribute of that kind whose table name the code does not show
  config         key paths of appsettings*.json; values only in memory, for the leak check; and `code_names`, the names
                 of the source folders and of the declared namespaces, which are no secret
  models         per type also: properties (type, nullable, required, accessors, computed, default,
                 attributes with their argument text, XML summary), positional record parameters as
                 properties, enum members with values, generic parameters, the type's XML summary,
                 and each method's return type
  object_maps    AutoMapper CreateMap<Source, Target>(), with ReverseMap

Folders bin/, obj/ and .git/ are skipped.
"""

import bisect
import importlib.util
import json
import pathlib
import re
import subprocess
import sys

_SPEC = importlib.util.spec_from_file_location("csharp_path_for_components", pathlib.Path(__file__).resolve().parents[2] / "csharp_path.py")
_PATH = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_PATH)
squash = _PATH.squash

SKIP = {"bin", "obj", ".git", "node_modules"}
IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
TYPE_DECL = re.compile(
    r"(?P<mods>(?:\b(?:public|internal|private|protected|sealed|abstract|static|partial|readonly|unsafe|file|new)\s+)*)"
    r"\b(?P<kind>class|interface|record|struct)\s+(?:(?:class|struct)\s+)?(?P<name>" + IDENT + r")\s*(?:<(?P<generics>[^>{(;]*)>)?\s*"
    r"(?:\((?P<pctor>(?:[^()]|\([^()]*\))*)\))?\s*(?::\s*(?P<bases>[^{;]+?))?\s*(?:where\s[^{;]*)?(?P<open>[{;])")
ENUM_DECL = re.compile(r"\benum\s+(?P<name>" + IDENT + r")\s*(?::\s*[\w.]+)?\s*\{")
PROPERTY = re.compile(
    r"(?P<mods>(?:\b(?:public|internal|protected|private|static|virtual|override|required|new|sealed|abstract|readonly)\s+)+)"
    r"(?P<type>[A-Za-z_(][\w<>,.?\[\] ()]*?)\s+(?P<name>" + IDENT + r")\s*(?P<open>\{|=>)")
ATTRIBUTE_BLOCK = re.compile(r"\[((?:[^\[\]]|\[[^\]]*\])*)\]")
NAMESPACE = re.compile(r"\bnamespace\s+(?P<name>" + IDENT + r"(?:\." + IDENT + r")*)\s*(?P<end>[;{])")
MEMBER = re.compile(
    r"(?P<mods>(?:\b(?:public|internal|private|protected|static|virtual|override|async|sealed|abstract|new|extern|unsafe|partial)\s+)*)"
    r"(?:(?P<rtype>[A-Za-z_(][\w<>,.?\[\] \t()]*?)\s+)?(?P<name>" + IDENT + r")\s*(?:<(?P<mgen>[^>()]*)>)?\s*\(")
FIELD = re.compile(
    r"(?:\b(?:public|internal|private|protected|static|readonly|required|volatile)\s+)+"
    r"(?P<type>[A-Za-z_][\w<>,.?\[\]]*)\s+(?P<name>" + IDENT + r")\s*(?:[;=]|\{)")
MEMBER_OF = r"\s*(?:[?!]\s*)?\.\s*(?P<member>" + IDENT + r")\s*(?:<(?P<generics>[^>()]*)>)?\s*(?P<paren>\()?"  # `.Save(`, `?.Save(` or `!.Save(`
CALL = re.compile(r"(?<![\w.])(?:this\s*\.\s*)?(?P<recv>" + IDENT + r")" + MEMBER_OF)
LAZY_CALL = re.compile(r"(?:this\s*\.\s*)?(?P<recv>" + IDENT + r")\s*(?:[?!]\s*)?\.\s*Value\b" + MEMBER_OF)
LAZY = re.compile(r"\s*(?:global\s*::\s*)?(?:System\s*\.\s*)?Lazy\s*<\s*(?P<type>.+?)\s*>\s*\??\s*", re.S)
LOCAL_CALL = re.compile(r"(?<![\w.])(?P<member>" + IDENT + r")\s*(?:<(?P<generics>[^>()]*)>)?\s*\(")
THIS_CALL = re.compile(r"(?<![\w.])this\s*\.\s*(?P<member>" + IDENT + r")\s*(?:<(?P<generics>[^>()]*)>)?\s*\(")
BASE_CALL = re.compile(THIS_CALL.pattern.replace("this", "base", 1))
UNDECLARED = " is not declared in "
NEXT_CALL = re.compile(MEMBER_OF)  # after the `)` of a call: `.Using(` in `_flow.For(order).Using(2)`
# an argument that is only a name: `_first`, `this._first`, `step: _first`, `_first.Value`
ONLY_A_NAME = re.compile(r"\s*(?:(?P<param>" + IDENT + r")\s*:\s*)?(?P<this>this\s*\.\s*)?(?P<name>" + IDENT + r")(?P<value>\s*\.\s*Value)?\s*")
LOCAL_OBJECT = re.compile(r"(?<![\w.<])(?P<type>[A-Za-z_][\w.]*)\s+(?P<name>" + IDENT + r")\s*=(?![=>])\s*(?:new\b\s*(?P<made>[A-Za-z_][\w.]*)?)?")
USING = re.compile(r"^[ \t]*(?P<all>global\s+)?using\s+(?P<name>[\w.]+)\s*;", re.M)
OPENING = re.compile(r'([@$]*)"')
WHERE_ARROW = re.compile(r"where\b(?:[^{;()=]|\(\s*\))*=>")
CHARACTER = re.compile(r"'(?:[^'\\\n]|\\[^\n]{1,9}?)'")
KEYWORDS = {"if", "for", "foreach", "while", "switch", "catch", "using", "lock", "return", "new", "nameof", "typeof",
            "sizeof", "default", "when", "await", "throw", "base", "this", "get", "set", "init", "fixed", "checked",
            "unchecked", "is", "as", "var", "where", "select", "from", "in"}


# ---------------------------------------------------------------------------------------- text

def _text_end(text, quote, verbatim, interpolated, depth=0):
    """Offset of the quote that closes the text whose opening quote is at `quote`. In an interpolated text, a `{…}` is
    code that can have its own texts. A text on one line that has no end stops at the end of its line."""
    k, n = quote + 1, len(text)
    while k < n:
        c = text[k]
        if c == '"' and not (verbatim and text.startswith('""', k)) or c == "\n" and not verbatim:
            return k
        if verbatim and c == '"' or c == "\\" and not verbatim or interpolated and text.startswith(("{{", "}}"), k):
            k += 2
        elif interpolated and c == "{" and depth < 9 and (after := _hole_end(text, k, verbatim, depth)):
            k = after
        else:
            k += 1
    return n


def _hole_end(text, start, verbatim, depth):
    """Offset after the `}` that closes the `{` of an interpolated text, or None when the text shows no end."""
    k, level, n = start + 1, 0, len(text)
    while k < n:
        c = text[k]
        if c in "([{":
            level += 1
        elif c == "}" and level == 0:
            return k + 1
        elif c in ")]}":
            level -= 1
        elif c == ":" and level == 0 and "::" not in text[k - 1:k + 2]:  # a format, such as `{day:yyyy-MM-dd}`
            while k < n and text[k] != "}":
                if text[k] == "\n" or text[k] == '"' and (verbatim or text[k - 1] != "\\"):
                    return None
                k += 1
            return k + 1 if k < n else None
        elif c == ";" and level == 0:
            return None
        elif c == "'":
            m = CHARACTER.match(text, k)
            k = m.end() - 1 if m else k
        elif m := OPENING.match(text, k):
            quote, marks = m.end() - 1, m[1]
            k = _text_end(text, quote, "@" in marks, "$" in marks, depth + 1)
        k += 1
    return None


def mask(text):
    """Two copies of the text with the same offsets: comments blanked (`code`), and comments and the
    contents of string and char literals blanked (`structure`). Newlines are kept."""
    code, structure = list(text), list(text)
    i, n = 0, len(text)

    def blank(a, b, both):
        for k in range(a, b):
            if text[k] != "\n":
                structure[k] = " "
                if both:
                    code[k] = " "

    while i < n:
        c = text[i]
        if text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            blank(i, j, True)
            i = j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            blank(i, j, True)
            i = j
        elif c == '"' or (c in "@$" and i + 1 < n and text[i + 1] in '"@$'):
            j = i
            verbatim = False
            while j < n and text[j] in "@$":
                verbatim = verbatim or text[j] == "@"
                j += 1
            if j >= n or text[j] != '"':
                i += 1
                continue
            if not verbatim and text.startswith('"""', j):
                quotes = re.compile('"+').match(text, j)[0]  # a raw text ends with as many quotes as it starts with
                end = text.find(quotes, j + len(quotes))
                blank(j + len(quotes), n if end < 0 else end, False)
                i = n if end < 0 else end + len(quotes)
                continue
            k = _text_end(text, j, verbatim, "$" in text[i:j])
            blank(j + 1, k, False)
            i = k + 1
        elif c == "'":
            k = i + 1
            while k < n and text[k] != "'" and text[k] != "\n":
                k += 2 if text[k] == "\\" else 1
            blank(i + 1, k, False)
            i = k + 1
        else:
            i += 1
    return "".join(code), "".join(structure)


def match_brace(s, open_at):
    """Offset of the brace that closes the one at open_at, in comment- and string-free text."""
    depth = 0
    for k in range(open_at, len(s)):
        if s[k] == "{":
            depth += 1
        elif s[k] == "}":
            depth -= 1
            if depth == 0:
                return k
    return len(s) - 1


def match_paren(s, open_at):
    depth = 0
    for k in range(open_at, len(s)):
        if s[k] == "(":
            depth += 1
        elif s[k] == ")":
            depth -= 1
            if depth == 0:
                return k
    return len(s) - 1


def _arrow_end(s, start, limit):
    """Offset of the `;` that ends a member with `=>`: the first one outside all brackets. Without one, it is the end of
    the type."""
    depth = 0
    for k in range(start, limit):
        if s[k] in "([{":
            depth += 1
        elif s[k] in ")]}":
            depth -= 1
        elif s[k] == ";" and depth <= 0:
            return k
    return limit


def depth_map(s, start, end):
    """Brace depth of every offset in s[start:end], relative to start."""
    depths, d = [], 0
    for k in range(start, end):
        if s[k] == "}":
            d -= 1
        depths.append(d)
        if s[k] == "{":
            d += 1
    return depths


def short(type_text):
    """`Fixture.Access.IVenueAccess?` → `IVenueAccess`; generic arguments are kept separately."""
    t = type_text.strip().rstrip("?")
    base = t.split("<", 1)[0]
    return base.split(".")[-1]


def generic_args(type_text):
    m = re.search(r"<(.*)>", type_text)
    return [a.strip() for a in m.group(1).split(",")] if m else []


def split_bases(text):
    parts, depth, cur = [], 0, ""
    for ch in text or "":
        if ch == "<":
            depth += 1
        elif ch == ">":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return [re.sub(r"\(.*", "", p).strip() for p in parts if p.strip()]


PARAM_MODIFIERS = ("this", "params", "ref readonly", "ref", "out", "in", "scoped")


def _split_params(text):
    """(start, end) of each top-level comma-separated part; tracks <>, (), [] and {}."""
    parts, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        if ch in "<([{":
            depth += 1
        elif ch in ">)]}" and not (ch == ">" and i and text[i - 1] == "="):
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append((start, i))
            start = i + 1
    parts.append((start, len(text)))
    return parts


def _default_at(text):
    """Offset of the top-level '=' that starts a default value, or -1."""
    depth = 0
    for i, ch in enumerate(text):
        if ch in "<([{":
            depth += 1
        elif ch in ">)]}":
            depth -= 1
        elif ch == "=" and depth == 0 and text[i + 1:i + 2] not in ("=", ">") and text[i - 1:i] not in ("=", "!", "<", ">"):
            return i
    return -1


def params(text, raw=None):
    """Parameters of a parameter list: type, name, modifier, nullable and default. `text` has string
    contents blanked (it decides where parts and defaults start); `raw` (same offsets) gives the text."""
    raw = text if raw is None else raw
    out = []
    for a, b in _split_params(text):
        seg, rseg = text[a:b], raw[a:b]
        lead = re.match(r"\s*(?:\[(?:[^\[\]]|\[[^\]]*\])*\]\s*)*", seg).end()
        seg, rseg = seg[lead:], rseg[lead:]
        eq = _default_at(seg)
        default = " ".join(rseg[eq + 1:].split()) if eq >= 0 else None
        decl = " ".join((rseg[:eq] if eq >= 0 else rseg).split())
        modifier = None
        for mod in PARAM_MODIFIERS:
            if decl.startswith(mod + " "):
                modifier, decl = mod, decl[len(mod) + 1:]
                break
        nm = re.search(r"\s(" + IDENT + r")$", decl)
        if not nm:
            continue
        typ = decl[:nm.start()].strip()
        out.append({"type": typ, "name": nm.group(1), "modifier": modifier, "nullable": typ.endswith("?"), "default": default})
    return out


def arity(params):
    """How many arguments a method takes: (at least, at most or None). The object of an extension method is no argument."""
    params = [p for p in params if p.get("modifier") != "this"]
    many = any(p.get("modifier") == "params" for p in params)
    return [sum(p.get("default") is None and p.get("modifier") != "params" for p in params), None if many else len(params)]


# ---------------------------------------------------------------------------------------- scan

class Source:
    def __init__(self, root, path):
        self.rel = path.relative_to(root).as_posix()
        self.text = path.read_text(encoding="utf-8-sig", errors="replace")
        self.code, self.struct = mask(self.text)
        self.lines = [0] + [m.end() for m in re.finditer("\n", self.text)]

    def line(self, offset):
        return bisect.bisect_right(self.lines, offset)


def _namespaces(src):
    spans = []
    for m in NAMESPACE.finditer(src.struct):
        if m.group("end") == ";":
            spans.append((m.start(), len(src.struct), m.group("name")))
        else:
            spans.append((m.start(), match_brace(src.struct, m.end() - 1), m.group("name")))
    return spans


def _namespace_at(spans, offset):
    best = ""
    for start, end, name in spans:
        if start <= offset <= end:
            best = name
    return best


def _without_attributes(s, depths, start, end):
    """The text up to `end`, with spaces in place of the attributes in front of the members of the body at `start`. Without
    this, `[Authorize] public Task Read()` has the return type `Authorize] public Task`."""
    out, k, first = None, start + 1, True  # `first`: a member can start here
    while k < end:
        c = s[k]
        if depths[k - start] != 1 or c in "{};":
            first = c in "};"
        elif c == "[" and first:
            depth, stop = 0, k
            while stop < end:
                depth += {"[": 1, "]": -1}.get(s[stop], 0)
                if not depth:
                    break
                stop += 1
            out = out or list(s[:end])
            out[k:stop + 1] = [x if x == "\n" else " " for x in s[k:stop + 1]]
            k = stop
        elif c == "#" and first:  # `#region`, `#if`
            while k < end and s[k] != "\n":
                k += 1
        elif not c.isspace():
            first = False
        k += 1
    return "".join(out) if out else s


def _members(src, body_start, body_end, type_name, kind="class"):
    """Methods and constructors at depth 1 of a type body, fields, and the calls in each method.
    A member without a body is kept when the type is an interface or the member is abstract."""
    s = src.struct
    depths = depth_map(s, body_start, body_end + 1)
    methods, ctor_params, fields = [], [], {}
    for m in FIELD.finditer(s, body_start + 1, body_end):
        if depths[m.start() - body_start] == 1 and "(" not in m.group("type"):
            fields[m.group("name")] = m.group("type")
    pos, plain = body_start + 1, _without_attributes(s, depths, body_start, body_end)
    while True:
        m = MEMBER.search(plain, pos, body_end)
        if not m:
            break
        pos = m.end()
        if depths[m.start() - body_start] != 1 or m.group("name") in KEYWORDS:
            continue
        rtype = (m.group("rtype") or "").strip()
        mods = m.group("mods") or ""
        if not rtype and m.group("name") != type_name:
            continue
        close = match_paren(s, m.end() - 1)
        k = close + 1
        while k < body_end and s[k].isspace():
            k += 1
        bodyless = kind == "interface" or "abstract" in mods.split()
        if s.startswith("=>", k):
            span = (k, _arrow_end(s, k, body_end))
        elif k < body_end and s[k] == "{":
            span = (k, match_brace(s, k))
        elif s.startswith("where", k) or s.startswith(":", k):
            brace = s.find("{", k)
            semi = s.find(";", k)
            arrow = WHERE_ARROW.match(s, k, body_end)
            if arrow:
                span = (arrow.end() - 2, _arrow_end(s, arrow.end() - 2, body_end))
            elif brace < 0 or (0 <= semi < brace):
                if not (bodyless and semi >= 0 and m.group("name") != type_name):
                    continue
                span = None
                pos = semi + 1
            else:
                span = (brace, match_brace(s, brace))
        elif bodyless and k < body_end and s[k] == ";" and m.group("name") != type_name:
            span = None
            pos = k + 1
        else:
            continue
        if span:
            pos = span[1]
        if m.group("name") == type_name and not rtype.replace("public", "").strip():
            ctor_params.extend(params(s[m.end():close], src.code[m.end():close]))
            continue
        methods.append({"name": m.group("name"), "line": src.line(m.start("name")),
                        "override": "override" in mods.split(),
                        "public": "public" in mods or (kind == "interface" and "private" not in mods.split()),
                        "span": span, "params": params(s[m.end():close], src.code[m.end():close]), "returns": rtype,
                        "arity": arity(params(s[m.end():close], src.code[m.end():close])),
                        "generics": [g.strip() for g in (m.group("mgen") or "").split(",") if g.strip()]})
    return methods, ctor_params, fields


def without_directives(text):
    """The text with spaces in place of the lines for the compiler: a `#pragma` can be between the name of an enum and its `{`."""
    return re.sub(r"(?m)^[ \t]*#[^\n]*", lambda m: " " * len(m[0]), text)


def enum_members(src, start, end):
    """[(name, the text of its value or None)] of the enum with this body. A `<` is a part of a value here (`1 << 2`), and not a bracket."""
    shape, code, cuts, depth, out = without_directives(src.struct), without_directives(src.code), [start], 0, []
    shape = ATTRIBUTE_BLOCK.sub(lambda m: " " * len(m[0]), shape[:end])
    for i in range(start, end):
        depth += (shape[i] in "({") - (shape[i] in ")}")
        if shape[i] == "," and not depth:
            cuts.append(i + 1)
    for a, b in zip(cuts, [*(c - 1 for c in cuts[1:]), end]):
        m = re.compile(r"\s*@?(" + IDENT + r")\s*(=)?").match(shape, a, b)
        if m:
            out.append((m[1], " ".join(code[m.end():b].split()) or None if m[2] else None))
    return out


def split_top(text):
    """Split on commas outside <>, (), [] and {}."""
    parts, depth, cur = [], 0, ""
    for ch in text:
        if ch in "<([{":
            depth += 1
        elif ch in ">)]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur)
    return parts


def attributes(text):
    """[A, B(1, "x")] [C] → [{"name": "A", "arguments": None}, ...]; a target prefix (property:) is dropped."""
    out = []
    for block in ATTRIBUTE_BLOCK.finditer(text):
        inner = re.sub(r"^\s*\w+\s*:(?!:)", "", block.group(1))
        for part in split_top(inner):
            part = part.strip()
            m = re.match(r"([\w.]+)\s*(?:\((.*)\))?\s*$", part, re.S)
            if m:
                args = m.group(2)
                out.append({"name": m.group(1), "arguments": squash(args) if args is not None and args.strip() else None})
    return out


def _type_and_nullable(type_text):
    t = " ".join(type_text.split())
    if t.endswith("?"):
        return t[:-1], True
    m = re.fullmatch(r"(?:System\.)?Nullable<(.+)>", t)
    return (m.group(1), True) if m else (t, False)


def xml_summary(src, line):
    """The <summary> of the /// comment just above a 1-based line (attribute lines skipped), or None."""
    lines = src.text.split("\n")
    k, doc = line - 2, []
    while k >= 0:
        stripped = lines[k].strip()
        if stripped.startswith("///"):
            doc.insert(0, stripped[3:])
        elif stripped.startswith("[") and not doc:
            pass
        else:
            break
        k -= 1
    m = re.search(r"<summary>(.*?)</summary>", " ".join(doc), re.S)
    return " ".join(re.sub(r"<[^>]+>", "", m.group(1)).split()) or None if m else None


def _properties(src, body_start, body_end):
    """Public instance properties at depth 1 of a type body."""
    s, code = src.struct, src.code
    depths = depth_map(s, body_start, body_end + 1)
    out = []
    for m in PROPERTY.finditer(s, body_start + 1, body_end):
        mods = m.group("mods")
        if depths[m.start() - body_start] != 1 or "public" not in mods or "static" in mods.split():
            continue
        if m.group("name") in KEYWORDS or m.group("type").strip() in ("class", "record", "struct", "interface", "enum", "event", "delegate"):
            continue
        typ, nullable = _type_and_nullable(m.group("type"))
        prop = {"name": m.group("name"), "type": typ, "nullable": nullable, "required": "required" in mods.split(),
                "computed": False, "accessors": [], "default": None, "line": src.line(m.start("name"))}
        if m.group("open") == "=>":
            prop["computed"], prop["accessors"] = True, ["get"]
        else:
            close = match_brace(s, m.end() - 1)
            body = s[m.end():close]
            prop["accessors"] = [" ".join(a.split()) for a in re.findall(r"((?:(?:private|protected|internal)\s+)?(?:get|set|init))\b", body)]
            if "=>" in body or "{" in body:
                prop["computed"] = "set" not in body and "init" not in body
            k = close + 1
            while k < body_end and s[k].isspace():
                k += 1
            if s.startswith("=", k) and not s.startswith("=>", k):
                end = k + 1
                depth = 0
                while end < body_end and not (s[end] == ";" and depth == 0):
                    depth += s[end] in "({[" and 1 or (s[end] in ")}]" and -1 or 0)
                    end += 1
                prop["default"] = squash(code[k + 1:end])
        prev = max(s.rfind(";", body_start, m.start()), s.rfind("}", body_start, m.start()), s.rfind("{", body_start, m.start()))
        prop["attributes"] = attributes(code[prev + 1:m.start()])
        prop["summary"] = xml_summary(src, prop["line"])
        out.append(prop)
    return out


def _getters(src, body_start, body_end):
    """The public properties of a type body that have code to read them: name, line, type and the span of that code."""
    s, out = src.struct, []
    depths = depth_map(s, body_start, body_end + 1)
    for m in PROPERTY.finditer(s, body_start + 1, body_end):
        mods = m.group("mods").split()
        if depths[m.start() - body_start] != 1 or "public" not in mods or "static" in mods:
            continue
        if m.group("open") == "=>":
            span = (m.end() - 2, _arrow_end(s, m.end() - 2, body_end))
        else:
            get = re.compile(r"\bget\s*(=>|\{)").search(s, m.end(), match_brace(s, m.end() - 1))
            if not get:
                continue
            span = (get.start(1), match_brace(s, get.start(1)) if get[1] == "{" else _arrow_end(s, get.start(1), body_end))
        out.append({"name": m.group("name"), "line": src.line(m.start("name")), "returns": squash(m.group("type")), "span": span})
    return out


def _record_properties(src, start, end):
    """Positional record parameters, from the comment-free text between the parentheses."""
    out = []
    pos = start
    for part in split_top(src.code[start:end]):
        stripped = part.strip()
        attrs = attributes(stripped)
        rest = ATTRIBUTE_BLOCK.sub("", stripped).strip()
        default = None
        if "=" in rest:
            rest, default = rest.split("=", 1)
            default = squash(default)
        words = rest.split()
        if len(words) >= 2:
            typ, nullable = _type_and_nullable(" ".join(words[:-1]))
            line = src.line(pos + part.find(words[-1]))
            out.append({"name": words[-1], "type": typ, "nullable": nullable, "required": default is None, "computed": False,
                        "accessors": ["get", "init"], "default": default, "line": line, "attributes": attrs, "summary": None})
        pos += len(part) + 1
    return out


def another_object(s, span, given, name, wanted):
    """The parts of the method where a name is a parameter or a variable that can be another object than the member of the
    class with that name, as (start, end). `given` has the types of the parameters; a variable of the same type is no other
    component. The parameter of a lambda hides the member only in the lambda."""
    if name in given and short(given[name]) != short(wanted):
        return [(span[0], span[1] + 1)]
    return [(k, _PATH.lambda_end(s, k, span[1])) if t is None else (span[0], span[1] + 1)
            for t, k in _PATH.declared(s, span, name) if t is None or short(t) != short(wanted)]


def lazy_type(type_text):
    """The `T` of `Lazy<T>`, `System.Lazy<T>` or `Lazy<T>?`; None for another type."""
    m = LAZY.fullmatch(type_text or "")
    return m["type"] if m else None


def dependency_type(type_text):
    """The type that a class uses: `T` for `Lazy<T>`, else the type itself."""
    return lazy_type(type_text) or type_text


def _scope_end(s, at, limit):
    """The end of the block that holds a declaration."""
    depth = 0
    while at < limit and depth >= 0:
        depth += {"{": 1, "}": -1}.get(s[at], 0)
        at += 1
    return at


def lazy_values(s, span, receivers, given):
    """The variables of a method that hold the value of a `Lazy<T>` member, as in `var engine = this.engine.Value;`: a dict
    with the name, the member, the type `T`, the offset of the member, and the start and end of the scope."""
    lazies = {k: lazy_type(v) for k, v in receivers.items() if lazy_type(v)}
    out = []
    for m in re.compile(r"(?<![\w.<])[A-Za-z_][\w.<>?]*\s+(?P<name>" + IDENT + r")\s*=\s*(?P<this>this\s*\.\s*)?(?P<recv>" + ("|".join(map(re.escape, lazies)) or "-")
                        + r")\s*(?:[?!]\s*)?\.\s*Value\s*!?\s*;").finditer(s, *span):
        recv = m["recv"]
        if m["this"] or not any(a <= m.start("recv") < b for a, b in another_object(s, span, given, recv, receivers[recv])):
            out.append({"name": m["name"], "member": recv, "type": lazies[recv], "at": m.start("recv"), "start": m.end(), "end": _scope_end(s, m.end(), span[1])})
    return out


def lazy_value_at(values, name, at):
    """The one of `lazy_values` that a name stands for at an offset, or None."""
    return max((v for v in values if v["name"] == name and v["start"] <= at < v["end"]), key=lambda v: v["start"], default=None)


def _generics(m):
    return [g.strip() for g in split_top(m.group("generics") or "") if g.strip()]


def _made_contexts(s, span, contexts):
    """The variables of a method that hold a context which the method makes or names, as (name, type, start, end of its scope)."""
    out = []
    for m in LOCAL_OBJECT.finditer(s, span[0], span[1]):
        made = m.group("made") if m.group("type") == "var" else m.group("type")
        if not made or short(made) not in contexts:
            continue
        using, end = re.search(r"\busing\s*(\()\s*$", s[span[0]:m.start()]), None
        if using:  # `using (var db = …)`: the statement that follows, also after more of them
            k = match_paren(s, span[0] + using.start(1)) + 1
            while (more := re.compile(r"\s*using\s*\(").match(s, k)):
                k = match_paren(s, more.end() - 1) + 1
            k = re.compile(r"\s*").match(s, k).end()
            end = match_brace(s, k) if s[k:k + 1] == "{" else _arrow_end(s, k, span[1])
        else:
            end = _scope_end(s, m.end(), span[1])
        out.append((m.group("name"), made, m.end(), end))
    return out


def _arguments(s, open_at):
    """The arguments of a call as texts; None when `<`, `>` and a comma leave the number of arguments open."""
    inside = s[open_at + 1:match_paren(s, open_at)].replace("=>", "  ")
    return None if "," in inside and ("<" in inside or ">" in inside) else split_top(inside)


STEP = re.compile(r"\s*(?:[?!]\s*)?\.\s*(?P<member>" + IDENT + r")\s*(?:<[^>()]*>)?\s*(?P<paren>\()?")
IN_A_QUERY = re.compile(r"\bin\s+(?:this\s*\.\s*)?$")
CHANGES_ROWS = re.compile(r"\bExecute(?:Update|Delete)(?:Async)?\s*(?:<[^>()]*>)?\s*\(")


def _after(s, m, span):
    """What a statement does with a set of a context, for data_access.py: `then` has the members that follow it, `query` says that a
    `from … in` or a `foreach` reads it, and `elsewhere` that the method changes rows with a call outside this statement."""
    at, then = match_paren(s, m.end() - 1) + 1 if m.group("paren") else m.end(), []
    while (step := STEP.match(s, at, span[1] + 1)):
        then.append(step["member"])
        at = match_paren(s, step.end() - 1) + 1 if step["paren"] else step.end()
    return {"then": then, "query": bool(IN_A_QUERY.search(s, max(span[0], m.start() - 40), m.start())),
            "elsewhere": any(not m.start() <= x.start() < at for x in CHANGES_ROWS.finditer(s, *span))}


def _on_parameters(s, span, given):
    """parameter → the members that a method calls on it. A parameter that gets another value is not in it."""
    out = {}
    for m in CALL.finditer(s, span[0], span[1] + 1) if given else ():
        if m["recv"] in given and m["paren"] and not re.match(r"this\b", m[0]):
            out.setdefault(m["recv"], []).append(m["member"])
    return {k: v for k, v in out.items() if not re.compile(rf"(?<![\w.]){re.escape(k)}\s*=(?![=>])").search(s, *span)}


def _calls(src, span, receivers, own_methods, given, contexts=(), returned=None):
    """The calls of a method on its members and on the class itself. A call of a fluent chain has `chain`, the offset of its
    first call, and as `type` the declared return type of the call before it, that `returned` gives; with `gap`, the chain
    cannot be followed further. `gives`: the members of the class that are an argument; `passes`: the parameters that are one."""
    s, hidden = src.struct, {}
    out, made, values = [], _made_contexts(s, span, contexts), lazy_values(s, span, receivers, given)

    def is_hidden(name, at):
        if name not in hidden:
            hidden[name] = another_object(s, span, given, name, receivers[name])
        return any(a <= at < b for a, b in hidden[name])

    def handed(m):
        """What a call has between its brackets, when it is a call."""
        if not m.re.groupindex.get("paren") is None and not m.group("paren"):
            return {}
        args = _arguments(s, m.end() - 1)
        found = {"count": None if args is None else len(args), "gives": [], "passes": []}
        for i, x in enumerate(ONLY_A_NAME.fullmatch(a) for a in args or ()):
            if not x:
                continue
            name, of = x["name"], receivers.get(x["name"])
            if of and bool(x["value"]) == bool(lazy_type(of)) and short(dependency_type(of)) not in contexts and (x["this"] or not is_hidden(name, m.end())):
                found["gives"].append({"at": i, "param": x["param"], "type": dependency_type(of)})
            elif name in given and not x["this"] and not x["value"]:
                found["passes"].append({"at": i, "param": x["param"], "name": name})
        return found

    def add(m, recv, of, lazy):
        out.append({"receiver": recv, "member": m.group("member"), "line": src.line(m.start("member")), "invocation": bool(m.group("paren")),
                    "generics": _generics(m), "type": of, **({"lazy": True} if lazy else {}), **handed(m), **(_after(s, m, span) if short(of) in contexts else {})})
        first, start = out[-1], m.start()
        while returned and m and m.group("paren"):
            after = NEXT_CALL.match(s, match_paren(s, m.end() - 1) + 1, span[1] + 1)
            if not after or not after.group("paren"):
                return
            of, gap = returned(of, out[-1]["member"], out[-1]["count"])
            if not gap and (not of or short(of) in contexts):
                return  # the result is data, or an object of a library
            unknown = None if gap else returned(of, after.group("member"), None)[1]
            gap = unknown if unknown and UNDECLARED in unknown else gap
            first["chain"] = start
            out.append({"receiver": recv, "member": after.group("member"), "line": src.line(after.start("member")), "invocation": True, "generics": _generics(after),
                        "type": of or "", "chain": start, "follows": True, "at": after.start("member"), "close": match_paren(s, after.end() - 1), **handed(after)})
            if gap:
                out[-1]["gap"] = gap
                return
            m = after
    for m in CALL.finditer(s, span[0], span[1] + 1):
        recv = m.group("recv")
        mine = re.match(r"this\b", m[0])  # `this.` gives the member, also when a variable has its name
        here = [x for x in made if x[0] == recv and x[2] <= m.start() < x[3] and not mine]
        value = None if mine else lazy_value_at(values, recv, m.start())
        if here:
            add(m, recv, max(here, key=lambda x: x[2])[1], False)
        elif value:
            add(m, value["member"], value["type"], True)
        elif recv in receivers:
            if not mine and is_hidden(recv, m.start()):
                continue
            of = lazy_type(receivers[recv])
            m = LAZY_CALL.match(s, m.start(), span[1] + 1) if of else m
            if m:  # else another member of the `Lazy<T>` itself
                add(m, recv, of or receivers[recv], bool(of))
    for m in sorted([*LOCAL_CALL.finditer(s, span[0], span[1] + 1), *THIS_CALL.finditer(s, span[0], span[1] + 1),
                     *BASE_CALL.finditer(s, span[0], span[1] + 1)], key=lambda m: m.start()):
        if m.group("member") in own_methods and m.group("member") not in KEYWORDS:
            out.append({"receiver": None, "member": m.group("member"), "line": src.line(m.start("member")), "invocation": True,
                        "generics": _generics(m), "type": None, **({"base": True} if m.re is BASE_CALL else {}), **handed(m)})
    return out


def _literal(src, offset):
    """The string literal starting at or after offset (in the comment-free text), or None."""
    m = re.compile(r'\s*"([^"\\]*)"').match(src.code, offset)
    return m.group(1) if m else None


def _registrations(src, facts):
    code = src.code
    for m in re.finditer(r"\.Add(Scoped|Transient|Singleton)\s*<\s*([\w.]+)\s*(?:,\s*([\w.]+)\s*)?>", src.struct):
        service, impl = short(m.group(2)), short(m.group(3) or m.group(2))
        facts["registrations"].append({"lifetime": m.group(1).lower(), "service": service, "implementation": impl,
                                       "file": src.rel, "line": src.line(m.start())})
    for m in re.finditer(r"\.AddDbContext(?:Pool|Factory)?\s*<\s*([\w.]+)\s*(?:,\s*([\w.]+)\s*)?>", src.struct):
        facts["registrations"].append({"lifetime": "scoped", "service": short(m.group(1)), "implementation": short(m.group(2) or m.group(1)),
                                       "file": src.rel, "line": src.line(m.start())})
    for m in re.finditer(r"\.AddHttpClient\s*(?:<\s*([\w.]+)\s*(?:,\s*([\w.]+)\s*)?>)?\s*\(", src.struct):
        close = match_paren(src.struct, m.end() - 1)
        name = _literal(src, m.end())
        stmt = code[m.end():close]
        base = re.search(r"BaseAddress\s*=\s*new\s+(?:System\.)?Uri\(\s*\"([^\"]+)\"", stmt)
        typed = short(m.group(2) or m.group(1)) if m.group(1) else None
        service = short(m.group(1)) if m.group(1) else None
        facts["http_clients"].append({"name": name or typed, "service": service, "implementation": typed,
                                      "base_address": base.group(1) if base else None,
                                      "file": src.rel, "line": src.line(m.start())})
        if typed:
            facts["registrations"].append({"lifetime": "transient", "service": service, "implementation": typed,
                                           "file": src.rel, "line": src.line(m.start())})


MAPPED = re.compile(r"\.\s*To(?P<kind>Table|View)\s*\(")
TABLE_NAME = re.compile(r'\s*(?:name\s*:\s*)?"([^"\\]*)"\s*(?:,\s*(?:schema\s*:\s*)?"([^"\\]*)")?')


def _mapped_table(src, start, end):
    """The ToTable or ToView with a literal name in a piece of code, as the keys of a mapping, or None. The call that is least
    deep counts, so not the one of an owned type; then a table comes before a view: rows are written to the table."""
    s, found = src.struct, []
    for m in MAPPED.finditer(s, start, end):
        lit = TABLE_NAME.match(src.code, m.end())
        if lit:
            before = s[start:m.start()]
            depth = sum(before.count(x) for x in "({") - sum(before.count(x) for x in ")}")
            found.append((depth, m.group("kind") != "Table", m.start(), lit))
    if not found:
        return None
    _, view, at, lit = min(found, key=lambda x: x[:3])
    return {"table": lit.group(1), "schema": lit.group(2), "kind": "view" if view else "table", "file": src.rel, "line": src.line(at)}


def _ef(src, facts):
    code, s, spans = src.code, src.struct, _namespaces(src)
    for m in re.finditer(r"\bHasDefaultSchema\s*\(", s):
        value = _literal(src, m.end())
        if value is not None:
            facts["ef"]["default_schemas"].append({"schema": value, "file": src.rel, "line": src.line(m.start())})

    for m in re.finditer(r"\.Entity\s*\(\s*\"", s):
        entity = _literal(src, m.end() - 1)
        close = match_paren(s, m.end() - 2)
        hit = _mapped_table(src, m.end(), close)
        if entity and hit and "Migrations" in src.rel.split("/")[:-1] or (entity and hit and "Snapshot" in src.rel):
            facts["ef"]["mappings"].append({"entity": short(entity), "source": "snapshot", **hit, "type": (entity, "")})
    for m in re.finditer(r"\.Entity\s*<\s*([\w.]+)\s*>\s*\(", s):
        close = match_paren(s, m.end() - 1)
        end = s.find(";", close)
        hit = _mapped_table(src, m.end(), end if end > 0 else len(s))
        if hit:
            facts["ef"]["mappings"].append({"entity": short(m.group(1)), "source": "fluent", **hit,
                                            "type": (m.group(1), _namespace_at(spans, m.start()))})
    for m in re.finditer(r"\[\s*(?:System\.ComponentModel\.DataAnnotations\.Schema\.)?Table\s*\(", s):
        lit = re.compile(r'\s*"([^"\\]*)"\s*(?:,\s*Schema\s*=\s*"([^"\\]*)")?\s*\)\s*\]').match(code, m.end())
        decl = TYPE_DECL.search(s, m.end())
        if lit and decl:
            facts["ef"]["mappings"].append({"entity": decl.group("name"), "source": "attribute", "table": lit.group(1),
                                            "schema": lit.group(2), "kind": "table", "file": src.rel, "line": src.line(m.start()),
                                            "type": (decl.group("name"), _namespace_at(spans, decl.start()))})


# ---------------------------------------------------------------------------------------- types, contexts, table attributes

class _Types:
    """Which type of the source a name stands for, by the namespace and the `using` lines where the name is written."""

    def __init__(self, types, sources):
        self.types, self.by_name, self.usings = types, {}, {}
        for full, t in types.items():
            self.by_name.setdefault(t["name"], []).append(full)
        everywhere = set()
        for src in sources:
            found = [(m["all"], m["name"]) for m in USING.finditer(src.struct)]
            self.usings[src.rel] = {name for _, name in found}
            everywhere |= {name for all_, name in found if all_}
        self.usings = {rel: names | everywhere for rel, names in self.usings.items()}

    def find(self, text, namespace, files):
        """The full names that the text can stand for: one when the code shows it, more when it does not."""
        out = self.by_name.get(short(text), [])
        written = text.strip().rstrip("?").split("<", 1)[0]
        if len(out) > 1 and "." in written:
            out = [x for x in out if x == written or x.endswith("." + written)] or out
        parts = namespace.split(".") if namespace else []
        for n in range(len(parts), -1, -1):
            if len(out) < 2:
                break
            here = [x for x in out if self.types[x]["namespace"] == ".".join(parts[:n])]
            out = here or out
        if len(out) > 1:
            seen = set().union(*(self.usings.get(f, set()) for f in files))
            out = [x for x in out if self.types[x]["namespace"] in seen] or out
        return out

    def bases(self, full, kinds):
        """(text of the base, the full names it can stand for) for each base type of these kinds."""
        t = self.types[full]
        files = [p.rsplit(":", 1)[0] for p in t["parts"]]
        found = ((b, [x for x in self.find(b, t["namespace"], files) if self.types[x]["kind"] in kinds]) for b in t["bases"])
        return [(b, x) for b, x in found if x]

    def ancestors(self, full):
        """The base classes in the source, the nearest first, each with what its type parameters stand for."""
        out, seen, bind = [], {full}, {}
        while True:
            hit = next(((b, x[0]) for b, x in self.bases(full, ("class", "record")) if len(x) == 1), None)
            if not hit or hit[1] in seen:
                return out
            inside = re.search(r"<(.*)>", hit[0], re.S)
            args = [bind.get(a.strip(), a.strip()) for a in split_top(inside[1])] if inside else []
            full, bind = hit[1], dict(zip(self.types[hit[1]]["generics"], args))
            seen.add(full)
            out.append({"type": full, "generics": bind})

    def returned(self, holder):
        """A function for the calls in the code of a type: (the declared return type of a member of a type, None) when it is an
        interface or a class of the source, (None, None) when it is something else, and (None, why) when it is not known."""
        files, known = [p.rsplit(":", 1)[0] for p in holder["parts"]], {}

        def find(of, member, count):
            found = self.find(of, holder["namespace"], files)
            if not found:
                return None, None
            if len(found) > 1:
                return None, f"more than one type has the name {short(of)}"
            full, inside = found[0], re.search(r"<(.*)>", of, re.S)
            stands_for = {full: dict(zip(self.types[full]["generics"], (x.strip() for x in split_top(inside[1])))) if inside else {}}
            stands_for.update({a["type"]: a["generics"] for a in self.types[full]["ancestors"]})
            methods = [(x, m) for x in [*stands_for, *sorted(self.interfaces(full) - {full})] for m in self.types[x]["methods"] if m["name"] == member]
            methods = [(x, m) for x, m in methods if count is None or m["arity"][0] <= count and (m["arity"][1] is None or count <= m["arity"][1])] or methods
            if not methods:
                return None, member + UNDECLARED + short(of)
            out = set()
            for x, m in methods:
                text = stands_for.get(x, {}).get(m["returns"].rstrip("?"), m["returns"]).rstrip("?")
                if text in m["generics"] or text in self.types[x]["generics"]:
                    return None, f"the return type of {short(of)}.{member} is the type parameter {text}"
                hits = self.find(text, self.types[x]["namespace"], [p.rsplit(":", 1)[0] for p in self.types[x]["parts"]])
                if len(hits) > 1:
                    return None, f"more than one type has the name {short(text)}"
                inside = re.search(r"<.*>", text, re.S)
                inside = re.sub(r"\w+", lambda g: stands_for.get(x, {}).get(g[0], g[0]), inside[0]) if inside else ""
                out.add(hits[0] + inside if hits and self.types[hits[0]]["kind"] in ("interface", "class") else None)
            return (out.pop(), None) if len(out) == 1 else (None, f"the overloads of {short(of)}.{member} have different return types")

        def cached(*key):
            if key not in known:
                known[key] = find(*key)
            return known[key]
        return cached

    def interfaces(self, full):
        """The interfaces in the source that a class has, also through its base classes and through other interfaces."""
        todo, seen = [full, *(a["type"] for a in self.types[full]["ancestors"])], set()
        while todo:
            for _, found in self.bases(todo.pop(), ("interface",)):
                new = set(found) - seen if len(found) == 1 else set()
                seen |= new
                todo += new
        return seen


def _contexts(facts, names):
    """Add each class that derives from a context of the source to the contexts, and say for every context which base contexts,
    interfaces and files it has."""
    types, ef = facts["types"], facts["ef"]
    known = {full for full, t in types.items() if t["kind"] != "interface" and any(short(b).endswith("DbContext") for b in t["bases"])}
    while True:
        more = {full for full, t in types.items() if full not in known and t["kind"] == "class"
                and any(set(found) <= known for _, found in names.bases(full, ("class",)))}
        if not more:
            break
        known |= more
        ef["contexts"] += [{"name": types[x]["name"], "file": types[x]["file"], "line": types[x]["line"]} for x in types if x in more]
    ef["context_types"] = {full: {"name": types[full]["name"],
                                  "chain": [types[a["type"]]["name"] for a in types[full]["ancestors"] if a["type"] in known],
                                  "interfaces": sorted({types[x]["name"] for x in names.interfaces(full)}),
                                  "files": [p.rsplit(":", 1)[0] for x in (full, *(a["type"] for a in types[full]["ancestors"])) for p in types[x]["parts"]]}
                           for full in types if full in known}


def _text_of(expression, args):
    """The text that an expression of an attribute's constructor gives: a literal, a parameter, or an interpolated text with
    only parameters in it. None for everything else."""
    expression = expression.strip()
    if expression in args:
        return args[expression]
    m = re.fullmatch(r'(\$?)"([^"\\]*)"', expression)
    if not m or not m[1]:
        return m[2] if m else None
    if "{{" in m[2] or "}}" in m[2]:
        return None
    holes = re.findall(r"\{([^{}]*)\}", m[2])
    if any(args.get(h.strip()) is None for h in holes):
        return None
    return re.sub(r"\{([^{}]*)\}", lambda h: args[h[1].strip()], m[2])


def _constructors(src, decl):
    """The constructors of an attribute class: parameters, the arguments of `base(…)` and the assignments in the body (None when
    the body has other code)."""
    s, code, out = src.struct, src.code, []
    if decl.group("pctor") is not None:
        base = re.compile(r"\s*:\s*[\w.]+\s*\(").match(s, decl.end("pctor") + 1)
        if base:
            close = match_paren(s, base.end() - 1)
            out.append({"params": params(s[slice(*decl.span("pctor"))], code[slice(*decl.span("pctor"))]), "base": _split_code(src, base.end(), close), "sets": []})
    if decl.group("open") != "{":
        return out
    end = match_brace(s, decl.end() - 1)
    for m in re.compile(r"\b" + decl.group("name") + r"\s*\(").finditer(s, decl.end(), end):
        close = match_paren(s, m.end() - 1)
        base = re.compile(r"\s*:\s*base\s*\(").match(s, close + 1)
        if not base:
            continue
        stop = match_paren(s, base.end() - 1)
        body = re.compile(r"\s*(\{|=>|;)").match(s, stop + 1)
        if not body:
            continue
        last = match_brace(s, body.start(1)) if body[1] == "{" else _arrow_end(s, body.start(1), end)
        parts = [x.strip() for x in code[body.end(1):last].split(";") if x.strip()] if body[1] != ";" else []
        sets = [re.fullmatch(r"(?:this\s*\.\s*)?(\w+)\s*=(?![=>])\s*(.+)", x, re.S) for x in parts]
        out.append({"params": params(s[m.end():close], code[m.end():close]), "base": _split_code(src, base.end(), stop),
                    "sets": [(x[1], x[2]) for x in sets] if all(sets) else None})
    return out


def _split_code(src, start, end):
    return [src.code[start + a:start + b].strip() for a, b in _split_params(src.struct[start:end]) if src.code[start + a:start + b].strip()]


def _attribute_table(constructors, written):
    """(table, schema, None) that an attribute gives with these arguments, or (None, None, why the code does not show it)."""
    named = {m[1]: m[2] for x in written if (m := re.fullmatch(r"(\w+)\s*=(?!=)\s*(.+)", x, re.S))}
    given = [x for x in written if not re.fullmatch(r"\w+\s*=(?!=)\s*.+", x, re.S)]
    fits = [c for c in constructors if len(given) <= len(c["params"]) and all(p["default"] is not None for p in c["params"][len(given):])]
    if len(fits) != 1:
        return None, None, "not exactly one constructor with `base(…)` fits"
    c, args = fits[0], {}
    for p in c["params"]:
        args[p["name"]] = _text_of(p["default"], {}) if p["default"] is not None else None
    for i, x in enumerate(given):
        by_name = re.fullmatch(r"(\w+)\s*:(?!:)\s*(.+)", x, re.S)
        args[by_name[1] if by_name else c["params"][i]["name"]] = _text_of(by_name[2] if by_name else x, {})
    if len(c["base"]) != 1 or (table := _text_of(c["base"][0], args)) is None:
        return None, None, "the constructor does not make the table name from its own parameters only"
    if c["sets"] is None:
        return None, None, "the constructor has other code than assignments"
    schemas = [named["Schema"]] if "Schema" in named else [value for name, value in c["sets"] if name == "Schema"]
    schema = _text_of(schemas[-1], {} if "Schema" in named else args) if schemas else None
    if schemas and schema is None:
        return None, None, "the code does not show the schema as a text"
    return table, schema, None


def _table_attributes(facts, names, sources):
    """The mappings by an attribute class of the source that derives from TableAttribute, and the uses that show no table."""
    types, ef = facts["types"], facts["ef"]
    own = {full for full, t in types.items() if t["kind"] == "class" and any(short(b) == "TableAttribute" for b in t["bases"])}
    below = {full for full, t in types.items() if t["kind"] == "class" and {a["type"] for a in t["ancestors"]} & own}
    if not own:
        return
    constructors = {}
    for src in sources:
        spans = _namespaces(src)
        for m in TYPE_DECL.finditer(src.struct):
            full = ".".join(x for x in (_namespace_at(spans, m.start()), m.group("name")) if x)
            if full in own:
                constructors.setdefault(full, []).extend(_constructors(src, m))
    for src in sources:
        s, spans = src.struct, _namespaces(src)
        for m in TYPE_DECL.finditer(s):
            start = max(s.rfind(x, 0, m.start()) for x in ";{}") + 1
            for block in ATTRIBUTE_BLOCK.finditer(s, start, m.start()):
                for a, b in _split_params(block[1]):
                    use = re.compile(r"\s*(?:type\s*:\s*)?(?P<name>[A-Za-z_][\w.]*)\s*(?P<open>\()?").match(s, block.start(1) + a, block.start(1) + b)
                    if not use:
                        continue
                    ns = _namespace_at(spans, m.start())
                    found = {x for n in (use["name"], use["name"] + "Attribute") for x in names.find(n, ns, [src.rel])} & (own | below)
                    if not found:
                        continue
                    at = {"entity": m.group("name"), "file": src.rel, "line": src.line(use.start("name"))}
                    written = _split_code(src, use.end(), match_paren(s, use.end() - 1)) if use["open"] else []
                    if len(found) > 1 or found & below:
                        table, schema, why = None, None, "more than one attribute class has this name" if len(found) > 1 else "its class derives from another attribute class of the source"
                    else:
                        table, schema, why = _attribute_table(constructors.get(next(iter(found)), []), written)
                    if why:
                        ef["gaps"].append({**at, "attribute": use["name"], "reason": why})
                        continue
                    by = types[next(iter(found))]
                    ef["mappings"].append({**at, "source": "attribute", "table": table, "schema": schema, "kind": "table",
                                           "by": f"{by['name']} at {by['file']}:{by['line']}", "type": (m.group("name"), ns)})


def _pattern(text):
    """A regular expression for a pattern on a path: `*` and `?` stay in one folder, `**` goes through folders."""
    signs = {"**/": "(?:[^/]+/)*", "**": ".*", "*": "[^/]*", "?": "[^/]"}
    text = re.sub(r"^\./", "", text.replace("\\", "/"))
    return re.compile("".join(signs.get(x, re.escape(x)) for x in re.split(r"(\*\*/|\*\*|\*|\?)", text)), re.S)


def ignored(root):
    """The paths under root that git ignores, for example restored packages; they are not the same on each computer. A folder ends with `/`.
    Empty without git, and when git ignores the source folder itself: then the person asks for that folder."""
    def git(*args):
        try:
            done = subprocess.run(["git", "-C", str(root), *args], stdin=subprocess.DEVNULL, capture_output=True)
        except OSError:
            return 1, b""
        return done.returncode, done.stdout
    code, out = git("ls-files", "--others", "--ignored", "--exclude-standard", "--directory", "-z")  # with a path pattern git gives nothing for an ignored folder
    if code or not out or git("check-ignore", "-q", ".")[0] == 0:
        return frozenset()
    return frozenset(out.decode("utf-8", "surrogateescape").split("\0")) - {""}


def _is_ignored(rel, hidden):
    return bool(hidden) and (rel.as_posix() in hidden or any(f"{x.as_posix()}/" in hidden for x in rel.parents))


def files(root, name, exclude=(), without=None):
    """`without` has the paths that are not there for a scan: those that git ignores when it is not given."""
    without = ignored(root) if without is None else without
    kept, left = _files(root, name, exclude)
    known = lambda paths: [p for p in paths if not _is_ignored(p.relative_to(root), without)]
    return known(kept), known(left)


def _files(root, name, exclude):
    """(the files under root with this name, those that a pattern of `exclude` leaves out), each in order. A pattern is for
    the path from root, for example `*.Tests/**` or `**/*Tests.cs`."""
    root, patterns, kept, left = pathlib.Path(root), [_pattern(x) for x in exclude], [], []
    for p in sorted(root.rglob(name)):
        rel = p.relative_to(root)
        if not SKIP & set(rel.parts):
            (left if any(x.fullmatch(rel.as_posix()) for x in patterns) else kept).append(p)
    return kept, left


ACCESS = {"public", "internal", "protected"}  # a nested class without one of these words is private


NO_COMPONENT = {"IEntityTypeConfiguration", "ModelSnapshot", "Migration", "DbContextOptions", "Profile"}  # classes with these bases
ENTITY_OF = re.compile(r"\b(?:DbSet|Entity|IEntityTypeConfiguration)\s*<\s*(?:\w+\s*\.\s*)*(\w+)\s*>|\bTable\s*\([^()]*\)\s*\](?:\s*\[[^\[\]]*\])*\s*(?:\w+\s+)*?class\s+(\w+)")
MODIFIERS = {"public", "private", "protected", "internal", "static", "readonly", "sealed", "abstract", "virtual", "override", "async", "new", "partial",
             "required", "const", "volatile", "extern", "unsafe", "return", "in", "out", "ref", "is", "as", "case", "throw", "await", "params", "this", "else", "class"}


def _different(fulls):
    """{full name: a short name of its own} for classes with one short name: the nearest part of the namespace that no other class has."""
    parts = {f: f.split(".")[:-1] for f in fulls}
    out = {}
    for f in fulls:
        name, others = f.rsplit(".", 1)[-1], {p for x in fulls if x != f for p in parts[x]}
        own = [p for p in reversed(parts[f]) if p not in others]
        # `Controllers` says nothing about an `OrderController`
        part = next((p for p in own if not name.endswith(p.removesuffix("s"))), own[0] if own else None)
        if not part:  # the shortest end of the namespace that no other class has
            ends = (parts[f][-n:] for n in range(1, len(parts[f]) + 1))
            part = "_".join(next((e for e in ends if not any(parts[x][-len(e):] == e for x in fulls if x != f)), parts[f]))
        out[f] = f"{part}_{name}" if part else name
    return out if len(set(out.values())) == len(out) else {f: f.replace(".", "_") for f in fulls}


def _own_names(sources):
    """Give each component and each interface its own name when more of them have the same short name in different namespaces: change the name in
    the code that the scans read, at each place that means the class. The files stay as they are, and so do the line numbers.
    Returns {new name: the full name in the source}."""
    types, places = {}, {}  # places: short name → [(source, declaration, full name)]
    for src in sources:
        src.spans = _namespaces(src)
        for m in TYPE_DECL.finditer(src.struct):
            ns, name = _namespace_at(src.spans, m.start()), m["name"]
            full = f"{ns}.{name}" if ns else name
            types.setdefault(full, {"name": name, "namespace": ns})
            if m["kind"] in ("class", "interface"):
                places.setdefault(name, []).append((src, m, full))
    entities = {m[1] or m[2] for src in sources for m in ENTITY_OF.finditer(src.struct)}

    def behaves(src, m):
        """Whether a class has methods or dependencies, so that it can be a component. An interface leads to one."""
        if m["pctor"] or m["kind"] == "interface":
            return True
        if m["open"] != "{":
            return False
        methods, dependencies, _ = _members(src, m.end() - 1, match_brace(src.struct, m.end() - 1), m["name"], "class")
        return bool(methods or dependencies)

    new = {}  # not for an attribute: the code uses `[Tenant]` for `TenantAttribute`
    for name, found in places.items():
        if name in entities or name.endswith("Attribute") or len({full for _, _, full in found}) < 2:
            continue
        data = {full for _, m, full in found if {short(b) for b in split_bases(m["bases"])} & NO_COMPONENT}
        fulls = sorted({full for src, m, full in found if full not in data and behaves(src, m)})
        if len(fulls) > 1:
            new.update(_different(fulls))
    if not new:
        return {}
    taken = {t["name"] for t in types.values()}
    new = {full: name if name not in taken else full.replace(".", "_") for full, name in new.items()}
    names, shorts = _Types(types, sources), {full.rsplit(".", 1)[-1] for full in new}
    word = re.compile(r"(?<![\w@])((?:\w+\s*\.\s*)*)(" + "|".join(sorted(shorts)) + r")\b(?=(\s*)(\w+|=>|==|::|\S)?)")
    before = re.compile(r"(\w+|\S)\s*$")

    def is_member(src, m, last):
        """Whether the word is the name of a member, a variable or a parameter: it comes after a type."""
        return not m[1] and bool(re.fullmatch(r"\w+|[>?\]]", last)) and last not in MODIFIERS and last not in KEYWORDS and last not in ("interface", "record", "struct") \
            and m[4] in ("{", "=", ";", "=>", ",", ")", "(", "in")

    seen, members = [], set()
    for src in sources:
        for m in word.finditer(src.struct):
            last = before.search(src.struct, max(0, m.start() - 200), m.start())
            last = last[1] if last else ""
            member = is_member(src, m, last)
            if member:
                members.add(m[2])
            seen.append((src, m, last, member))
    changes = {}
    for src, m, last, member in seen:
        written, after = re.sub(r"\s", "", m[1]) + m[2], m[4] or ""
        if member or last == "." or last in ("namespace", "using") or not m[1] and after in ("=", ":") and last in ("{", ",", "("):
            continue
        found = names.find(written, _namespace_at(src.spans, m.start()), [src.rel])
        if len(found) != 1 or found[0] not in new:
            continue
        if m[1] and not found[0].endswith("." + written) and found[0] != written:
            continue  # `order.Price`: a member of something else
        if not m[1] and m[2] in members and not (re.match(r"[A-Za-z_]", after) and after not in KEYWORDS or after == "<" or last in (
                "new", "class", ":", "<") or after == "(" and last in MODIFIERS or re.search(r"\btypeof\s*\(\s*$", src.struct[max(0, m.start() - 20):m.start()])):
            continue  # a member with the name of a class: the code can mean the member
        changes.setdefault(src, []).append((m.start(2), m.end(2), new[found[0]]))
    for src, places_ in changes.items():
        for text in ("code", "struct"):
            old, out, at = getattr(src, text), [], 0
            for start, end, name in places_:
                out += [old[at:start], name]
                at = end
            setattr(src, text, "".join(out) + old[at:])
        src.lines = [0] + [x.end() for x in re.finditer("\n", src.struct)]
    return {name: full for full, name in new.items()}


def old_names(facts, components):
    """The components that have the short name that they share with another component: an older version of the toolkit made the layer."""
    return sorted(c["full_name"] for c in components.get("components", []) if c["name"] == c["full_name"].rsplit(".", 1)[-1]
                  and c["full_name"] in facts["own_names"].values())


def scan(root, exclude=(), sources=None):
    """The facts of the *.cs files under root, and the configuration keys of appsettings*.json, without the files that a
    pattern of `exclude` matches and those that git ignores. The configuration values of those files stay in the facts: they are for the leak check. A list in
    `sources` gets the Source of each file, for a scan that needs more of the same files."""
    root = pathlib.Path(root)
    facts = {"root": root.name, "types": {}, "registrations": [], "http_clients": [],
             "ef": {"contexts": [], "dbsets": [], "default_schemas": [], "mappings": [], "gaps": []},
             "object_maps": [], "config": {"keys": [], "values": []}}
    hidden = ignored(root)
    (code, no_code), (settings, no_settings) = files(root, "*.cs", exclude, hidden), _files(root, "appsettings*.json", exclude)
    no_settings += [p for p in settings if _is_ignored(p.relative_to(root), hidden)]
    settings = [p for p in settings if p not in no_settings]
    left = [p.relative_to(root).as_posix() for p in no_code + no_settings]
    facts["exclude"] = {"patterns": list(exclude), "files": len(no_code), "unmatched": [x for x in exclude if not any(_pattern(x).fullmatch(p) for p in left)]}
    sources = [] if sources is None else sources
    sources += [Source(root, p) for p in code]
    named = _own_names(sources)
    facts["own_names"] = named  # name → full name of the components that share their short name
    for src in sources:
        spans, around = _namespaces(src), []  # `around`: (end, full name, kind) of the types that hold this place
        for m in TYPE_DECL.finditer(src.struct):
            name, ns = m.group("name"), _namespace_at(spans, m.start())
            full = f"{ns}.{name}" if ns else name
            bases = split_bases(m.group("bases"))
            around = [x for x in around if x[0] > m.start()]
            t = facts["types"].setdefault(full, {
                "name": name, "namespace": ns, "kind": m.group("kind"), "file": src.rel, "line": src.line(m.start("name")),
                "bases": [], "partial": "partial" in (m.group("mods") or ""), "methods": [], "dependencies": [], "fields": {}, "getters": [],
                "parts": [], "properties": [], "members": [], "summary": None,
                "source_name": named[name].rsplit(".", 1)[-1] if name in named else name, "generics": [g.strip() for g in (m.group("generics") or "").split(",") if g.strip()],
                "inside": [x[1] for x in around], "private": bool(around) and around[-1][2] != "interface"})
            if ACCESS & set((m.group("mods") or "").split()):
                t["private"] = False
            t["parts"].append(f"{src.rel}:{src.line(m.start('name'))}")
            t["bases"] += [b for b in bases if b not in t["bases"]]
            t["summary"] = t["summary"] or xml_summary(src, src.line(m.start("name")))
            if m.group("pctor"):
                t["dependencies"] += params(m.group("pctor"))
                if m.group("kind") == "record":
                    t["properties"] += _record_properties(src, m.start("pctor"), m.end("pctor"))
            if m.group("open") == "{":
                end = match_brace(src.struct, m.end() - 1)
                around.append((end, full, m.group("kind")))
                methods, ctor, fields = _members(src, m.end() - 1, end, name, m.group("kind"))
                for meth in methods:
                    meth["file"] = src.rel
                    meth["_src"] = src
                t["methods"] += methods
                t["getters"] += [{**g, "file": src.rel, "_src": src} for g in _getters(src, m.end() - 1, end)] if m.group("kind") != "interface" else []
                t["properties"] += _properties(src, m.end() - 1, end)
                t["dependencies"] += ctor
                t["fields"].update(fields)
                for prop in re.finditer(r"\bDbSet\s*<\s*([\w.]+)\s*>\s+(" + IDENT + r")", src.struct[m.end():end]):
                    off = m.end() + prop.start()
                    facts["ef"]["dbsets"].append({"context": name, "entity": short(prop.group(1)), "property": prop.group(2),
                                                  "file": src.rel, "line": src.line(off), "type": (prop.group(1), ns)})
                for cfg in re.finditer(r"\bIEntityTypeConfiguration\s*<\s*([\w.]+)\s*>", m.group("bases") or ""):
                    hit = _mapped_table(src, m.end(), end)
                    if hit:
                        facts["ef"]["mappings"].append({"entity": short(cfg.group(1)), "source": "configuration", **hit, "type": (cfg.group(1), ns)})
            if m.group("kind") != "interface" and any(short(b) == "DbContext" or short(b).endswith("DbContext") for b in bases):
                facts["ef"]["contexts"].append({"name": name, "file": src.rel, "line": src.line(m.start("name"))})
        for m in ENUM_DECL.finditer(without_directives(src.struct)):
            name, ns = m.group("name"), _namespace_at(spans, m.start())
            end = match_brace(src.struct, m.end() - 1)
            members = [{"name": n, "value": v} for n, v in enum_members(src, m.end(), end)]
            facts["types"][f"{ns}.{name}" if ns else name] = {
                "name": name, "namespace": ns, "kind": "enum", "file": src.rel, "line": src.line(m.start("name")),
                "bases": [], "partial": False, "methods": [], "dependencies": [], "fields": {}, "getters": [], "parts": [f"{src.rel}:{src.line(m.start('name'))}"],
                "properties": [], "members": members, "summary": xml_summary(src, src.line(m.start("name"))), "generics": [], "inside": [], "private": False}
        for m in re.finditer(r"\bCreateMap\s*<\s*([\w.]+)\s*,\s*([\w.]+)\s*>\s*\(\s*\)", src.struct):
            stmt_end = src.struct.find(";", m.end())
            facts["object_maps"].append({"source": short(m.group(1)), "target": short(m.group(2)),
                                         "reverse": "ReverseMap" in src.struct[m.end():stmt_end if stmt_end > 0 else len(src.struct)],
                                         "file": src.rel, "line": src.line(m.start())})
        _registrations(src, facts)
        _ef(src, facts)
        for m in re.finditer(r"(" + IDENT + r")\s*=\s*\w+\s*\.\s*CreateClient\s*\(", src.struct):
            client = _literal(src, src.struct.index("(", m.end() - 1) + 1)
            facts["http_clients"].append({"name": client, "assigned_to": m.group(1), "use": "create", "file": src.rel,
                                          "line": src.line(m.start())})
    # what needs every type: base classes, contexts, table attributes, and the full name of each entity
    types, ef = facts["types"], facts["ef"]
    names = _Types(types, sources)
    for full, t in types.items():
        t["ancestors"] = names.ancestors(full) if t["kind"] in ("class", "record") else []
    _contexts(facts, names)
    _table_attributes(facts, names, sources)
    for x in ef["mappings"] + ef["dbsets"]:
        found = [f for f in names.find(*x["type"], [x["file"]]) if types[f]["kind"] in ("class", "record")]
        x["type"] = found[0] if len(found) == 1 else None
    contexts = {x for c in ef["context_types"].values() for x in (c["name"], *c["interfaces"])}
    # calls, now that every type's fields and dependencies are known
    for t in types.values():
        receivers = dict(t["fields"])
        for d in t["dependencies"]:
            receivers.setdefault(d["name"], d["type"])
            if lazy_type(d["type"]):
                d["uses"] = lazy_type(d["type"])
        inherited = {}  # a context in a field of a base class
        for a in t["ancestors"]:
            for name, of in types[a["type"]]["fields"].items():
                of = a["generics"].get(of, of)
                if name not in receivers and short(dependency_type(of)) in contexts:
                    inherited.setdefault(name, of)
        own = {m["name"] for x in (t, *(types[a["type"]] for a in t["ancestors"])) for m in x["methods"]}
        returned = names.returned(t)
        for meth in t["getters"]:
            src, span = meth.pop("_src"), meth.pop("span")
            meth["calls"] = _calls(src, span, {**inherited, **receivers}, own, {}, contexts)
        for meth in t["methods"]:
            src = meth.pop("_src")
            span = meth.pop("span")
            given = {p["name"]: p["type"] for p in meth["params"]}
            meth["calls"] = _calls(src, span, {**inherited, **receivers}, own, given, contexts, returned) if span else []
            meth["on_parameters"] = _on_parameters(src.struct, span, given) if span else {}
        t["receivers"] = receivers
    for cfg in sorted(settings + no_settings):
        try:
            data = json.loads(cfg.read_text(encoding="utf-8-sig"))
        except ValueError:
            continue
        _config(data, "", {"keys": [], "values": facts["config"]["values"]} if cfg in no_settings else facts["config"])
    facts["config"]["code_names"] = sorted({root.resolve().name} | {part for src in sources for part in src.rel.split("/")[:-1]}
                                           | {t["namespace"] for t in facts["types"].values() if t["namespace"]})
    facts["config"]["keys"] = sorted(set(facts["config"]["keys"]))
    facts["config"]["values"] = sorted(set(facts["config"]["values"]))
    return facts


def configuration_values(root):
    """The values of all appsettings*.json files under root, also of those that a scan leaves out."""
    out = {"keys": [], "values": []}
    for path in _files(root, "appsettings*.json", ())[0]:
        try:
            _config(json.loads(path.read_text(encoding="utf-8-sig")), "", out)
        except ValueError:
            continue
    return sorted(set(out["values"]))


def _config(node, prefix, out):
    if isinstance(node, dict):
        for k, v in node.items():
            _config(v, f"{prefix}:{k}" if prefix else k, out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _config(v, f"{prefix}:{i}", out)
    else:
        out["keys"].append(prefix)
        if isinstance(node, str) and len(node) >= 4 and node.lower() not in {"true", "false", "none", "null"}:
            out["values"].append(node)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    facts = scan(argv[0])
    facts["config"].pop("values")
    print(json.dumps(facts, indent=2, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
