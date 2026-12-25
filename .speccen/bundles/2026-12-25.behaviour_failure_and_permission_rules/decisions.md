---
type: Decisions
description: Delegated decisions and fence records — review, adopt or override
---

# Behaviour failure and permission rules — Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — When this step is done

|     | Info |
| --- | --- |
| **Phase** | Feature Analysis |
| **When** | 2026-12-25 16:05 UTC |
| **Question** | When is this step done? |
| **Interview question** | `01/1` |
| **Decision** | Decided under delegation (factory): the sample shows one example of each case of the brief, the two defects appear under "Needs attention", no existing rule id changes, and all suites pass |
| **Basis** | brief, "What to deliver" 1 to 7 and "Limits" |
| **Alternatives** | a comparison with a real codebase: step 5 of the larger plan, outside this repository |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 18:54) |

<a id="dd-2"></a>
## DD-2 — When does a return type hold a fault

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 16:12 UTC |
| **Question** | When does a return type hold a fault? |
| **Interview question** | `03/1` |
| **Decision** | Decided under delegation (factory): a type in the source holds a fault when it has a member with one of these names: `IsFault`, `IsFaulted`, `HasFault`, `IsFailure`, `IsFailed`, `IsError`, `HasError`, `IsSuccess`, `IsOk`, `Succeeded`, or a property of a type whose name ends with `Fault`. A type that is not in the source holds a fault when the code tests one of these members on the result of a call that returns it. Then the rule is `inferred`, with that reason |
| **Basis** | brief, "The code pattern to recognise"; `2026-12-13.provenance_on_every_link` |
| **Alternatives** | the name `Outcome` only; every generic return type |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | `binding (B-1)` — B-1 — a later scanner must use the same list, or two layers differ |
| **ADR** | [2026-12-25.fault_result_types](./adrs/2026-12-25.fault_result_types.md) |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 18:54) |

<a id="dd-3"></a>
## DD-3 — Which handling gives a failure rule

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 16:12 UTC |
| **Question** | Which handling gives a failure rule? |
| **Interview question** | `03/2` |
| **Decision** | Decided under delegation (factory): only certain forms. `ignore`: the call is a statement of its own, also after `_ =`. `return` and `translate`: the call is returned, or the next test of its variable is an `if` on the fault alone, on the same path, that returns or throws. An exception gives a rule when its `catch` block has only log calls and an optional `throw`. Other use of a result gives no rule and one line under "Needs attention". When one method handles the same call in more than one way, the id has a hash of the handling |
| **Basis** | brief, "Limits"; `2026-12-24.conversion_never_guesses`; `2026-12-24.facts_that_keep_a_text_exact` |
| **Alternatives** | follow the value through the method; one rule with a gap for two ways |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | `binding (B-1, B-6)` — B-1 — certifications use these ids <br/> B-6 — extends `2026-12-24.five_new_rule_kinds`, whose id has a hash of the types |
| **ADR** | [2026-12-25.failure_rules_from_certain_forms](./adrs/2026-12-25.failure_rules_from_certain_forms.md) |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 18:54) |

<a id="dd-4"></a>
## DD-4 — What does an authorization attribute state

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 16:12 UTC |
| **Question** | What does an authorization attribute state? |
| **Interview question** | `03/3` |
| **Decision** | Decided under delegation (factory): `[Authorize]` states `user.IsAuthenticated`. `Roles = "A,B"` states `user.Role == "A" \|\| user.Role == "B"`. The outcome is `NotAuthorized`. `Policy` and other arguments give a rule with `dsl_gap`, because the source does not show what they need. `[AllowAnonymous]` gives a rule with `anonymous: true` and the text `allow Anyone -> X`, and it wins over `[Authorize]`. The attribute is `declared`; its link to the operation is `inferred`, because the framework enforces it |
| **Basis** | brief, "What to deliver" 3; `rule-dsl.md`, the permission example; `2026-12-20.request_validation_is_reject` (an attribute that a framework enforces) |
| **Alternatives** | the HTTP codes 401 and 403 as outcome; no text for `[Authorize]` |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | `binding (B-1, B-6)` — B-1 — readers and later scanners use this form <br/> B-6 — adds the key `anonymous` to the facts of `2026-12-24.five_new_rule_kinds` |
| **ADR** | [2026-12-25.authorization_attributes_as_permission](./adrs/2026-12-25.authorization_attributes_as_permission.md) |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 18:54) |

<a id="dd-5"></a>
## DD-5 — Is the correction of calls with `this.` part of this step

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 16:12 UTC |
| **Question** | Is the correction of calls with `this.` part of this step? |
| **Interview question** | `03/4` |
| **Decision** | Decided under delegation (factory): yes, in the behaviour scan only. The domain scanner has the same gap; it is reported and stays as it is |
| **Basis** | brief, "The code pattern to recognise" uses `this.orderAccess`; phase-02 P02-1 |
| **Alternatives** | a separate change first; a correction in both scanners |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 18:54) |

<a id="dd-6"></a>
## DD-6 — Which colours do the two kinds get

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 16:12 UTC |
| **Question** | Which colours do the two kinds get? |
| **Interview question** | `03/5` |
| **Decision** | Decided under delegation (factory): `failure` is magenta-red, next to but different from the red of `reject`; `permission` is slate grey, the colour of a lock |
| **Basis** | brief, "Limits": people expect a failure to be red-like, and neighbours must differ |
| **Alternatives** | orange, which is too near to the amber of `derive` |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 18:54) |

