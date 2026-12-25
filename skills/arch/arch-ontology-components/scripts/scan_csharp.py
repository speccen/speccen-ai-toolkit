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
  ef             DbContext classes, DbSet<T> properties, HasDefaultSchema, and table mappings from the
                 model snapshot, Fluent Entity<T>().ToTable, IEntityTypeConfiguration<T> and [Table]
  config         key paths of appsettings*.json; values only in memory, for the leak check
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
CALL = re.compile(r"(?<![\w.])(?:this\s*\.\s*)?(?P<recv>" + IDENT + r")\s*\.\s*(?P<member>" + IDENT + r")\s*(?:<[^>()]*>)?\s*(?P<paren>\()?")
LOCAL_CALL = re.compile(r"(?<![\w.])(?P<member>" + IDENT + r")\s*(?:<[^>()]*>)?\s*\(")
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
                        "public": "public" in mods or (kind == "interface" and "private" not in mods.split()),
                        "span": span, "params": params(s[m.end():close], src.code[m.end():close]), "returns": rtype,
                        "generics": [g.strip() for g in (m.group("mgen") or "").split(",") if g.strip()]})
    return methods, ctor_params, fields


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


def _calls(src, span, receivers, own_methods, given):
    s, hidden = src.struct, {}
    out = []
    for m in CALL.finditer(s, span[0], span[1] + 1):
        recv = m.group("recv")
        if recv in receivers:
            if recv not in hidden:
                hidden[recv] = another_object(s, span, given, recv, receivers[recv])
            if any(a <= m.start() < b for a, b in hidden[recv]) and not re.match(r"this\b", m[0]):
                continue
            out.append({"receiver": m.group("recv"), "member": m.group("member"), "line": src.line(m.start("member")),
                        "invocation": bool(m.group("paren"))})
    for m in LOCAL_CALL.finditer(s, span[0], span[1] + 1):
        if m.group("member") in own_methods and m.group("member") not in KEYWORDS:
            out.append({"receiver": None, "member": m.group("member"), "line": src.line(m.start("member")), "invocation": True})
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
    for m in re.finditer(r"\.AddDbContext(?:Pool|Factory)?\s*<\s*([\w.]+)\s*>", src.struct):
        facts["registrations"].append({"lifetime": "scoped", "service": short(m.group(1)), "implementation": short(m.group(1)),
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


def _ef(src, facts):
    code, s = src.code, src.struct
    for m in re.finditer(r"\bHasDefaultSchema\s*\(", s):
        value = _literal(src, m.end())
        if value is not None:
            facts["ef"]["default_schemas"].append({"schema": value, "file": src.rel, "line": src.line(m.start())})

    def to_table(after, limit):
        t = re.compile(r"\.ToTable\s*\(").search(s, after, limit)
        if not t:
            return None
        lit = re.compile(r'\s*"([^"\\]*)"\s*(?:,\s*"([^"\\]*)")?').match(code, t.end())
        if not lit:
            return None
        return lit.group(1), lit.group(2), src.line(t.start())

    for m in re.finditer(r"\.Entity\s*\(\s*\"", s):
        entity = _literal(src, m.end() - 1)
        close = match_paren(s, m.end() - 2)
        hit = to_table(m.end(), close)
        if entity and hit and "Migrations" in src.rel.split("/")[:-1] or (entity and hit and "Snapshot" in src.rel):
            facts["ef"]["mappings"].append({"entity": short(entity), "source": "snapshot", "table": hit[0], "schema": hit[1],
                                            "file": src.rel, "line": hit[2]})
    for m in re.finditer(r"\.Entity\s*<\s*([\w.]+)\s*>\s*\(", s):
        close = match_paren(s, m.end() - 1)
        end = s.find(";", close)
        hit = to_table(m.end(), end if end > 0 else len(s))
        if hit:
            facts["ef"]["mappings"].append({"entity": short(m.group(1)), "source": "fluent", "table": hit[0], "schema": hit[1],
                                            "file": src.rel, "line": hit[2]})
    for m in re.finditer(r"\[\s*(?:System\.ComponentModel\.DataAnnotations\.Schema\.)?Table\s*\(", s):
        lit = re.compile(r'\s*"([^"\\]*)"\s*(?:,\s*Schema\s*=\s*"([^"\\]*)")?\s*\)\s*\]').match(code, m.end())
        decl = TYPE_DECL.search(s, m.end())
        if lit and decl:
            facts["ef"]["mappings"].append({"entity": decl.group("name"), "source": "attribute", "table": lit.group(1),
                                            "schema": lit.group(2), "file": src.rel, "line": src.line(m.start())})


def scan(root):
    """The facts of every *.cs file under root, and the configuration keys of appsettings*.json."""
    root = pathlib.Path(root)
    facts = {"root": root.name, "types": {}, "registrations": [], "http_clients": [],
             "ef": {"contexts": [], "dbsets": [], "default_schemas": [], "mappings": []},
             "object_maps": [], "config": {"keys": [], "values": []}}
    sources = [Source(root, p) for p in sorted(root.rglob("*.cs")) if not SKIP & set(p.relative_to(root).parts)]
    for src in sources:
        spans = _namespaces(src)
        for m in TYPE_DECL.finditer(src.struct):
            name, ns = m.group("name"), _namespace_at(spans, m.start())
            full = f"{ns}.{name}" if ns else name
            bases = split_bases(m.group("bases"))
            t = facts["types"].setdefault(full, {
                "name": name, "namespace": ns, "kind": m.group("kind"), "file": src.rel, "line": src.line(m.start("name")),
                "bases": [], "partial": "partial" in (m.group("mods") or ""), "methods": [], "dependencies": [], "fields": {},
                "parts": [], "properties": [], "members": [], "summary": None,
                "generics": [g.strip() for g in (m.group("generics") or "").split(",") if g.strip()]})
            t["parts"].append(f"{src.rel}:{src.line(m.start('name'))}")
            t["bases"] += [b for b in bases if b not in t["bases"]]
            t["summary"] = t["summary"] or xml_summary(src, src.line(m.start("name")))
            if m.group("pctor"):
                t["dependencies"] += params(m.group("pctor"))
                if m.group("kind") == "record":
                    t["properties"] += _record_properties(src, m.start("pctor"), m.end("pctor"))
            if m.group("open") == "{":
                end = match_brace(src.struct, m.end() - 1)
                methods, ctor, fields = _members(src, m.end() - 1, end, name, m.group("kind"))
                for meth in methods:
                    meth["file"] = src.rel
                    meth["_src"] = src
                t["methods"] += methods
                t["properties"] += _properties(src, m.end() - 1, end)
                t["dependencies"] += ctor
                t["fields"].update(fields)
                for prop in re.finditer(r"\bDbSet\s*<\s*([\w.]+)\s*>\s+(" + IDENT + r")", src.struct[m.end():end]):
                    off = m.end() + prop.start()
                    facts["ef"]["dbsets"].append({"context": name, "entity": short(prop.group(1)), "property": prop.group(2),
                                                  "file": src.rel, "line": src.line(off)})
                for cfg in re.finditer(r"\bIEntityTypeConfiguration\s*<\s*([\w.]+)\s*>", m.group("bases") or ""):
                    body = src.struct[m.end():end]
                    tt = re.search(r"\.ToTable\s*\(", body)
                    if tt:
                        lit = re.compile(r'\s*"([^"\\]*)"\s*(?:,\s*"([^"\\]*)")?').match(src.code, m.end() + tt.end())
                        if lit:
                            facts["ef"]["mappings"].append({"entity": short(cfg.group(1)), "source": "configuration",
                                                            "table": lit.group(1), "schema": lit.group(2), "file": src.rel,
                                                            "line": src.line(m.end() + tt.start())})
            if any(short(b) == "DbContext" or short(b).endswith("DbContext") for b in bases):
                facts["ef"]["contexts"].append({"name": name, "file": src.rel, "line": src.line(m.start("name"))})
        for m in ENUM_DECL.finditer(src.struct):
            name, ns = m.group("name"), _namespace_at(spans, m.start())
            end = match_brace(src.struct, m.end() - 1)
            members = []
            for part in split_top(src.code[m.end():end]):
                part = ATTRIBUTE_BLOCK.sub("", part).strip()
                mm = re.match(r"(" + IDENT + r")\s*(?:=\s*(.+))?$", part, re.S)
                if mm:
                    members.append({"name": mm.group(1), "value": " ".join(mm.group(2).split()) if mm.group(2) else None})
            facts["types"][f"{ns}.{name}" if ns else name] = {
                "name": name, "namespace": ns, "kind": "enum", "file": src.rel, "line": src.line(m.start("name")),
                "bases": [], "partial": False, "methods": [], "dependencies": [], "fields": {}, "parts": [f"{src.rel}:{src.line(m.start('name'))}"],
                "properties": [], "members": members, "summary": xml_summary(src, src.line(m.start("name"))), "generics": []}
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
    # calls, now that every type's fields and dependencies are known
    for t in facts["types"].values():
        receivers = dict(t["fields"])
        for d in t["dependencies"]:
            receivers.setdefault(d["name"], d["type"])
        own = {m["name"] for m in t["methods"]}
        for meth in t["methods"]:
            src = meth.pop("_src")
            span = meth.pop("span")
            meth["calls"] = _calls(src, span, receivers, own - {meth["name"]}, {p["name"]: p["type"] for p in meth["params"]}) if span else []
            for c in meth["calls"]:
                c["type"] = receivers.get(c["receiver"]) if c["receiver"] else None
        t["receivers"] = receivers
    for cfg in sorted(root.rglob("appsettings*.json")):
        if SKIP & set(cfg.relative_to(root).parts):
            continue
        try:
            data = json.loads(cfg.read_text(encoding="utf-8-sig"))
        except ValueError:
            continue
        _config(data, "", facts["config"])
    facts["config"]["keys"] = sorted(set(facts["config"]["keys"]))
    facts["config"]["values"] = sorted(set(facts["config"]["values"]))
    return facts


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
