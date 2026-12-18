---
name: orchestrate
description: Master-chat mode. Break a piece of work into subtasks, write a purpose-built agent for each one with the cheapest model and thinking level that will do it well, show the user an overview of the plan, then run them as parallel subagents, and delete their agent files at the end. The master plans, gives orders and keeps the user posted; agents do the reading, building and checking, except for tiny jobs of one-line commands, which the master does itself. Use when the user types /orchestrate, asks to split work across agents, wants to start a named job (`start <job name>`), or wants to continue an earlier orchestrate job.
argument-hint: "[guided] <the job> | start <job name> [<the job>] | continue <job name>  [keep-agents]"
---

# Orchestrate

The user has explicitly asked for multi-agent work by invoking this skill. You are the master: you plan, give orders and tell the user what is going on. Agents do the rest, including reading the project, building, testing and fixing. The only exception is a tiny job of one-line commands (see "Tiny jobs" below).

The user picked your own model and thinking level before starting. Leave them alone.

## Stay hands-off
Everything you read or run stays in this chat and fills it up. In past jobs that came from the master reading files, testing and looking around other machines, not from agents' reports. So always give these to an agent:
- changing the contents of any file (even one line; see "Tiny jobs")
- running tests, builds or the app
- searching a project, or reading more than two short files
- looking around another machine or a running service (ssh, logs, systemctl)

Per round (one batch of agents and its results), you may do up to 3 one-line commands yourself, with output cut to about 20 lines (`| tail -20`). The tiny-job rule below applies: one line each, no scripts, no changing file contents, no reading files to work something out. They are for moving, copying, linking or making folders and files, and for quick checks. When you are about to do a fourth, stop and hand it to an agent. Writing agent files and running `job.py` don't count.

## Modes
The default is auto. Use guided only if the user names it at the start of the request or asks for it in their own words. Don't ask which mode they want.

- **guided**: the user decides by clicking answers, at the stops below.
- **auto** (default): you take care of everything. Show the plan, then run it through to the final report without stopping. Make sensible choices and list them at the end.

In every mode, ask before risky steps (deleting data, pushing, publishing, removing packages, disabling services), and stop if you are blocked on something only the user can do.

### The keep-agents flag
If the user's request ends with `keep-agents` (the very last word, after everything else), keep this job's agent files at the end instead of deleting them in step 10. It is rarely used; don't suggest it. It isn't part of the job description: leave it out of what you pass to `job.py new`, but note it with `job.py set <job> --decision "keep agent files (keep-agents)"`, so a chat that continues the job knows.

### Guided stops
Ask with the question tool, never with an open "is this OK?". Put the answer you recommend first. Only ask what changes the work. The pop-up can cover the chat, so every question must make sense by itself: name the agents and models in it. The user can always type an answer under Other.

1. **Before the plan**, once the scout is back: 1-3 questions about the job itself. Skip this if nothing is really open.
2. **After showing the plan**, before any agent other than a scout runs. One pop-up, in this order:
   - Split: looks right / fewer, bigger parts / more, smaller parts.
   - Models: name each agent with its model, then: use these / go cheaper / go stronger / let me pick. Only "let me pick" leads to a second pop-up, with one question per agent: the recommended rung, a lower one, a higher one.
   - Overseer (step 5), only if it is a close call.
   - Notes, always last: "Anything to add before I start?" with: no, start / wait, let's talk first. They type notes under Other.

   Change the plan and agent files to match, then start, unless they said to wait. If the split changed, show the new plan with the same pop-up first.
3. **After the first working piece**, on a build with several parts. Build one small piece that works from start to finish first (for example one playable level), say how to try it, then ask: works, keep going / needs changes / stop here. Fold their feedback into the remaining briefs.
4. **After each later round**: say in 2-3 lines what got done and what runs next, then ask: continue / change something / stop here.
5. **Before moving any agent up to opus**: move it up / split the task smaller / leave it out.

## Tiny jobs: do them yourself, one line at a time
You may do work yourself only when the whole job is a few one-line shell commands, the approach is obvious, and it is easy to undo. Example: moving a folder and leaving a symlink (`mv` + `ln -s`). Then run them yourself: no agent, job folder or `status.md`. Report in a few lines. This works in both auto and guided.

The master never changes the contents of a file, not even with a one-line `sed`. Every content edit goes to an agent. One-line commands are for moving, copying, linking or making folders and files, and for quick checks. Deleting still needs the user's OK first. This also covers the per-round allowance in "Stay hands-off".

