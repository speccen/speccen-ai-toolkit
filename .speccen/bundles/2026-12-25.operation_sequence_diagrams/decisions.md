---
type: Decisions
description: Delegated decisions and fence records — review, adopt or override
---

# Operation sequence diagrams — Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — When this step is done

|     | Info |
| --- | --- |
| **Phase** | Feature Analysis |
| **When** | 2026-12-25 19:17 UTC |
| **Question** | When is this step done? |
| **Interview question** | `01/1` |
| **Decision** | Decided under delegation (factory): the example ontology shows a diagram for each operation with each case of the brief; a scan of a codebase with configuration values writes its pages without a value; the comparison with the page made by hand is recorded; no existing rule id or call record changes; all suites pass, also with Linux line endings |
| **Basis** | brief, "What to deliver" 1 to 6 and "Limits" |
| **Alternatives** | stop at the example ontology, without the comparison |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-2"></a>
## DD-2 — Where the result of the comparison goes

|     | Info |
| --- | --- |
| **Phase** | Feature Analysis |
| **When** | 2026-12-25 19:17 UTC |
| **Question** | Where does the result of the comparison go? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (factory): the generated page stays in a local folder outside the repository. The bundle records the comparison in general words, without a name or a line of the real code |
| **Basis** | brief, "What to deliver" 5 and "Limits": the repository is public |
| **Alternatives** | no record; a record with invented names |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-3"></a>
## DD-3 — Where the facts of the diagram are

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Question** | Where are the facts of the diagram kept? |
| **Interview question** | `03/1` |
| **Decision** | Decided under delegation (factory): `behaviour.json` gets one new key, `flows`: for each method that an operation reaches, its steps in the order of the code, each with its conditions, its place and its rules. `steps`, `rules` and `sites` do not change |
| **Basis** | `2026-12-14.format_changes_stay_additive`; brief, "Limits": rule ids and call records do not change |
| **Alternatives** | add conditions and stops to `steps`: the pages and the explanations of every operation change, and a called method is stored again at each place |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | binding (B-1) |
| **ADR** | [2026-12-25.operation_flow_facts](./adrs/2026-12-25.operation_flow_facts.md) |
| **Status** | ADOPTED — as [ADR 2026-12-25.operation_flow_facts](./adrs/2026-12-25.operation_flow_facts.md); review round 2026-12-25, question R/1 (log.md 2026-12-25 21:22) |

<a id="dd-4"></a>
## DD-4 — Calls that have no call record

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Question** | Does the diagram show a call that the components layer does not record? |
| **Interview question** | `03/2` |
| **Decision** | Decided under delegation (factory): yes, as a step without a rule. Two forms are certain enough: a call through `Lazy<T>.Value` on a component, and a call that gives a component to a method of another class, when exactly one method in the source has that name, that number of arguments and that component type at that place. When more than one method fits, the step says so and shows no inner steps. A line under "Needs attention" says that the components layer has no record for these calls |
| **Basis** | brief, "What to deliver" 1 and 5; P02-1 and P02-2; `2026-12-24.conversion_never_guesses`; `2026-12-13.provenance_on_every_link` |
| **Alternatives** | leave the calls out (the diagram of the largest component of the real codebase is empty); correct `scan_csharp.py`, which `2026-12-19.domain_scanner_reuses_text_helpers` keeps unchanged |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | binding (B-1, B-5) |
| **ADR** | [2026-12-25.flow_shows_calls_without_a_record](./adrs/2026-12-25.flow_shows_calls_without_a_record.md) |
| **Status** | ADOPTED — as [ADR 2026-12-25.flow_shows_calls_without_a_record](./adrs/2026-12-25.flow_shows_calls_without_a_record.md); review round 2026-12-25, question R/1 (log.md 2026-12-25 21:22) |

