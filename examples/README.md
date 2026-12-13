# Examples

Reference artifacts that set the quality bar for what the workflow produces.

## `pump-safety-rules-refactor.html`

A worked example of a **Phase 08 Reference** — the layered,
designed HTML page that the `sdd-reference` skill produces.

It documents a fictional water-pump safety-rule refactor on a generic rule engine
(Specification + Remedy + FactBag). The subject is invented; the **structure and craft are
the point**.

**Imitate its structure and visual craft:**

- **Progressive disclosure** — the document descends from the highest level to the deepest,
  and a reader can stop at any layer with a true picture.
- **C4 layering** of the architecture diagrams — L1 context → L2 containers → L3 components →
  L4 runtime sequence, each a zoom-in of the last.
- **Delta-highlighting** — every structural diagram makes what *changed* stand out and mutes
  what stayed.
- **Argument-diagrams** — a diagram that exists to make one subtle point visible (here, that a
  crash and a real violation look identical except for one field).
- **The "why" on the page** — rejected-alternatives and verdict tables at the key decisions,
  not just links out.
- **Grounded header** — test counts, commit, "baselines changed."

**Do not imitate its prose voice.** This example was built outside the workflow and is **not**
written in Simplified Technical English (STE); it uses rhetorical questions and narrative
framing that STE forbids. Everything the workflow itself produces follows STE (see the
STE-style rules in `skills/sdd/sdd-governing-workflow/SKILL.md`). The example is the bar for
*layout and depth*, not for *sentences*.

## `data-store-ontology/`

A worked example of what **`arch-ontology-data-store`** writes, for an invented PostgreSQL
event-booking database (`harbour_events`: 4 schemas, 24 tables, 2 views, 34 foreign keys). The
database does not exist; [`make_sample.py`](data-store-ontology/make_sample.py) describes it as
the skill would read it from the catalog and writes the files with the skill's own code.

- [`ontology/data-stores/harbour_events/view.html`](data-store-ontology/ontology/data-stores/harbour_events/view.html)
  — the browsable diagram, one self-contained page: download it and open it in a browser.
- [`ontology/index.md`](data-store-ontology/ontology/index.md) → `summary.md` →
  `tables/<schema>.<table>.md` — the path an agent follows, loading only what its task needs.
- `schema.json` — the full structure, for scripts.
- `ossie.json` — the same structure as an Apache Ossie semantic model, for tools that read Ossie.

In a real repository these files live in `.speccen/architecture/ontology/`. After a change to the
viewer or the page writers, rerun `python -I examples/data-store-ontology/make_sample.py`;
`tests/arch-ontology` fails while the committed sample is out of date.
