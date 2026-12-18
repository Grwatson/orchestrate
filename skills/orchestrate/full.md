# Orchestrate: the full process

The master's steps for any job that isn't tiny or small. `SKILL.md` still applies (hands-off rules, modes, rungs); `agents.md` covers splitting, agent files, escalating and checking. `<session>` means this chat's session ID, given in `SKILL.md`.

## 1. Set up the job
To continue an earlier job, go to "Continue a job" below. To start a job the user named, see "Start a job".

Where the job goes depends on the folder this chat runs in. The user runs `/orchestrate` only from one project folder (`~/projects/<name>`) or from `~/work`:
- In a project folder (or any folder under it), `job.py` finds the project from the working directory by itself. The real job folder is `~/projects/<name>/jobs/<job>`, and `~/work/jobs/<job>` is only a link to it. It adds `jobs/` to `.git/info/exclude` if the project has a `.git`.
- In `~/work`, the job goes in `~/work/jobs/<job>`.
- Anywhere else, `job.py` would also use `~/work/jobs`, without saying so. So tell the user this chat isn't in a project folder or `~/work`, and ask before going on.

Pick a short job name (lowercase and dashes; if the user named it, see "Start a job") and run:

```bash
python3 -I ~/.claude/skills/orchestrate/job.py new <job> "<session>" "<title>" <<'EOF'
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

### The keep-agents flag
If the user's request ends with `keep-agents` (the very last word, after everything else), keep this job's agent files at the end instead of deleting them in step 6. It is rarely used; don't suggest it. It isn't part of the job description: leave it out of what you pass to `job.py new`, but note it with `job.py set <job> --decision "keep agent files (keep-agents)"`, so a chat that continues the job knows.

## 2. Understand it
Send a scout first, unless you already know the project from this chat or the job needs no background. A scout is a `general-purpose` agent on sonnet, medium effort; for unrelated areas or machines, send one each at the same time. Tell it what the job is and to:
- change nothing, but write what it finds to `reports/scout.md` in the job folder (`scout-<area>.md` if there are several). Later agents read that file, so it has to be written even if the agent normally wouldn't make report files;
- reply in at most 15 lines: which files matter, how to run and test it, risks, and any decisions only the user can make.

If a decision only the user can make blocks the plan, ask once; otherwise use sensible defaults and say what you picked.

Then split the work and pick a rung for each subtask ("Split it" in `agents.md`, "Pick the rung" in `SKILL.md`).

## 3. Decide on an overseer, round by round
An overseer is one agent (sonnet) that runs a round of agents for you: it writes their agent files, starts them, reads their reports and updates `status.md`, and you get one short report back. Everything an agent reports, and every agent file written, otherwise lands in this chat, on your more expensive model, and is re-read on every later turn. So:

- **A round of 3 or more agents (a checker counts) goes to an overseer.** Rounds of 1 or 2 agents you run yourself.
- In auto mode, give it the whole rest of the job if several rounds are left and need no input from the user between them; otherwise one round at a time.
- In guided mode, always one round at a time, and start a fresh overseer for each round, so the user keeps their stops. Decide it the same way; ask about it at stop 2 only if it is a close call.
- If this chat has been compacted and more than one small round is left, hand the rest to an overseer even if the rounds are small.
- Put the decision in the plan, round by round, with a one-line reason.
- Catching yourself doing hands-on work is a different problem. That needs a normal agent, not an overseer.

It runs on sonnet, high. Use opus, medium only if it will have to make real design decisions that the plan couldn't settle. Go higher only if the user asks.

You still write the plan (step 4); the overseer writes the agent files for its part itself, so you only create its own, `task-<job>-overseer.md`:

```markdown
---
name: task-<job>-overseer
description: Runs the agents of the <job> job for the master chat
model: sonnet
effort: high
---

Read ~/.claude/skills/orchestrate/overseer.md and follow it.
- Job: <job>
- Job folder: <the real job folder>
- Your part: <the whole rest of the job, or round N only: which agents>
- Mode: <guided or auto>
- Also know: <anything that matters and isn't in status.md>
```

For a later round with a fresh overseer, edit the "Your part" line (and "Also know") and run it again.

While it runs, it updates `status.md`, so leave that file alone and tell the user to follow along there. If it comes back with `NEEDS USER`, ask the user with the question tool (in auto, answer it yourself unless it is risky or really theirs to decide), then send the answer to the same overseer with SendMessage. If that fails, start a new one; `status.md` tells it where things stand. If it replies `ESCALATE`, move it up one rung (step 5) or, if it couldn't start agents at all, run the round yourself and say so.

## 4. Show the plan and run it
Write the agent files for the rounds you run yourself first ("Create the agents" in `agents.md`). Then put the plan in `status.md`, so the user can read it there while a guided pop-up covers the chat. Send it as a table; `job.py` turns that into an aligned list, so keep the Does column to a few words:

```bash
python3 -I ~/.claude/skills/orchestrate/job.py plan <job> <<'EOF'
Mode: <mode>. Overseer: <per round: yes or no, and why>.

| # | Agent | Does | Model | Runs with | After | Status |
|---|---|---|---|---|---|---|
| 1 | task-<job>-1 | <a few words> | sonnet medium | 2 | - | waiting |
EOF
```

`status.md` holds the full plan, so keep the chat version short:
1. One line per agent: number, name, what it does, model + effort (rung), runs with, after.
2. One line on the overseer decision.
3. A reason only for agents above rung 5, and for opus, why sonnet wouldn't be enough. Don't give token or usage estimates.
4. Where the agent files are (`~/.claude/agents/<job>/`) and that the full plan is in `status.md`. Don't paste briefs, except when the user asks; then give each one in its own copyable code block, headed with the agent name and file path.
5. In the first plan of a job only: the user can run any agent themselves by typing `@task-<name>` in any Claude Code chat; it runs on the model and thinking level in its file.

Then follow the mode: guided asks (stop 2 in `guided.md`), auto runs the agents.

Launch independent agents in one message so they run in parallel; run dependent ones after the ones they depend on. While they run, don't poll them or redo their work. Tell the user in a line or two when something finishes, fails or changes.

## 5. Escalate, check, recount
- Escalate and check as `agents.md` says. An overseer moves from sonnet high to opus medium. If that fails too, stop and tell the user.
- Before each new round, recount for step 3: does this round get an overseer?

## 6. Report and clean up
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
3. Run `python3 -I ~/.claude/skills/orchestrate/job.py take <job> "<session>"`, then read `status.md`.
4. Carry on from where it stopped, in the same mode. Agents marked as running belonged to the old chat and may have been cut off: if one left no report, have an agent check what it got done before re-running it.

If this chat gets compacted, read `status.md` again before going on, and tell the user they can also continue in a fresh chat with `/orchestrate continue <job>`.

## System access (include in briefs when relevant)
- Agents can edit files and run commands as the user without approval prompts.
- Assume agents have no sudo. Before planning, run `sudo -n -l` to check; always use `-n`, so it fails instead of hanging on a password prompt.
- If a job needs root (installing packages, editing /etc or /usr), collect those steps into one script and give it to the user to run with sudo before launching the agents that depend on it.
- Before removing packages, disabling services, or making changes that are hard to undo, the orchestrator asks the user first.
