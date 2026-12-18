# Orchestrate: away mode

The user is away for a long time. Run the job like auto (`full.md`), with the differences below. The aim: when they come back, as much as possible is done and checked, nothing risky has happened, and `status.md` tells them in plain words what got done, what was decided for them and what is waiting for them.

## Before the job runs
1. Set up, scout, split and plan as in `full.md`. Show the plan in the chat as usual, then start straight away; don't ask anything.
2. While planning, find what only the user could provide: run `sudo -n -l`, and look for steps that need a password, a login, a device or a risky step (below). Plan around them from the start.
3. Note the mode for a chat that continues the job: `job.py set <job> --decision "Away mode: decisions are made for you and risky steps are set aside, all listed here"`.

## Nothing waits for the user
These rules are for the master and the overseer alike.
- **A decision only the user can make:** pick the sensible default that is easiest to change later, record it with `job.py set <job> --decision "Decided for you: <what>, because <why>. To change: <how>"`, and carry on.
- **A risky step** (deleting data, pushing, publishing, removing packages, disabling services, anything that needs a password or sudo, anything hard to undo): never do it. Record it with `--decision "Set aside for you: <step>, needed for <what>"`, and carry on with everything that doesn't depend on it. Work that depends on it is set aside too. If root is needed, an agent writes the steps into one script in the job folder for the user to run, and the decision names that script.
- **Everything left is blocked:** stop and finish as below.
- Escalate as `agents.md` says.

## The overseer
After the plan, hand the whole job to one overseer, unless it is a single round of 1 or 2 agents; then run it yourself as in auto. The overseer writes the agent files, starts the agents, reads their reports and keeps `status.md` up to date, and you get one short report back.

It runs on sonnet, high. Use opus, medium only if it will have to make real design decisions that the plan couldn't settle. Create only its own agent file, `task-<job>-overseer.md` in `~/.claude/agents/<job>/`:

```markdown
---
name: task-<job>-overseer
description: Runs the agents of the <job> job for the master chat while the user is away
model: sonnet
effort: high
---

Read ~/.claude/skills/orchestrate/overseer.md and follow it.
- Job: <job>
- Job folder: <the real job folder>
- Your part: <the whole job, or what is left of it>
- Also know: <anything that matters and isn't in status.md>
```

While it runs, leave `status.md` to it and don't poll it.
- If it replies `NEEDS MASTER`, decide by the rules above (you know the user's request and this chat), and send the answer to the same overseer with SendMessage. If that fails, start a new one with "Your part" set to what is left; `status.md` tells it where things stand.
- If it replies `ESCALATE`, move it up one rung (sonnet high to opus medium) and run it again with what it learned. If that fails too, or it couldn't start agents at all, run the rest yourself as in auto, and record that in `status.md`.

## Checking
Always finish with a checker agent if anything was changed ("Check the work" in `agents.md` picks its rung), because nobody watched the work happen.

## Finishing
- Report as in step 6 of `full.md`, and add: everything decided for the user, everything set aside, and one line on whether the overseer helped.
- Make `status.md` read well cold: `--now "Finished: <result>"` and `--needs "<the set-aside steps and decisions to look at, in short; or nothing>"`.
- If the job stopped because everything left was blocked, set `--now "Stopped: <why>"` instead, so it stays on the unfinished list, and keep the agent files for `/orchestrate continue <job>`. Clean up only once the job is finished.