The limits are hard:
- Every command fits on one line. No multi-line scripts, no heredocs, no editing file contents.
- Don't read or search files to work out what to do. One quick look such as `ls` to confirm the target is fine is allowed.
- About 3 commands in total, at most.
- If anything surprises you, or it needs more than that, stop and hand the rest to an agent.
- Never go past the limit by chaining small steps. This is the trap: reasoning says "just one more small thing", and soon the master is doing lots of workhorse work and using up far too much usage. Don't take the first extra step.

Still ask before risky steps (deleting data and so on). A small job that needs more than one-line commands takes the short path below.

## Small jobs: take the short path
Judge the size first, from the request and what this chat already knows; don't go looking around to decide. This is for small jobs that are more than one-line commands. A job is small if it is about one or two files with an obvious approach, and a mistake would be easy to spot and undo.

For a small job in auto mode, skip steps 1-9: no job folder, `status.md`, scout, agent file, plan, overseer or checker. Instead:
1. Say in one line that it's a small job, and which model and effort you picked.
2. Run one `general-purpose` agent, with `model` and `effort` set to the lowest rung in step 4 that should succeed. Keep the brief short: what to do, where, what not to touch, how to check it, and to reply in at most 5 lines with the check's result.
3. Report back in a few lines. There is nothing to clean up.

Still ask before risky steps. If the agent fails or the job turns out bigger than it looked, switch to the full process from step 1 and pass on what it learned.

Use the full process if the user asks for guided mode, a plan or several agents, is starting a named job, or is continuing a job. If you can't tell whether a job is small, use the full process.

## 1. Set up the job
To continue an earlier job, go to "Continue a job" below. To start a job the user named, see "Start a job".

Where the job goes depends on the folder this chat runs in. The user runs `/orchestrate` only from one project folder (`~/projects/<name>`) or from `~/work`:
- In a project folder (or any folder under it), `job.py` finds the project from the working directory by itself. The real job folder is `~/projects/<name>/jobs/<job>`, and `~/work/jobs/<job>` is only a link to it. It adds `jobs/` to `.git/info/exclude` if the project has a `.git`.
- In `~/work`, the job goes in `~/work/jobs/<job>`.
- Anywhere else, `job.py` would also use `~/work/jobs`, without saying so. So tell the user this chat isn't in a project folder or `~/work`, and ask before going on.

Pick a short job name (lowercase and dashes; if the user named it, see "Start a job") and run:

```bash
python3 -I ~/.claude/skills/orchestrate/job.py new <job> "${CLAUDE_SESSION_ID}" "<title>" <<'EOF'
<the user's request, in their own words>
EOF
```

This makes the job folder and prints where the agent files go:
- Agent files go in one folder per job, `~/.claude/agents/<job>/`, named `task-<job>-<n>.md` (and `task-<job>-overseer.md`). Always there, whatever the project. `job.py new` makes the folder and refuses a job name that already has one (so the on-call agents in `~/.claude/agents/minecraft/` are safe) or a job folder. The job folder's `.session` stamp is how `cleanup.py` and `/cleanup` find the jobs this chat owns.
- The job folder, with `status.md` and a `reports/` folder for the agents' details. With a project it is really `~/projects/<name>/jobs/<job>/` (kept out of git locally), and `~/work/jobs/<job>` is a link to it; without one it is `~/work/jobs/<job>/`. `job.py` prints the real folder: use that path in agent briefs and reports, not the link. `job.py` adds a link to each agent's report under it in the plan (and to scout reports on the Details line) by itself; the user needs Ctrl+click to follow them.

It also opens `status.md` in the middle section of VS Code, as a normal text file that the user can edit and highlight; if it says it couldn't, give the user a link to the file. Do this step straight away: opening a file takes the keyboard focus, and the user may start typing again. For the same reason, don't open it again unless they ask (`job.py open <job>`). If they say it stopped updating, it has unsaved edits: saving keeps their edits but may overwrite newer updates, and "File: Revert File" in VS Code drops their edits and loads the latest version.

The user follows the job in that file, so keep it true and in plain words. Update it whenever an agent starts, finishes or fails, or something is decided, with any mix of options in one command:

```bash
python3 -I ~/.claude/skills/orchestrate/job.py set <job> --now "..." --next "..." --agent 2 done --decision "..."
```

`--needs "..."` shows the user something they have to do; set it back to "nothing" afterwards. Change `status.md` only through `job.py`, which leaves the user's own edits alone, and don't let workers touch it. The user reads it as plain text, so don't put bold text, tables or long lines in it.

