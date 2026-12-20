---
name: arch-data-probe
description: Find which data is missing or inconsistent behind a question such as "I don't see invoices for March" — by turning the data store's ontology into testable hypotheses and approved, read-only, aggregate-only queries on SQL Server or PostgreSQL. The agent never writes SQL; a script builds it from declared tables and foreign keys. Results are counts, never row data, and are recorded in .speccen/diagnostics/. Use when asked why data is missing, wrong or not shown.
---

# Data Probe Skill

Answers "which data is missing?" with evidence. It reads the system ontology of the data store,
and the code behind the screen or endpoint the person names, to form hypotheses; plans one round
of aggregate queries that settle them; runs only the queries the person approves; and records
hypotheses, counts and conclusions in a probe record.

Invocation: `/speccen:arch-data-probe [question]`.

---

## Rules that hold in every step

1. **No free SQL.** Write a plan in the format of [references/PLAN.md](references/PLAN.md);
   `scripts/probe.py` builds every statement from names the ontology declares. Never run SQL
   yourself, with any tool, against any database.
2. **Every query is approved before it runs.** Show the SQL that `probe.py check` prints and run
   only the query ids the person approves. A query on a table above 10 million estimated rows
   needs its own confirmation. Never run a round on your own initiative, and never in
   a delegated mode.
3. **Aggregates only.** Results are counts, distinct counts, and min / max of dates and numbers,
   grouped only as [references/PLAN.md](references/PLAN.md) allows. Never ask for, print or
   record row values, and never work around a refusal of `probe.py`.
4. **The connection string is never stored.** It reaches the script only through an environment
   variable (`--conn-env NAME`) or standard input (`--conn-stdin`). The rules of
   `arch-ontology-data-store` apply in full: never in a command-line argument, an `export`, a
   file, a commit, a log, memory or a reply. A string pasted in the conversation goes to standard
   input once, as a quoted heredoc ending in `SPECCEN_CONN_END`.
5. **An ontology is required.** The data store must have an ontology in
   `.speccen/architecture/ontology/data-stores/`. Without one, offer to run
   `/speccen:arch-ontology-data-store` first; if the person declines, stop.
6. **Facts, hypotheses, conclusions.** A hypothesis states its basis — a declared fact or a code
   filter with its file and line. It stays a hypothesis until a result confirms or rules it out.
   A conclusion cites query ids and counts.
7. **Code is read, never changed.** Search the code read-only for the data access behind the
   screen or endpoint the person names, to find its filters (tenant, status, soft delete, date
   window, permissions). Never change code, configuration or data.
8. **Two engines only:** SQL Server and PostgreSQL, as the ontology records them.
9. **Never install a driver without asking.** On exit code 3, name the package and ask; where
   `pip install --user` is refused, propose a virtual environment.

## Asking the person

A multiple-choice question uses the **`AskUserQuestion` tool**: one call, at most four questions,
2–4 options each, headers of at most 12 characters, never an "Other" option of your own. On an
empty answer, or on a host without the tool, ask one short plain-text question per field, and
never proceed on an assumed answer.

---

## Step 1 — Question and setup

Take the question from the arguments; if there is none, ask for it in plain text. Then read
`.speccen/architecture/ontology/index.md` and ask in **one** `AskUserQuestion` call:

- header `Store` — up to three data stores from the index (database name and engine), and
  `Not listed` ("No ontology yet: I'll offer to create one first"). With exactly one data store,
  skip this question and name it in your next message.
- header `Environment` — `Production`, `Test or acceptance`, `Development`. Select Other for a
  name.
- header `Connection` — `Environment variable (Recommended)`, `Paste it here`, `Hidden prompt`,
  as in `arch-ontology-data-store`.
- header `Where` — `A screen or endpoint` ("Select Other and name it"), `Only the data`.

The probe folder is `.speccen/diagnostics/<YYYY-MM-DD>.<name_snake_case>/`, with a short name
derived from the question. Never ask for the folder. A follow-up on the same question continues
its folder with the next round.

For `Production`, recommend a read-only login or a replica, and say that each query runs with a
30-second timeout and at most 50 groups. The login needs permission to read the tables
(`db_datareader`, or `SELECT` on them; in PostgreSQL `pg_read_all_data` or `SELECT` grants).

## Step 2 — Read

