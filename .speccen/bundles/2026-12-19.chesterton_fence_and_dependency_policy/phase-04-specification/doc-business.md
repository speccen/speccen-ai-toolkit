---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: Every decision that touches a recorded decision gets a record; a committed policy says which dependencies the delegate may add
---

# Chesterton fence and dependency policy — Business Process & Experience (intent, seed)

## Capability
- Each decision that touches a recorded decision (an ADR) gets a fence record. The record quotes why the ADR stands.
- A committed policy file lists the dependencies that the delegate may add without a stop.

## Business Process (end to end, intended)
- A decision comes up in Phase 03, 04, 05 or 06.
- speccen checks if the decision touches an ADR. If yes, speccen writes a fence record.
- If the decision goes against the ADR, the Architect chooses: comply, bypass (an exception for this feature) or override (replace the ADR).
- In a delegated run, the delegate complies when it can. When it cannot, the run stops and asks the Architect one fence question.
- When a new dependency comes up in a delegated run, the delegate checks the policy. An allowed dependency is added and recorded for review. Any other dependency stops the run.
- At the end of every phase, the gate test checks the fence records.

## Where It Will Surface (UI/UX)
- No user interface. The touchpoints are bundle files (`decisions.md`, ADRs), the interview questions, the stop round and the file `.speccen/dependency-policy.yaml`.

## What Will Change For The User
- Before: a new dependency always stopped a delegated run. After: the team approves dependencies in advance.
- Before: work could cross an ADR without a record. After: each crossing has a record and a choice by the Architect.

## Not Included
- How the factory mode handles fences and dependencies without a stop (issue #63).
- A script that checks a package against the policy.
