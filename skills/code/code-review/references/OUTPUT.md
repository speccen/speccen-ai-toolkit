# Output — report, assessment, issues and the PR comment

**Applies when:** Step 7 of the skill, after `review_tool.py validate` exits 0 and the record check (if the profile has one) is done.

## Render the report

```
python <skill-dir>/scripts/review_tool.py render <run-folder>
```

It writes two files from the same records: `<run-folder>/review.html`, the report people read
(one self-contained page: inline styles, no scripts, no external assets, light and dark themes),
and `<run-folder>/review.md`, its Markdown version next to it, for agents, diffs and plain-text
tools. Both come from `run.json`, `coverage-ledger.json`, `findings.json` and,
when Resolution is selected, `resolution.json` alone: the header (scope, profile, isolation,
assessment), the coverage statement (domains, units per status, every exclusion reason, the
domains not available in this version, the blueprint, the prior run), the Resolution section
(the intent sources and one row per intent item with its status), the records by verdict, and the records resolved since the prior run.
The HTML adds a count tile per verdict and links from each Resolution item to its records.
Its coverage table groups the status columns as Reviewed (`covered`, `candidate`), Skipped
(`not_applicable`, `out_of_scope`) and Gaps (`deferred`, `blocked`, `planned`), hides a column
with no unit in any domain and says which it hid; `review.md` keeps all seven columns. In the records,
`confirmed` and `needs_validation` records are expanded, `rejected` and `consider` are
collapsed. Two renders of the same run are identical, byte for byte. To change the report, change the records, validate, and
render again.

Then tell the person where `review.html` is (with `review.md` next to it), the count per verdict, and the coverage gaps (units
`deferred` or `blocked`, and the domains not available).

## The assessment

After `review.html` and `review.md` exist, ask the person for the assessment with one `AskUserQuestion` call,
header `Assessment`: `approved`, `changes requested`, `rejected`, or `leave open`. Record the
answer in `run.json` (`assessment`: `approved`, `changes_requested`, `rejected` or `open`;
`assessed_by`: the person's name from `git config user.name`), validate, and render again.

The AI never sets or proposes the assessment, and the report never names the AI as the reviewer.

## GitHub issues

Issues are offered for `confirmed` records only — a `needs_validation`, `rejected` or `consider`
record has no demonstrated consequence to fix. Only issues for confirmed records are created.

1. Ask with one `AskUserQuestion` call, header `Issues`: `No`, `Yes — pick findings`. On `No`,
   stop here.
2. Put the `confirmed` records to the person as one table: `# | Finding | Severity | Location`,
   where each row's Finding is the subject `[<fingerprint> | <title>]`. Preselect `critical`,
   `high` and `medium`; the person answers with the numbers to file. Detect the repository with
   `git remote get-url origin` and confirm `owner/repo` in the same message.
3. Write the bodies:
   ```
   python <skill-dir>/scripts/review_tool.py issues <run-folder> --fingerprint <fp> [--fingerprint <fp> ...] --out <run-folder>/issues
   ```
   It writes one file per finding and refuses any record that is not `confirmed`.
4. Labels: every issue gets `review-finding` and `severity:<level>`. Check which exist with
   `gh label list --repo <owner/repo> --limit 200`. List the missing ones in the confirmation
   below; they are created with `gh label create <name> --repo <owner/repo>` only after the
   person confirms.
5. Confirm: show the full list — title, labels to use, labels to create — and ask with one
   `AskUserQuestion` call, header `Create`: `Create now`, `Edit the list`, `Cancel`. Run nothing
   before `Create now`.
6. Run, after `gh auth status` succeeds:
   ```
   gh issue create --repo <owner/repo> --title "<title line of the body file>" --body-file <run-folder>/issues/<file>.md --label review-finding --label severity:<level>
   ```
   Report each URL. If one call fails, report it and continue with the rest. Record the issue
   URLs in the run folder (`issues/created.txt`).
7. Without `gh`, or without authentication: print the commands in one fenced block and run
   nothing. The body files are already in `issues/`.

The title comes from the first line of the body file, which `review_tool.py issues` writes as
`[<severity>] <title>`; pass it quoted as one argument. Never put body text on the command line:
reviewed code can hold backticks, `$` and quotes, and `--body-file` keeps them out of the shell.

## PR summary comment

When the scope is a PR, offer one summary comment (no inline comments in this version).

1. Write the comment to `<run-folder>/pr-comment.md`: the assessment, the counts per verdict, one
   line per `confirmed` record (`[<severity>] <title>` — `<path>:<line>`), the coverage gaps, and
   the path of `review.html`.
2. Show it and ask with one `AskUserQuestion` call, header `PR comment`: `Post now`, `Cancel`.
   Post only after the person confirms:
   ```
   gh pr comment <number> --repo <owner/repo> --body-file <run-folder>/pr-comment.md
   ```
3. Without `gh`: print the command and run nothing.
