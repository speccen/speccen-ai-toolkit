---
name: arch-start
description: Start (or continue) the architecture analysis of a codebase — shortcut to the governing architecture skill.
argument-hint: "['<subject>' | --status | --page | --update] — optional, one at a time; without an argument the skill proposes the next step"
---

Start or continue the architecture analysis.

Load the governing architecture skill, `arch-governing-workflow`
(`skills/arch/arch-governing-workflow/SKILL.md` in this plugin), and follow it from Step 1.

This command is only a shortcut: the skill is the single source of truth. Do not duplicate or
reinterpret its logic here. Pass `$ARGUMENTS` on as it is: a subject, `--status`, `--page` or
`--update`. The skill gives them their meaning, and refuses an option it does not know.
