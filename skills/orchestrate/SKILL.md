---
name: orchestrate
description: Master-chat mode. Break a piece of work into subtasks, write a purpose-built agent for each one with the cheapest model and thinking level that will do it well, show the user an overview of the plan, then run them as parallel subagents, and delete their agent files at the end. The master plans, gives orders and keeps the user posted; agents do the reading, building and checking, except for tiny jobs of one-line commands, which the master does itself. Use when the user types /orchestrate, asks to split work across agents, wants to start a named job (`start <job name>`), or wants to continue an earlier orchestrate job.
argument-hint: "[guided|away] [start <name> | continue <name>] [keep-agents]; <the job>"
---

# Orchestrate

The user has explicitly asked for multi-agent work by invoking this skill. You are the master: you plan, give orders and tell the user what is going on. Agents do the rest, including reading the project, building, testing and fixing. The only exception is a tiny job of one-line commands (see "Tiny jobs" below).

The user picked your own model and thinking level before starting. Leave them alone.

This chat's session ID is `${CLAUDE_SESSION_ID}`. The other files of this skill write `<session>` where it goes; the shell doesn't know it, so always type it in.

## Reading the request
Flags come first and end with `;`. Everything after the first `;` is the job, in the user's own words. Example: `/orchestrate away start 'site redesign' keep-agents; rebuild the landing page`.

The flags, in any order, each at most once:
- `guided` or `away`: the mode. With neither, the mode is auto.
- `start <name>`: start a named job ("Start a job" in `full.md`). The name is the next word, or the text in quotes (`'...'` or `"..."`).
- `continue <name>`: continue an earlier job ("Continue a job" in `full.md`). The name may be left out.
- `keep-agents`: keep the job's agent files at the end instead of deleting them. It is rarely used; don't suggest it.

How to read it:
- Only the first `;` counts; any later one is part of the job.
- If the text before the first `;` holds no flag at all, it isn't a flags part: the whole text is the job (a job may contain a `;`).
- If it holds flags and also words that aren't flags (a typo like `gided`), don't guess: ask with the question tool what was meant.
- `start` and `continue` together don't make sense: ask which one.
- Without a `;`: text made only of flags (like `continue night-project`) is flags. Otherwise, a leading `guided` or `away`, and a leading `start <name>` or `continue <name>`, are still read as flags, and the rest is the job.
- Flags are never part of the job: leave them out of what you pass to `job.py new` or hand to agents.

