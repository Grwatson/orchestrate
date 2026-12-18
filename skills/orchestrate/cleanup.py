#!/usr/bin/env python3
"""Clean up after /orchestrate jobs.

cleanup.py list [SESSION_ID]   show jobs that still have agent files (all, or one chat's)
cleanup.py owned SESSION_ID    show the job folders one chat owns, with their Now line
cleanup.py delete SESSION_ID   delete the agent files of that chat's jobs
cleanup.py delete-job SLUG     delete the agent files of one job by name
cleanup.py remove-job SLUG     delete one job completely: its agent files, its job folder
                               (status.md, reports, .session) and its link in ~/work/jobs

Agent files sit in one folder per job, ~/.claude/agents/<job>/. Only files named exactly
task-<job>-<n>.md (n like 1, 2, 3a) or task-<job>-overseer.md are deleted, and only for a
job that has a job folder in ~/work/jobs; the agents folder is removed once empty. Agents
folders without a job folder (like minecraft/) are never touched.
remove-job only deletes a folder that holds a status.md and is either ~/work/jobs/<job> or
~/projects/<name>/jobs/<job> (reached through the link in ~/work/jobs).
A job's owning chat is the .session file in its job folder.
"""
import os, re, shutil, sys
from pathlib import Path

AGENTS = Path(os.environ.get("ORCHESTRATE_AGENTS_DIR", Path.home() / ".claude/agents"))
JOBS = Path(os.environ.get("ORCHESTRATE_JOBS_DIR", Path.home() / "work/jobs"))
PROJECTS = Path(os.environ.get("ORCHESTRATE_PROJECTS_DIR", Path.home() / "projects"))
SLUG = re.compile(r"[a-z0-9][a-z0-9-]*")

def owner(d):
    try: return (d / ".session").read_text().strip()
    except OSError: return ""

def now_line(d):
    try:
        for line in (d / "status.md").read_text().splitlines():
            if line.startswith("- Now:"): return line[6:].strip()
    except OSError: pass
    return "?"

def job_dirs():
    """Job folders listed in JOBS (links followed, broken ones skipped), by job name."""
    if not JOBS.is_dir(): return []
    return sorted(d for d in JOBS.iterdir() if d.is_dir() and SLUG.fullmatch(d.name))

def agent_files(job):
    pat = re.compile(rf"^task-{re.escape(job)}-([0-9]+[a-z]?|overseer)\.md$")
    d = AGENTS / job
    if d.is_symlink() or not d.is_dir(): return []
    return sorted(f for f in d.iterdir() if pat.match(f.name) and f.is_file() and not f.is_symlink())

def delete(job):
    files = agent_files(job)
    for f in files:
        f.unlink(); print(f"deleted {f}")
    d = AGENTS / job
    if files and not any(d.iterdir()):
        d.rmdir(); print(f"removed empty folder {d}")
    return len(files)

def remove_job(slug):
    if not SLUG.fullmatch(slug): print(f"not a job name: {slug}"); return 2
    entry = JOBS / slug
    if not entry.is_dir(): print(f"no job folder for {slug} in {JOBS}; nothing deleted"); return 1
    real = entry.resolve()
    allowed = real == JOBS.resolve() / slug or (
        real.name == slug and real.parent.name == "jobs" and real.parent.parent.parent == PROJECTS.resolve())
    if not allowed or not (real / "status.md").is_file():
        print(f"{real} doesn't look like a job folder; nothing deleted"); return 1
    delete(slug)
    shutil.rmtree(real); print(f"deleted job folder {real}")
    if entry.is_symlink(): entry.unlink(); print(f"removed link {entry}")
    return 0

def main(a):
    if a[:1] == ["list"] and len(a) <= 2:
        n = 0
        for d in job_dirs():
            files = agent_files(d.name)
            if files and (len(a) == 1 or owner(d) == a[1]):
                n += 1; print(f"{d.name}  (chat {owner(d) or 'unknown'})  {len(files)} agent file(s)")
        if not n: print("no matching jobs with agent files")
    elif a[:1] == ["owned"] and len(a) == 2:
        found = [d for d in job_dirs() if owner(d) == a[1]]
        for d in found: print(f"{d.name}  ({d.resolve()})  Now: {now_line(d)}")
        if not found: print("this chat owns no job folders")
    elif a[:1] in (["delete"], ["delete-job"]) and len(a) == 2 and a[1].strip():
        found = [d for d in job_dirs() if (owner(d) if a[0] == "delete" else d.name) == a[1] and agent_files(d.name)]
        if not found: print("no matching jobs with agent files; nothing deleted"); return 1
        print(f"{sum(delete(d.name) for d in found)} agent file(s) deleted")
    elif a[:1] == ["remove-job"] and len(a) == 2:
        return remove_job(a[1])
    elif a[:1] in (["help"], ["-h"], ["--help"]):
        print(__doc__)
    else:
        print("usage: cleanup.py list [SESSION_ID] | owned SESSION_ID | delete SESSION_ID | "
              "delete-job SLUG | remove-job SLUG   (details: cleanup.py help)"); return 2
    return 0

sys.exit(main(sys.argv[1:]))
