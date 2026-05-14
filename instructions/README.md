# instructions/

Durable how-to for CRI. The contents here are not chronological; they describe how the project works and how to do specific things.

Two kinds of files live in this folder:

- **Decisions and plans** — the durable, "what does this project do about X" form of decisions taken in planning threads. Examples: [phase1/pruning-plan.md](phase1/pruning-plan.md), [phase1/storage-decision.md](phase1/storage-decision.md).
- **Prompt packs** — self-contained instructions for an Execution Claude Code session to perform a specific piece of work. Each pack references the doctrine and the relevant decisions; an Execution session reads its pack and the cross-references, then does the work.

Files are organized by phase. See [../handoff/phases.md](../handoff/phases.md).

## Files at the root

- [how-this-repo-works.md](how-this-repo-works.md) — orientation for anyone landing here
- [how-claude-code-works-here.md](how-claude-code-works-here.md) — the Planning / Execution split, naming, memory, conventions
- [_template-instruction.md](_template-instruction.md) — skeleton for a durable instruction
- [_template-prompt-pack.md](_template-prompt-pack.md) — skeleton for an execution prompt pack

## Discipline

An instruction file is the *durable* form of a decision. If you find yourself updating one, ask: is this a new decision (in which case the old one should be marked superseded with a brief history entry), or a refinement (in which case the previous wording moves into a history section). Decisions don't get silently overwritten.
