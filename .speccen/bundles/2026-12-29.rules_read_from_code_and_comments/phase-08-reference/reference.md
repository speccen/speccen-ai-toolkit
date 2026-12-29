---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: "Technical reference of the rules layer of the system ontology: rules an agent reads from code and comments, with checked proofs"
---

# Rules read from code and comments — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

This is the reduced view. [reference.html](./reference.html) is the full, authoritative reference.

An agent writes the business rules in plain English. A script checks each proof and makes the pages.

30 test methods, all pass · 8 planned tests, T-1 to T-8 · 4 ADRs decided · 10 delegated decisions, adopted · 4b2e711 commit

## Purpose and context

The domain and behaviour layers find rules that the structure of the code shows. They do not read comments. This change adds a layer for rules that an agent reads.

The agent writes each business rule in plain English. The agent also writes each place where a comment or a name says something else than the code does. Each entry has a proof: a file and a text in it. A script checks each proof at each build. A person decides what is a bug.

The script checks that the text is there. The script does not check that the rule is true. Each rule and difference has `provenance: inferred`.

**Diagram.** Context. The agent writes one file. The script checks it against the repository and writes the layer. The index and the start page show the layer. [See the diagram](./reference.html#fig-context).

## Parts and files

**Diagram.** Parts and files. `proof.py` knows nothing about rules. The build script finds the proofs and gives the pages to `render_rules.py`. [See the diagram](./reference.html#fig-parts).

| File | Change |
|---|---|
| `skills/arch/proof.py` | New. File and text give a line. Standard library only. |
| `skills/arch/arch-ontology-rules-reading/SKILL.md` | New. The method of the agent, with a second check before the conclusion `code`. No issue without a clear go. |
| `.../scripts/build_rules.py, render_rules.py` | New. The checks and the pages. |
| `skills/arch/ontology_index.py, ontology_links.py` | One more layer, `rules`. A new anchor key `d=`. |
| `skills/arch/render_start_page.py, start-page/` | The layer, a search item with its own id, the list of differences. |
| `render_domain_view.py, render_behaviour_view.py` | The link *Rules* under *Other layers*. |
| `skills/arch/rule-model.md, skills/sdd/.../*.md` | Text: the new layer has its own format, and how a phase reads it. |
| `examples/components-behaviour-ontology/` | `rules.txt`, the built layer, five layers in `make_sample.py`. One wrong comment, on purpose, in `BookingAccess.cs`. |

### Interfaces

The toolkit has no service contract: it is a set of scripts. The person runs `/speccen:arch-ontology-rules-reading`. These are the component interfaces.

| Interface | What it gives |
|---|---|
| `proof.Reader(root).find(proof)` | `{path, line, gone, warning}`. Raises `proof.Wrong` for a wrong form. |
| `build_rules.write_layer(onto, name, root, update=False, settings=None)` | Writes the layer. Returns `(model, warnings, written paths)`. Raises `build_rules.Fail` with `problems` and `code`. `settings` is the folder with the settings files; the default is `root`. |
| `render_rules.markdown(model, links, folder), view(model, links, targets)` | The text of `rules.md` and of `view.html`. |

## One run of build_rules.py

Command

```text
python3 <skill-folder>/scripts/build_rules.py <codebase> --root <repo-root> [--update]
```

The script reads `.speccen/architecture/ontology/rules/<codebase>/rules.txt`. It writes the other files next to it. It never writes `rules.txt`, and never runs or changes the source.

**Diagram.** One run. All checks come before the first write. An exit from a check writes nothing. [See the diagram](./reference.html#fig-run).

| Exit code | Meaning | What to do |
|---|---|---|
| 0 | Written. | Read each warning. |
| 1 | Errors in `rules.txt`, or a proof that is gone. Nothing is written. | Correct all lines of the list. Run again. |
| 2 | Usage error, no `rules.txt`, a file that is not UTF-8, or invalid JSON of another layer. Nothing is written. | Correct the name, the folder or the file. |
| 3 | Written with `--update`, with at least one mark *check again*. | Read the code of these entries again. |
| 4 | A configuration value would be written. Nothing is written. | Write what the value is, not the value. |

### --update

Without `--update`, a proof that is gone is an error. With `--update`, the rule or difference stays with the mark *check again*. It has no line and no link. All other lines are up to date.

`--update` does not hide other errors. A wrong proof form or a key that is used two times still gives exit code 1. The mark goes away when a person or an agent reads the code again and corrects the line.

## The file rules.txt

The file is UTF-8, with or without a byte order mark. It has one record on each line. The separator is ` | `, so a text cannot have it. The script reduces each run of white space to one space. Empty lines have no meaning. Each other unknown line is an error.

Forms

```text
## <subject>
rule | <what the code does> | <proof>
rule | <what the code does> | <proof> | rule: <id of a domain or behaviour rule>
diff | <key> | <title> | <conclusion> | <the comment or name says> | <the code does> | <effect> | <proof of the comment> | <proof of the code>
diff | …the same parts… | issue: <key in the issue tracker>
closed | <key> | <reason>
```

From the sample, `examples/components-behaviour-ontology/rules.txt` (5 of its lines and one subject head)

```text
## Booking of seats
rule | A booking has at most 10 seats. | examples/components-ontology/src/Managers/BookingManager.cs ~ request.Quantity > 10) | rule: reject:BookingManager.Book#7f171a30
rule | Each seat costs 25. The type of the ticket does not change the price. | examples/components-ontology/src/Engines/PricingEngine.cs ~ quantity * 25m
rule | Only a booking with a price above zero gets an invoice. | examples/components-ontology/src/Managers/BookingManager.cs ~ _billing.Invoice(booking.Id) << price > 0 | rule: gate:BookingManager.Book->BillingManager.Invoice#2425a422
diff | HE-4 | Nobody can join the waitlist | unused | The booking operations are book, cancel and join the waitlist | No controller and no other class calls JoinWaitlist | A user cannot join a waitlist. Not checked: an application in another repository. | examples/components-ontology/src/Managers/BookingManager.cs ~ Owns the booking operations | examples/components-ontology/src/Managers/BookingManager.cs ~ public Task JoinWaitlist
closed | HE-2 | The comment about the opening time of the door was corrected.
```

- A rule or a difference must be below a subject. A subject can occur two times; the page shows it one time.
- The conclusion is `code` (the code is probably wrong), `comment` (the comment is wrong or old) or `unused` (the code is not used).
- When a comment and the code disagree, the rule says what the code does. The promise of the comment goes into a `diff`.
- A rule id of another layer that does not exist gives a warning and no link. The id stays in `rules.json`.
- One run names all errors, each with its line number.

## Proofs: how a line is found

| Form | Finds |
|---|---|
| `path ~ text` | The line with the text. |
| `path ~ anchor >> text` | The first line with the text, at or below the line with the anchor. |
| `path ~ anchor << text` | The nearest line with the text, at or above the line with the anchor. |

**Diagram.** How `>>` and `<<` find a line. The text is on lines 3, 9 and 15. The anchor is on line 10. `path` stands for the file. [See the diagram](./reference.html#fig-proof).

- A text matches when it is a part of a line. Text and anchor can be on the same line.
- When the anchor is on more than one line, the first one counts, with a warning.
- ` ~ `, ` >> ` and ` << ` have a space on both sides. So `List<List<int>>` is a text. A proof has at most one operator.
- The path starts at the root of the repository and has `/` between its parts. A path with `\`, `.`, `..`, a leading `/` or a drive is wrong. A path that leaves the repository through a link is wrong.
- The case of the path must be exact, also on Windows. The reason then names the name on disk.
- The reader accepts UTF-8 with or without a mark, UTF-16 with a mark, and else Windows-1252. A file with a zero byte and no UTF-16 mark is not a text file.
- *Gone* means: the code changed. *Wrong* means: the proof has a mistake. `--update` accepts gone, not wrong.

## Keys, closed keys and anchors

| Element | Id | Anchor |
|---|---|---|
| Rule | `read:<8 hex>`, the start of the SHA-1 of subject, line end and text | `r=read:945b998a` |
| Difference | Its key, for example `HE-1` | `d=HE-1` |
| Closed key | Its key | `d=HE-2` |

- A key has no space. It is unique over all codebases, and the check ignores case.
- A solved or withdrawn difference becomes a line `closed | <key> | <reason>`. The key then stays taken.
- The same rule two times in one subject stops the build.
- A change of the subject name or of the rule text gives a new rule id. An old link to the rule then does not work.

## Outputs

| File | For | Content |
|---|---|---|
| `rules.json` | scripts | Format `speccen.ontology.rules-reading/1`. |
| `rules.md` | agents and the git website | Frontmatter, scope, differences by conclusion, closed keys, rules by subject. |
| `view.html` | people | The same content and order. No script, no network. |
| `../../index.md` | all | Index of the ontology, with a section for each layer that exists. |

Each proof is a link to its line (`#L34`), with `path:line` as text. The same input and code give the same bytes, with LF on each computer. No output has a time stamp.

The pages say how the rules were found, that nobody ran the application, and which subjects were read. A text of the agent shows as text, also with `<`, `*` or a backtick.

The shape of `rules.json`, shortened from the sample

```text
{
 "format": "speccen.ontology.rules-reading/1",
 "codebase": "harbour_events",
 "counts": {"subjects": 3, "rules": 7, "differences": 3, "code": 1, "comment": 1,
            "unused": 1, "closed": 1, "check_again": 0},
 "subjects": ["Booking of seats", "Notice to the caterer", "Check-in at the door"],
 "rules": [{"id": "read:945b998a", "subject": "Booking of seats",
   "text": "A booking has at most 10 seats.", "provenance": "inferred",
   "rule_id": "reject:BookingManager.Book#7f171a30",
   "proof": {"proof": "examples/.../BookingManager.cs ~ request.Quantity > 10)",
             "path": "examples/.../BookingManager.cs", "line": 34, "gone": null}}, …],
 "differences": [{"key": "HE-3", "subject": …, "title": …, "conclusion": "comment",
   "comment_says": …, "code_does": …, "effect": …, "issue": null,
   "provenance": "inferred", "comment_proof": {…}, "code_proof": {…}}, …],
 "closed": [{"key": "HE-2", "reason": "…"}]
}
```

A proof that is gone has `line: null` and the reason in `gone`. `issue` and `rule_id` are `null` when the line has no last part.

### Index, store line and links between layers

`index.md` gets the section *Rules read from code and comments* and an entry in its introduction only when a rules layer exists. The store line counts it as *rules inventory*. Without the layer, no output of another layer changes.

The rules view links to the views of the other layers that exist. The domain and behaviour views name *Rules* at their next build. No rule of another layer links to a read rule.

## The configuration-value check

The check uses the rule of the other layers. It reads the files `appsettings*.json` under the root. It skips the folders `bin`, `obj`, `.git` and `node_modules`, and a file that is not valid JSON.

A value, or a part of a connection string, counts only when it has at least 8 characters and is not only letters. The database name of a connection string does not count. A value that is exactly the name of a folder or of a declared namespace does not count.

- First, the script checks `rules.txt`. A hit gives exit code 4. The message names the line and never the value.
- Then, the script checks `rules.json`, `rules.md` and `view.html` in memory. A hit gives exit code 4. A link to a file of the ontology does not count.
- The script refuses. It does not replace the value, as the scans of the other layers do. This is an exception (FR-2, below).

The script does not find a short value, a value with only letters, or a secret of another file. The agent is the only check for these (F-1.2).

## The start page

- A new layer *Rules*, last in the reading order. It counts subjects, rules and differences.
- The search finds a rule by its text, and a difference by its key and title. A search item can now have a fifth value: the id of the anchor, when the name is not the id.
- *Needs attention* counts the differences and the rules with a proof that is gone.
- Below it, a table *Differences between comments and code*: key, difference, conclusion, codebase, issue. The order is `code`, `comment`, `unused`. Closed keys are not in the table.
- A filter selects one conclusion. It shows only when the script runs. Without a script, all rows show.
- The table does not show the mark *check again*. The layer pages show it.

Build the page again after a build of the layer: `python3 <toolkit>/skills/arch/render_start_page.py --root <repo-root>`.

## Use proof.py from another script

Load the module by its path, make one `Reader` for a repository, and call `find` for each proof. The reader reads each file one time. Catch `Wrong` for a proof with a mistake.

Run from the folder of the toolkit; tested at commit 4b2e711

```text
import importlib.util
import pathlib

toolkit = pathlib.Path(".").resolve()  # the toolkit folder
spec = importlib.util.spec_from_file_location("proof", toolkit / "skills" / "arch" / "proof.py")
proof = importlib.util.module_from_spec(spec)
spec.loader.exec_module(proof)

reader = proof.Reader(toolkit)  # the root of the repository that the paths start at
file = "examples/components-ontology/src/Managers/BookingManager.cs"

for text in ("request.Quantity > 10)", "_billing.Invoice(booking.Id) << price > 0", "request.Quantity > 11"):
    hit = reader.find(f"{file} ~ {text}")
    print(hit["line"], hit["gone"])

try:
    reader.find("../other.cs ~ x")
except proof.Wrong:
    print("wrong form")
```

Output

```text
34 None
47 None
None the text `request.Quantity > 11` is not in examples/components-ontology/src/Managers/BookingManager.cs
wrong form
```

## Decisions, and why

The Architect accepted these decisions in the review round of 2026-12-29. DD-1 to DD-10 are **ADOPTED**. The four ADRs are **DECIDED**.

| Decision | Status | Basis | Rejected | Verdict |
|---|---|---|---|---|
| DD-1: the step is done when the acceptance criteria hold, the example shows the layer, other layers change only in links and index, and the ontology tests pass | ADOPTED | The brief | Done when only the script and tests exist | Scope choice |
| DD-2: the skill is checked on the invented sample only | ADOPTED | The brief excludes a real codebase | A local run on a real codebase, not recorded | The quality on real code is not known |
| DD-3: rule anchor from a hash, difference anchor `d=<key>` | ADOPTED; ADR DECIDED | Active anchor and rule-id decisions; a rule has no key | A number in file order (links move); a key that the agent writes | Required for stable links |
| DD-4: a lost anchor makes the proof gone; nearest hit in both directions; first hit with a warning; one space; exact case; four encodings | ADOPTED, material; ADR DECIDED | Specification and brief; same files on each computer | `<<` takes the highest hit | Placement choice with effect on three later skills |
| DD-5: a search item can have an anchor id; a table of differences with a filter | ADOPTED | The brief and the specification input | The list only in the layer view | Placement choice |
| DD-6: the format `rules-reading/1`, each entry `inferred` | ADOPTED; ADR DECIDED | The brief asks for an own format | `rules/1` with a kind for each rule (many rules span kinds) | Required by the brief |
| DD-7: the sample is in the folder with all layers | ADOPTED | The brief | A sample folder of its own (a second copy) | Placement choice |
| DD-8: domain and behaviour views link back to the rules view | ADOPTED | The brief: view links | No link back | Required by the brief |
| DD-9: a configuration value is refused with exit 4 | ADOPTED; ADR DECIDED | The brief; names of the code are no value | Replace the value (the proof text would be wrong) | Required for correctness |
| DD-10: an unknown rule id warns; an entry above the first subject is an error; a path with `\` is wrong | ADOPTED | R-1, R-3, R-6 | Make the id null; a subject *Other*; accept `\` | Small input choices |

### Two exceptions to older decisions

The Architect chose both in the brief. The question to the Architect named the choice, but did not name the older decision.

| Record | Older decision | What differs here |
|---|---|---|
| FR-1 | `2026-12-19.rule_id_and_record_format` | Each rule was one record in `speccen.ontology.rules/1`. Read rules have an own format. |
| FR-2 | `2026-12-25.configuration_values_left_out` | In part. A value in a fact was replaced. A value in the text of an agent is refused. No value is written in both cases. |

## Deviation

**Deviation 1** (approved by the delegate, not by the Architect). The plan had no change to tests of other layers. `test_ontology_navigation.py` now expects five views in the example. It also checks that each link from a view into the source has an existing line. No assertion is weaker.

## Tests

`tests/arch-ontology/test_rules_reading.py` has 30 test methods in 8 classes. All pass at commit 4b2e711. Two tests of the start page need `node` and are skipped without it.

Run

```text
python -I -m unittest discover -s tests/arch-ontology -p test_rules_reading.py
```

| Test | Class | Methods | Checks |
|---|---|---|---|
| T-1 | `ProofTest` | 7 | The three forms, warnings, encodings, gone, wrong. |
| T-2 | `InputTest` | 4 | All errors in one run; keys; closed keys; repeated rule. |
| T-3 | `PagesTest` | 5 | Content, order, links, same bytes, escaped text. |
| T-4 | `UpdateTest` | 2 | The mark and exit 3; other errors still stop. |
| T-5 | `ConfigurationValueTest` | 2 | A value is refused and not repeated; a name of the code is no value. |
| T-6 | `LayersTest` | 4 | Index, store line, links between layers. |
| T-7 | `StartPageTest` | 3 | Search, list, filter. |
| T-8 | `SkillAndExampleTest` | 3 | The skill text; the example is current and shows each part. |

A mutant check on T-1 changed `<<` to take the first hit and not the nearest one. The test failed, so the mutant was killed.

## Known limits

From the retrospective, iteration 1 (0 critical, 0 high, 2 medium, 4 low, 1 info). None was repaired in this change.

| Finding | Level | Limit |
|---|---|---|
| F-1.1 | Medium | A proof can stay *found* after its line changed. `MaxSeats = 5` is also in `MaxSeats = 50`. With an anchor, the same text in a later method can take the place of a removed line. End the text after a number: `MaxSeats = 5;`. |
| F-1.2 | Medium | The script does not find a value with fewer than 8 characters or with only letters. The skill text now says so. |
| F-1.3 | Low | Some correct proofs and pages are refused: a setting that is a file name, a path, or a text of the page style. Use a proof in another file. |
| F-1.4 | Low | The skill text does not tell the agent to write the store line to `.speccen/index.md`. The script prints it. *Corrected* in the skill text after the review. |
| F-1.5 | Low | On Windows, a codebase name in another case than the folder makes each key look used. |
| F-1.6 | Low | The advice not to change only the proof text stands only with `--update`. A proof that is gone in a later run also means that the code changed. *Corrected* in the skill text after the review. |
| F-1.7 | Info | The files are written one after the other. After a crash, the pages can be newer than the index. The next build repairs it. |

The layer also cannot see what only happens at run time, such as data and settings of an environment.

## References

- Bundle `.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/`: the specification (Phase 04), `decisions.md`, `adrs/`, the deviation (Phase 05), the retrospective (Phase 07). The bundle can be removed after the merge.
- Skill: `skills/arch/arch-ontology-rules-reading/SKILL.md`.
- Built example: `examples/components-behaviour-ontology/ontology/rules/harbour_events/`.
- Commits: `a19c3ee` (failing tests), `c614a44` (the layer). Base `26e7d55`.
