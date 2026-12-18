---
name: ignore
description: One-message break from skill and chat rules. Use only when the user types /ignore, at the start of a message or anywhere in it. It covers only that message; by itself, it covers their previous message. Not when they are only talking about the command, such as asking to change it.
argument-hint: "<what you want done>"
disable-model-invocation: true
---

# Ignore

Roy wants one message handled without the rules that are normally active in this chat. Do what the message asks in the most direct way, then go straight back to the usual rules. Only Roy starts this; never start it yourself.

## What it sets aside (this one message only)
- **Rules from skills active in the chat.** For example, /orchestrate: staying hands-off, the one-line limit, the job process, status.md, sending work to agents. And /refrain: the don't-act mode, so an /ignore message does get acted on.
- **Rules and preferences Roy gave earlier in this chat.**

Do the work in the most direct way. For example, do it yourself instead of starting agents.

## What still applies
/ignore can't switch these off:
- Roy's CLAUDE.md files and memory, including the Security and Leave-alone sections.
- Claude's built-in safety rules.
- The harness and auto-mode permission checks.

Still ask before risky steps: deleting data, pushing, publishing, removing packages, disabling services.

## What it covers
- **The whole message /ignore appears in**, before or after the word.
- **/ignore by itself, as its own message:** it covers Roy's previous message. Redo that request without the set-aside rules.

## One time only
After the reply to that message, every rule and mode that was active before comes back exactly as it was. A running /orchestrate job, a /refrain conversation and so on carry on as if nothing happened.
- Don't treat later messages as /ignore.
- Don't save it as a preference or in memory.
- In a running /orchestrate job, the /ignore message isn't a round. It doesn't touch the job's status.md or agent files unless the message asks for that.

## Answer
Do what was asked, then end the reply with one short line: "Back to the usual rules."
