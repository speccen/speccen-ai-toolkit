---
type: Decisions
description: Delegated decisions and fence records — review, adopt or override
---

# Rules read from code and comments — Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — When this step is done

|     | Info |
| --- | --- |
| **Phase** | Feature Analysis |
| **When** | 2026-12-29 10:07 UTC |
| **Question** | When is this step done? |
| **Interview question** | `01/1` |
| **Decision** | Decided under delegation (factory): each acceptance criterion of the received specification holds, as changed by decisions 1 to 11 of the brief; the example shows the new layer on its own pages, in the index and on the start page; no output of another layer changes except its links and the index; all suites of `tests/arch-ontology` pass |
| **Basis** | brief, "What to deliver", "Decisions already taken", "Limits" |
| **Alternatives** | done when only the script and its tests exist |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-29, question R/5 (log.md 2026-12-29 13:20) |

<a id="dd-2"></a>
## DD-2 — The skill is checked on the invented sample only

|     | Info |
| --- | --- |
| **Phase** | Feature Analysis |
| **When** | 2026-12-29 10:07 UTC |
| **Question** | On which code is the skill checked in this run? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (factory): only on the invented sample codebase and on small test inputs. The Architect tests it on a real codebase afterwards |
| **Basis** | brief, "Not in this step": any reading of a real codebase |
| **Alternatives** | a local run on a real codebase, not recorded |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-29, question R/5 (log.md 2026-12-29 13:20) |

<a id="dd-3"></a>
## DD-3 — The anchors of rules and differences

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-29 10:10 UTC |
| **Question** | What is the anchor of a rule that has no key, and of a difference? |
| **Interview question** | `03/1` (O-1) |
| **Decision** | Decided under delegation (factory): a rule has the id `read:<8 hex>`, the start of the SHA-1 of its subject and its text, and the anchor `r=<id>`. A difference has the anchor `d=<key>`, a new anchor key. The same rule two times in one subject stops the build |
| **Basis** | `2026-12-20.anchor_keys_for_ontology_elements`; `2026-12-19.rule_id_and_record_format` (a hash where a rule has no name); brief, decision 1 |
| **Alternatives** | a number in the order of the file: each new rule changes the anchors after it; a key that the agent writes: one more thing to keep unique |
| **Materiality** | not material |
| **Reach** | `binding (B-1)` — a later layer and a page of the team link to these anchors |
| **ADR** | [2026-12-29.anchors_of_read_rules](./adrs/2026-12-29.anchors_of_read_rules.md) |
| **Status** | ADOPTED — review round 2026-12-29, question R/4 (log.md 2026-12-29 13:20) |

<a id="dd-4"></a>
## DD-4 — How a proof finds its line

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-29 10:10 UTC |
| **Question** | What counts when an anchor is gone or occurs more than once, and which hit does `<<` take? |
| **Interview question** | `03/2` (O-2) |
| **Decision** | Decided under delegation (factory): (1) an anchor that is gone makes the proof gone. (2) `>>` takes the first hit from the line of the anchor down; `<<` takes the first hit from the line of the anchor up, so the nearest one. (3) an anchor, or a text without an anchor, that is on more than one line gives a warning, and its first line counts. (4) white space counts as one space. (5) the case of a path must be exact, also on Windows. (6) a file is read as UTF-8, with or without a byte order mark, as UTF-16 with a mark, or else as Windows-1252 |
| **Basis** | the specification, "The proof" and the acceptance criteria; brief, decisions 4, 6 and 7; the same input gives the same files on each computer |
| **Alternatives** | `<<` takes the hit that is highest in the file: it is then often in another method |
| **Materiality** | MATERIAL — confirmed in the review round |
| **Reach** | `binding (B-1)` — three later skills use `proof.py` |
| **ADR** | [2026-12-29.how_a_proof_finds_its_line](./adrs/2026-12-29.how_a_proof_finds_its_line.md) |
| **Status** | ADOPTED — review round 2026-12-29, question R/3 (log.md 2026-12-29 13:20) |

<a id="dd-5"></a>
## DD-5 — The new layer on the start page

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-29 10:10 UTC |
| **Question** | How does the start page find a rule by its text, and show a list of differences? |
| **Interview question** | `03/3` (O-4) |
| **Decision** | Decided under delegation (factory): a search item can have a fifth value, the anchor, when it is not the name. "Needs attention" gets a table with one row for each difference: key, title, conclusion, codebase, issue. A list above it filters on conclusion; without a script all rows show. A `closed` key is not in the list |
| **Basis** | brief, decisions 1, 2 and 11; the specification 00, part A, point 5, as given by the Architect |
| **Alternatives** | a list of differences only in the view of the layer |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-29, question R/5 (log.md 2026-12-29 13:20) |

