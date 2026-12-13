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

Folders bin/, obj/ and .git/ are skipped.
"""

import bisect
import json
import pathlib
import re
import sys

SKIP = {"bin", "obj", ".git", "node_modules"}
IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
TYPE_DECL = re.compile(
    r"(?P<mods>(?:\b(?:public|internal|private|protected|sealed|abstract|static|partial|readonly|unsafe|file|new)\s+)*)"
    r"\b(?P<kind>class|interface|record|struct)\s+(?P<name>" + IDENT + r")\s*(?:<[^>{(;]*>)?\s*"
    r"(?:\((?P<pctor>[^)]*)\))?\s*(?::\s*(?P<bases>[^{;]+?))?\s*(?:where\s[^{;]*)?(?P<open>[{;])")
NAMESPACE = re.compile(r"\bnamespace\s+(?P<name>" + IDENT + r"(?:\." + IDENT + r")*)\s*(?P<end>[;{])")
MEMBER = re.compile(
    r"(?P<mods>(?:\b(?:public|internal|private|protected|static|virtual|override|async|sealed|abstract|new|extern|unsafe|partial)\s+)*)"
    r"(?:(?P<rtype>[A-Za-z_(][\w<>,.?\[\] \t()]*?)\s+)?(?P<name>" + IDENT + r")\s*(?:<[^>()]*>)?\s*\(")
FIELD = re.compile(
    r"(?:\b(?:public|internal|private|protected|static|readonly|required|volatile)\s+)+"
    r"(?P<type>[A-Za-z_][\w<>,.?\[\]]*)\s+(?P<name>" + IDENT + r")\s*(?:[;=]|\{)")
CALL = re.compile(r"(?<![\w.])(?:this\s*\.\s*)?(?P<recv>" + IDENT + r")\s*\.\s*(?P<member>" + IDENT + r")\s*(?:<[^>()]*>)?\s*(?P<paren>\()?")
LOCAL_CALL = re.compile(r"(?<![\w.])(?P<member>" + IDENT + r")\s*(?:<[^>()]*>)?\s*\(")
KEYWORDS = {"if", "for", "foreach", "while", "switch", "catch", "using", "lock", "return", "new", "nameof", "typeof",
            "sizeof", "default", "when", "await", "throw", "base", "this", "get", "set", "init", "fixed", "checked",
            "unchecked", "is", "as", "var", "where", "select", "from", "in"}


# ---------------------------------------------------------------------------------------- text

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
            if text.startswith('"""', j):
                end = text.find('"""', j + 3)
                end = n if end < 0 else end + 3
                blank(j + 3, max(j + 3, end - 3), False)
                i = end
                continue
            k = j + 1
            while k < n:
                if verbatim and text[k] == '"' and k + 1 < n and text[k + 1] == '"':
                    k += 2
                    continue
                if not verbatim and text[k] == "\\":
                    k += 2
                    continue
                if text[k] == '"' or (not verbatim and text[k] == "\n"):
                    break
                k += 1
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


def params(text):
    out = []
    for p in split_bases(text):
        p = re.sub(r"\[[^\]]*\]", "", p)
        p = p.split("=", 1)[0].strip()
        words = p.replace("this ", "").split()
        if len(words) >= 2:
            out.append({"type": " ".join(words[:-1]), "name": words[-1]})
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


def _members(src, body_start, body_end, type_name):
    """Methods and constructors at depth 1 of a type body, fields, and the calls in each method."""
    s = src.struct
    depths = depth_map(s, body_start, body_end + 1)
    methods, ctor_params, fields = [], [], {}
    for m in FIELD.finditer(s, body_start + 1, body_end):
        if depths[m.start() - body_start] == 1 and "(" not in m.group("type"):
            fields[m.group("name")] = m.group("type")
    pos = body_start + 1
    while True:
        m = MEMBER.search(s, pos, body_end)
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
        if s.startswith("=>", k):
            end = s.find(";", k)
            span = (k, end)
        elif k < body_end and s[k] == "{":
            span = (k, match_brace(s, k))
        elif s.startswith("where", k) or s.startswith(":", k):
            brace = s.find("{", k)
            semi = s.find(";", k)
            if brace < 0 or (0 <= semi < brace):
                continue
            span = (brace, match_brace(s, brace))
        else:
            continue
        pos = span[1]
        if m.group("name") == type_name and not rtype.replace("public", "").strip():
            ctor_params.extend(params(s[m.end():close]))
            continue
        methods.append({"name": m.group("name"), "line": src.line(m.start("name")), "public": "public" in mods,
                        "span": span, "params": params(s[m.end():close])})
    return methods, ctor_params, fields


def _calls(src, span, receivers, own_methods):
    s = src.struct
    out = []
    for m in CALL.finditer(s, span[0], span[1] + 1):
        if m.group("recv") in receivers:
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
             "config": {"keys": [], "values": []}}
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
                "parts": []})
            t["parts"].append(f"{src.rel}:{src.line(m.start('name'))}")
            t["bases"] += [b for b in bases if b not in t["bases"]]
            if m.group("pctor"):
                t["dependencies"] += params(m.group("pctor"))
            if m.group("open") == "{":
                end = match_brace(src.struct, m.end() - 1)
                methods, ctor, fields = _members(src, m.end() - 1, end, name)
                for meth in methods:
                    meth["file"] = src.rel
                    meth["_src"] = src
                t["methods"] += methods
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
            meth["calls"] = _calls(src, meth.pop("span"), receivers, own - {meth["name"]})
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
