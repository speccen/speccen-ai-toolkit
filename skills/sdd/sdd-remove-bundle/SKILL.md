---
name: sdd-remove-bundle
description: Remove a finished speccen bundle after its feature has merged — retire its Safety-net tests, remove what only they needed, and delete the bundle folder. Not a workflow phase — a repo-level operation the Architect invokes on main. It rehearses everything in a throwaway worktree first; nothing is removed without the Architect's go, in every mode.
argument-hint: "['<bundle id>' — optional; speccen lists the finished bundles to pick from]"
---

# speccen — Bundle Removal
## BUNDLE REMOVAL (repo-level operation, not a phase)

> This is **not** a workflow phase. A bundle is disposable scaffolding: once its feature has
> merged and its durable residue has graduated (Phase 06), it may go. This operation removes it
> together with the one kind of code that was scaffolding too — the bundle's **Safety-net tests**
> (governing skill → **Tests**). It runs on the main branch, after the merge, when the Architect
> asks for it. It has no `STATE.md` of its own and no phase sequence. Paths and conventions follow
> the governing skill (`skills/sdd/sdd-governing-workflow/SKILL.md`).

---

## Why this exists

A Safety-net test pins today's behaviour so a refactor cannot change it silently. Once the
refactor has merged and its retire condition holds, the test has done its job — and a test kept
past that point pins the *old* shape of the code, so the next refactor has to fight it. Left in
place, agents also copy it as the established pattern. The bundle is in the same position: the
durable store keeps what matters (the feature node, the specification, the test register,
graduated decisions and lessons), and the in-flight detail only adds noise. Git history keeps
both.

Removing tests by hand loses the record of which ones were scaffolding. This operation reads that
record — the bundle's test register — so it removes exactly the Safety-net tests, and nothing a
Proof, Logic or Regression test depends on.

---

## What it never does

- It never removes a Proof, Logic or Regression test, and never removes a Safety-net test the
  Architect did not choose.
- It never writes the durable store (Invariant 1). The feature node, the graduated register and
  every entry stay exactly as close-out wrote them. The one exception is a **direct capture**
  the Architect asks for in Step 4 (a kept Safety-net test), written by the rules for direct
  capture (`skills/sdd/sdd-governing-workflow/references/durable-store-entries.md`).
- It never changes production code, and never changes a test file beyond removing the chosen
  tests and what only they used.
- It never removes anything before the Architect's go — in every mode
  alike. The delegate never starts this operation and never answers its questions (Invariant 12).
- It never pushes. The Architect pushes, opens a PR or merges, as the project works.
- It never commits AI attribution (Invariant 6).

---

## Execution

Questions with options use the **`AskUserQuestion` tool**; the per-test decisions are one
**`sdd-interview`** round, run as **Outside a bundle** describes, numbered `remove-bundle/<n>`
(governing skill → **Structured questions**). Record every Architect answer verbatim in the
bundle's `log.md` under today's date, with the phase label `REMOVE BUNDLE`, while the bundle still
exists.

### Step 1 — Pick the bundle

If the Architect named a bundle id, use it. Otherwise list the bundles under `.speccen/bundles/`
whose `STATE.md` shows `CLOSE-OUT PHASE` / `COMPLETE` (or a completed optional pass), and ask
which one with `AskUserQuestion`. Set `{{FOLDER_NAME}}` = `.speccen/bundles/<id>`.

### Step 2 — Check the preconditions (read-only)

Check each one, and report each result with its evidence. A failed **hard** check ends the
operation here with the reason; a **question** goes to the Architect with `AskUserQuestion`.

