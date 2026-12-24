# What makes a good lesson?

A good lesson changes how a capable agent would approach a future problem. It preserves the insight behind an improvement, the circumstances that reveal it, and the reasoning that makes it valuable.

## 1. Inventing a capability

An agent repeatedly resubmitted thousands of bytes of source code to correct minor mistakes.

**Bad**

> Use the retry ID and a literal replacement to correct failed Lua executions.

**Good**

> When a small correction requires repeating a disproportionately expensive operation, reconsider the interface. Can the system retain the original work and accept incremental corrections? Preserving a failed execution reduced one repair from 7,263 bytes to 85.

## 2. Challenging an assumed limitation

An AI artist repeatedly simplified its designs after encountering geometry errors.

**Bad**

> Check winding and open edges when generating complex geometry. Use supported profile types.

**Good**

> When an agent sacrifices quality to work around a limitation, investigate whether that limitation deserves to exist. I should have examined what the artist originally attempted before trying to improve its instructions. Extending the modeling capability restored all seven original designs without rewriting them.

## 3. Questioning apparent success

An automated playtest consistently completed a game successfully.

**Bad**

> Run a second playtest without pressing the interaction button. Compare the final score and completion time.

**Good**

> A successful outcome can conceal a completely broken causal mechanism. Ask whether the same outcome would have occurred without the behavior you're trying to validate. In this case, the game completed in 241 seconds regardless of whether the player participated.

## 4. Reconsidering the problem itself

Players waited several minutes before they could interact with a generated experience.

**Bad**

> Assign a title earlier during world generation so the publication system can release the opening sooner.

**Good**

> Before optimizing how quickly a process finishes, establish when its output first becomes valuable to the consumer. A playable experience existed after two minutes, but an unrelated metadata requirement prevented access for several more. Separating readiness from completeness can eliminate entire categories of waiting.

## 5. Improving how we improve

A delegated agent spent 80 minutes investigating an optimization without meaningful progress.

**Bad**

> Require optimization agents to provide status updates every 10–15 minutes.

**Good**

> I delegated an optimization before establishing whether the measurement could reliably distinguish improvement from noise. For expensive investigations, identify the assumption most likely to invalidate the work and test it early. Here, separating thread initialization and machine contention from actual computation could have prevented an extended investigation into misleading measurements.

## 6. Evaluating nondeterministic behavior

**An evaluation of intelligence must be capable of recognizing a better solution than the evaluator anticipated.**

Automate checks for verifiable constraints. For subjective claims, use an independent reviewer who can reason about alternatives. Prescribe a specific method only when the method itself is a genuine requirement.

Suppose we want to know whether an agent recognizes opportunities to improve how it works. Some runs produce a new Lever lesson. Others don't.

**Bad**

> Add “ALWAYS call `lever save` before finishing” to the system prompt. Fail any run that ends without a new lesson.

**Good**

> I turned a question about judgment into a test of obedience. An agent could pass by saving a platitude and fail by eliminating the problem at its source. I should have tested storage and recall deterministically, then given an independent reviewer the original task, transcript, and resulting work. Across varied runs, what opportunity did the agent have, what did it do, and was that choice justified? Include a case where doing nothing extra is the best decision.

## What to preserve

A lesson can be highly technical, narrowly applicable, or specific to a particular user. Generality is valuable only where the underlying reasoning transfers.

Preserve concrete evidence. Avoid turning incidental implementation details into permanent rules. Consider whether the discovery belongs in the code, a tool, documentation, or the agent's judgment.

**Could this lesson help a future agent recognize an opportunity that the original agent had to discover the hard way?**
