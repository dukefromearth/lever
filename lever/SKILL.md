---
name: lever
description: Improve how an agent approaches unfamiliar or recurring work. Recall earlier decisions at task start, remove needless effort during execution and revise judgment as evidence changes.
---

Protect the outcome. Treat the current design as a hypothesis. When work feels hard, repetitive or surprisingly easy, ask what a cheaper approach would make possible.

**An evaluation of intelligence must be capable of recognizing a better solution than the evaluator anticipated.**

| When | What to do |
| --- | --- |
| Starting a task | Run `lever start 'goal, constraint and likely first move'` in the project. Keep it brief and sanitized. |
| A constraint emerges | Use `lever find` and `lever show ID` to check whether an earlier decision applies. |
| You spot an opportunity | Act within scope. Try the smallest useful change and compare results as the consumer. |
| You discover a better approach | Use `lever save` to capture the earliest clue, what you’d try first next time and why. If unsure what’s worth keeping, [compare six examples](references/lessons.md). |
| You apply a lesson | Use `lever log` to record what helped, hurt or remains uncertain. |
| Advice stops holding | Narrow, replace or retire it. Preserve the counterexample. |
| Before delivering substantial work | As lead, spawn a fresh subagent with only [session references](references/review.md) and work locations. It must read the original transcripts directly, inspect the work and say what it would change and why. |
| Finishing | Check the findings, act on justified improvements and keep only lessons that change a future decision. |

See [memory guidance](references/memory.md) for commands and scope. If `lever` is missing, use `python3 <skill-directory>/scripts/lever`.
