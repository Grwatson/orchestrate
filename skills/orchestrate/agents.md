# Orchestrate: agents

How to split a job, write agent files, escalate and check. Used by the master and by an overseer. Pick each agent's model and effort with "Pick the rung" in `SKILL.md`.

## Split it
Break the work into subtasks that are:
- independent where possible, so they can run in parallel;
- self-contained: workers start with no memory of this chat, so each brief must carry or point to everything it needs;
- not overlapping: two agents must never edit the same file at the same time.

Don't over-split. Every agent costs about 30k tokens before it does any work (its own setup), even on haiku, and then has to read up on the project again. So a task one agent can finish in a few minutes stays as one subtask, and closely related small tasks go to one agent. Usually 1-5 subtasks.

## Create the agents
For each subtask, write a purpose-built agent file named `task-<job>-<n>.md` in `~/.claude/agents/<job>/`. The rules every worker follows (scope, checking, escalating, reporting) are in `worker.md`, so the file holds only what is special to this subtask. Keep it short: put background that several agents need in one file in the job folder (often the scout's report already covers it) and point to it. Use this template:

```markdown
---
name: task-<job>-<n>
description: <one line: what this agent does in this job>
model: <haiku|sonnet|opus>
effort: <low|medium|high|xhigh>
---

Read ~/.claude/skills/orchestrate/worker.md first and follow it.
- Job: <one-sentence summary of the overall goal>
- Report to: <real job folder>/reports/task-<job>-<n>.md

## Your subtask
<what to do, precisely>

## Scope
- Read first: <scout report or other shared background, full path>.
- Work only in: <files/dirs>. Do not edit: <files other agents own>.
- Constraints: <conventions, versions, things to avoid>.

## Done means
<concrete, checkable outcome, and how to verify it: command, test, or check>
```

The file body is the agent's standing brief; the prompt you send when running it can then be one short line ("Do your subtask."), plus the paths of any earlier reports it depends on.

New agent files can take a few seconds to be picked up. If one still isn't available by name, run the built-in `general-purpose` agent with the `model` and `effort` from its file, and tell it to read that file as its standing brief (ignoring the frontmatter).

## Escalate, don't retry blindly
If an agent reports `ESCALATE`, fails, or misses "done", raise it one rung (edit its file's `model`/`effort`, and add what the first attempt learned to the brief), then re-run it. Never re-run the same rung on the same failure. Mention each escalation in the report.

## Check the work
- Every agent checks its own part. If its reply doesn't show how, with the result, it isn't done.
- If more than one agent changed things, or a mistake would matter, finish with a checker agent, as its own row in the plan. Run one earlier too when the next round builds on unchecked work.
- Use rung 4 (sonnet, medium) for the checker: it runs the build or tests and compares the result with the user's request. Use rung 5 (sonnet, high) when agents changed shared interfaces or the same feature, or the work has no tests to run, so the checker has to read the changes closely. Use rung 7 only if a mistake could cause a security problem or lose data. If a checker escalates, go up one rung as usual.
- The checker reads the changes, runs the build or tests, compares the result with the user's request in `status.md`, and settles conflicts between agents. It fixes small, clear mistakes itself and lists them; bigger ones come back as a new subtask.

Don't repeat the checker's work yourself.
