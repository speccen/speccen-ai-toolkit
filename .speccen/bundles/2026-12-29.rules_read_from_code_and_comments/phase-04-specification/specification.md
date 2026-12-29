---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: The complete specification — rules in plain English with a checked proof, 8 requirements
---

<a id="phase-top"></a>
# Rules read from code and comments — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

Assembled from the phase files of this bundle (Phases 01–04). The phase files are the source. The full page is [specification.html](./specification.html).

## What is being built

An agent reads code and comments. It writes the business rules in plain English, each with a proof. It also writes the places where a comment and the code disagree. A script checks each proof and makes the pages. A person decides what is a bug.

## What already exists

| Part | Today |
|---|---|
| Domain and behaviour layers | find rules that show in the structure of the code; they read no comments |
| `ontology_index.py`, `ontology_links.py` | know four layers |
| Start page | finds components, operations, tables, entities and rules by their id |
| Check for configuration values | stops a page that has a value of `appsettings*.json` |

## Decisions and constraints

| Decision | Status | What it says |
|---|---|---|
| `how_a_proof_finds_its_line` | PENDING | the nearest hit from an anchor; a lost anchor makes the proof gone; exact paths |
| `anchors_of_read_rules` | PENDING | `r=` with a hash of the text, `d=` with the key |
| `format_of_read_rules` | PENDING | a format of its own; an exception to a standing decision, asked by the Architect ([fence record](../decisions.md#fr-1)) |
| Configuration values | in the brief | refuse and name the line, do not replace; an exception, asked by the Architect ([fence record](../decisions.md#fr-2)) |

## How it will be built

1. Tests that fail first.
2. The proof.
3. The layer: checks and pages.
4. The index, the links and the start page.
5. The skill, the example and the documents.

```
        ┌──────────────────────────────────┐
        │ rules.txt, written by the agent  │
        └────────────────┬─────────────────┘
                         ▼
          ┌────────────────────────────┐ yes
          │ a line has a configuration ├──────► exit 4, names the line,
          │ value?                     │        nothing written
          └──────────────┬─────────────┘
                      no ▼
        ┌──────────────────────────────────┐
        │ read each line; check the keys   │
        │ over all codebases; find each    │
        │ proof with proof.py              │
        └────────────────┬─────────────────┘
                         ▼
          ┌────────────────────────────┐ yes
          │ an error in the file?      ├──────► exit 1, one list,
          └──────────────┬─────────────┘        nothing written
                      no ▼
          ┌────────────────────────────┐ yes, no --update ──► exit 1, same list
          │ a proof is gone?           │
          │                            ├─ yes, --update ────► mark "check again",
          └──────────────┬─────────────┘                      write, exit 3
                      no ▼
        ┌──────────────────────────────────┐
        │ rules.json, rules.md, view.html, │
        │ index.md: exit 0                 │
        └──────────────────────────────────┘
```

## Requirements & acceptance scenarios

### Requirement R-1: A proof finds its line
The system SHALL find the line of a proof `path ~ text`, `path ~ anchor >> text` or `path ~ anchor << text` in a text file of the repository at each build, in a module that knows nothing about rules (`skills/arch/proof.py`).

#### Scenario: one text
- WHEN the text is on one line of the file, also with other white space
- THEN the result is the number of that line, counted from 1

#### Scenario: anchor
- WHEN the text is on lines 3, 9 and 15, and the anchor is on line 9 or 10
- THEN `>>` gives the first line with the text at or below the anchor, and `<<` the nearest line at or above it

#### Scenario: more than one hit
- WHEN a text without an anchor, or an anchor, is on more than one line
- THEN the first one counts, and the result has a warning that asks for an anchor or for a longer text

#### Scenario: code with angle brackets
- WHEN the text is `List<List<int>>` or `a>>b`
- THEN it is text and no operator, because an operator has a space on both sides

#### Scenario: kinds of files
- WHEN the file has a byte order mark, CRLF line ends, UTF-16 with a mark, or bytes that are not UTF-8
- THEN the line is found

#### Scenario: gone
- WHEN the file, the anchor or the text is not there, or the case of the path is not exact
- THEN the proof is gone, with the reason

#### Scenario: wrong form
- WHEN a path is absolute, has `..` or goes outside the repository through a link, or a proof has two operators or an empty part
- THEN the proof is wrong, which is not the same as gone

### Requirement R-2: The input file is checked
The system SHALL read `rules/<codebase>/rules.txt`, stop with exit code 1 for each error of the list below, name all errors in one list with their line, and then change no file.

#### Scenario: all errors together
- WHEN one file has an unknown line, a wrong number of parts, an unknown conclusion, a wrong last part, a key that is used twice, a proof with a wrong form and a proof that is gone
- THEN one run names all of them, each with its line, and no output file changes

#### Scenario: keys over all codebases
- WHEN a key is in the file of another codebase, as a difference or as a closed key
- THEN the build stops and names both places

#### Scenario: closed key
- WHEN a line `closed | <key> | <reason>` and a `diff` with that key
- THEN the build stops

#### Scenario: same rule twice
- WHEN one subject has the same rule text two times
- THEN the build stops

#### Scenario: normal file
- WHEN the file has a byte order mark, CRLF, empty lines, and a subject that occurs two times
- THEN the build works, and the subject is on the page one time

### Requirement R-3: Pages with links to the source
The system SHALL write `rules.json` (format `speccen.ontology.rules-reading/1`), `rules.md` and `view.html`, with an anchor for each rule (`r=<id>`) and each difference (`d=<key>`), and a link to the line of each proof.

#### Scenario: content
- WHEN a valid file
- THEN `rules.md` and `view.html` say how the rules were found, that nobody ran the application and what the scope is; then the differences by conclusion, then the rules by subject; a closed key is in its own list, with its reason

#### Scenario: links
- WHEN each rule and difference without the mark "check again"
- THEN its link goes to a file that exists, with `#L<n>`, and the page shows `path:n` as text

#### Scenario: same result
- WHEN the build runs two times
- THEN all files have the same bytes, with LF

#### Scenario: text of the agent
- WHEN a text has `<`, `*`, `[` or a backtick
- THEN the pages show it as text

### Requirement R-4: An update without a person
The system SHALL, with `--update`, keep a rule or difference whose proof is gone, with the mark "check again", and end with exit code 3.

#### Scenario: one proof is gone
- WHEN a build with `--update`
- THEN the mark is on the page and in the JSON, that proof has no link to a line, the other lines are up to date, and the exit code is 3

#### Scenario: other errors
- WHEN `--update` and a key that is used twice
- THEN exit code 1, and no file changes

### Requirement R-5: No configuration value
The system SHALL write nothing and end with exit code 4 when a line of `rules.txt` has a value of `appsettings*.json` of the repository, by the rule of the other layers.

#### Scenario: value
- WHEN a line has a password of `appsettings.json`
- THEN exit code 4; the message names the line of `rules.txt` and not the value; no file changes

#### Scenario: name of the code
- WHEN a value is exactly the name of a folder or of a declared namespace
- THEN it is no configuration value, and the build works

### Requirement R-6: One of the layers
The system SHALL show the layer in `index.md` and in the views of the other layers when it exists, link a rule to the domain or behaviour rule in its last part `rule: <id>`, and change no output of a repository without the layer.

#### Scenario: index
- WHEN the layer is written
- THEN `index.md` has a section with the counts and says how to read the layer, and the store line counts it

#### Scenario: rule of another layer
- WHEN `rule: <id>` exists in the domain or behaviour layer
- THEN the rule links to it

#### Scenario: unknown rule
- WHEN the id does not exist
- THEN a warning, no link, and the build works

#### Scenario: other layers
- WHEN the examples without the layer are built again
- THEN their bytes are the same as before

### Requirement R-7: On the start page
The system SHALL show the layer on the start page: its rules and differences in the search, and a list of all differences under "Needs attention" with a filter on conclusion.

#### Scenario: search
- WHEN a person types words of a rule, or a key
- THEN the result has the text of the rule, or the key and title, and opens the anchor in `view.html`

#### Scenario: list
- WHEN the layer has differences
- THEN each has a row with key, title, conclusion, codebase and issue key, and the filter shows one conclusion; without a script all rows show

#### Scenario: closed
- WHEN a key is closed
- THEN it is not in the list

### Requirement R-8: The skill and the example
The system SHALL have a skill text with the method, and an example of the layer in the sample with all layers.

#### Scenario: second check
- WHEN an agent reads the skill
- THEN it has the four questions before the conclusion `code`, and says that no issue is created without a go

#### Scenario: no product
- WHEN a team has no issue tracker
- THEN the skill works, and it names no product

#### Scenario: example
- WHEN the sample is built again
- THEN its bytes are the committed ones, and it shows each conclusion, an anchor, a closed key, an issue key and a rule of another layer

## Not covered

- that a rule or a difference is true: the script checks only that the text of the proof is there;
- a proof whose text is still there after the code around it changed;
- configuration values in other files than `appsettings*.json`, and in an `appsettings` file that is not strict JSON; the other layers have the same limit;
- a file in another old encoding than Windows-1252;
- the quality of the reading by an agent on a real codebase: the Architect checks this ([DD-2](../decisions.md#dd-2)).