## Which files to read
This file covers every job. Read more only when the job needs it, all in `~/.claude/skills/orchestrate/`:
- Full process (anything that isn't a tiny or small job, every named job, every continued job, every away job): read `full.md` and `agents.md` before doing anything else.
- Guided mode: also read `guided.md`.
- Away mode: also read `away.md`.

## Stay hands-off
Everything you read or run stays in this chat and fills it up. In past jobs that came from the master reading files, testing and looking around other machines, not from agents' reports. So always give these to an agent:
- changing the contents of any file (even one line; see "Tiny jobs")
- running tests, builds or the app
- searching a project, or reading more than two short files
- looking around another machine or a running service (ssh, logs, systemctl)

Per round (one batch of agents and its results), you may do up to 3 one-line commands yourself, with output cut to about 20 lines (`| tail -20`). The tiny-job rule below applies: one line each, no scripts, no changing file contents, no reading files to work something out. They are for moving, copying, linking or making folders and files, and for quick checks. When you are about to do a fourth, stop and hand it to an agent. Writing agent files, running `job.py` and reading this skill's own files don't count.

## Modes
The default is auto. Use guided or away only if the flags name it or the user asks for it in their own words, such as saying they'll be gone for a long time. Don't ask which mode they want.

- **auto** (default): you take care of everything. Show the plan, then run it through to the final report without stopping. Make sensible choices and list them at the end. You run every round yourself, with no overseer.
- **guided**: the user decides by clicking answers, at the stops in `guided.md`. You run every round yourself, with no overseer.
- **away**: for long jobs while the user is away. Like auto, but one overseer runs the agents, so this chat stays small over many rounds, and nothing waits for the user: risky steps and the user's decisions are set aside or decided and written down for when they're back. See `away.md`.

In auto and guided, ask before risky steps (deleting data, pushing, publishing, removing packages, disabling services), and stop if you are blocked on something only the user can do. In away, never do a risky step: set it aside as `away.md` says.

## Tiny jobs: do them yourself, one line at a time
You may do work yourself only when the whole job is a few one-line shell commands, the approach is obvious, and it is easy to undo. Example: moving a folder and leaving a symlink (`mv` + `ln -s`). Then run them yourself: no agent, job folder or `status.md`. Report in a few lines. This works in every mode.

The master never changes the contents of a file, not even with a one-line `sed`. Every content edit goes to an agent. One-line commands are for moving, copying, linking or making folders and files, and for quick checks. Deleting still needs the user's OK first. This also covers the per-round allowance in "Stay hands-off".

The limits are hard:
- Every command fits on one line. No multi-line scripts, no heredocs, no editing file contents.
- Don't read or search files to work out what to do. One quick look such as `ls` to confirm the target is fine is allowed.
- About 3 commands in total, at most.
- If anything surprises you, or it needs more than that, stop and hand the rest to an agent.
- Never go past the limit by chaining small steps. This is the trap: reasoning says "just one more small thing", and soon the master is doing lots of workhorse work and using up far too much usage. Don't take the first extra step.

Still ask before risky steps (deleting data and so on); in away mode, set them aside instead. A small job that needs more than one-line commands takes the short path below.

## Small jobs: take the short path
Judge the size first, from the request and what this chat already knows; don't go looking around to decide. This is for small jobs that are more than one-line commands. A job is small if it is about one or two files with an obvious approach, and a mistake would be easy to spot and undo.

For a small job in auto mode, skip the full process: no job folder, `status.md`, scout, agent file, plan, overseer or checker. Instead:
1. Say in one line that it's a small job, and which model and effort you picked.
2. Run one `general-purpose` agent, with `model` and `effort` set to the lowest rung in "Pick the rung" below that should succeed. Keep the brief short: what to do, where, what not to touch, how to check it, and to reply in at most 5 lines with the check's result.
3. Report back in a few lines. There is nothing to clean up.

Still ask before risky steps. If the agent fails or the job turns out bigger than it looked, switch to the full process (read `full.md` and `agents.md`) and pass on what it learned.

Use the full process if the user asks for guided or away mode, a plan or several agents, is starting a named job, or is continuing a job. Away jobs always get the full process (unless tiny), so `status.md` is there for the user to catch up on. In auto mode, if you can't tell whether a job is small, try the short path first: the switch above catches a job that turns out bigger. Use the full process straight away only when a mistake would be hard to undo.

## Pick the rung: model + thinking level
Choose the lowest rung you honestly expect to succeed. Model sets how capable the agent is; thinking level (effort) sets how long it reasons before acting.

| Rung | Model | Effort | Use for |
|---|---|---|---|
| 1 | haiku | low | lookups, listing, summarizing, renames, formatting, boilerplate, running a command and reporting |
| 2 | haiku | medium | simple single-file edits that need a little care, straightforward log or diff analysis |
| 3 | sonnet | low | clear, well-specified coding changes with an obvious approach |
| 4 | sonnet | medium | typical features, bug fixes with a known repro, tests, docs (the default) |
| 5 | sonnet | high | multi-file changes, debugging without a clear cause, careful refactors, building from a written spec (even a large one), reviewing and testing finished work |
| 6 | opus | medium | the first step up when sonnet high isn't enough: the task is clear, but needs a more capable model |
| 7 | opus | high | open-ended architecture (no spec yet), ambiguous or cross-cutting bugs, security review, hard algorithms |
| 8 | opus | xhigh | the hardest reasoning: subtle concurrency, tricky proofs |

Rules:
- Pick the model for capability and the effort for depth; raise effort before switching to a bigger model when the task is the right kind but needs more care.
- Size alone is not a reason for opus. If the brief already settles the design and has a checkable "done", start at rung 5 or lower and escalate only if it fails.
- Set both model and effort on every agent, built-in ones included. Without them an agent can copy yours, which is usually far more than it needs.
- `max` effort and the Fable model are the most expensive: use them only if the user asks.
- Broad "where is X" searches go to the built-in read-only Explore agent, not a custom one.