Read the ontology as the governing skill's `references/system-ontology.md` describes: index,
the data store's summary (and only the schemas the question touches, if it is split), then the
table pages of the tables the question names and of the tables they depend on. If the person
named a screen or endpoint, search the code read-only for its data access and note each filter
with its file and line (rule 7).

When the codebase has a domain layer (`.speccen/architecture/ontology/domain/<codebase>/`), read the
entity page (`entities/<Entity>.md`) of each entity whose table the question names. Its rules give
ready hypothesis bases, each with its file and line:
- a `visibility` rule: a query filter such as `o => !o.IsDeleted`, which every read applies;
- a soft-delete `side-effect`: a delete that only sets a flag;
- a lifecycle's states and transitions: which status values the code writes, and which operation
  writes them.

When the codebase has a behaviour layer (`.speccen/architecture/ontology/behaviour/<codebase>/`), read the
operation pages (`operations/<Component>.<Operation>.md`) of the operations whose chains reach the question's
table. Their rules give hypothesis bases for data that is never written:
- a `gate` rule: the write happens only when its condition holds;
- a `reject` rule: a guard clause, validator or attribute ends the operation before the write;
- a `route` rule: another branch calls another component, which does not write the table.

A rule stays a basis, not a conclusion, until a query confirms it.

## Step 3 — Plan the round

Write `round-<NN>.plan.json` in the probe folder ([references/PLAN.md](references/PLAN.md)):
hypotheses with their basis, and at most eight queries, each settling one hypothesis. Then run:

```bash
python3 <skill-folder>/scripts/probe.py check <probe-folder>/round-<NN>.plan.json
```

Exit 2 is a plan error: fix the plan as the message says and check again.

## Step 4 — Approval

Show the person the hypotheses and the output of `check` (each query's SQL, parameters and the
estimated rows of its tables) as it is. Ask in one `AskUserQuestion` call, header `Approve`:
`Run all (Recommended)`, `Run some` ("Select Other and list the query ids"), `Change the plan`.
For a query marked `LARGE`, ask for its confirmation separately, naming the table and its
estimated rows.

## Step 5 — Run

Run only the approved ids, with the connection method from Step 1:

```bash
python3 <skill-folder>/scripts/probe.py run <probe-folder>/round-<NN>.plan.json --approve Q1,Q3 [--confirm-large Q3] --conn-env <NAME>
```

For a pasted string, use `--conn-stdin` with the quoted heredoc of `arch-ontology-data-store`.
The script checks that the connected database is the plan's data store and writes
`round-<NN>.results.json` beside the plan.

| Exit | Meaning | What to do |
|---|---|---|
| 0 | Results written | Step 6 |
| 1 | Database error (scrubbed) | Show it; a timeout means the query is too broad: narrow it in a new round |
| 2 | Plan or usage error | Fix the plan or the approval list |
| 3 | Driver missing | Rule 9 |
| 4 | A result would contain a connection-string value | Report it; nothing was written |
| 5 | Connected to a different database than the plan's data store | Ask which environment and connection the person meant |

## Step 6 — Conclude

Add `conclusions` to the plan — per hypothesis `Confirmed: …`, `Ruled out: …` or `Open: …`,
citing query ids and counts — then run `python3 <skill-folder>/scripts/probe.py render
<probe-folder>`, which writes `probe.md` from all rounds. Report in a few lines: what is missing,
the evidence, and what is still open. Do not propose a data fix as a fact; a fix is the person's
decision, and changing data is outside this skill.

If hypotheses stay open, propose the next round (Step 3). Stop when every hypothesis is
confirmed or ruled out, or when the person ends it.

If the durable store's `.speccen/index.md` exists, upsert this probe's one line in its
`## Diagnostics` section — `- [<question>](./diagnostics/<folder>/probe.md) — <rounds> round(s)`
— in the section order of the governing skill's `references/durable-store.md` → Navigation, and
change nothing else in that file. Do not commit; the person decides.

---

## The probe record

```
.speccen/diagnostics/<YYYY-MM-DD>.<name_snake_case>/
├── round-01.plan.json      hypotheses and queries (the agent), conclusions added after the run
├── round-01.results.json   aggregates only (probe.py run)
├── …
└── probe.md                the record, derived from all rounds (probe.py render)
```

`probe.md` has frontmatter (`type: Probe`, `kind: data-probe`, `question`, `environment`,
`data_store`, `rounds`, `description`). A workflow phase may cite it as evidence when the person
adds it to a bundle's `files/`; phases never start a probe (governing skill → Invariant 15).
