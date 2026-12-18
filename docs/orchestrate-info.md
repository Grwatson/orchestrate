# What /orchestrate does

As of 2026-12-18. The skill itself is in ~/.claude/skills/orchestrate/; if this note and the skill ever disagree, the skill wins.

## The skill's files
The skill is split so that each chat reads only what it needs:
- SKILL.md: read for every job. Ground rules, tiny and small jobs, the rung table.
- full.md: also read for the full process. Setup, scout, plan, report, start and continue.
- agents.md: also read for the full process, by the master and the overseer. Splitting, agent files, escalating, checking.
- guided.md: also read in guided mode. The five stops.
- away.md: also read in away mode. The overseer, and how nothing waits for you.
- worker.md: read by every worker agent. The rules all workers share.
- overseer.md: read by an overseer (away mode only).
- job.py (job folders and status.md) and cleanup.py (deleting agent files and jobs).
- Backups: ~/.claude/backups/orchestrate-2026-12-18/ (before the split), orchestrate-2026-12-18-before-away/ (before away mode) and orchestrate-2026-12-18-before-flags/ (before the `;` flags).

## How to start it
Flags first, ended with `;`, then the job:
`/orchestrate away start 'site redesign' keep-agents; rebuild the landing page`

The flags, in any order, each at most once:
- `guided`: you decide at each stop by clicking answers.
- `away`: for long jobs while you're away. Always the full process, an overseer runs the agents, and nothing waits for you.
- Neither: auto, which picks the size of job by itself (see below).
- `start <name>`: starts a job with the name you choose (one word, or several in quotes), always with the full process. If no job follows the `;`, it asks what the job is.
- `continue <name>`: picks up an earlier job. Without a name, it lists unfinished jobs to pick from. Text after the `;` is added to the job (written under Decisions), and a mode flag switches the mode from then on.
- `keep-agents`: keeps the job's agent files at the end instead of deleting them. Rarely needed.

How it reads it:
- Only the first `;` counts; any later one belongs to the job.
- No flags before the `;`: the whole text is the job, so a job can contain a `;`.
- A word before the `;` that isn't a flag (a typo like `gided`): it asks what you meant instead of guessing. Same for `start` and `continue` together.
- Without a `;`: flags alone work (`/orchestrate continue night-project`), and a leading mode word or `start <name>` / `continue <name>` still works as before. `keep-agents` only works before a `;`.

Also:
- `/cleanup [<job name>]`: a separate command. Deletes a job's folder completely (status.md, reports, the link in ~/work/jobs, any agent files left). Without a name, it picks the job this chat runs; if that's unclear, it asks. It asks first if the job isn't finished.

Run it only from a project folder (~/projects/<name>) or from ~/work. Anywhere else, it says so and asks before going on.

## Ground rules
- The master (the chat you typed /orchestrate in) plans, gives orders and keeps you posted. Agents read the project, build, test and fix.
- It leaves its own model and thinking level alone; you picked them.
- Always given to an agent:
  - changing the contents of any file, even one line
  - running tests, builds or the app
  - searching a project, or reading more than two short files
  - looking around another machine or a running service (ssh, logs, systemctl)
- Between agent rounds, the master may run up to 3 one-line commands itself, output cut to about 20 lines. They are only for moving, copying, linking or making folders and files, and quick checks. A fourth goes to an agent. Writing agent files, running job.py and reading the skill's own files don't count.

## Modes
- auto (default): shows the plan, then runs everything through to the final report without stopping. Lists the choices it made at the end.
- guided: only if you ask for it. You decide by clicking answers at five stops:
  1. before the plan (1-3 questions about the job, if anything is really open)
  2. after the plan: split, models, then "anything to add?"
  3. after the first working piece, on a build with several parts
  4. after each later round: continue / change something / stop here
  5. before any agent moves up to opus
- away: only if you ask for it, by name or by saying you'll be gone a long time. Like auto, but built to run without you:
  - one overseer runs the agents, so the master's chat stays small over many rounds
  - your decisions: it picks the default that's easiest to change later and writes it under Decisions as "Decided for you", with how to change it
  - risky steps: never done; written under Decisions as "Set aside for you", and everything that depends on them waits too (root steps go into one script for you to run)
  - always ends with a checker, because nobody watched
  - when done, Now says Finished and Needs you lists what to look at; if everything left was blocked, Now says Stopped, the job stays unfinished and its agent files are kept for /orchestrate continue
- In auto and guided it asks before risky steps (deleting data, pushing, publishing, removing packages, disabling services), and stops if it's blocked on something only you can do.
- There is no manual ("prompts only") mode any more.

## Three sizes of job
1. Tiny (every mode): the whole job is about 3 single-line commands at most, obvious and easy to undo. Example: moving a folder and leaving a link (mv + ln -s). The master runs them itself: no agent, job folder or status.md.
   - Hard limits: one line per command, no scripts or heredocs, never changing a file's contents (not even a one-line sed), and no reading files to work out what to do, apart from one quick ls.
   - If anything surprises it, or it needs more, it stops and hands the rest to an agent.
   - The trap it is told to avoid: "just one more small thing", until the master is doing workhorse work and using up too much usage. It doesn't take the first extra step.
   - Deleting still needs your OK.
