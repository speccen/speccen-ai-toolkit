---
name: start
description: Start (or resume) a speccen workflow — shortcut to the governing workflow skill.
argument-hint: "[--mode interactive|guided|supervised|autonomous|factory] [--brief <issue-url|file>] ['<feature-name>'] — all optional except --brief with factory; the workflow asks for anything missing, except in factory"
---

Start the speccen workflow.

Load the governing workflow skill, `sdd-governing-workflow`
(`skills/sdd/sdd-governing-workflow/SKILL.md` in this plugin), and follow its **Session Start
Protocol** from Step 1 — resolve the bundle via the structured question set, then proceed
under the governing skill's orchestration.

This command is only a shortcut: the governing skill is the single source of truth for how
the workflow starts, decides new-vs-resume, and runs. Do not duplicate or reinterpret its
logic here — defer to it entirely. If `$ARGUMENTS` contains a feature name, pass it through so
the Session Start Protocol can skip that question. If `$ARGUMENTS` contains `--mode <value>`, pass it
through too: it answers the Mode question when a bundle is created; the Session Start Protocol
refuses a value it does not accept, and ignores a different mode on resume. If `$ARGUMENTS` contains `--brief <issue-url | file>`, pass it through too: with `--mode
factory` it is the request, and the run asks no question (governing skill → **Factory**); with another
mode it is reported in one line and ignored.