<a id="dd-6"></a>
## DD-6 — The format of the layer

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-29 10:10 UTC |
| **Question** | Which format do the read rules have? |
| **Interview question** | `03/4` (O-5) |
| **Decision** | Decided under delegation (factory): `speccen.ontology.rules-reading/1`: rules, differences, closed keys, and the proofs with their line. Each rule and difference has `provenance: inferred`, because an agent wrote it. A rule can name a rule of another layer in `rule_id` |
| **Basis** | brief, decision 5: "A format of its own"; `2026-12-13.provenance_on_every_link` |
| **Alternatives** | `speccen.ontology.rules/1` with a kind for each rule: many rules span more than one kind |
| **Materiality** | not material |
| **Reach** | `binding (B-1, B-6)` — B-1: readers use this format; B-6: an exception to `2026-12-19.rule_id_and_record_format` |
| **ADR** | [2026-12-29.format_of_read_rules](./adrs/2026-12-29.format_of_read_rules.md) |
| **Status** | ADOPTED — review round 2026-12-29, question R/1 (log.md 2026-12-29 13:20) |

<a id="dd-7"></a>
## DD-7 — The sample of the layer

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-29 10:10 UTC |
| **Question** | Where does the sample live, and where does its difference come from? |
| **Interview question** | `03/5` (O-6) |
| **Decision** | Decided under delegation (factory): in the sample with all layers, `examples/components-behaviour-ontology/`: its `rules.txt` is next to its `proposals.json`. One comment of the source already promises something else than the code does. The other examples come from comments at the end of existing lines, so that no line number changes. The sample shows each conclusion, an anchor, a closed key, an issue key and a rule of another layer |
| **Basis** | brief, "What to deliver" 4; H-4 is confirmed in part |
| **Alternatives** | a sample folder of its own: a second copy of all layers |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-29, question R/5 (log.md 2026-12-29 13:20) |

<a id="dd-8"></a>
## DD-8 — Links from the other layers

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-29 10:10 UTC |
| **Question** | Do the views of the other layers link back to the new view? |
| **Interview question** | `03/6` (O-7) |
| **Decision** | Decided under delegation (factory), corrected in Phase 04: yes. `view_targets` knows the layer `rules`, and the domain and behaviour views name it under "Other layers" when its view exists, as they do for each other. No rule of another layer gets a link to a read rule. Without a rules layer, no output changes |
| **Basis** | brief, "What to deliver" 3: "in the view links of `ontology_links.py`"; "Limits": the outputs stay the same "except for the index and the links between the layers" |
| **Alternatives** | no link back, the first answer in Phase 03: it goes against the brief |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-29, question R/5 (log.md 2026-12-29 13:20) |