<a id="dd-5"></a>
## DD-5 — A configuration value in an output

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Question** | What happens when a text of the source is the same as a configuration value? |
| **Interview question** | `03/3` |
| **Decision** | Decided under delegation (factory): the text is replaced by `configuration_value_left_out` in the facts of the layer, before a page is made. The layer lists how many places changed. The check of every output stays, and a hit still writes nothing (exit 4) |
| **Basis** | the scope that the Architect confirmed (log.md, "yes, start the factory run"): stop the refusal, and never write a value; `2026-12-13.configuration_values_never_recorded` |
| **Alternatives** | a list of allowed values (it writes a value); names of namespaces count as no value (it writes a value); keep the refusal |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | binding (B-1, B-6) |
| **ADR** | [2026-12-25.configuration_values_left_out](./adrs/2026-12-25.configuration_values_left_out.md) |
| **Status** | ADOPTED — as [ADR 2026-12-25.configuration_values_left_out](./adrs/2026-12-25.configuration_values_left_out.md); review round 2026-12-25, question R/1 (log.md 2026-12-25 21:22) |

<a id="dd-6"></a>
## DD-6 — How the diagram is drawn

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Question** | Is the diagram drawn by the page writer, or by a script in the page? |
| **Interview question** | `03/4` |
| **Decision** | Decided under delegation (factory): by the page writer in Python, as SVG in the page, without a script |
| **Basis** | `2026-12-19.domain_view_rendered_in_python` |
| **Alternatives** | a script, as in the page made by hand |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-7"></a>
## DD-7 — Operations with many steps

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Question** | What does the diagram show for an operation with many steps? |
| **Interview question** | `03/5` |
| **Decision** | Decided under delegation (factory): all steps. A called method is opened at its first place in the diagram; a later call of it says that its steps are above. The figure scrolls from left to right when it is wider than the page |
| **Basis** | brief, "What to deliver" 1: all calls in order; Phase 02, Performance |
| **Alternatives** | a limit on the depth: it hides stops; open a method at each place: the page can grow very fast |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-8"></a>
## DD-8 — Line endings of the pages

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Question** | Which line endings do the commands write? |
| **Interview question** | `03/6` |
| **Decision** | Decided under delegation (factory): always LF, on each computer, in the four commands of the ontology that write layers from code |
| **Basis** | Phase 02 P02-3; the correction of the last run |
| **Alternatives** | keep the endings of the computer: the hash of a layer differs between computers |
| **Materiality** | not material |
| **Reach** | binding (B-1) |
| **ADR** | [2026-12-25.layer_files_have_lf](./adrs/2026-12-25.layer_files_have_lf.md) |
| **Status** | ADOPTED — as [ADR 2026-12-25.layer_files_have_lf](./adrs/2026-12-25.layer_files_have_lf.md); review round 2026-12-25, question R/1 (log.md 2026-12-25 21:22) |

## Fence records

