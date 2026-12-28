#!/usr/bin/env python3
"""Render a data store's schema.json as one self-contained, browsable HTML page.

    python render_view.py <folder>      reads <folder>/schema.json, writes <folder>/view.html

Standard library only. The page has no external requests: the viewer's CSS and JavaScript
modules (../viewer/) and the schema data are inlined, so it opens from disk (file://) and can be
shared as a single file. The same schema.json gives a byte-identical view.html.

Exit codes: 0 written, 2 usage or input error.
"""

import html
import json
import pathlib
import sys

VIEWER = pathlib.Path(__file__).resolve().parent.parent / "viewer"
MODULES = ("core.js", "model.js", "layout.js", "render.js", "minimap.js", "panel.js", "app.js")


def embed_json(doc):
    """JSON safe inside a <script> element: no '<', '>' or '&' can end or open a tag."""
    text = json.dumps(doc, ensure_ascii=False, separators=(",", ":"))
    return (text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def _title(doc):
    return html.escape(f"{doc.get('database', 'data store')} — data store", quote=True)


def dynamic(doc):
    """The parts of the page that come from the data: the title and the embedded data. The rest is the viewer's own source,
    which is the same for each page, so a check for secrets reads only these parts."""
    return f"{_title(doc)}\n{embed_json(doc)}"


def render(doc):
    template = (VIEWER / "index.html").read_text(encoding="utf-8")
    css = (VIEWER / "viewer.css").read_text(encoding="utf-8")
    js = "\n".join((VIEWER / m).read_text(encoding="utf-8") for m in MODULES)
    for marker in ("</script", "</style"):
        if marker in js.lower() or marker in css.lower():
            raise ValueError(f"viewer source contains {marker}")
    out = template
    for key, value in (("{{CSS}}", css), ("{{JS}}", js), ("{{TITLE}}", _title(doc)), ("{{DATA}}", embed_json(doc))):
        if key not in out:
            raise ValueError(f"viewer template lacks {key}")
        out = out.replace(key, value, 1)
    return out


def write_view(folder):
    folder = pathlib.Path(folder)
    doc = json.loads((folder / "schema.json").read_text(encoding="utf-8"))
    path = folder / "view.html"
    path.write_bytes(render(doc).encode("utf-8"))
    return path


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    try:
        path = write_view(argv[0])
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