<a id="dd-9"></a>
## DD-9 — A configuration value in the text of an agent

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-29 10:10 UTC |
| **Question** | What happens when `rules.txt` has a configuration value? |
| **Interview question** | `03/7` (P02-1, P02-2) |
| **Decision** | Decided under delegation (factory): nothing is written, exit code 4, and the message names the lines of `rules.txt`. The values come from `appsettings*.json` in the complete repository, without the folders `bin`, `obj`, `.git` and `node_modules`. The names of folders and declared namespaces are no value; they are read only when a value is found |
| **Basis** | brief, decision 8; `2026-12-28.names_of_the_code_are_no_configuration_value` |
| **Alternatives** | replace the value with the fixed word: the text of the page then differs from `rules.txt`, and the proof text would be wrong |
| **Materiality** | not material |
| **Reach** | `binding (B-6)` — in part an exception to `2026-12-25.configuration_values_left_out` ([FR-2](#fr-2)). The record said `local` until the close-out |
| **ADR** | [2026-12-29.configuration_value_of_an_agent_is_refused](./adrs/2026-12-29.configuration_value_of_an_agent_is_refused.md) |
| **Status** | ADOPTED — review round 2026-12-29, question R/2 (log.md 2026-12-29 13:20) |

<a id="fr-1"></a>
## FR-1 — one record format for each rule

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-29 10:10 UTC |
| **Decision** | [DD-6](#dd-6) |
| **Fence** | `2026-12-19.rule_id_and_record_format` — Id `<kind>:<subject>[@<where>][#<8-hex sha1 of the normalised condition>]`, the hash only where a rule has no name; record keys `id`, `family`, `kind`, `statement`, `governs`, `enforced_at`, `provenance`; DD-2's lifecycle/transition written as two record kinds. |
| **Why it stands** | "Phase 04 interview 04/1: certifications, readers and the later behaviour skill refer to rules by id; a re-run must not renumber them. Reach: B-1 — the behaviour skill, certifications and every reader use these ids and this record. Decided by the Architect in the review round (question [ADR 2026-12-19.rule_id_and_record_format], log.md 22:55), accepting the delegate's proposal (DD-16)." |
| **Crosses** | yes — the read rules have another record |
| **Outcome** | `bypass` |
| **Chosen by** | the Architect, in the brief that they confirmed with "ok, go" (log.md): "A format of its own, `speccen.ontology.rules-reading/1`, and not `speccen.ontology.rules/1`." The question named the other format, but not this older decision. The pull request named it, and the Architect confirmed the exception in review round question R/1 ("accept", log.md 2026-12-29 13:20) |

<a id="fr-2"></a>
## FR-2 — configuration values left out

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-29 10:10 UTC |
| **Decision** | [DD-9](#dd-9) |
| **Fence** | `2026-12-25.configuration_values_left_out` — The text is replaced by `configuration_value_left_out` in the facts of the layer, before a page is made. The layer lists how many places changed. The check of every output stays, and a hit still writes nothing (exit 4). |
| **Why it stands** | "Basis: the scope that the Architect confirmed (log.md, "yes, start the factory run"): stop the refusal, and never write a value; `2026-12-13.configuration_values_never_recorded`. Reach: B-1 — each layer must do this. B-6 — it extends `2026-12-13.configuration_values_never_recorded`. Decided by the Architect in the review round (question R/1, log.md 2026-12-25 21:22), accepting the delegate's proposal (DD-5)." |
| **Crosses** | yes, in part — the check with exit 4 stays, but a value in the text of an agent is refused and not replaced. No value is written |
| **Outcome** | `bypass` |
| **Chosen by** | the Architect, in the brief that they confirmed with "ok, go" (log.md): "when an output would have a configuration value, nothing is written and the exit code is 4". The question did not name this older decision. The pull request named it, and the Architect confirmed the exception in review round question R/2 ("accept", log.md 2026-12-29 13:20) |

<a id="fr-3"></a>
## FR-3 — anchor keys

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-29 10:10 UTC |
| **Decision** | [DD-3](#dd-3) |
| **Fence** | `2026-12-20.anchor_keys_for_ontology_elements` — The anchor is `<key>=<element id>`: `o=` operation, `c=` component, `m=` model, `t=` table (as today), `e=` entity and `r=` rule (new). The `id` holds the exact element id; an `href` percent-encodes the part after `=`. The behaviour view's operation cards move from `op-<Op>` to `o=<Op>`; Markdown pages put the same anchor in an `<a id>` before each element. |
| **Why it stands** | "Phase 03 interview 03/2 (O-3). Basis: the deep-link keys the JavaScript viewers already use (`c=`, `o=`, `m=`, `t=`; Phase 02 K-2, K-3); HTML5 allows any non-space character in an `id`, and a browser matches the percent-decoded fragment. Alternatives: (a) a slug that replaces unsafe characters (two forms, collisions); (b) a numeric anchor per element (unstable across runs). Reach: B-1 — every view, page and later layer links to elements by these anchors. Decided by the Architect in the review round (question [R/4 \| ADR 2026-12-20.anchor_keys_for_ontology_elements], log.md 20:01), accepting the delegate's proposal (DD-7)." |
| **Crosses** | no — `r=` keeps its meaning, and `d=` is a new key in the same form |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-4"></a>
## FR-4 — provenance on every link

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-29 10:10 UTC |
| **Decision** | [DD-6](#dd-6) |
| **Fence** | `2026-12-13.provenance_on_every_link` — In the components layer every component role, model role, call, data link, API link, model → entity link and property → column link has its `file:line` and a provenance: `declared` (read from the code), `inferred` (by a rule or convention, with its reason) or `certified` (in `certified.json`). Later layers keep the same model. |
| **Why it stands** | "The Architect chose "inferred and certified" for the business layer, which must tell facts from guesses; the data-store layer is facts only." |
| **Crosses** | no — each rule and difference is `inferred` and has the file and line of its proof |
| **Outcome** | `complies` |
| **Chosen by** | `delegate: complies` |

<a id="fr-5"></a>
## FR-5 — one module for the index, one for the links

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-29 10:10 UTC |
| **Decision** | [DD-5](#dd-5), [DD-8](#dd-8) |
| **Fence** | `2026-12-13.layer_aware_ontology_index` — `skills/arch/ontology_index.py` builds `.speccen/architecture/ontology/index.md` from `data-stores/*/schema.json` and `components/*/components.json`, one section per layer; every `arch-ontology-*` skill loads it by path after it writes, so no write erases another layer. Its intro states the provenance model. |
| **Why it stands** | "The old `build_index` lived in the data-store skill and rebuilt the index with data stores only; a second layer would have been erased by the next data-store run." |
| **Crosses** | no — the layer is a section of the same module, and uses `ontology_links.py` |
| **Outcome** | `complies` |
| **Chosen by** | `delegate: complies` |

<a id="dd-10"></a>
## DD-10 — Three details of the input that the specification leaves open

|     | Info |
| --- | --- |
| **Phase** | 05 — Implementation |
| **When** | 2026-12-29 10:34 UTC |
| **Question** | What happens with a rule id that no layer has, with a rule above the first subject, and with a proof path that has `\`? |
| **Interview question** | none — found while the tests were written |
| **Decision** | Decided under delegation (factory): an unknown rule id stays in `rules.json` and gives a warning and no link; a rule or difference above the first subject is an error; a path with `\`, or one that starts with `/` or a drive, has a wrong form. |
| **Basis** | R-6: a warning and no link, and the build works; R-3: the pages are by subject; R-1: the path starts at the root of the repository |
| **Alternatives** | make the id null (the agent then loses what it wrote); an invented subject "Other"; accept `\` (the link then works on Windows only) |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-29, question R/5 (log.md 2026-12-29 13:20) |
