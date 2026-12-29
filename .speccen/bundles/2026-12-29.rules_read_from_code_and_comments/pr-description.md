---
type: PullRequest
status: DRAFT
description: Rules read from code and comments, finished and reviewed; 4 ADRs decided
---

# Rules read from code and comments

A new skill, `arch-ontology-rules-reading`. An agent reads the code and its comments, and writes the business rules in plain English, each with a
proof: a file and a text in it. A script finds the line of each proof at every build. The places where a comment and the code disagree have one
conclusion each, and are a list on the start page.

## Outcome

**Finished.** 8 of 8 planned tests pass, and all other parts of `tests/arch-ontology` pass on Windows. The review found nothing HIGH or CRITICAL.
The skill was used on the invented example only, not on a real codebase.

**Review round 2026-12-29: "accept".** The 4 ADRs are decided as proposed, the 10 delegated decisions are adopted, and 4 decisions are in the durable store.
Two of them are exceptions to an older decision:

| # | Exception | What it means |
|---|---|---|
| FR-1 | [FR-1 \| The new layer has a format of its own] | `2026-12-19.rule_id_and_record_format` says that every rule is one record in `speccen.ontology.rules/1`. These rules use `speccen.ontology.rules-reading/1` |
| FR-2 | [FR-2 \| A configuration value stops the build] | `2026-12-25.configuration_values_left_out` says that a value is replaced by a fixed word. Here the script refuses the file (exit 4) and names the line, because the agent can correct it |

## Decisions

| # | Decision | Status |
|---|---|---|
| [DD-4](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#dd-4) | [DD-4 \| How a proof finds its line] `>>` takes the first hit at or below the anchor, `<<` the nearest at or above it. An anchor that is gone makes the proof gone. More than one hit gives a warning, and the first one counts | adopted |
| [DD-1](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#dd-1) | [DD-1 \| When this step is done] The acceptance criteria hold, and no other layer changes except its links | adopted |
| [DD-2](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#dd-2) | [DD-2 \| Where the skill is checked] On the invented example; a real codebase comes after it | adopted |
| [DD-3](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#dd-3) | [DD-3 \| The anchors] `r=read:<8 hex>` from the subject and the text of a rule; `d=<key>` for a difference | adopted |
| [DD-5](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#dd-5) | [DD-5 \| The start page] One row for each difference, with a filter; probable bugs first | adopted |
| [DD-6](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#dd-6) | [DD-6 \| The format] Its own format, each rule `inferred` | adopted |
| [DD-7](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#dd-7) | [DD-7 \| The example] In the example with all layers | adopted |
| [DD-8](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#dd-8) | [DD-8 \| Links from other layers] The other views name "Rules" when it exists | adopted |
| [DD-9](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#dd-9) | [DD-9 \| A configuration value in the text] Refused, never repeated in the message | adopted |
| [DD-10](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#dd-10) | [DD-10 \| Details of the input] An unknown rule id gives a warning; a rule above the first subject is an error; a path uses `/` | adopted |

## ADRs

Binding decisions: 4 · ADRs: 4 (decided 4, pending 0)

| ADR | Question |
|---|---|
| [2026-12-29.how_a_proof_finds_its_line](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/adrs/2026-12-29.how_a_proof_finds_its_line.md) | How does a proof find its line? |
| [2026-12-29.format_of_read_rules](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/adrs/2026-12-29.format_of_read_rules.md) | Which format do rules have that an agent reads? |
| [2026-12-29.configuration_value_of_an_agent_is_refused](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/adrs/2026-12-29.configuration_value_of_an_agent_is_refused.md) | What happens with a configuration value in the text of an agent? |
| [2026-12-29.anchors_of_read_rules](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/adrs/2026-12-29.anchors_of_read_rules.md) | What are the anchors of rules and differences? |

## Fence records

| # | Older decision | Outcome |
|---|---|---|
| [FR-1](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#fr-1) | [FR-1 \| one record format for each rule] | bypass, chosen in the brief |
| [FR-2](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#fr-2) | [FR-2 \| configuration values left out] | bypass, chosen in the brief |
| [FR-3](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#fr-3) | [FR-3 \| anchor keys] | does not cross |
| [FR-4](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#fr-4) | [FR-4 \| provenance on every link] | complies |
| [FR-5](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/decisions.md#fr-5) | [FR-5 \| one module for the index, one for the links] | complies |

## Retrospective

| Iteration | Findings | Changes to the specification |
|---|---|---|
| [1](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/phase-07-retrospective/retrospective-1.md) | 0 critical, 0 high, 2 medium, 4 low, 1 info. Recommendation: stop | none |

## Out of scope

| # | Item |
|---|---|
| P05-1 | [P05-1 \| Five tests of `tests/sdd-implementation` fail on Windows] They fail also on `main` without this change: an encoding problem of the console |

## Medium and below

Known limits. After the review the skill text got the warning of F-1.1 and F-1.2, and the corrections of F-1.4 and F-1.6. The code did not change.

| # | Finding | Severity |
|---|---|---|
| F-1.1 | [F-1.1 \| A proof can stay "found" after the code changed] `MaxSeats = 5` is also in `MaxSeats = 50`; and an anchored text can move to the next method that has the same text | MEDIUM |
| F-1.2 | [F-1.2 \| Short values are not checked] A value with fewer than 8 characters, or with only letters, is not found. A password `hunter2` that an agent writes gets on the pages. The skill forbids it, and now says that the script does not see it | MEDIUM |
| F-1.3 | [F-1.3 \| A setting that is a file name or a path] A proof in that file is refused | LOW |
| F-1.4 | [F-1.4 \| The line in `.speccen/index.md`] The skill does not tell the agent to write it | LOW |
| F-1.5 | [F-1.5 \| Another case of the codebase name on Windows] Gives a wrong message about used keys | LOW |
| F-1.6 | [F-1.6 \| A proof that is gone at exit 1] The table does not say "read the code again" | LOW |
| F-1.7 | [F-1.7 \| Four files, one after the other] A crash between them leaves an old index; the next build repairs it | INFO |
| O8-1 | [O8-1 \| "check again" on the start page] The list of differences does not show this mark; the page of the rules does | LOW |

Also not covered: values outside strict JSON `appsettings*.json` files; and if a rule is true. The script checks that the text is there, not that the agent
understood it.

## Reference

[reference.html](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/phase-08-reference/reference.html) · [reduced view](https://github.com/speccen/speccen-ai-toolkit/blob/speccen/factory/2026-12-29.rules_read_from_code_and_comments/.speccen/bundles/2026-12-29.rules_read_from_code_and_comments/phase-08-reference/reference.md)

## Review round

Answered with "accept": R/1 to R/7 as proposed. Nothing is open.
