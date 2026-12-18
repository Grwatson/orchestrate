#!/usr/bin/env python3
"""Job folders and the live status file for /orchestrate.

job.py new SLUG SESSION_ID TITLE [--project NAME|PATH] [--no-open]
                                   make the job's folder and status.md (the user's
                                   request comes from stdin), and open it in VS Code.
                                   Makes the agents folder ~/.claude/agents/SLUG/ and refuses a
                                   name that already has one (like minecraft), has task-SLUG-*
                                   files in it, or has a job folder. The owning chat is stored in
                                   the job folder (.session).
                                   With a project in ~/projects (given, or the one the
                                   current folder is in), the real job folder is
                                   <project>/jobs/SLUG and ~/work/jobs/SLUG is a link to it.
                                   Prints the real folder; use that path in briefs.
job.py plan SLUG                   put the plan from stdin in status.md; its table of agents
                                   becomes an aligned list
job.py set SLUG [options]          update status.md; any mix of:
    --now TEXT         what is happening now (also logged with the time)
    --next TEXT        what happens after that
    --needs TEXT       what the user has to do ("nothing" if nothing)
    --decision TEXT    add a decision (repeatable)
    --agent N STATUS   set the status of agent N in the plan (repeatable)
job.py open SLUG                   open status.md in VS Code
job.py list [--all]                unfinished jobs, newest first (--all: finished ones too),
                                   with the project of each job that lives in one
job.py take SLUG SESSION_ID [--no-open]
                                   continue a job in another chat (updates the owner in the job folder)

Every write also adds a [report] link under each agent whose reports/<agent>.md exists, and
puts scout links on the Details line. They are relative to status.md; the user Ctrl+clicks them.

A job counts as finished once its "Now" line starts with "Finished".

The user reads and edits status.md as plain text, not as a rendered page. So it has no bold
text or tables, and things line up with spaces.
"""
import os, re, shutil, subprocess, sys
from datetime import datetime
from pathlib import Path

AGENTS = Path(os.environ.get("ORCHESTRATE_AGENTS_DIR", Path.home() / ".claude/agents"))
JOBS = Path(os.environ.get("ORCHESTRATE_JOBS_DIR", Path.home() / "work/jobs"))
# Every job is listed in JOBS. A job about one project is really in <project>/jobs/<job>,
# and JOBS/<job> is a link to it, so all other commands work the same for both kinds.
PROJECTS = Path(os.environ.get("ORCHESTRATE_PROJECTS_DIR") or Path.home() / "projects")

TEMPLATE = """# {title}

- Now:       Getting started
- Needs you: nothing
- Next:      read up on the project, then make a plan
- Details:   each agent's report is linked in the plan once it is ready

## Plan
Not made yet.

## Decisions
None yet.

## Log

## What you asked for
{request}

## Continue in a fresh chat
/orchestrate continue {slug}
"""

# An agent in the plan: "2. running   Draws the menus", with its details on the line below.
AGENT_ROW = re.compile(r"^(\w+)\. +(\S.*?) {2,}(\S.*)$")


def die(msg):
    print(msg)
    sys.exit(1)


def one_line(text):
    return " ".join(text.split())


def stdin_text():
    return "" if sys.stdin is None or sys.stdin.isatty() else sys.stdin.read().strip()


def check_slug(slug):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", slug):
        die(f"bad job name {slug!r}: use lowercase letters, digits and dashes")


def status_file(slug):
    check_slug(slug)
    link = JOBS / slug
    f = link / "status.md"
    if not f.is_file():
        if link.is_symlink() and not link.exists():
            die(f"the job folder of {slug!r} is gone (broken link {link} -> {os.readlink(link)})")
        die(f"no job called {slug!r}; run: job.py list --all")
    return f.resolve()  # the real path, so VS Code shows the file under its project


def project_of(path):
    """Name of the project folder that holds this path, or None."""
    try:
        parts = Path(os.path.realpath(path)).relative_to(os.path.realpath(PROJECTS)).parts
    except ValueError:
        return None
    return parts[0] if parts else None


