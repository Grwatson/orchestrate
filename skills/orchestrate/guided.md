# Orchestrate: guided stops

In guided mode the user decides by clicking answers, at the stops below. Ask with the question tool, never with an open "is this OK?". Put the answer you recommend first. Only ask what changes the work. The pop-up can cover the chat, so every question must make sense by itself: name the agents and models in it. The user can always type an answer under Other.

1. **Before the plan**, once the scout is back: 1-3 questions about the job itself. Skip this if nothing is really open.
2. **After showing the plan**, before any agent other than a scout runs. One pop-up, in this order:
   - Split: looks right / fewer, bigger parts / more, smaller parts.
   - Models: name each agent with its model, then: use these / go cheaper / go stronger / let me pick. Only "let me pick" leads to a second pop-up, with one question per agent: the recommended rung, a lower one, a higher one.
   - Overseer (step 3 of `full.md`), only if it is a close call.
   - Notes, always last: "Anything to add before I start?" with: no, start / wait, let's talk first. They type notes under Other.

   Change the plan and agent files to match, then start, unless they said to wait. If the split changed, show the new plan with the same pop-up first.
3. **After the first working piece**, on a build with several parts. Build one small piece that works from start to finish first (for example one playable level), say how to try it, then ask: works, keep going / needs changes / stop here. Fold their feedback into the remaining briefs.
4. **After each later round**: say in 2-3 lines what got done and what runs next, then ask: continue / change something / stop here.
5. **Before moving any agent up to opus**: move it up / split the task smaller / leave it out.
