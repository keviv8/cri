# How this repo works

CRI is organized so the doctrine, the running code, and the planning record are all legible to anyone landing cold.

## The shape

- [docs/cri_architectural_design_doctrine.md](../docs/cri_architectural_design_doctrine.md) — the canonical spine. Architectural, design, epistemic, and ethical doctrine. Read this first if you want the *why*.
- [void_service/](../void_service/) — the local node. Generates and persists sessions; will host the local UI. After phase 1 pruning, the only running service.
- [handoff/](../handoff/) — orientation for cold readers. Start with [handoff/start-here.md](../handoff/start-here.md).
- [threads/](../threads/) — chronological log of planning and execution sessions, organized by phase.
- [instructions/](../instructions/) — durable how-to: decisions, plans, prompt packs, organized by phase.
- [output/](../output/) — artifacts produced *during or after* execution sessions: pre/post snapshots, comparison reports, screenshots. Organized by phase.

## Reading paths

- **Shortest path to understanding:** [handoff/start-here.md](../handoff/start-here.md) → [docs/cri_architectural_design_doctrine.md](../docs/cri_architectural_design_doctrine.md)
- **Path for running it:** [handoff/start-here.md](../handoff/start-here.md) → [handoff/current-state.md](../handoff/current-state.md) → [README.md](../README.md)
- **Path for contributing or extending:** all of the above + [how-claude-code-works-here.md](how-claude-code-works-here.md) + the most recent file in [threads/](../threads/)

## Phases

CRI's work is organized into phases. See [handoff/phases.md](../handoff/phases.md). Phase numbers don't imply hard chronology, but they do imply coherence: phase N cannot depend on something phase N−1 hasn't earned.