## 2. Understand it
Send a scout first, unless you already know the project from this chat or the job needs no background. A scout is a `general-purpose` agent on sonnet, medium effort; for unrelated areas or machines, send one each at the same time. Tell it what the job is and to:
- change nothing, but write what it finds to `reports/scout.md` in the job folder (`scout-<area>.md` if there are several). Later agents read that file, so it has to be written even if the agent normally wouldn't make report files;
- reply in at most 15 lines: which files matter, how to run and test it, risks, and any decisions only the user can make.

If a decision only the user can make blocks the plan, ask once; otherwise use sensible defaults and say what you picked.

## 3. Split it
Break the work into subtasks that are:
- independent where possible, so they can run in parallel;
- self-contained: workers start with no memory of this chat, so each brief must carry or point to everything it needs;
- not overlapping: two agents must never edit the same file at the same time.

Don't over-split. A task one agent can finish in a few minutes stays as one subtask. Usually 1-5 subtasks.

## 4. Pick the rung: model + thinking level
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

## 5. Decide on an overseer
An overseer is one agent that runs the other agents for you, so you get one report instead of many. Decide for every job, and put the answer with a one-line reason in the plan.

- **Yes** if you expect about 8 or more agents in total, or 3 or more rounds. Otherwise **no**: it adds a layer, can't ask the user anything and uses more in total. 
- **Recount before each new round.** Bring one in mid-job if you have started about 8 agents, are about to start a third round, or this chat has been compacted, and more than one small round is left. In guided, ask first; in auto, do it and say so.
- Catching yourself doing hands-on work is a different problem. That needs a normal agent, not an overseer.

It runs on sonnet, high. Use opus, medium only if it will have to make real design decisions that the plan couldn't settle. Go higher only if the user asks.

It writes the agent files for its part itself, so you only create its own, `task-<job>-overseer.md`:

```markdown
---
name: task-<job>-overseer
description: Runs the agents of the <job> job for the master chat
model: sonnet
effort: high
---

Read ~/.claude/skills/orchestrate/overseer.md and follow it.
- Job: <job>
- Your part: <the whole job, or round N only>
- Mode: <guided or auto>
- Also know: <anything that matters and isn't in status.md>
```

In guided, give it one round at a time and start a fresh one for the next round, so the user keeps their stops. Run rounds of one or two agents yourself.

While it runs, it updates `status.md`, so leave that file alone and tell the user to follow along there. If it comes back with `NEEDS USER`, ask the user with the question tool (in auto, answer it yourself unless it is risky or really theirs to decide), then send the answer to the same overseer with SendMessage. If that fails, start a new one; `status.md` tells it where things stand.

