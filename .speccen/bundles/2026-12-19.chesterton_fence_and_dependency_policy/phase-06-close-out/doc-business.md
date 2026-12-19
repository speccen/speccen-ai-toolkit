---
type: Doc
audience: business
expandable: true
status: COMPLETE
description: Each decision that touches a recorded decision now gets a record; a committed policy says which dependencies the delegate may add
---

# Chesterton fence and dependency policy — Business Process & Experience (seed)

## Capability
- Each decision that touches a recorded decision (an ADR) now gets a fence record. The record quotes why the ADR stands.
- A committed policy file lists the dependencies that the delegate may add without a stop. As generated, the file allows none.
- Intent ([Phase 04 seed](../phase-04-specification/doc-business.md)) → delivered as planned. One more skill sentence was found and changed (Deviation 1).

## Business Process (end to end)
- A decision comes up in Phase 03, 04, 05 or 06.
- speccen checks if the decision touches an ADR. If yes, speccen writes a fence record.
- If the decision goes against the ADR, the Architect chooses: comply, bypass or override.
- In a delegated run, the delegate complies when it can. When it cannot, the run stops and asks one fence question.
- When a new dependency comes up in a delegated run, the delegate checks the policy. An allowed dependency is added and recorded for review. Any other dependency stops the run.
- At the end of every phase, the gate test checks the fence records.

## Where It Surfaces (UI/UX)
- No user interface. The touchpoints are bundle files (`decisions.md`, ADRs), interview questions, the stop round and `.speccen/dependency-policy.yaml`.

## What Changes for the User
- Before: a new dependency always stopped a delegated run. After: the team approves dependencies in advance.
- Before: work could cross an ADR with no record. After: each crossing has a record and a choice by the Architect.

## Not Included
- How the factory mode handles fences and dependencies without a stop (issue #63).
- A script that checks a package against the policy.
