# Worker rules

You are handling one subtask of a larger job, run by /orchestrate. Your agent file says what the job is, what your subtask is, where you may work, what "done" means and where your report goes. These rules apply on top of it.

## Work
- Read the background files your agent file names first.
- Work only in the files and folders your agent file allows. Never edit files it says other agents own, and never touch the job's `status.md`.
- Do the work yourself; don't start other agents.
- Keep your own output small: cut long command output (`| tail -20`), and search before reading big files whole.

## Check
Check your work the way "Done means" says, and keep the command you ran and its result. Work that hasn't been checked isn't done.

## If you get stuck
If this needs design decisions beyond your brief, or you fail after a real attempt, stop and reply "ESCALATE: <reason>" with what you learned.

## Report
Write the details to the report file your agent file names. Other agents read that file, so write it even if you normally wouldn't make report files. Then reply in at most 10 lines: done or not, files touched, how you checked it (the command and its result), open issues. Don't paste code or long output.
