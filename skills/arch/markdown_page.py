#!/usr/bin/env python3
"""A Markdown page as HTML, for a reader that opens it from disk in a browser.

    render(text, link) -> (the text of the first heading of level 1 or None, HTML)

`link` gets the address of each link and gives the address to write, or None: then the link is only text.

It knows what the pages of the toolkit use: headings with the anchors of a git website, paragraphs, nested lists, tables, code, fenced
blocks, links, bold, italic, a horizontal rule, and the empty anchor `<a id="..."></a>`. Front matter and comments are not shown. All
other text stays as it is, and HTML is shown as text. No pattern goes back over the text again and again, so a strange page is not slow.
Standard library only.
"""

import html
import re

DEEP = 20  # lists in lists; what is deeper is text
TOKEN = re.compile(r'\\([!-/:-@\[-`{-~])|(`+)|<a (?:id|name)="([^"<>]*)"></a>')
LINK = re.compile(r'\[([^\[\]]*)\]\([ ]*(<[^<>]*>|[^\s()]*(?:\([^\s()]*\)[^\s()]*)*)(?:[ ]+"[^"]*")?[ ]*\)')
FENCE = re.compile(r"( {0,3})(`{3,}(?=[^`]*$)|~{3,})")
HEADING = re.compile(r" {0,3}(#{1,6})(?:[ \t]+(.*))?$")
LINE = re.compile(r" {0,3}([-*_])(?:[ \t]*\1){2,}[ \t]*$")
ITEM = re.compile(r"( {0,3})([-*+]|\d{1,9}[.)])( +(?=\S)|\s*$)")
COLUMNS = re.compile(r"[ \t]*\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*$")


def _e(text):
    return html.escape(text, quote=True)


def _inline(text, link):
    kept = []  # (HTML, the text itself) of each part in which bold and italic have no meaning

    def keep(out, raw):
        kept.append((out, raw))
        return f"\0{len(kept) - 1}\0"

    def back(x, n):
        return re.sub("\0(\\d+)\0", lambda m: back(kept[int(m[1])][n], n), x)

    def styled(x):
        x = _e(html.unescape(x))
        x = re.sub(r"\*\*(?=[^\s*])((?:[^*]|\*(?!\*))+)(?<=\S)\*\*", r"<strong>\1</strong>", x)
        x = re.sub(r"(?<!\w)__(?=[^\s_])([^_]+)(?<=\S)__(?!\w)", r"<strong>\1</strong>", x)
        x = re.sub(r"\*(?=[^\s*])([^*]+)(?<=\S)\*", r"<em>\1</em>", x)
        return re.sub(r"(?<!\w)_(?=[^\s_])([^_]+)(?<=\S)_(?!\w)", r"<em>\1</em>", x)

    text = text.replace("\0", "")
    ticks, later = {}, {}  # for each run of backticks: the start of the next run with the same length
    for m in reversed(list(re.finditer(r"`+", text))):
        ticks[m.start()] = later.get(len(m[0]))
        later[len(m[0])] = m.start()
    out, at = [], 0
    while m := TOKEN.search(text, at):
        out.append(text[at:m.start()])
        at = m.end()
        if m[1]:
            out.append(keep(_e(m[1]), m[1]))
        elif m[2]:
            end = ticks.get(m.start())
            if end is None:
                out.append(m[2])
                continue
            code, at = text[at:end], end + len(m[2])
            if code.strip() and code[0] == code[-1] == " ":
                code = code[1:-1]
            out.append(keep(f"<code>{_e(code)}</code>", code))
        else:
            out.append(keep(f'<a id="{_e(html.unescape(m[3]))}"></a>', ""))
    text = "".join(out) + text[at:]

    def linked(m):
        url = html.unescape(back(m[2][1:-1] if m[2].startswith("<") else m[2], 1))
        to = link(url)
        inside = styled(m[1])
        return keep(inside if to is None else f'<a href="{_e(to)}">{inside}</a>', m[1])

    return back(styled(LINK.sub(linked, text)), 0)


def plain(out):
    """The text of a piece of HTML from this module."""
    return html.unescape(re.sub(r"<[^>]*>", "", out))


