# Phase 2 prompt packs

Execution prompt packs for phase 2 live here. Each pack is a self-contained brief for a fresh Execution Claude Code session ("Do").

A pack's filename matches the execution thread it produces. For example:

- `exec-0001-pivot-to-shared-context.md` produces `../../../threads/phase2/exec-0001-pivot-to-shared-context.md`

The skeleton each pack starts from is [`../../_template-prompt-pack.md`](../../_template-prompt-pack.md). Every pack assumes the rules in [`../../execution-common.md`](../../execution-common.md) are already read at the start of the Do session.

## Phase 2 posture

Phase 2 is **use-driven** (see [`../../../handoff/phases.md`](../../../handoff/phases.md)). Items get drafted as real use surfaces concrete needs, not on a schedule. Doctrine §11.2 lists candidates (live bit streaming, UI polish, exports, journaling, richer charts, summaries); none are scheduled, none are required.

## Packs

1. [`exec-0001-pivot-to-shared-context.md`](exec-0001-pivot-to-shared-context.md) — drafted, ready to run. Mirrors the Code-side Claude memory to `memory/` in the repo (per-project workaround for the Code ↔ Chat parity gap), cleans up pre-restructure orphan top-level directories, clarifies `docs/status-baseline.md` as a pre-doctrine reference, and pushes `main` to `origin/main`. Also adds a memory-mirror refresh step to `dialogue-common.md`'s *Close-out* so the mirror stays current going forward.

Subsequent packs will be drafted only when a phase-2 concern has been earned by real use.
