---
name: cleanup
description: Delete an /orchestrate job's folder completely (status.md, reports, its link in ~/work/jobs and any agent files left). Use only when the user types /cleanup, with or without a job name. Not when they are only talking about the command.
argument-hint: "[<job name>]"
disable-model-invocation: true
---

# Cleanup

The user typed this to delete a finished job's folder. That is their approval for the job it names: don't ask again, except in the cases below.

## Which job
- **A job name was given:** that job.
- **No name:** the job this chat runs. Find it with:
  `python3 -I ~/.claude/skills/orchestrate/cleanup.py owned "${CLAUDE_SESSION_ID}"`
  If it shows exactly one job, use it. If it shows none or several, run `python3 -I ~/.claude/skills/orchestrate/job.py list` and ask the user which one with the question tool. Never guess.

## Before deleting
- If an agent of that job is still running in this chat, say so and stop.
- If the job's Now line (shown by `owned`, or the `- Now:` line of its status.md) doesn't start with "Finished", say it isn't finished and ask first. Another chat may still be working on it.

## Delete
Run:
`python3 -I ~/.claude/skills/orchestrate/cleanup.py remove-job <job>`

It deletes the job's agent files in `~/.claude/agents/<job>/`, the whole job folder (real folder, also inside a project's jobs/), and the link in `~/work/jobs`. It refuses anything that isn't a job folder with a status.md. It never touches other agents (like `~/.claude/agents/minecraft/`), the project's own files or the project's jobs/ folder itself.

Then tell the user in two or three lines what was deleted.
