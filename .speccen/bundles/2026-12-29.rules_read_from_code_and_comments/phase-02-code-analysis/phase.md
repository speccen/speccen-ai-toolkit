---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: The shared modules take a new layer with small additions; the search data and the configuration check need one extension each
---

<a id="phase-top"></a>
# Rules read from code and comments — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="code-analysis"></a>
## Code Analysis

### Architecture Overview

| Part | Role for this change |
|---|---|
| `skills/arch/ontology_index.py` | `index.md` of the ontology: one section for each layer, and the store line |
| `skills/arch/ontology_links.py` | the anchor keys, and the views that exist beside a layer |
| `skills/arch/render_start_page.py` | the start page: `LAYERS`, the search data, "Needs attention" |
| `skills/arch/config_values.py` with `secret_fragments` in `inspect_components.py` | the check that an output has no configuration value |
| `arch-ontology-components-domain/scripts/render_domain_view.py` | a static view in Python; its style and small helpers are used by the behaviour view |
| `examples/components-behaviour-ontology/make_sample.py` | the sample with all layers, compared byte by byte by the tests |

### Behavioural Analysis

How a layer is written today. The new layer has the same end, and a text file of an agent in the place of the scan.

```
  source ──► scan ──► model ──► pages in memory
                                     │
                                     ▼
                       ┌──────────────────────────┐ yes
                       │ an output has a          ├────► exit 4,
                       │ configuration value?     │      nothing written
                       └────────────┬─────────────┘
                                 no ▼
                       write the files with LF
                                    │
                                    ▼
                       build_index: every layer that exists
```

- **The configuration check (H-1, confirmed in part).** `config_values.found` needs only the values. Today the values come from
  `scan_csharp.scan`, which reads all C# files. Its helpers `files` (finds the settings files) and `_config` (gives the values of parsed JSON)
  work without the scan; the few lines that read and parse a file are inside `scan`. The names of the code (folders and namespaces) that are
  no value also come from the scan.
- **A new layer in the shared modules (H-2, confirmed in part).** The index has one function for each layer and a text about each layer. The
  start page has one entry for each layer. But a search item of the start page has one text that is both the name and the anchor. A rule of
  the new layer has a sentence as its name and another anchor.
- **The style of a view (H-3, confirmed).** The behaviour view loads `STYLE`, `_e`, `_text` and `_tag` from the domain view.
- **The sample (H-4, confirmed in part).** One comment promises something else than the code does: `Access/MailAccess.cs:11` says that the base
  address comes from `Mail:BaseUrl`, and no code reads that key. There is no example of a wrong comment or of unused code.

### Data Model

| Record | Keys that this change uses |
|---|---|
| `domain.json`, `behaviour.json` | `rules[].id`: the target of `rule: <id>` |
| `components.json` | `codebase`, `data_store` |
| a layer entry of the start page | `name`, `folder`, `file`, `format`, `unit`, `depth`, `question`, `counts`, `attention`, `items` |

A trial of the Architect gave about 230 rules and 116 differences for one codebase.

### Coding Patterns & Style

- One script for each step, loaded by path; standard library only; pages are made in memory and written after all checks.
- Exit codes of the layers: 0 written, 2 usage or input error, 4 a configuration value. The start page uses 1 for a stop with a message.
- A link is written only when its target exists.
- **Tests:** `unittest` in `tests/arch-ontology/`, run by `python -I -m unittest discover -s tests/arch-ontology`. A test works in a
  temporary folder. The marker `<bundle id>/T-<n>` is a comment above the test. Node runs the pure JavaScript.

<a id="conventions"></a>
## Project Conventions Confirmation

#### `.github/SECURITY.md`
**Read:** ✓ — how to report a vulnerability. No rule for code. Other categories: N/A.

There is no `.claude/` file and no `CLAUDE.md` in the repository. The binding conventions are the active decisions in
`.speccen/decisions/`. Those that this change touches: `rule_id_and_record_format`, `provenance_on_every_link`,
`anchor_keys_for_ontology_elements`, `shared_ontology_links_module`, `layer_aware_ontology_index`, `views_link_by_relative_path_and_hash`,
`configuration_values_left_out`, `names_of_the_code_are_no_configuration_value`, `format_changes_stay_additive`.

### Performance Characteristics

A proof reads one file. With about 350 rules and differences and up to two proofs each, each file is read one time when its lines are kept in
memory: O(files + proofs × lines). The names of the code need a walk over the repository; they are needed only when a value is found.

### Relationship to Similar Components

`proposals.json` of the domain and behaviour layers also has sentences of an agent, one for each rule that the scan found. The new layer has
rules that no scan found, and a proof in the place of the scan.

### Known Issues & Code Commentary

- **P02-1.** The check for configuration values knows only `appsettings*.json`. A value in `web.config`, `.env` or a script file is not known
  to it. The other layers have the same limit.
- **P02-2.** `scan_csharp.files` walks the complete tree, also `node_modules`, and then leaves the results out. From the root of a repository
  with a frontend this is slow.
- No `TODO`, `FIXME` or `HACK` in `skills/arch`.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| O-1 | [O-1 \| What is the anchor of a rule that has no key?] | 03 |
| O-2 | [O-2 \| Does the anchor text of a proof count when only the anchor is gone, or occurs more than once?] | 03 |
| O-4 | [O-4 \| How does the start page show a list of differences and stay small?] | 03 |
| O-5 | [O-5 \| The brief asks for an own format; a standing decision says that each rule is one record in `speccen.ontology.rules/1`] | 03 |
| O-6 | [O-6 \| Where does the sample of the new layer live, and where does its difference come from (H-4)?] | 03 |
| O-7 | [O-7 \| Do the views of the other layers link back to the new view?] | 03 |

O-3 is answered: `appsettings*.json` in the complete repository, as in the other layers; P02-1 is a known limit.

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

The toolkit is ready for a layer that an agent writes: the check, the index, the links and the style exist. Two shared parts need an extension:
the search data of the start page, and the source of the configuration values. The dominant finding is O-5: the format that the Architect
chose crosses a standing decision, so Phase 03 needs a recorded exception.
