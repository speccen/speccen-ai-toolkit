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
| **Status** | DELEGATED |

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
| **Status** | DELEGATED |