<a id="dd-7"></a>
## DD-7 — Four older expectations change

|     | Info |
| --- | --- |
| **Phase** | Implementation |
| **When** | 2026-12-25 17:10 UTC |
| **Question** | May the expectations of four older assertions change? |
| **Interview question** | — (Deviation 1) |
| **Decision** | Decided under delegation (factory): yes: one becomes stricter, and three follow from the new rules and the larger sample |
| **Basis** | [Deviation 1](./phase-05-implementation/phase.md#deviations) |
| **Alternatives** | keep the sample small, so that it shows no failure or permission rule |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 18:54) |

<a id="dd-8"></a>
## DD-8 — The number of arguments selects the overload

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-25 17:10 UTC |
| **Question** | Which result type does a call have when the method has overloads? [F-1.1](./phase-07-retrospective/retrospective-1.md#f-1-1) |
| **Interview question** | — (finding F-1.1) |
| **Decision** | Decided under delegation (factory): the result types of all overloads that take the number of arguments. When only some of them can hold a fault, there is no rule and one line says that the scan cannot tell. New scenario in R-1; T-10 |
| **Basis** | brief, "Limits": a wrong "ignored" is worse than a missing one; R-1, second scenario |
| **Alternatives** | compare the types of the arguments, which the scanner does not know for each expression |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 18:54) |

<a id="dd-9"></a>
## DD-9 — Each implementation of a contract is counted by itself

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-25 17:10 UTC |
| **Question** | Which operations are compared when two components have one contract? [F-1.3](./phase-07-retrospective/retrospective-1.md#f-1-3) |
| **Interview question** | — (finding F-1.3) |
| **Decision** | Decided under delegation (factory): each component has its own list and count. An operation is listed when any implementation of the contract has the attribute. New scenario in R-5; T-11 |
| **Basis** | R-5: "when another operation of its contract has one" |
| **Alternatives** | compare only inside one component, which hides a class that has no attribute at all |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 18:54) |

<a id="dd-10"></a>
## DD-10 — Three limits are written in the skill, not repaired

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-25 17:10 UTC |
| **Question** | What happens with [F-1.2](./phase-07-retrospective/retrospective-1.md#f-1-2), [F-1.4](./phase-07-retrospective/retrospective-1.md#f-1-4) and [F-1.5](./phase-07-retrospective/retrospective-1.md#f-1-5)? |
| **Interview question** | — (findings F-1.2, F-1.4, F-1.5) |
| **Decision** | Decided under delegation (factory): "What it cannot see" names them. F-1.2 is older than this change and touches all kinds of rules; the other two are MEDIUM. The pull request names all three |
| **Basis** | governing skill → Factory: out-of-scope findings, and MEDIUM and below, start no repair |
| **Alternatives** | repair them now, which makes the change larger without a decision of the Architect |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 18:54) |

<a id="dd-11"></a>
## DD-11 — Two defects of older code are written in the skill, not repaired

|     | Info |
| --- | --- |
| **Phase** | Retrospective (iteration 2) |
| **When** | 2026-12-25 17:15 UTC |
| **Question** | What happens with [F-2.1](./phase-07-retrospective/retrospective-2.md#f-2-1) and [F-2.2](./phase-07-retrospective/retrospective-2.md#f-2-2)? |
| **Interview question** | — (findings F-2.1, F-2.2) |
| **Decision** | Decided under delegation (factory): "What it cannot see" names them, and the pull request asks the Architect. F-2.1 needs a change in `scan_csharp.py`, which every layer reads |
| **Basis** | [FR-2](#fr-2): that file stays unchanged, and the delegate never bypasses a fence; governing skill → Factory: out-of-scope findings start no repair |
| **Alternatives** | repair the scanner now, which needs a bypass that only the Architect can give |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 18:54) |

<a id="fr-1"></a>
## FR-1 — five new rule kinds

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 16:12 UTC |
| **Decision** | [03/2] — [DD-3](#dd-3) |
| **Fence** | `2026-12-24.five_new_rule_kinds` — ids: `failure:<From>-><To>@<fault or exception>[#<hash of the types>]`, `permission:<Operation>[#<hash of the condition>]` |
| **Why it stands** | "The brief asks for an id pattern, a meaning and an STE template for each new kind." |
| **Crosses** | no — each id keeps its form; a hash of the handling is added only when one method handles the same call in two ways, and no such id exists yet |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-2"></a>
## FR-2 — domain scanner reuses text helpers

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 16:12 UTC |
| **Decision** | [03/4] — [DD-5](#dd-5) |
| **Fence** | `2026-12-19.domain_scanner_reuses_text_helpers` — `scan_csharp.py` and `components.json` stay unchanged. |
| **Why it stands** | "`scan()` drops method body spans; the components skill must not change." |
| **Crosses** | no — only the behaviour scan changes |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-3"></a>
## FR-3 — code layer stdlib scanner

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 16:12 UTC |
| **Decision** | [03/1] — [DD-2](#dd-2) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — text patterns and the standard library only |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-4"></a>
## FR-4 — conversion never guesses

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-25 16:12 UTC |
| **Decision** | [03/3] — [DD-4](#dd-4) |
| **Fence** | `2026-12-24.conversion_never_guesses` — A closed list of C# and SQL forms becomes CEL; every other form leaves the rule without a text and names the form |
| **Why it stands** | "see the entry" |
| **Crosses** | no — a policy, which the source does not explain, has a gap |
| **Outcome** | `does not cross` |
| **Chosen by** | — |