class _Page:
    def __init__(self, link):
        self.link, self.title, self.slugs = link, None, {}

    def slug(self, text):
        slug = re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")
        n = self.slugs.get(slug, 0)
        self.slugs[slug] = n + 1
        return f"{slug}-{n}" if n else slug

    def starts(self, line):
        """A line that ends a paragraph."""
        item = ITEM.match(line)
        return bool(HEADING.match(line) or FENCE.match(line) or LINE.match(line) or line.lstrip().startswith("<!--")
                    or (item and item[2] in ("-", "*", "+", "1.", "1)") and line[item.end():].strip()))

    def blocks(self, lines, deep=0):
        """[(kind, HTML)]"""
        out, i, closed = [], 0, True
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
            elif m := FENCE.match(line):
                end = next((j for j in range(i + 1, len(lines)) if re.fullmatch(rf" {{0,3}}{m[2][0]}{{{len(m[2])},}}\s*", lines[j])), len(lines))
                code = [re.sub(rf"^ {{0,{len(m[1])}}}", "", x) for x in lines[i + 1:end]]
                out.append(("pre", f"<pre><code>{_e(chr(10).join(code))}</code></pre>"))
                i = end + 1
            elif closed and line.lstrip().startswith("<!--"):
                end = next((j for j in range(i, len(lines)) if "-->" in lines[j]), None)
                closed = end is not None
                if closed and lines[end].rstrip().endswith("-->"):
                    i = end + 1
                else:
                    i = self.paragraph(lines, i, out)
            elif m := HEADING.match(line):
                inside = _inline(re.sub(r"(^|[ \t]+)#+[ \t]*$", "", m[2] or "").strip(), self.link)
                n, text = len(m[1]), plain(inside)
                self.title = self.title or (text if n == 1 else None)
                out.append(("h", f'<h{n} id="{_e(self.slug(text))}">{inside}</h{n}>'))
                i += 1
            elif LINE.match(line):
                out.append(("hr", "<hr>"))
                i += 1
            elif "|" in line and i + 1 < len(lines) and "|" in lines[i + 1] and COLUMNS.match(lines[i + 1]):
                i = self.table(lines, i, out)
            elif ITEM.match(line) and deep < DEEP:
                i = self.list(lines, i, out, deep)
            else:
                i = self.paragraph(lines, i, out)
        return out

    def paragraph(self, lines, i, out):
        end = i + 1
        while end < len(lines) and lines[end].strip() and not self.starts(lines[end]):
            end += 1
        out.append(("p", f"<p>{_inline(' '.join(x.strip() for x in lines[i:end]), self.link)}</p>"))
        return end

    def table(self, lines, i, out):
        def cells(line):
            line = line.strip()
            line = line[1:] if line.startswith("|") else line
            line = line[:-1] if line.endswith("|") and not line.endswith("\\|") else line
            return [x.strip().replace("\\|", "|") for x in re.split(r"(?<!\\)\|", line)]

        heads = cells(lines[i])
        right = [' class="r"' if x.endswith(":") and not x.startswith(":") else "" for x in cells(lines[i + 1])]
        right = (right + [""] * len(heads))[:len(heads)]
        rows, i = [], i + 2
        while i < len(lines) and "|" in lines[i]:
            rows.append((cells(lines[i]) + [""] * len(heads))[:len(heads)])
            i += 1

        def row(tag, xs):
            return "<tr>" + "".join(f"<{tag}{r}>{_inline(x, self.link)}</{tag}>" for x, r in zip(xs, right)) + "</tr>"

        body = "\n".join(row("td", r) for r in rows)
        out.append(("table", f'<div class="scroll"><table><thead>{row("th", heads)}</thead><tbody>{body}</tbody></table></div>'))
        return i

    def list(self, lines, i, out, deep):
        first = ITEM.match(lines[i])
        ordered, items = first[2][0].isdigit(), []
        while i < len(lines) and (m := ITEM.match(lines[i])) and m[2][0].isdigit() == ordered and not LINE.match(lines[i]):
            wide = len(m[1]) + len(m[2]) + (len(m[3]) if 1 <= len(m[3]) <= 4 else 1)
            own, i = [lines[i][wide:]], i + 1
            while i < len(lines):
                line = lines[i]
                if not line.strip():
                    after = next((x for x in lines[i + 1:i + 9] if x.strip()), "")
                    if not after.startswith(" " * wide):
                        break
                    own.append("")
                elif line.startswith(" " * wide):
                    own.append(line[wide:])
                elif own[-1].strip() and not self.starts(line) and not ITEM.match(line):
                    own.append(line.strip())
                else:
                    break
                i += 1
            blocks = self.blocks(own, deep + 1)
            items.append("".join(x[3:-4] if n == 0 and kind == "p" else x for n, (kind, x) in enumerate(blocks)))
            while i < len(lines) and not lines[i].strip():
                i += 1
        start = int(first[2][:-1]) if ordered else 1
        tag = "ol" if ordered else "ul"
        out.append((tag, f"<{tag}{f' start={chr(34)}{start}{chr(34)}' if start != 1 else ''}>" + "\n".join(f"<li>{x}</li>" for x in items) + f"</{tag}>"))
        return i


def render(text, link):
    lines = text.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n").expandtabs(4).split("\n")
    if lines[0].rstrip() == "---":
        end = next((n for n, x in enumerate(lines[1:], 1) if x.rstrip() == "---"), None)
        lines = lines[end + 1:] if end else lines
    page = _Page(link)
    out = "\n".join(x for _, x in page.blocks(lines)) + "\n"
    return page.title, out
