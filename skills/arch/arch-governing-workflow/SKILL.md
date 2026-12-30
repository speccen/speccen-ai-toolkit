---
name: arch-governing-workflow
description: Runs the architecture skills in the correct order and keeps the architecture knowledge of a repository up to date. It looks at what is missing, old or open in .speccen/architecture/, proposes one next step with its reason, runs the skill or the update script for that step, and then updates the progress and the start page. Use when asked to start, continue or update the architecture analysis or the system ontology of a codebase, or to show what is missing or old in it. Started by /speccen:arch-start.
---

# Architecture Governing Workflow

Combines the `arch-ontology-*` skills. It finds no information itself: each layer has its own skill, and the rules of that skill stay valid. It gives no
judgement about the architecture; the audit skills do that. There are no phases and no gates: architecture knowledge is never finished, so each run
adds something useful and can be the last one.

Invocation: `/speccen:arch-start`, or this skill by its own name.

## Rules that hold in every step

1. Read `skills/arch/shared-rules.md` before step 1 (in this toolkit: `../shared-rules.md` from this folder). When you cannot read it, say so and stop.
2. **Look with the script, never by scanning the source.**
3. **One step at a time.** Propose one step, and do it only after the person chose it. `--update` is the only exception.
4. **A subject that is left out is never proposed again by you.** When the person asks for it, show the stored reason first, and then go on.
5. Never write `progress.json` by hand; the script does it.

## The arguments

| Argument | Do |
|---|---|
| none | The four steps below |
| a subject, for example `'rules for locks'` | Step 1, then step 3 with this subject. No proposal. See "A subject" |
| `--status` | Only step 1. Show the result and stop. No file changes |
| `--page` | Run `python3 <toolkit>/skills/arch/render_start_page.py --root <repo-root>`, give the path of `index.html`, and stop. Only the start page changes |
| `--update` | See "Update without questions" |

With two options together, an option with a subject, or an unknown option: show this table in short, and stop.

## Step 1 — Look

```bash
python3 <skill-folder>/scripts/next_step.py look --root <repo-root>
```

It writes nothing. `<repo-root>` is the top folder of the repository. Exit code 1 means that a file cannot be used: report the message, and correct
the file together with the person.

## Step 2 — Propose

Say in a few lines what exists, and what is missing, old or open. Then propose the **first** step of the list, with its reason and its kind of work. The
script does not know a time in minutes, so do not invent one. Name the other steps in one line. Say it when a skill is not installed.

Ask with one question: do this step, choose another one, or stop. The person can also give a subject. When the person does not want a step at all, ask for the
reason in one short question, and store it with the values that the script shows behind "to leave it out":

```bash
python3 <skill-folder>/scripts/next_step.py set --root <repo-root> --layer <layer> [--codebase <name>] --name "<subject>" --state "left out" --reason "<reason>"
```

Then look again, and propose the step that is now the first one. When the person stops after this, first run `close` (step 4), so that the start page shows it.

"Not now" is no reason to leave a step out: only go on or stop.

- **No layer yet:** the data store comes first, because the later layers link to its tables. When there is no database, or nobody can connect, leave it out with that
  reason; the components are then the next proposal. When there is more than one codebase, propose to start with the smallest one as a trial.
- **Nothing in the list:** say that all is up to date. Propose one new subject to read, or to stop.

## Step 3 — Run

- **`skill`:** load that skill and follow it. Its questions and its approvals stay. Independent steps, such as the components of two codebases, can run at the same time
  only when the person wants that; they write the same `index.md`, so afterwards run `python3 <toolkit>/skills/arch/ontology_index.py <repo-root>/.speccen/architecture/ontology`.
- **`script`:** run the command that the list shows. It builds the old layers in the correct order and gives the same files as the skills. What it does and its
  exit codes are in `skills/arch/update-architecture.md`. For `--accept-version`, first say that many files will change.
- **`person`:** explain what is wrong in the file and what the choices are. Change the file only after a clear answer. When the list shows an
  entry to complete, an older toolkit built the layers and did not store the source folder. Ask for the source folder, and for the taxonomy file when the entry has a place for it, in
  one question. Then add the entry to `codebases` in `settings.json`, and look again.
- **A proof is gone, and the person wants to do something else first:** that is possible. The rule keeps its mark "check again"; see step 5 of the rules skill, or step 4 of the system map skill.
- **Sentences for the rules:** load the skill of that layer and do only its step "Propose statements". With many rules, take one operation or one entity in each round.

## Step 4 — Close

1. When you read a subject, store it. Use the same name as its `## <subject>` heading in `rules.txt`:
   `python3 <skill-folder>/scripts/next_step.py set --root <repo-root> --layer rules --codebase <name> --name "<subject>" --state done`.
   A subject that is not finished, or that you found and did not read, gets `--state open`.
2. Run `python3 <skill-folder>/scripts/next_step.py close --root <repo-root>`. It adds the read subjects that are missing, and builds the start page.
   When `.speccen/index.md` exists, bring its one `## System ontology` line up to date with the last line of the output, as the skills do. Never create that file.
3. Report in a few lines: what is new, what a person must look at, and the path of `index.html`. Do not commit; the person decides.
4. Look again (step 1), and propose the next step, or stop when the person wants to stop.

## A subject

Look first. Then find the layer for it:

| The person asks for | Layer |
|---|---|
| Tables, columns, keys of a database | data store |
| What a component does or uses; a codebase that is not there yet | components |
| States of data, who can change them | domain |
| What happens in an operation | behaviour |
| Which screen uses an operation, what a component of the frontend uses | frontend |
| Business rules or a meaning, in words of the user | rules, with this subject |
| What a table is for, who owns its content, what a code or a status means, which date makes a row valid | data meaning |
| Which parts the system has, how systems work together, what uses which database or external system | system map |

When a layer that it needs is missing or old, say so, and do that one first. When it fits more than one layer, ask one question. When no skill can do it, say
so, and store the subject as `open` when the person wants to keep it.

## Update without questions

1. Run `python3 <toolkit>/skills/arch/update_architecture.py --root <repo-root>`.
2. Exit code 2 is a problem with the settings or the version. Show the message and the command that it names, and stop. Do not run `--init` or `--accept-version` yourself:
   the person asked for an update without questions, and these two decide more than that.
3. With each other code, run `next_step.py close` as in step 4, show the report, and stop.
