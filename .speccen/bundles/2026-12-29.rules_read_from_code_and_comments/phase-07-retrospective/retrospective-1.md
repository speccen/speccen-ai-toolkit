---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: APPROVED
description: Iteration 1 — 0 critical, 0 high, 2 medium, 4 low, 1 info; the recommendation is to stop
---

# Rules read from code and comments — Retrospective, iteration 1

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-29
**Reviewer:** the Architect (with AI co-review)
**Branch/Commit:** `speccen/factory/2026-12-29.rules_read_from_code_and_comments`, `7624e68` (base `26e7d55`)

## Summary

| Field | Value |
|---|---|
| Overall Assessment | APPROVED (proposed; the Architect decides) |
| Critical | 0 |
| High | 0 |
| Medium | 2 |
| Low | 4 |
| Info | 1 |

**Key findings:** A proof can stay "found" after the line that it proved changed or went away. The skill text does not say that short values and
values with only letters are not checked.

## Findings by Severity

### MEDIUM

#### F-1.1 — A proof stays "found" after its line changed or went away
| | |
|---|---|
| **File** | `skills/arch/proof.py`, `Reader.find`; `skills/arch/arch-ontology-rules-reading/SKILL.md`, "The proof" and "What it cannot see" |
| **Scope** | `in` |
| **Description** | Two cases have the same result: the build ends with exit code 0, without a mark and without a warning. (a) The text is a part of a longer text: `MaxSeats = 5` is also in `MaxSeats = 50`. (b) The text with an anchor goes away from its method, and the same text is in a later method. The proof then moves to the other method. |
| **Harm** | A reader sees "at most 5 seats", or "a locked document cannot be saved" with a link to another method, and thinks that the last build checked it. Also `--update` gives no mark. Plausible, not seen: it needs a change of the code after the reading. Case (b) is likely for a guard that many methods have, and an anchor is made for exactly such a text. |
| **Evidence** | (a) Proof `src/A.cs ~ MaxSeats = 5`; change the code to `MaxSeats = 50`; run again: exit 0, "0 to check again". The first rule of the committed example has the same form: `request.Quantity > 10` is still found at line 34 after a change to `> 100`. (b) `Save()` and `Close()` each have `if (locked)`. Proof `src/Lock.cs ~ void Save() >> if (locked)`. Remove the guard from `Save()` and run with `--update`: exit 0, and the line goes from 3 to 6, which is in `Close()`. |
| **Recommendation** | Add both cases to "What it cannot see". Add to "The proof": let the text end after the number, for example `MaxSeats = 5;`. A check in `proof.py` (a whole number or word at the ends of the text; a warning when the line is now in another place than in the last `rules.json`) changes the decision, so the Architect decides it with the pending ADR. |
| **Reference** | [DD-4](../decisions.md#dd-4), ADR `2026-12-29.how_a_proof_finds_its_line`; R-4. The behaviour agrees with R-1 and the brief. "Not covered" names a change around a proof, but not these two cases |

#### F-1.2 — The skill text does not say which values of `appsettings*.json` are not checked
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-rules-reading/SKILL.md`, rule 3 and "What it cannot see" |
| **Scope** | `in` for the text; `out` for the rule itself (`secret_fragments` in `inspect_components.py`, an active decision) |
| **Description** | The text says that the script knows the values of `appsettings*.json`, and that the agent is the only check "for each other file". But a value with less than 8 characters, or with only letters, is not checked. |
| **Harm** | An agent can trust exit code 0, and a short password stays in `rules.md`, `rules.json`, `view.html` and the search data. Plausible, not seen. It is not HIGH: rule 3 already forbids the agent to write the value, and the value is normally in the same repository. The harm is larger when the pages go to other readers, or when the settings file is not committed. |
| **Evidence** | `appsettings.json` with `"Password": "hunter2"` (also `correcthorse` and `S3cret!`), and the line `rule \| The mail password is hunter2 \| src/A.cs ~ class A`: exit 0, and the value is in the pages. |
| **Recommendation** | Add one sentence to rule 3 and to "What it cannot see": the script does not find a value with less than 8 characters or with only letters. |
| **Reference** | R-5 ("by the rule of the other layers"); `2026-12-13.configuration_values_never_recorded` |

### LOW

#### F-1.3 — Some correct proofs and pages are refused, and the advice does not help
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-rules-reading/scripts/build_rules.py`, `write_layer` |
| **Scope** | `in` |
| **Description** | A setting can be the name of a file or a path with more than one folder. Then no proof in that file is possible, because only the name of one folder or a namespace is an exception. The message says "write what it is, and not the value", but a path cannot be written in another way. A setting can also be a text of the page style; then the layer cannot be built, and no line is named. |
| **Harm** | The agent must leave out the rule, or cannot build the layer. The result is missing with a reason. Plausible, not seen; the case of the page style is rare. |
| **Evidence** | `"Template": "invoice-mail.html"` with a proof in `web/invoice-mail.html`: exit 4. `"TemplateFolder": "wwwroot/templates"` with a proof in that folder: exit 4. `"Font": "Arial, sans-serif"`: exit 4, "view.html would contain a configuration value". |
| **Recommendation** | Say in the skill text that such a rule needs a proof in another file. An exception for the path of an existing file is a decision for the Architect. |
| **Reference** | [DD-9](../decisions.md#dd-9); `2026-12-28.names_of_the_code_are_no_configuration_value` |

#### F-1.4 — The skill text does not tell the agent to write the line of the durable store
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-rules-reading/SKILL.md`, Step 5 |
| **Scope** | `in` |
| **Description** | `durable-store.md` now says that this skill upserts the "System ontology" line in `.speccen/index.md`. The script prints the line, but the skill text does not say what to do with it. The four other ontology skills have this step. |
| **Harm** | The line in the store does not count the new layer until reconcile or close-out. A reader still finds the layer through the index of the ontology. Certain in normal use, small effect. |
| **Evidence** | `durable-store.md:159`; `arch-ontology-components-domain/SKILL.md:152`; no such text in the new `SKILL.md`. |
| **Recommendation** | Add the same sentence as in the other skills. |
| **Reference** | `2026-12-13.store_line_counts_every_layer`; `durable-store.md`, Navigation |

#### F-1.5 — On Windows, another case of the codebase name gives a wrong message
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-rules-reading/scripts/build_rules.py`, `_keys_of_others` |
| **Scope** | `in` |
| **Description** | With the folder `shop` and the command `build_rules.py Shop`, the script finds the folder, but sees its own `rules.txt` as the file of another codebase. |
| **Harm** | Each key gives the error "is used before". An agent can then change correct keys. Rare: the name must have the wrong case. |
| **Evidence** | `rules.txt:4: the key R-1 is used before (shop/rules.txt:4); a key is never used again`, exit 1. |
| **Recommendation** | Refuse a name that is not exactly the name on disk, as `proof.py` does for a path. |
| **Reference** | R-2, "keys over all codebases" |

#### F-1.6 — The warning about a changed rule stands only with `--update`
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-rules-reading/SKILL.md`, Step 5 |
| **Scope** | `in` |
| **Description** | For exit code 1 the table says "correct all lines of the list". The text "Never change only the proof text" is only about the mark of `--update`. In a later run without `--update`, a proof that is gone also means that the code changed. |
| **Harm** | An agent can repair the proof text and keep a rule that is no longer true. Plausible, not seen; a careful agent reads the code to find the new text. |
| **Evidence** | The row for code 1 and the paragraph below the table. |
| **Recommendation** | Add to the row for code 1: for a proof that was found before, read the code again first. |
| **Reference** | Brief, "The proof": a mark goes away when somebody "reads the code again" |

### INFO

#### F-1.7 — The four files are written one after the other
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-rules-reading/scripts/build_rules.py`, end of `write_layer` |
| **Scope** | `in` |
| **Description** | Known before this review. `index.md` is built after the three pages are written. |
| **Harm** | After a crash, the pages are new and the index is old. No content is lost, and the next build repairs it. Rare: a layer file with invalid JSON does not cause a crash, because the index leaves it out. |
| **Evidence** | A `domain.json` with the content `{` in another codebase: exit 0, all files written. |
| **Recommendation** | None needed. Building the index text before the first write is not possible without a change, because the index reads `rules.json` from disk. |
| **Reference** | R-2, "change no file" (it is about errors in `rules.txt`, and it holds) |

## Compliance Assessment

- **Project conventions:** followed. Standard library only, LF, no time stamp, anchors from `ontology_links.py`, no client name.
- **Implementation Plan alignment:** aligned. R-1 to R-8 are met. Deviation 1 is recorded. `scripts/guardrails.lock` also changed; it is the generated
  lock of the changed skill texts, and is no finding.
- **ADR compliance:** the three pending ADRs describe what the code does. F-1.1 is information for `how_a_proof_finds_its_line`. The active decisions on the
  index, the store line, the anchors, the provenance, LF and configuration values are followed, with the two exceptions in FR-1 and FR-2.
- **Test adequacy:** the 8 planned tests are there, with their class and marker, and check behaviour that a user sees. Each was red first, with the
  "not implemented" of its seam or an assertion. The mutant of T-1 fits the test: the first hit for `<<` gives line 3, and the test expects 9.
- **Delegation:** DD-1 to DD-10 agree with the code and with their basis. DD-4 is marked as material and waits for the Architect. FR-1 and FR-2 quote the
  brief correctly, and say that the question did not name the older decision. No fence is crossed without a record. The gate-check rows that were
  checked again hold: K-12 to K-16 (Phase 05) and K-9 (Phase 04).

## Change Delta

| File | +/- | Type of change | Issue introduced? |
|---|---|---|---|
| `skills/arch/proof.py` | +115/-0 | new module | F-1.1 |
| `skills/arch/arch-ontology-rules-reading/scripts/build_rules.py` | +291/-0 | new script | F-1.3, F-1.5, F-1.7 |
| `skills/arch/arch-ontology-rules-reading/scripts/render_rules.py` | +168/-0 | new pages | none |
| `skills/arch/arch-ontology-rules-reading/SKILL.md` | +159/-0 | new skill | F-1.1, F-1.2, F-1.4, F-1.6 |
| `skills/arch/ontology_index.py`, `ontology_links.py` | +34/-5 | one more layer | none |
| `skills/arch/render_start_page.py`, `start-page/` | +60/-18 | layer, search, list | none |
| `render_domain_view.py`, `render_behaviour_view.py` | +2/-2 | one more link | none |
| `tests/arch-ontology/` | +659/-2 | tests | none |
| `skills/sdd/`, `README.md`, `ARCHITECTURE.md`, `rule-model.md`, `examples/`, CI | text and the built example | documents | none |

After the implementation commit `c614a44` there is only the bundle commit `7624e68`.

## Recommendations

- **Must Fix (blocking):** none
- **Should Fix (non-blocking):** none
- **Consider (optional):** four short additions to `SKILL.md` for F-1.1, F-1.2, F-1.4 and F-1.6; the question of F-1.1 in the review round

## Approval Status

| | |
|---|---|
| Status | APPROVED (proposed; the Architect decides) |
| Rationale | No in-scope HIGH or CRITICAL finding. Nothing is written at an error, and no message has a configuration value |
| Next steps | Phase 06. The Architect sees F-1.1 with the pending ADR |
