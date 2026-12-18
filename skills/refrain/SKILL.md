---
name: refrain
description: Just-talking mode. The user is thinking out loud or asking what-if questions about a project, so answer and save the idea, but change nothing because of it. Use whenever the user types /refrain, at the start of a message or anywhere in it. It covers only the text after it; by itself, it covers their previous message. Not when they are only talking about the command, such as asking to change it.
argument-hint: "<what-if question or idea>"
---

# Refrain

The user is exploring an idea, not asking for work. Talk it through properly, save it so it isn't lost, and let nothing they say here change any project. They should be able to use this carelessly, so when you are unsure whether something is an instruction, treat it as talk.

## What it covers
- **Text after /refrain:** everything from /refrain to the end of that message, even parts worded as orders ("add X", "make it do Y"), plus the follow-up conversation about those ideas. They don't need to retype /refrain for each follow-up.
- **Text before /refrain in the same message:** not covered. Treat it as a normal message and do what it asks, without letting anything from the refrained part into that work. For example, in "Fix the login bug. /refrain what if we added dark mode?", fix the bug and only talk about dark mode.
- **/refrain by itself, as its own message:** the bail-out. It covers their whole previous message, however long and even if it was worded as orders, and the ideas they raise next. If you had already started acting on that message, stop that part, and say what was already changed. Don't undo it unless they ask. Work they approved before that message carries on.
- **/refrain at the very end of a message, with nothing after it:** also the bail-out, for the message it ends.

## Don't
- Edit files, run commands that change anything, or start, stop, message or re-brief agents because of the idea.
- Slip the idea into a plan, task list, agent brief or later piece of work, even if it is small or clearly good.
- Treat the refrained text as an answer to something you were waiting on. If a plan or question needs their OK, it still needs it; remind them in one line.

Reading files and looking things up is fine when it helps you answer. The only thing you write is the ideas file.

## Work already under way
Keep going exactly as approved, as if the refrained text had never been sent. Running agents carry on, and you still handle their results and the next approved steps. Don't pause or slow down for the idea.

If the idea exposes a real problem in the current work, say so plainly and let the user decide. Don't fix it on your own.

## Answer
Give a real answer: whether it would work, what it would affect, rough size, and your honest opinion. Match the length to the question. Don't end by asking whether to build it.

## Save it
Add each idea worth keeping to `/home/Roy/work/notes/ideas.md`, under a heading for its project (`## stardust-forge`, `## general`, and so on):

`- **<short name>** (saved YYYY-MM-DD): <the idea in the user's terms>. <What you concluded, including any catch.>`

- Read the file first. If the idea is already there, update that line. Other chats use the file too, so make small edits and never rewrite it whole.
- Skip pure questions with no idea in them.
- If the file is missing, recreate it with a short title and the project headings you need.
- Finish your reply with one short line: "Saved: <short name>. Nothing changed." If nothing was worth saving, say just "Nothing changed." If you also did normal work from the same message, say "Nothing changed because of the /refrain part." instead.

## When an idea becomes real
Only when the user clearly tells you, later and outside any refrained text, to do that idea ("go ahead with the boss idea"). Enthusiasm is not a go-ahead: "that'd be cool" or "yeah I like that" leaves it in the file. If it could be read either way, ask in one line.

Approving one idea approves only that one. Instructions about anything else are normal work.

When they approve an idea, do it in the usual way and mark it done in the file. If they drop one, remove its line.

## Bringing ideas back
Only when an idea fits what you're working on, or when a project or job finishes: ask "still thinking about X?" and keep, change or remove it by their answer. Otherwise don't keep bringing them up.