| # | Check | Kind |
|---|---|---|
| 1 | The current branch is the repository's default branch, the working tree is clean, and it is not behind its remote (`git fetch`, then compare). | hard |
| 2 | `STATE.md` shows the core workflow complete, and `Pending Architect Action` is `none` — no pending graduation proposal, no open review round. | hard |
| 3 | The feature has merged: the close-out commit (the last commit that changed `phase-06-close-out/summary.md`) is an ancestor of `HEAD`. | hard |
| 4 | The feature node `features/<id>/node.md` exists, and — when the bundle has a Test Plan table — so does `features/<id>/test-register.md`. Otherwise graduation did not finish: run close-out first. | hard |
| 5 | `sdd-reconcile` has run since the merge: a `.speccen/reconciliation-<UTC>.md` record is dated after the merge commit. If not, ask: `Run sdd-reconcile first (Recommended)` · `Not needed — no concurrent merges` · `Stop`. On the first answer, run `sdd-reconcile` now and continue only when it reports no open judgment item that names this feature. | question |
| 6 | The optional passes. If Phase 07 or Phase 08 has not run, ask once: `Remove without them (Recommended)` · `Stop — I want to run a pass first`. They read the bundle, so they cannot run after it is gone. | question |
| 7 | Files in the bundle folder that git does not track (`git status --ignored -- {{FOLDER_NAME}}`), such as `speccen-config.local.yaml`. Removing the folder deletes them from disk too: name them now. | report |
| 8 | Prototype branches and worktrees of this bundle (`speccen/proto/<id>/…`, `git worktree list`). | report |
| 9 | Binding decisions without an ADR: a DD whose **Reach** is `binding`, or a deviation whose **Reach** is `binding`, that no ADR in `adrs/` links (decided or `PENDING`). Its rule would be lost with the bundle. If any, name each with its `[DD-<n> \| what was decided]` subject and ask: `Stop — record them first (Recommended)` · `Remove anyway`. A decision with no **Reach** row (recorded before reach existed) is not checked. | question |

Then run the register's retire report:

```
python skills/sdd/sdd-implementation/scripts/test_register.py retire {{FOLDER_NAME}}
```

It lists every Safety-net test with its **Retire when** condition and its marker locations, and
flags two things: a marker file that **changed after the close-out commit** (someone may have
adapted the test and made it load-bearing), and a file that **also holds durable tests** (remove
the test, never the file). A bundle with no Test Plan table has no Safety-net tests: say so, and
the operation removes the folder only.

### Step 3 — Rehearse in a throwaway worktree

Do the whole removal in a throwaway worktree first, so the Architect decides on a result that
built and passed — not on a plan.

1. Create a worktree outside the working tree on a new branch `speccen/remove/<id>`, at `HEAD`.
2. In it, remove every Safety-net test whose proposed answer (Step 4) is `remove`:
   - delete the test itself — the method, function or case that carries the marker
     `<id>/T-<n>`; delete the file only when nothing else is left in it;
   - then remove what **only** the removed tests used: fixtures, builders, test data, helpers;
     a test project left with no test (and its references from solution and build files); a CI
     job or filter that selects only these tests or this bundle's marker; config or a flag that
     existed only for them. Search for every other use before removing any of them — a thing
     another test still uses stays.
3. Run `test_register.py verify {{FOLDER_NAME}}` in the worktree: no chosen Safety-net marker is
   left, and every Proof, Logic and Regression test still has its marker.
4. Build, and run the **full** test suite. It must pass, with the same result for every remaining
   test as on `HEAD`.
5. Leave the bundle folder in the rehearsal: Step 5 removes it, after the decisions are logged in
   it. Treat it as gone from here on.
6. **Residue scan.** Search every tracked file outside the bundle folder for the bundle path, the bundle id and the markers
   of the removed tests. Expected hits: the feature node's **Origin bundle** row and the
   `origin:` lines of graduated entries (plain text, written to outlive the bundle), the
   graduated `test-register.md`, the markers of the tests that stay, and the published software factory
   dashboard (`.speccen/factory/`, or `.factory/` in an older setup): generated data that names bundles; never
   edit it, the next publish replaces it. Report every other hit —
   a link from another bundle, a README, a CI file — and fix it in the worktree only if it is a
   reference to something this rehearsal removed.
7. Commit in the worktree branch — one commit, the message from Step 5. Keep the diff and the
   test result for the report.

If the build or the suite fails, find what the rehearsal removed that something still needs, put
it back, and run again. If it still fails, stop: report the failure and remove the worktree and
its branch. Nothing on main has changed.

### Step 4 — The report and the Architect's decisions

Show the rehearsal: the Safety-net tests removed (with their retire conditions), every other file
removed or changed (with the reason — "used only by T-3"), the folder, the residue-scan result,
the build and test result, and the untracked files and prototype branches from Step 2.

Then put the decisions to the Architect as **one interview round** — one question per
Safety-net test, then one per prototype branch, then the go:

