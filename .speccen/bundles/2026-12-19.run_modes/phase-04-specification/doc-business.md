---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: The Architect chooses one mode per run; speccen asks less or more from that choice
---

# run modes — Business Process & Experience (intent, seed)

## Capability
- The Architect chooses how present to be, in one word, when the run starts.
- In `guided` mode, the Architect answers the first interview, and the analysis of the code starts with no stop.

## Business Process (end to end, intended)
- The Architect starts speccen, with `--mode` or without it.
- Without `--mode`, speccen asks for one of the four modes. The project default comes first.
- speccen keeps that mode for the whole run.
- In `interactive` and `guided` mode, the Architect answers the interviews and gives the go for each phase. In `guided` mode, Phase 02 starts without a go.
- In `supervised` and `autonomous` mode, the delegate decides. `supervised` stops on every open decision. `autonomous` records its proposal and continues. Both stop on hard stops.
- At the end of a delegated run, the Architect reviews each decision.

## Where It Will Surface (UI/UX)
- The session-start question in the terminal, and the `--mode` option of the start command.
- The project file `.speccen/speccen-config.yaml`. speccen upgrades the file once and reports each change in one line.

## What Will Change For The User
- Before: two keys, `mode` and `stops`, at the top and for each phase. Now: one word for the run.
- Before: the delegate repaired a gate test up to `fixes` times. Now: the `repairs:` block holds that number and the test retry number.

## Not Included
- The `factory` mode (issue #63).
- The ADR fence and the dependency policy (issue #62).
- One mode for some phases and a different mode for other phases.