2. Small (auto only): one or two files, an obvious approach, but more than one-line commands. The master says it's a small job and which model and effort it picked, runs one agent on the cheapest rung that should work, and reports back. No job folder or plan. If the agent fails or the job turns out bigger, it switches to the full process.
3. Full process: anything bigger, or when you ask for guided or away mode, a plan or several agents, start a named job, or continue a job.

When the size is unclear in auto mode, it tries the small path first and switches to the full process if the job turns out bigger. It goes straight to the full process only when a mistake would be hard to undo.

## Chain of command
- You talk to the master. The master runs on the model and thinking level you picked, the most expensive one in the job, so it stays hands-off: everything it reads lands in its chat and gets re-read on every later turn.
- auto and guided: no overseer. The master writes the agent files, runs every round and reads the short reports itself. You're around, so it can ask you directly.
- away: after the plan, the master hands the whole job to one overseer on sonnet high (unless the job is a single round of 1 or 2 agents). The overseer writes the agent files, starts the agents, reads their reports and keeps status.md up to date. The master gets one report of at most 15 lines.
  - The overseer decides things for you by the away rules. Only if the plan turns out wrong, or it needs over half as many agents again as planned, does it stop with NEEDS MASTER; the master decides and sends the answer back.
  - If the overseer fails, it moves up to opus medium once; after that the master runs the rest itself.
- Workers do the actual reading, building and testing. Each one checks its own part, writes a report file and replies in at most 10 lines.
- Why only away: with short agent files and 10-line reports, an overseer's fixed cost usually outweighs what it saves the master. It pays off on long jobs with many rounds, where the master's chat would otherwise grow until it is compacted.
- Tested on 2026-12-18: an agent can start its own agents, so overseers work. Every agent costs about 30k tokens before doing any work, even on haiku, which is why the master doesn't split jobs too finely.

## The full process
1. Set up: job.py makes the job folder and status.md, and opens status.md in VS Code.
   - In a project folder, the job goes in ~/projects/<name>/jobs/<job>, kept out of git, with a link in ~/work/jobs.
   - In ~/work, it goes in ~/work/jobs/<job>.
   - status.md is your view of the job. Only job.py changes it, in plain words, and it leaves your own edits alone.
2. Understand: a scout (sonnet medium) reads the project, changes nothing, writes reports/scout.md and replies in at most 15 lines. Skipped if the master already knows the project from the chat.
3. Split: usually 1-5 subtasks. As independent as possible, each brief self-contained, never two agents on the same file. Closely related small tasks go to one agent, because every agent has a fixed startup cost.
4. Pick the rung: the cheapest model and effort expected to succeed.
   - 1 haiku low: lookups, listing, renames, running a command
   - 2 haiku medium: simple single-file edits
   - 3 sonnet low: clear coding changes with an obvious approach
   - 4 sonnet medium: typical features, known bugs, tests, docs (the default)
   - 5 sonnet high: multi-file changes, unclear bugs, building from a spec, checking work
   - 6 opus medium: when sonnet high isn't enough
   - 7 opus high: open-ended design, security review, hard algorithms
   - 8 opus xhigh: the hardest reasoning
   Effort goes up before the model does. Size alone is no reason for opus. Fable and max effort are used only if you ask.
5. Overseer: away mode only, as in "Chain of command" above. It runs on sonnet high, or opus medium if it has to make real design decisions.
6. Agent files: one per agent in ~/.claude/agents/<job>/. Each holds only its own task, scope and what "done" means, and points to worker.md for the shared rules. Each agent writes its own report file and replies in at most 10 lines.
7. Plan and run: the full plan goes in status.md. The chat gets a short version: one line per agent (what it does, model and effort, what it runs with and after) and a reason only for agents above sonnet high. Independent agents run in parallel. The master doesn't poll them or redo their work. You can run any agent yourself with @task-<name>.
8. Escalate: a failed agent goes up one rung, with what was learned, never re-run on the same rung.
9. Check: every agent shows how it checked its own part. A checker agent runs if more than one agent changed things or a mistake would matter. It runs on sonnet medium (run the build or tests, compare with your request), on sonnet high if agents changed the same feature or shared interfaces or there are no tests, and on opus high only if a mistake could cause a security problem or lose data.
10. Report: what got done, a table of agents and results, how it was verified, and in away mode what was decided for you, what was set aside and whether the overseer helped. status.md is marked Finished. Then it deletes the job's agent files by itself, unless you ended the request with keep-agents. The job folder, status.md and reports stay until you type /cleanup. If ideas.md has open ideas for the project, it asks you about them.

## Start and continue
- start: uses your name for the job (lowercase with dashes), in the folder you're in, always with the full process. Mode is auto unless you say guided or away. If the name is taken, it asks for another name or offers to continue that job.
- continue: never two chats on one job; if the old chat may still be working, it asks first. It takes the job over, reads status.md and carries on in the same mode. Agents left marked as running get checked by an agent before being re-run.
- If a chat gets compacted, it rereads status.md. You can also carry on in a fresh chat with /orchestrate continue <job>.

## System access
- Agents edit files and run commands as you, without approval prompts.
- Agents have no sudo. Anything that needs root is collected into one script for you to run first.
- It asks before removing packages, disabling services or anything hard to undo; in away mode it sets those aside instead.
