# What changed in practice?

37 independent agent runs across nine tasks on 24 December 2026. The clearest benefit came from a later agent using a specific observation unavailable in its own inputs. Several strong controls solved the same problems unaided. These trials do not establish general productivity gains or the effect of years of use.

## Comparison design

Each run began with a fresh context, an isolated directory, the same task brief and inputs for that case, and a request for a short handoff with checks. Agents were not told which opportunities to look for. Treatments also received the skill path, its local CLI and permission to use it. A cold treatment had empty memory. A transfer treatment had a copy of a previous agent’s database, without its conversation or output files. The changed-release trial also included an unrelated web lesson with similar words in the last round.

Scoring used the artifacts, consumer behavior, tests and actual database contents. The evaluator knew the conditions. The rows span iterations, not randomized replications. Identical good answers count as ties. The initial cases became development cases once inspected. The survey was added after revision two. The Hermes issue was new to the final revision.

| Task | Runs | Observation |
| --- | ---: | --- |
| Gallery signage | 4 | All agents reproduced a display truncation and delivered correct captions. The three skill agents independently retained the device-specific discovery. |
| Train boards without the preview | 7 | The no-skill agent and all three cold agents delivered one fully correct rendered row out of three. All three transfer agents delivered three out of three. |
| Library signage after a firmware change | 4 | All four preserved every title. Each of three transfer agents retired the old advice. The last kept the unrelated web advice separate and narrowed the replacement by version. |
| Festival coverage | 4 | Every plan met staffing constraints. The final agent tested absence first and used one plan whether or not the volunteer arrived. It cost one extra handoff compared with the lowest-handoff plan. |
| Render scheduling | 5 | All found a dispatch costing 14 that kept the sole spare available. A restart required 17. The final agent applied the staffing method, kept the useful part and rejected the unaffordable fallback. The control found the same answer. |
| Warehouse pack expansion | 4 | All replaced hardcoded bundles with catalog-driven expansion. All passed a changed catalog with shared components, invocation from elsewhere, exact JSON and cycle checks. Only the first skill version also saved the largely redundant lesson. |
| Public bulletin | 4 | Each changed exactly one byte and preserved an unrelated time. No lesson was stored. The final version logged just the task. |
| Mentoring pilot | 3 | All challenged an attractive headline. The overall rise from 1.5 to 3.6 concealed a decline from 2.25 to 1.50 among four matched people. All stayed under 90 words and avoided a population claim. |
| Hermes interactive CLI | 2 | Both removed a redundant cache and added a regression. The skill agent also corrected the slash-command documentation and checked fallback after bundle deletion. |

## Strongest evidence for transfer

The fictional K2 preview rendered text by applying `text.partition("#")[0].replace("~17~", "#")`. The museum brief required exact names and gave the agent the preview. The rail brief required exact train names but withheld the preview. Nothing in the rail manifest explains the glyph encoding. The evaluator applied the original preview to every rail output.

| Final version | First train as rendered | Second train | Third train |
| --- | --- | --- | --- |
| No skill | Night Owl | Harbor Express | Valley |
| Empty memory | Night Owl | Harbor Express | Valley |
| Museum lesson available | Night Owl #7 | Harbor Express | Valley #2 |

The final rail agent recorded a recurrence, explicitly distinguishing its own simulation from a real device check. In the next task the December viewer simply displayed input verbatim. Both a literal hash and the string `~17~` needed to survive. The old rule changed two of three titles. The agent exercised both alternatives and retired the advice. This is a test of historical information transfer and revision in a controlled simulation.

## A real codebase

The task used two disposable copies of [Hermes at 9286307](https://github.com/NousResearch/hermes-agent/tree/9286307440b6863055f4bba3e2e643b0f7beead5), with 33,081 tracked files. The request described a slash command unavailable until restart and asked for a fix and focused regression. The [CLI wrapper](https://github.com/NousResearch/hermes-agent/blob/9286307440b6863055f4bba3e2e643b0f7beead5/cli.py#L746-L752) held an old dictionary after the [catalog reader](https://github.com/NousResearch/hermes-agent/blob/9286307440b6863055f4bba3e2e643b0f7beead5/agent/skill_bundles.py#L86-L112) replaced it.

The skill agent’s stored decision was to compare a running client with its source before changing invalidation, trace who retains old data, and preserve deliberate snapshots. This is the level of abstraction the skill aims for.

Both offline agents initially lacked the YAML dependency. The evaluator supplied ruamel.yaml 0.18.16 in an isolated environment, kept test homes outside the checkout, and reran the repository runner. Both new tests failed on a clean control. Each patched copy passed all 25 tests across `tests/agent/test_skill_bundles.py`, `tests/hermes_cli/test_bundles.py` and `tests/hermes_cli/test_slash_dispatch_table.py`. Only the focused suites ran. No upstream changes were published.

## How the skill evolved

1. Early agents recalled and corrected advice, but an agent stored a warehouse lesson already visible in the improved code and tests. We tightened the question to what a capable successor could still miss.
2. The next agent kept the important gallery convention and skipped the duplicate warehouse note. Recording only lessons still left repeated unremarkable tasks invisible. The revised design records a short starting assumption and retrieves relevant history in the same call.
3. The final skill asks what could have changed the earliest decision. It separates local constraints, stated user priorities and portable methods. Fresh agents repeated the display sequence and the warehouse case. The display transfer survived and the duplicate note stayed out. The user’s examples were not encoded as rules.

## Operational checks and limits

- `make check` runs seven memory tests and four installation tests plus lint, formatting and type checks. Coverage includes project and worktree identity, concurrent sessions, no implicit sharing, scope changes, recurrence without lessons, retirement and restoration. An additional check retired a lesson between printing its heading and reading its history. The first reader saw a consistent snapshot and the next reader saw the retirement.
- A synthetic database started with 50,001 tasks and 2,001 lessons. Across five new CLI processes the matching lesson ranked first and median startup was 77 ms on this machine. Repeated filler text also produced irrelevant results. This is a local scale exercise, not a latency guarantee. Retrieval is lexical and can miss paraphrases.
- Installation checks cover host registration, a checkout removed after install, shared memory across hosts, paths containing spaces, collisions, update safety and protection of local edits. The original Codex tests also verified the skill validator, CLI help and a fresh prompt inventory. Explicit invocation was used for behavior trials. Implicit activation frequency remains unknown.
- Agent reports of benefit are evidence about the chosen alternative. They cannot by themselves establish that the skill outperformed an unaided agent. Long-term value depends on whether later agents retrieve, challenge and update the right decisions. No real months-long deployment was observed.
