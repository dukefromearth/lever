# When should an agent change its method?

A useful improvement changes a decision some future worker would otherwise get wrong, makes a difficult check affordable, or removes the need for the decision altogether. A perfect outcome can hide a fragile method. A failed attempt can reveal the right instrument for the next one.

## What belongs where

| Owner | Decision | Evidence that it worked |
| --- | --- | --- |
| Agent | Notice surprise, question a constraint, protect judgment and choose a proportionate experiment. | A better outcome or an expensive detour avoided under the same requirements. |
| Project | Express a stable operation once, use its natural interface and make mechanical mistakes visible. | A different input works without an edit. A known bad case fails for the right reason. |
| Skill | Teach a way to recognize an opportunity and when to abstain. | A fresh agent acts on an unmentioned opportunity and leaves an adjacent exception alone. |
| Memory | Carry only the cue, intervention and evidence a future worker would otherwise lose. | A new task changes a decision. Counterevidence can overturn it. |
| Runtime | Supply isolation, persistence, provenance, lookup and reversible retirement. | Concurrent sessions keep their evidence and unrelated projects cannot see local advice through the CLI. |

## Ideas that changed the design

**Observe where the choice changes.** [Nelson and Narens](https://www.imbs.uci.edu/~lnarens/1990/Nelson%26Narens_Book_Chapter_1990.pdf#page=3) distinguish monitoring from control. Surprise is useful when it redirects effort while the choice remains open. [Argyris](https://hbr.org/1977/09/double-loop-learning-in-organizations) asks whether the governing assumption itself needs revision. When a new bundle bypasses a warehouse pick list, the deeper question is why a program has its own list of valid bundles. The catalog can own that decision. Confirm the consumer contract first. The user may have a reason for a restriction.

**Improve the means of noticing.** In [Engelbart’s ABC model](https://dougengelbart.org/content/view/230/), A delivers, B improves delivery and C improves B. In these trials A was accurate signage, B was a consumer preview and a learned encoding, and C was changing which discoveries survive into the next task. Evaluate C on both an unfamiliar use and a situation where carrying the discovery forward would do damage.

**Learn a smaller operation.** [DreamCoder](https://arxiv.org/abs/2006.08381) builds a vocabulary of composable abstractions. [LATM](https://arxiv.org/abs/2305.17126) separates inventing an operation from applying it. [Voyager](https://arxiv.org/abs/2305.16291) uses execution feedback to refine reusable code. Apply this selectively. Price a fallback under a failed resource by holding unaffected assignments fixed. That operation travels from staffing to rendering. The staffing policy does not. A disposable enumeration can establish feasibility, while an existing catalog reader can be worth keeping.

**Let evidence change the procedure.** [Memp](https://arxiv.org/abs/2508.06433) treats construction, retrieval and correction as separate problems. [AFTER](https://arxiv.org/abs/2606.23127) tests transfer across settings. [Break It Down, Pass It On](https://arxiv.org/abs/2608.20274) reports negative transfer from some whole-task skills and better transfer in its subtask conditions. A cue should be recognizable before the decision, a move small enough to test, and an observation specific enough to contradict it. A ledger entry can remain uncertain indefinitely.

**Keep an honest alternative.** [Harness²](https://arxiv.org/abs/2610.14224) probes edits and learns how to make future edits. [Recursive Harness Self-Improvement](https://arxiv.org/abs/2607.15524) compares revisions using earlier executions. [EvoSkill](https://arxiv.org/abs/2603.02766) tests variants against held-out tasks. A branch winning once cannot isolate the reason it won. For small everyday tasks, start with an unchanged comparison or a cheap counterexample. Reserve independent runs for consequential changes. These studies motivate the design. Their benchmark gains do not establish an effect here.

## Rehearsal before building

An initial design captured free-form lessons, searched by similarity and promoted frequently repeated successes. It failed on paper and in a small matching experiment.

- The fainir matcher below produced the same tokens for “export should include archived entries” and “export should not include archived entries”. Conversely, “newsletter guest” shared no words with “attendee export”. Use literal matches for convenience, provide a cue index for browsing, and let the agent compare constraints.
- Retrying in one job inflated a putative recurrence score. Separate known sessions from observation counts. Never promote on a count. Unknown sessions add no fabricated independence.
- A success-only log missed useful failures, and a failure-only trigger missed cheap new checks. An overwrite erased the reason to stop. Preserve the initial evidence, later observations and retirement history.
- Global by default exposed project facts across contexts. Use local scope and require explicit portable writes. Automatic transcript collection, forced reports, periodic rewrites and model-based scoring added work even to a one-digit edit. Omit them.

## Why start with the task?

Reconstructing a choice after success encourages hindsight. A starting description preserves the original direction and allows the next agent to notice recurring work before anyone proposes a lesson. It also creates a cost in storage and attention. Use one sanitized line, keep it local, and search it independently of decision evidence. A task title can suggest repetition. It cannot establish that the same action was performed.

Separate the question of who benefits from how confident the agent is. A repository exception may be decisive but narrow. A stated priority can follow this user across projects. A portable method needs a recognizable causal mechanism and a boundary. Each can be challenged later. For example, freshness matters when the claim hinges on changing model behavior. A foundational source can still be the right starting point for a stable concept. A fixed publication cutoff would obscure that distinction.

## Implementation evidence

Inspected shallow clones of all ten repositories on 24 December 2026. Links pin the inspected revisions. Upstream findings are source observations, with the matcher experiment identified separately. The [behavior trials](validation.md) concern this skill.

### goodnight000/cstack

[Reflect](https://github.com/goodnight000/cstack/blob/72c4a9be18c1a7d455ecc3f5a4d4547725970a10/skills/reflect/SKILL.md#L18-L38) reconstructs what could have been known at the time. A missed rule may have a discovery problem. [RSI](https://github.com/goodnight000/cstack/blob/72c4a9be18c1a7d455ecc3f5a4d4547725970a10/skills/rsi/SKILL.md#L22-L58) and its [evaluation fixtures](https://github.com/goodnight000/cstack/blob/72c4a9be18c1a7d455ecc3f5a4d4547725970a10/skills/rsi/evals/evals.json#L4-L44) distinguish delivery of instructions from their effect, and flag exposed holdouts. Test nearby exceptions and label reruns as development evidence.

### EveryInc/compound-engineering-plugin

[Capture](https://github.com/EveryInc/compound-engineering-plugin/blob/58772c33a194cf357392147c3718b82d54e2f812/skills/ce-compound/SKILL.md#L27-L37) asks what would be lost. [Form selection](https://github.com/EveryInc/compound-engineering-plugin/blob/58772c33a194cf357392147c3718b82d54e2f812/skills/ce-compound/references/form.md#L9-L35) asks again after installing a stronger check. The [worktree logic](https://github.com/EveryInc/compound-engineering-plugin/blob/58772c33a194cf357392147c3718b82d54e2f812/skills/ce-retro/scripts/retro-state.py#L84-L107) uses the shared Git directory to identify the repository. The [retrospective ledger](https://github.com/EveryInc/compound-engineering-plugin/blob/58772c33a194cf357392147c3718b82d54e2f812/skills/ce-retro/scripts/retro-state.py#L275-L355) preserves decisions by target. A [paired evaluation](https://github.com/EveryInc/compound-engineering-plugin/blob/58772c33a194cf357392147c3718b82d54e2f812/docs/solutions/skill-design/paired-old-vs-new-injection-skill-evals.md#L45-L53) and a [convention test](https://github.com/EveryInc/compound-engineering-plugin/blob/58772c33a194cf357392147c3718b82d54e2f812/docs/solutions/workflow/measuring-a-packs-effect-needs-non-inferable-rules.md#L25-L43) explain why baseline success can hide transfer. We used a device convention unavailable to the cold agent.

### rebelytics/one-skill-to-rule-them-all

The [observer](https://github.com/rebelytics/one-skill-to-rule-them-all/blob/dc737c8bc563b3752044f3192075a2a4a0c58457/skills/task-observer/SKILL.md) and [acting guidance](https://github.com/rebelytics/one-skill-to-rule-them-all/blob/dc737c8bc563b3752044f3192075a2a4a0c58457/skills/task-observer/references/acting-on-observations.md#L18-L41) distinguish immediate action from durable edits. [Creation](https://github.com/rebelytics/one-skill-to-rule-them-all/blob/dc737c8bc563b3752044f3192075a2a4a0c58457/skills/task-observer/scripts/new-observation.sh#L344-L435) protects concurrent identifiers. [Lookup](https://github.com/rebelytics/one-skill-to-rule-them-all/blob/dc737c8bc563b3752044f3192075a2a4a0c58457/skills/task-observer/scripts/skill-load.sh#L217-L262) narrows pending advice by context. Its [evaluation](https://github.com/rebelytics/one-skill-to-rule-them-all/blob/dc737c8bc563b3752044f3192075a2a4a0c58457/evals/cases/lookup-bodies-applied.yaml#L5-L17) checks changed output. Use transactional writes and early recall. A short task record suffices when no new judgment emerges.

### fainir/agent-harness

[Learn](https://github.com/fainir/agent-harness/blob/335f2e2eb442f16fdefd2491d6823fbb4df4ab2d/skills/learn/SKILL.md#L8-L34) distinguishes project facts and general methods. Its [review](https://github.com/fainir/agent-harness/blob/335f2e2eb442f16fdefd2491d6823fbb4df4ab2d/skills/learn/scripts/review.sh#L7-L38) groups causes with a [matcher](https://github.com/fainir/agent-harness/blob/335f2e2eb442f16fdefd2491d6823fbb4df4ab2d/skills/learn/scripts/similar.py#L9-L28) that drops negation. The [probe script](https://github.com/fainir/agent-harness/blob/335f2e2eb442f16fdefd2491d6823fbb4df4ab2d/skills/learn/scripts/probe.sh#L20-L64) copies workspaces and randomizes labels. [Tests](https://github.com/fainir/agent-harness/blob/335f2e2eb442f16fdefd2491d6823fbb4df4ab2d/tests/test.sh#L107-L127) exercise injection and isolation. Keep separate workspaces and the possibility of no change. Similarity is a lead.

### mattpocock/skills

[Diagnosis](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/diagnosing-bugs/SKILL.md#L18-L47) treats feedback speed as a design variable. [Deepening](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/codebase-design/DEEPENING.md#L27-L37) points tests toward the interface. [Writing for agents](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity/writing-for-agents/SKILL.md#L76-L81) argues for pruning instructions that add nothing over default behavior. The [metadata checker](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/scripts/check-frontmatter.mjs#L20-L38) illustrates the separate problem of discoverability. We verify both actual host loading and agent outcomes.

### lufox-digital/retro-skill

The [pipeline](https://github.com/lufox-digital/retro-skill/blob/87658141e3b7bd57f49279e6b1aec43be7b6091d/skills/retro/SKILL.md#L89-L114) and [learning contract](https://github.com/lufox-digital/retro-skill/blob/87658141e3b7bd57f49279e6b1aec43be7b6091d/skills/retro/references/learning-contract.md#L43-L64) allow learning from ease and justified inaction. [Prior attempts](https://github.com/lufox-digital/retro-skill/blob/87658141e3b7bd57f49279e6b1aec43be7b6091d/skills/retro/references/prior-attempts.md#L86-L105) retain the original prediction. The [cross-session summarizer](https://github.com/lufox-digital/retro-skill/blob/87658141e3b7bd57f49279e6b1aec43be7b6091d/skills/retro/scripts/scan-cross-session.py#L1207-L1281) leaves unassessed outcomes out of benefit estimates. The [evaluation builder](https://github.com/lufox-digital/retro-skill/blob/87658141e3b7bd57f49279e6b1aec43be7b6091d/skills/retro/scripts/prepare-behavior-evals.py#L120-L165) separates input from scoring. Record observations without automatic credit.

### NousResearch/hermes-agent

The [prompt builder](https://github.com/NousResearch/hermes-agent/blob/9286307440b6863055f4bba3e2e643b0f7beead5/agent/prompt_builder.py#L237-L257) separates procedures from ambient facts. The [turn finalizer](https://github.com/NousResearch/hermes-agent/blob/9286307440b6863055f4bba3e2e643b0f7beead5/agent/turn_finalizer.py#L647-L661) can trigger review, and the [curator](https://github.com/NousResearch/hermes-agent/blob/9286307440b6863055f4bba3e2e643b0f7beead5/agent/curator.py#L210-L264) considers time, pins and provenance. [Loading a skill](https://github.com/NousResearch/hermes-agent/blob/9286307440b6863055f4bba3e2e643b0f7beead5/tools/skills_tool.py#L1068-L1081) can register usage. Borrow [recoverable retirement](https://github.com/NousResearch/hermes-agent/blob/9286307440b6863055f4bba3e2e643b0f7beead5/tools/skill_usage.py#L662-L716) and avoid equating views or age with value.

### ychamel/MetaHarness

The [tool rule](https://github.com/ychamel/MetaHarness/blob/4cfe3249bdca0606851b5735db84a6e821a0a1c6/defaults/rules/tools.md#L7-L23) and [toolsmith role](https://github.com/ychamel/MetaHarness/blob/4cfe3249bdca0606851b5735db84a6e821a0a1c6/defaults/roles/toolsmith.md#L13-L53) treat an inability to perceive the result as an opportunity for invention. The [hub](https://github.com/ychamel/MetaHarness/blob/4cfe3249bdca0606851b5735db84a6e821a0a1c6/src/hub.ts#L270-L294) and [integration tests](https://github.com/ychamel/MetaHarness/blob/4cfe3249bdca0606851b5735db84a6e821a0a1c6/test/tools.test.ts#L160-L237) support fresh summaries and handoff. The [guide](https://github.com/ychamel/MetaHarness/blob/4cfe3249bdca0606851b5735db84a6e821a0a1c6/GUIDE.md#L792-L807) separates project use from promotion. Let the agent build a cheap instrument in place, without a dedicated role.

### google-research/harness2

[Recursion](https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/harness2/core/recursion.py#L354-L460) probes changes before composing. [Reflection](https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/harness2/core/prompts.py#L1116-L1147) distinguishes a chosen output from evidence for each edit. The [library](https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/harness2/core/library.py#L106-L181) couples cues to evidence and [workflow tests](https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/tests/test_workflow.py#L108-L146) check isolation. The published [selection pool](https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/harness2/core/selection.py#L93-L111) excludes the base. Here the original method remains eligible to win.

### sentient-agi/EvoSkill

The [proposer](https://github.com/sentient-agi/EvoSkill/blob/36f6f04952293d7054145550c2b9f0b0411bff1c/src/agent_profiles/skill_proposer/prompt.py#L23-L35) considers earlier failed variants and repairs. The [runner](https://github.com/sentient-agi/EvoSkill/blob/36f6f04952293d7054145550c2b9f0b0411bff1c/src/loop/runner.py#L308-L387) skips all-success samples and evaluates children separately. Its [registry](https://github.com/sentient-agi/EvoSkill/blob/36f6f04952293d7054145550c2b9f0b0411bff1c/src/registry/manager.py#L378-L430) can retain a weaker child while space remains. [Discovery tests](https://github.com/sentient-agi/EvoSkill/blob/36f6f04952293d7054145550c2b9f0b0411bff1c/tests/test_codex_skill_discovery.py#L42-L76) protect existing folders. Preserve failed evidence separately from active advice and look for unanticipated leverage in successful work.