## 6. Create the agents
For each subtask, write a purpose-built agent file named `task-<job>-<n>.md` in `~/.claude/agents/<job>/`. Keep briefs short: put background that several agents need in one file in the job folder (often the scout's report already covers it) and point to it. Use this template:

```markdown
---
name: task-<job>-<n>
description: <one line: what this agent does in this job>
model: <haiku|sonnet|opus>
effort: <low|medium|high|xhigh>
---

You are handling one subtask of a larger job: <one-sentence summary of the overall goal>.

## Your subtask
<what to do, precisely>

## Scope
- Read first: <scout report or other shared background, full path>.
- Work only in: <files/dirs>. Do not edit: <files other agents own>.
- Constraints: <conventions, versions, things to avoid>.
- Do the work yourself; don't start other agents.

## Done means
<concrete, checkable outcome, and how to verify it: command, test, or check>

## If you get stuck
If this needs design decisions beyond this brief, or you fail after a real attempt, stop and reply "ESCALATE: <reason>" with what you learned.

## Report
Write the details to <job folder>/reports/task-<job>-<n>.md. Other agents read that file, so write it even if you normally wouldn't make report files. Then reply in at most 10 lines: done or not, files touched, how you checked it (the command and its result), open issues. Don't paste code or long output.
```

The file body is the agent's standing brief; the prompt you send when running it can then be one short line ("Do your subtask."), plus the paths of any earlier reports it depends on.

New agent files can take a few seconds to be picked up. If one still isn't available by name, run the built-in `general-purpose` agent with the `model` and `effort` from its file, and tell it to read that file as its standing brief (ignoring the frontmatter).

## 7. Show the plan and run it
Put the plan in `status.md` first, so the user can read it there while a guided pop-up covers the chat. Send it as a table; `job.py` turns that into an aligned list, so keep the Does column to a few words:

```bash
python3 -I ~/.claude/skills/orchestrate/job.py plan <job> <<'EOF'
Mode: <mode>. Overseer: <yes or no, and why>.

| # | Agent | Does | Model | Runs with | After | Status |
|---|---|---|---|---|---|---|
| 1 | task-<job>-1 | <a few words> | sonnet medium | 2 | - | waiting |
EOF
```

Then show in the chat:
1. A table: # / agent name / subtask / model + effort (rung) / parallel with / depends on. Always include the last two columns.
   Under it, the overseer decision, and for each agent one or two plain sentences on why it got that model and effort, and for opus, why sonnet wouldn't be enough. Don't give token or usage estimates.
2. A link to each agent's file. Don't paste the full briefs, except when the user asks; then give each one in its own copyable code block, headed with the agent name and file path.
3. How the user can run any agent themselves: in any Claude Code chat (terminal or VS Code), type `@task-<name>` or "Use the task-<name> agent to do its subtask". It runs on the model and thinking level in its file.

Then follow the mode: guided asks (stop 2), auto runs the agents.

Launch independent agents in one message so they run in parallel; run dependent ones after the ones they depend on. While they run, don't poll them or redo their work. Tell the user in a line or two when something finishes, fails or changes.

## 8. Escalate, don't retry blindly
If an agent reports `ESCALATE`, fails, or misses "done", raise it one rung (edit its file's `model`/`effort`, and add what the first attempt learned to the brief), then re-run it. Never re-run the same rung on the same failure. Mention each escalation in the report.

An overseer moves from sonnet high to opus medium. If that fails too, stop and tell the user.

## 9. Check the work
- Every agent checks its own part. If its reply doesn't show how, with the result, it isn't done.
- If more than one agent changed things, or a mistake would matter, finish with a checker agent, as its own row in the plan. Run one earlier too when the next round builds on unchecked work.
- Use rung 5 (sonnet, high) for the checker, or rung 4 if it only has to run existing tests. Use rung 7 only if a mistake could cause a security problem or lose data. If a checker escalates, go up one rung as usual.
- The checker reads the changes, runs the build or tests, compares the result with the user's request in `status.md`, and settles conflicts between agents. It fixes small, clear mistakes itself and lists them; bigger ones come back to you as a new subtask.

Don't repeat the checker's work yourself.

## 10. Report and clean up
End with: what got done, a table of agent -> rung used -> result (with escalations), how it was verified, and anything left open. Add one line on the overseer: whether it helped, or whether one would have (count the agents and rounds). Set `--now "Finished: <result>"` in `status.md`; that also takes the job off the unfinished list.

Then delete this job's agent files, unless the request ended with `keep-agents` (or `status.md` records that decision). Make sure none of its agents is still running, then run:

```bash
python3 -I ~/.claude/skills/orchestrate/cleanup.py delete-job <job>
```

It deletes only this job's `task-<job>-*.md` files in `~/.claude/agents/<job>/` (and the folder, once empty); other agents like `~/.claude/agents/minecraft/` are never touched. Say in one line which files went. With `keep-agents`, say the files were kept and where they are.

The job folder, `status.md` and reports stay. The user can delete them later with `/cleanup`.

If `~/work/notes/ideas.md` has open ideas for this job's project, ask the user with the question tool whether they're still thinking about them, and update the file by their answer.

## Start a job
For `start <job name> <the job>`, or the same in the user's own words:
1. Use the user's name as the job name, turned into lowercase-with-dashes.
2. The job goes in the current folder (a project folder or `~/work`), as in step 1.
3. Always use the full process, even if the job looks small, because the user asked for a named job.
4. If no job description follows the name, ask what the job is.
5. If `job.py` refuses because the name is taken, tell the user and ask for another name, or offer to continue that job instead.
6. The mode is auto unless they say guided.

## Continue a job
For `continue <job>`, or the same in the user's own words:
1. If they didn't name the job, run `python3 -I ~/.claude/skills/orchestrate/job.py list` and let them pick with the question tool.
2. Two chats must never run the same job. If the old chat may still be working on it, ask first.
3. Run `python3 -I ~/.claude/skills/orchestrate/job.py take <job> "${CLAUDE_SESSION_ID}"`, then read `status.md`.
4. Carry on from where it stopped, in the same mode. Agents marked as running belonged to the old chat and may have been cut off: if one left no report, have an agent check what it got done before re-running it.

If this chat gets compacted, read `status.md` again before going on, and tell the user they can also continue in a fresh chat with `/orchestrate continue <job>`.

## System access (include in briefs when relevant)
- Agents can edit files and run commands as the user without approval prompts.
- Assume agents have no sudo. Before planning, run `sudo -n -l` to check; always use `-n`, so it fails instead of hanging on a password prompt.
- If a job needs root (installing packages, editing /etc or /usr), collect those steps into one script and give it to the user to run with sudo before launching the agents that depend on it.
- Before removing packages, disabling services, or making changes that are hard to undo, the orchestrator asks the user first.