```markdown
**Round 1**

| # | Question | Why it matters | Proposed |
|---|---|---|---|
| remove-bundle/1 | Remove Safety-net test T-1 (old checkout flow)? | Retire when "the retry refactor is merged" — merged in a1b2c3d; its file did not change after close-out | remove |
| remove-bundle/2 | Remove Safety-net test T-4 (legacy export)? | Its file changed after close-out (e4f5a6b "export: cover null dates"): the test may have been adapted | keep — adopt as a durable test |
| remove-bundle/3 | Delete prototype branch speccen/proto/<id>/1? | Kept as Phase 03 evidence; nothing references it | delete |
| remove-bundle/4 | Apply the rehearsed removal to main? | One commit, after the tagged log commit; the suite passed in the rehearsal | yes |
```

The answers for a Safety-net test:

- **`remove`** — the retire condition holds. Propose it when the condition is met and the file
  did not change after close-out.
- **`keep — adopt as a durable test`** — the test turned out to be worth keeping. It stays in the
  code with its marker; the graduated register still calls it `safety-net`, so record why it
  stays: offer a **direct capture** of a `note` ("`<id>/T-<n>` is kept as a durable `<class>` test
  because …"), in the Architect's words, written only if the Architect accepts. Propose it when
  the file changed after close-out.
- **`keep for now`** — the retire condition does not hold yet. The test stays, and **so does the
  bundle folder**: its register is the only record that marks the test for retirement. Run this
  operation again once the condition holds.

When an answer differs from the rehearsal, rehearse again (Step 3) and show the new result before
the go. A `no` to the go ends the operation: remove the worktree and its branch, and say that
nothing changed. In a delegated mode this round is the same — the Architect answers.

### Step 5 — Apply

On the go:

1. Append the round's answers to the bundle's `log.md` (verbatim) and commit only that file:
   `chore: record removal of bundle <id> [skip ci]`. Tag this commit
   `speccen/<id>/before-removal` — the bundle, with the decisions that removed it, stays one
   `git checkout` away.
2. Cherry-pick the rehearsal commit onto main (nothing but the step 1 commit may have changed
   on main meanwhile — if something has, rehearse again). Unless a Safety-net test is kept for
   later, remove the bundle folder (`git rm -r -- {{FOLDER_NAME}}`, then delete what git did not
   track, named in Step 2) and amend it into that same commit, so the removal is one commit. Its
   message:

   ```
   chore: remove speccen bundle <id>

   Retired safety-net tests: T-1, T-3
   Kept: T-4 (adopted as a durable logic test — note <note id>)
   Also removed: [the fixtures, projects, CI filters, with the test they served]
   Bundle folder: removed  [or: kept — T-6 waits for "<retire condition>"]
   Before removal: tag speccen/<id>/before-removal
   ```

   No `[skip ci]`: the removal changes the test suite, so CI must run it. No AI attribution.
3. Write the direct-capture note the Architect accepted, if any, by the direct-capture rules,
   and regenerate the store's `index.md`; commit it separately.
4. Delete the prototype branches the Architect chose to delete. Remove the rehearsal worktree
   and its branch.
5. Tell the Architect what changed, the two commits and the tag, and that pushing is theirs.
   If the bundle folder stayed, name the tests that still wait and their conditions.

---

## What it does NOT do

- Does not run on a branch other than the default branch, or before the feature has merged
- Does not decide which tests to remove — it proposes; the Architect decides
- Does not remove a test the register does not classify as `safety-net`
- Does not write the durable store, except a direct capture the Architect accepted
- Does not leave a partial removal on main — the rehearsal either applies whole or not at all
- Does not push, open a PR or merge

---

## Quality Criteria

Bundle removal is complete when:

- [ ] Every precondition was checked and reported with its evidence; no hard check failed
- [ ] The rehearsal built and passed the full suite in a throwaway worktree before the go
- [ ] `test_register.py verify` passed in the rehearsal: no chosen Safety-net marker left, every durable test still marked
- [ ] Every Safety-net test was decided by the Architect: `remove`, `keep — adopt as a durable test` (with a note, if accepted) or `keep for now`
- [ ] The residue scan was run and every unexpected hit reported
- [ ] The decisions are in `log.md`, committed and tagged `speccen/<id>/before-removal` before anything was removed
- [ ] One removal commit on main, without `[skip ci]` and without AI attribution
- [ ] The bundle folder is removed — or kept, with the tests that still wait named
- [ ] The rehearsal worktree and branch are gone; nothing was pushed