def find_project(arg):
    """The project folder for --project (a name or a path), or for the current folder if none given."""
    if arg is None:
        name = project_of(Path.cwd())
        return PROJECTS / name if name else None
    path = Path(arg).expanduser()
    if not path.is_absolute() and "/" not in arg:
        path = PROJECTS / arg
    name = project_of(path)
    if not name or not (PROJECTS / name).is_dir():
        die(f"{arg!r} is not a project in {PROJECTS}; nothing changed")
    return PROJECTS / name


def hide_jobs(project):
    """Keep jobs/ out of the project's git status, locally (not in .gitignore)."""
    if not (project / ".git").exists():
        return
    try:
        out = subprocess.run(["git", "-C", str(project), "rev-parse", "--git-path", "info/exclude"],
                             capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return
    if out.returncode:
        return
    exclude = Path(out.stdout.strip())
    if not exclude.is_absolute():
        exclude = project / exclude
    old = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
    if "jobs/" not in (l.strip() for l in old.splitlines()):
        exclude.parent.mkdir(parents=True, exist_ok=True)
        exclude.write_text(old + ("" if not old or old.endswith("\n") else "\n") + "jobs/\n", encoding="utf-8")


def read(f):
    return f.read_text(encoding="utf-8")


def write(f, text):
    # Written in place, so an editor that has the file open picks up the change.
    f.write_text(text, encoding="utf-8")


LINK_LINE = re.compile(r"^\s+\[report\]\(reports/[^)]*\)\s*$")


def add_links(text, folder):
    """Put a [report] link under the details of each agent that has a report; fix the Details line."""
    reports = folder / "reports"
    m = re.search(r"^## Plan\n", text, re.M)
    if m:
        following = re.search(r"^## ", text[m.end():], re.M)
        end = m.end() + following.start() if following else len(text)
        lines = [l for l in text[m.end():end].split("\n") if not LINK_LINE.match(l)]
        out, i = [], 0
        while i < len(lines):
            out.append(lines[i])
            row = AGENT_ROW.match(lines[i])
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            if row and nxt.startswith(" ") and nxt.strip():
                name = nxt.split("|")[0].strip()
                if re.fullmatch(r"task-[\w.-]+", name) and (reports / f"{name}.md").is_file():
                    out += [nxt, f"{nxt[:len(nxt) - len(nxt.lstrip())]}[report](reports/{name}.md)"]
                    i += 1
            i += 1
        text = text[:m.end()] + "\n".join(out) + text[end:]
    scouts = sorted(p.stem for p in reports.glob("scout*.md") if re.fullmatch(r"scout(-[\w.-]+)?", p.stem))
    value = ", ".join(f"[{n}](reports/{n}.md)" for n in scouts) or "each agent's report is linked in the plan once it is ready"
    return re.sub(r"^- Details:.*$", lambda _: f"- {'Details:':<10} {value}", text, count=1, flags=re.M)


def write_job(f, text):
    write(f, add_links(text, f.parent))


def set_line(text, label, value):
    pattern = re.compile(rf"^- {re.escape(label)}:.*$", re.M)
    if not pattern.search(text):
        die(f"status.md has no '{label}' line any more; nothing changed")
    return pattern.sub(lambda m: f"- {label + ':':<10} {one_line(value)}", text, count=1)


def section(text, name):
    """Start and end of a section's body. The request is quoted, so it can't hold a heading."""
    m = re.search(rf"^## {re.escape(name)}\n", text, re.M)
    if not m:
        die(f"status.md has no '{name}' section any more; nothing changed")
    following = re.search(r"^## ", text[m.end():], re.M)
    return m.end(), m.end() + following.start() if following else len(text)


def add_log(text, entry):
    start, _ = section(text, "Log")
    return f"{text[:start]}- {datetime.now():%b %d %H:%M} {one_line(entry)}\n{text[start:]}"


def add_decision(text, decision):
    start, end = section(text, "Decisions")
    body = text[start:end].strip()
    body = "" if body == "None yet." else body + "\n"
    return f"{text[:start]}{body}- {one_line(decision)}\n\n{text[end:]}"


def align(lines):
    """Line up the agents in a plan: number, status, task, and the details under the task."""
    rows = [m for m in map(AGENT_ROW.match, lines) if m]
    if not rows:
        return lines
    number_width = max(len(m[1]) for m in rows) + 2
    status_width = max(8, *(len(m[2]) for m in rows)) + 2
    out, in_row = [], False
    for line in lines:
        m = AGENT_ROW.match(line)
        if m:
            out.append(f"{m[1] + '.':<{number_width}}{m[2]:<{status_width}}{m[3]}")
        elif in_row and line.startswith(" ") and line.strip():
            out.append(" " * (number_width + status_width) + line.strip())
        else:
            out.append(line)
        in_row = bool(m) or (in_row and line.startswith(" "))
    return out


def table_to_list(body):
    """Turn the plan's table into a list, because a wide table is hard to read as plain text."""
    out, header = [], None
    for line in body.split("\n"):
        if not line.strip().startswith("|"):
            header = None
            out.append(line)
            continue
        cells = [one_line(cell) for cell in line.strip().strip("|").split("|")]
        if header is None:
            header = [cell.lower() for cell in cells]
            if not {"#", "does", "status"} <= set(header):
                die("the plan's table needs the columns #, Does and Status; nothing changed")
            continue
        if all(re.fullmatch(r":?-+:?", cell) for cell in cells) and len(cells[0]) > 1:
            continue
        if len(cells) != len(header):
            die(f"this plan row doesn't have {len(header)} cells; nothing changed: {line.strip()}")
        row = dict(zip(header, cells))
        if not re.fullmatch(r"\w+", row["#"]) or not row["does"]:
            die(f"this plan row needs a plain number and a task; nothing changed: {line.strip()}")
        details = [f"{name} {row[name]}" if name in ("runs with", "after") else row[name]
                   for name in header if name not in ("#", "does", "status") and row[name] not in ("", "-")]
        out.append(f"{row['#']}. {row['status'] or 'waiting'}  {row['does']}")
        if details:
            out.append("  " + " | ".join(details))
    return "\n".join(align(out))


def set_agent(text, number, status):
    start, end = section(text, "Plan")
    lines = text[start:end].split("\n")
    for i, line in enumerate(lines):
        m = AGENT_ROW.match(line)
        if m and m[1] == number:
            lines[i] = f"{number}. {one_line(status) or 'waiting'}  {m[3]}"
            return text[:start] + "\n".join(align(lines)) + text[end:]
    die(f"the plan has no agent {number!r}; nothing changed")


def show(f):
    """Open the file in the editor area, but only if this chat runs inside VS Code.

    This takes the keyboard focus. Anything the user is typing then lands in the file, and
    VS Code stops refreshing a file with unsaved edits. So only call it right after the
    user has started or continued a job, never on later updates.
    """
    inside = os.environ.get("CLAUDE_CODE_ENTRYPOINT") == "claude-vscode" or os.environ.get("TERM_PROGRAM") == "vscode"
    if inside and shutil.which("code"):
        try:
            done = subprocess.run(["code", "--reuse-window", str(f)], stdin=subprocess.DEVNULL,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
            if done.returncode == 0:
                print("opened status.md in VS Code")
                return
        except (OSError, subprocess.TimeoutExpired):
            pass
    print(f"could not open status.md in VS Code, so link it for the user: {f}")


def new(slug, session, title, project=None, no_open=False):
    check_slug(slug)
    if not session.strip():
        die("no session ID given")
    project = find_project(project)
    link = JOBS / slug
    job = project / "jobs" / slug if project else link
    agents = AGENTS / slug
    if os.path.lexists(agents):
        taken = sorted(p.name for p in agents.glob(f"task-{slug}-*")) if agents.is_dir() else []
        die(f"{slug!r} is already used by the agents folder {agents}" + (f" ({', '.join(taken[:3])})" if taken else "") + "; pick another name")
    if os.path.lexists(link) or job.exists():
        die(f"{slug!r} is already used; pick another name")
    request = stdin_text() or "(not written down)"
    quoted = "\n".join(f"> {line}".rstrip() for line in request.splitlines())
    agents.mkdir(parents=True)
    (job / "reports").mkdir(parents=True)
    (job / ".session").write_text(session.strip() + "\n")
    if project:
        hide_jobs(project)
        JOBS.mkdir(parents=True, exist_ok=True)
        link.symlink_to(job)
    f = job / "status.md"
    write_job(f, add_log(TEMPLATE.format(title=one_line(title), slug=slug, request=quoted), "Job started"))
    print(f"agent files: {agents} (task-{slug}-<n>.md)\njob folder:  {job}" + (f"\nproject:     {project.name} (listed in {link})" if project else ""))
    if not no_open:
        show(f)


def plan(slug):
    f = status_file(slug)
    body = stdin_text()
    if not body:
        die("no plan on stdin; nothing changed")
    if re.search(r"^## ", body, re.M):
        die("the plan can't contain '## ' headings; nothing changed")
    body = table_to_list(body)
    text = read(f)
    start, end = section(text, "Plan")
    write_job(f, add_log(f"{text[:start]}{body}\n\n{text[end:]}", "Plan written"))
    if not any(map(AGENT_ROW.match, body.split("\n"))):
        print("warning: the plan has no table of agents, so 'set --agent' won't work")
    print("ok")


def update(slug, args):
    f = status_file(slug)
    text, labels, i = read(f), {"--now": "Now", "--next": "Next", "--needs": "Needs you"}, 0
    if not args:
        die("nothing to set")
    while i < len(args):
        option, values = args[i], args[i + 1:i + (3 if args[i] == "--agent" else 2)]
        if option not in (*labels, "--decision", "--agent"):
            die(f"unknown option {option!r}; nothing changed")
        if len(values) < (2 if option == "--agent" else 1):
            die(f"{option} is missing a value; nothing changed")
        if option == "--agent":
            text = set_agent(text, *values)
        elif option == "--decision":
            text = add_decision(text, values[0])
        else:
            text = set_line(text, labels[option], values[0])
            if option == "--now":
                text = add_log(text, values[0])
        i += 1 + len(values)
    write_job(f, text)
    print("ok")


def now_line(f):
    m = re.search(r"^- Now:(.*)$", read(f), re.M)
    return m.group(1).strip() if m else "unknown"


def list_jobs(everything):
    files = sorted((f for f in JOBS.glob("*/status.md") if f.is_file()), key=lambda f: f.stat().st_mtime, reverse=True)
    rows = [(f, now_line(f)) for f in files]
    rows = [(f, now) for f, now in rows if everything or not now.lower().startswith("finished")]
    for f, now in rows:
        project = project_of(f)
        where = f"  [{project}]" if project else ""
        print(f"{f.parent.name}{where}  (last change {datetime.fromtimestamp(f.stat().st_mtime):%b %d %H:%M})  {now}")
    if not rows:
        print("no jobs" if everything else "no unfinished jobs")


def take(slug, session, no_open=False):
    f = status_file(slug)
    if not session.strip():
        die("no session ID given")
    (f.parent / ".session").write_text(session.strip() + "\n")
    write_job(f, add_log(read(f), "Continued in a fresh chat"))
    print(f"status file: {f}\nagent files: {AGENTS / slug} (task-{slug}-<n>.md)")
    if not no_open:
        show(f)


USAGE = ("usage: job.py new SLUG SESSION_ID TITLE [--project NAME|PATH] [--no-open] | plan SLUG | "
         "set SLUG [--now T] [--next T] [--needs T] [--decision T] [--agent N STATUS] | open SLUG | "
         "list [--all] | take SLUG SESSION_ID [--no-open]   (details: job.py help)")


def main(a):
    command, rest = (a[0], a[1:]) if a else ("", [])
    if command == "new":
        project, no_open, args = None, False, []
        while rest:
            arg, rest = rest[0], rest[1:]
            if arg == "--no-open": no_open = True
            elif arg == "--project" and rest: project, rest = rest[0], rest[1:]
            else: args.append(arg)
        if len(args) != 3:
            print(USAGE)
            return 2
        new(*args, project=project, no_open=no_open)
    elif command == "plan" and len(rest) == 1: plan(*rest)
    elif command == "set" and rest: update(rest[0], rest[1:])
    elif command == "open" and len(rest) == 1: show(status_file(rest[0]))
    elif command == "list" and rest in ([], ["--all"]): list_jobs(bool(rest))
    elif command == "take" and len(rest) in (2, 3) and (len(rest) == 2 or rest[2] == "--no-open"): take(*rest[:2], no_open=len(rest) == 3)
    elif command in ("help", "-h", "--help"): print(__doc__)
    else:
        print(USAGE)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
