# orchestrate

Roy's `/orchestrate` command for Claude Code, with everything it needs: a master chat splits a job into subtasks, gives each one to an agent on the cheapest model that will do it well, and keeps a live status file.

## What is here
- `skills/orchestrate/`: the command itself (`SKILL.md` and the files it reads, `job.py`, `cleanup.py`)
- `skills/cleanup/`: `/cleanup`, deletes a finished job's folder
- `skills/refrain/`: `/refrain`, saves ideas to `~/work/notes/ideas.md`, which orchestrate asks about when a job finishes
- `skills/ignore/`: `/ignore`, sets orchestrate's rules aside for one message
- `docs/orchestrate-info.md`: what `/orchestrate` does, in plain words. Start here.
- `sync.sh`, `install.sh`: see below

Not here: job folders, reports and ideas. They hold project details and stay on the laptop.

## Saving changes
Claude Code uses the live copy in `~/.claude/skills/`. This repo is a copy of it, so after changing a skill:

    ./sync.sh                        # copy and show what changed
    ./sync.sh push "What changed"    # copy, commit and push

## Restoring, or a new machine
    gh repo clone Grwatson/orchestrate ~/projects/orchestrate
    ~/projects/orchestrate/install.sh

Needs `python3`, `rsync`, `gh` (logged in) and Claude Code. It replaces the live skills, after saving any that differ in `~/.claude/backups/`. To go back to an older version, check out that commit first. `/refrain` has `/home/Roy/work/notes/ideas.md` written into it; change that if the username differs.

## Folders it expects
- `~/work/jobs/`: every job, or a link to it
- `~/projects/<name>/jobs/`: jobs about one project
- `~/.claude/agents/<job>/`: a job's agent files, deleted when it finishes