<a id="fr-1"></a>
## FR-1 — view links to the owning layer

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Decision** | [DD-3](#dd-3) and the request itself |
| **Fence** | `2026-12-20.view_links_to_the_owning_layer` — Link. The behaviour view and pages link to the components view (`#o=`, `#c=`, `#m=`) for the call chain, components and models, and draw no chain diagram of their own. One source per fact. |
| **Why it stands** | "Phase 01 interview 01/2. Basis: files/analysis-report.md ("Linking keeps one source and is my recommendation"); the request text given to `/speccen:start` (log.md 09:03). The Architect did not answer the report's question in their own words. Alternatives: (a) embed a small chain diagram in each operation card; (b) both. Reach: B-1 — sets that a layer's view links to the layer that owns a fact instead of drawing it again; later layer views follow it. Decided by the Architect in the review round (question [R/1 \| ADR 2026-12-20.view_links_to_the_owning_layer], log.md 20:01), accepting the delegate's proposal (DD-2)." |
| **Crosses** | yes — the behaviour view gets a diagram of its own that also shows the calls. It still links to the components view for the call chain, the components and the models |
| **Outcome** | `bypass` — scope: the sequence diagram of an operation in the behaviour view; the parent stays valid elsewhere |
| **Chosen by** | the Architect: "yes, start the factory run for the sequence diagram" (log.md 19:17), to this scope: "`view.html` of the behaviour layer shows a generated diagram for each operation". The question did not name this older decision. The pull request put it to the Architect as R/1, and the Architect confirmed the exception: "yes to both" (log.md) |

<a id="fr-2"></a>
## FR-2 — configuration values never recorded

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Decision** | [DD-5](#dd-5) |
| **Fence** | `2026-12-13.configuration_values_never_recorded` — The components layer records `appsettings*.json` key names, never values; a base address is recorded only as the host of a literal in code. Before writing, every output is checked for configuration values (at least 8 characters, not a plain word, and each `key=value` part of a connection string except `Database` / `Initial Catalog`); a hit writes nothing (exit 4). |
| **Why it stands** | "`.github/SECURITY.md` puts secrets in scope; the data-store skill already has a leak check (rule 2)." |
| **Crosses** | no — no value is written, and the check with exit 4 stays |
| **Outcome** | `complies` |
| **Chosen by** | `delegate: complies` |

<a id="fr-3"></a>
## FR-3 — domain view rendered in python

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Decision** | [DD-6](#dd-6) |
| **Fence** | `2026-12-19.domain_view_rendered_in_python` — Python renders one self-contained page: per entity an inline SVG state diagram and the rule tables; no JavaScript viewer folder. |
| **Why it stands** | "Phase 04 interview 04/2: agents read the pages; the view is for people; the components layer uses a JavaScript viewer folder. Reach: B-4 — a way of building a view that the ontology did not use before. Decided by the Architect in the review round (question [ADR 2026-12-19.domain_view_rendered_in_python], log.md 22:55), accepting the delegate's proposal (DD-17)." |
| **Crosses** | no — inline SVG from Python, no script |
| **Outcome** | `complies` |
| **Chosen by** | `delegate: complies` |

<a id="fr-4"></a>
## FR-4 — format changes stay additive

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Decision** | [DD-3](#dd-3) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — one new key |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-5"></a>
## FR-5 — domain scanner reuses text helpers

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Decision** | [DD-4](#dd-4) |
| **Fence** | `2026-12-19.domain_scanner_reuses_text_helpers` — Its own pass: a new `scan_domain.py` in the domain skill loads `scan_csharp.py` by path and calls its text helpers (`mask`, `match_brace`, `match_paren`, `_members`, `_properties`, `split_top`, `params`) to read statement facts. `scan_csharp.py` and `components.json` stay unchanged. |
| **Why it stands** | "Phase 03 interview 03/4 (O-7): `scan()` drops method body spans; the components skill must not change. Reach: B-1 — the reused helpers become an interface the components skill must keep. Decided by the Architect in the review round (question [ADR 2026-12-19.domain_scanner_reuses_text_helpers], log.md 22:55), accepting the delegate's proposal (DD-10)." |
| **Crosses** | no — `scan_csharp.py` does not change; the behaviour scan reads the two forms itself |
| **Outcome** | `complies` |
| **Chosen by** | `delegate: complies` |

<a id="fr-6"></a>
## FR-6 — conversion never guesses

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Decision** | [DD-4](#dd-4) |
| **Fence** | `2026-12-24.conversion_never_guesses` — A closed list of forms is converted. Any other form gives `dsl_gap` with the form in the sentence. Names stay as the code writes them. A condition that ends an operation is written as `require !(…) else …`, and only `!x`, `==` and `!=` are turned around, because the inverse of `>` is not certain for every type. |
| **Why it stands** | "`_clock.Now()` can be a call to a component. `Contains` can be a text or a list operation. Reach: B-1 — later scanners must follow it. Decided by the Architect in the review round (questions R/2 and R/5, log.md 2026-12-25 08:12), accepting the delegate's proposal (DD-9)." |
| **Crosses** | no — a call that fits more than one method is named and not opened |
| **Outcome** | `complies` |
| **Chosen by** | `delegate: complies` |

<a id="fr-7"></a>
## FR-7 — rules anchored on operations and call edges

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 19:25 UTC |
| **Decision** | [DD-4](#dd-4) |
| **Fence** | `2026-12-20.rules_anchored_on_operations_and_call_edges` — Yes. `governs` holds the operations (from `method_chains`) and the call edges; `enforced_at` holds the condition, guard or block with its `file:line`. |
| **Why it stands** | "Phase 01 interview 01/1: Options: anchor on call edges and operations; on the component method only; on operations only. The Architect: "biz rules, as I see these, should drive the behaviour of component integration" (domain bundle log 21:42). Reach: B-1 — the business capability layer and every reader find integration rules through these anchors. Decided by the Architect in the review round (question [R/1 \| ADR 2026-12-20.rules_anchored_on_operations_and_call_edges], log.md 08:53), accepting the delegate's proposal (DD-1)." |
| **Crosses** | no — a call without a record gets no rule |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="dd-9"></a>
## DD-9 — A call that has no certain target stays in the diagram

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-25 20:16 UTC |
| **Question** | What does the diagram show when the scan cannot tell which class runs, or when another method runs the call? [F-1.3](./phase-07-retrospective/retrospective-1.md#f-1-3) |
| **Interview question** | — (finding F-1.3) |
| **Decision** | Decided under delegation (factory): an arrow with the reason in words, and nothing opened below it. This holds for an interface with more than one class, a method that is given as an argument, and code in a lambda or a local function. New scenarios in R-1 and R-5; T-10, T-12 |
| **Basis** | brief, "What to deliver" 1 to 4; FR-6: a call that fits more than one method is named and not opened |
| **Alternatives** | leave the call out, which made the page say that there is no call |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-10"></a>
## DD-10 — A stop comes after the calls in its own statement

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-25 20:16 UTC |
| **Question** | Where is a stop when its `return` or `throw` contains a call? [F-1.2](./phase-07-retrospective/retrospective-1.md#f-1-2) |
| **Interview question** | — (finding F-1.2) |
| **Decision** | Decided under delegation (factory): after that call: the place of a stop is the end of its statement. New scenario in R-3; T-9 |
| **Basis** | R-1: the calls are in the order of the code |
| **Alternatives** | keep the start of the statement as the place, which shows the call after the end of the method |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-11"></a>
## DD-11 — One function knows the forms of a configuration value

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-25 20:16 UTC |
| **Question** | In which forms can a value be in the code? [F-1.1](./phase-07-retrospective/retrospective-1.md#f-1-1) |
| **Interview question** | — (finding F-1.1) |
| **Decision** | Decided under delegation (factory): also a quote as `""` and a brace as `{{`. The replacement and the check of each output use the same list. New scenario in R-7; T-13 |
| **Basis** | DD-5; FR-2 |
| **Alternatives** | a list for each command, which let the three commands differ |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-12"></a>
## DD-12 — Findings that stay as limits

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-25 20:16 UTC |
| **Question** | What happens with the MEDIUM and LOW findings? |
| **Interview question** | — (findings F-1.4 to F-1.11) |
| **Decision** | Decided under delegation (factory): the MEDIUM ones and F-1.9 and F-1.11 are repaired, because they are in the same functions. F-1.10, and F-1.8 for a lambda over items, are written in the skill as limits |
| **Basis** | governing skill → Factory: MEDIUM and below start no repair, and go into the pull request |
| **Alternatives** | repair all; F-1.10 needs a code for each value, which would show that two values differ |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-13"></a>
## DD-13 — The class that runs selects the method

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 2) |
| **When** | 2026-12-25 20:36 UTC |
| **Question** | Which method opens when a class overrides a method of its base class? [F-2.1](./phase-07-retrospective/retrospective-2.md#f-2-1) |
| **Interview question** | — (finding F-2.1) |
| **Decision** | Decided under delegation (factory): the override in the class that runs. A flow of an inherited method carries that class in its id: `ManagerBase.Run@OrderManager`. An overload that does not take the number of arguments never opens. New scenario in R-1; T-14 |
| **Basis** | R-1; FR-6: no guess; the source shows the class and the word `override` |
| **Alternatives** | open nothing when a class overrides the method, which hides steps that the source does show |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-14"></a>
## DD-14 — F-2.2 counts as an open part of F-1.3, not as a finding that comes back

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 2) |
| **When** | 2026-12-25 20:36 UTC |
| **Question** | Does the repair loop end here? [F-2.2](./phase-07-retrospective/retrospective-2.md#f-2-2) |
| **Interview question** | — (finding F-2.2) |
| **Decision** | Decided under delegation (factory): no. The second review says that F-1.3 was repaired in part. F-2.2 is about forms of a call (`=>`, `?`, `??`) that repair 1 did not handle, in a function that did not exist at the first review. Budget is left: this is repair 2 of 2 |
| **Basis** | factory.md → Retrospective repair, step 3: the loop ends when a finding that was fixed before comes back |
| **Alternatives** | end the run unfinished, with a known fault that has a small repair |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-15"></a>
## DD-15 — The fields of a base class count as fields of the class

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-25 20:53 UTC |
| **Question** | Does the diagram show a call on a field, a property or a dependency that a class inherits? [F-3.1](./phase-07-retrospective/retrospective-3.md#f-3-1) |
| **Interview question** | — (finding F-3.1) |
| **Decision** | Decided under delegation (factory): yes, as a step without a rule: the components layer has no record of it. The nearest class wins when two have the same name. New scenario in R-5; T-16 |
| **Basis** | R-1; DD-4 |
| **Alternatives** | change the components scanner, which changes the calls and rules of each layer |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-16"></a>
## DD-16 — A local function needs a body, and a type before its name

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-25 20:53 UTC |
| **Question** | When is a name with brackets a declaration and not a call? [F-3.2](./phase-07-retrospective/retrospective-3.md#f-3-2) |
| **Interview question** | — (finding F-3.2) |
| **Decision** | Decided under delegation (factory): only when `{`, `=>` or `where T :` follows the parameters and a type is before the name. A table of 43 ordinary forms of code is a test now. New scenario in R-1; T-16 |
| **Basis** | R-1; a missing call misleads (DD-9) |
| **Alternatives** | a longer list of words that are no type |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-17"></a>
## DD-17 — An abstract class opens the only class below it

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-25 20:53 UTC |
| **Question** | What opens when the dependency is an abstract class, or when a class below the called class overrides the method? [F-3.3](./phase-07-retrospective/retrospective-3.md#f-3-3) |
| **Interview question** | — (finding F-3.3) |
| **Decision** | Decided under delegation (factory): with one class below an abstract class: that class. In other cases, when a class below overrides the method: nothing opens, and the step names the classes. New scenario in R-5; T-17 |
| **Basis** | DD-9; DD-13; FR-6 |
| **Alternatives** | open the base version with a remark |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |

<a id="dd-18"></a>
## DD-18 — Small findings are repaired after the approval

|     | Info |
| --- | --- |
| **Phase** | Retrospective |
| **When** | 2026-12-25 21:11 UTC |
| **Question** | What happens with the findings of iterations 4 and 5, when both approve the change? |
| **Interview question** | — (findings F-4.1 to F-4.5, F-5.1 to F-5.5) |
| **Decision** | Decided under delegation (factory): F-4.1, F-4.2, F-4.4, F-5.1, F-5.2, F-5.3 and the common part of F-5.4 are repaired in the same function, each with a row in the table of T-16. The other rare forms are in the skill as limits. No review follows the last repair: 56 forms in T-16, the full suite and the real codebase check it |
| **Basis** | the Architect: "run until it works, no limit on rounds"; governing skill → Factory: MEDIUM and below start no repair on their own |
| **Alternatives** | leave them as known limits |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 21:22) |
