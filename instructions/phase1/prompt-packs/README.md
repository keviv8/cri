# Phase 1 prompt packs

Execution prompt packs for phase 1 live here. Each pack is a self-contained brief for a fresh Execution Claude Code session.

A pack's filename matches the execution thread it produces. For example:

- `exec-0001-archive-and-prune-compose.md` produces `../../../threads/phase1/exec-0001-archive-and-prune-compose.md`

The skeleton each pack starts from is [../../_template-prompt-pack.md](../../_template-prompt-pack.md).

## Packs for phase 1

The suggested sequencing from [../pruning-plan.md](../pruning-plan.md):

1. [`exec-0001-archive-and-prune-compose.md`](exec-0001-archive-and-prune-compose.md) — landed (`9f47da7`, 2026-05-14)
2. [`exec-0002-fix-void-persistence.md`](exec-0002-fix-void-persistence.md) — landed (`be6e52d`, 2026-05-14)
3. [`exec-0003-session-types-and-intention.md`](exec-0003-session-types-and-intention.md) — landed (`1af0ebf`, 2026-05-14)
4. [`exec-0004-sidecar-storage.md`](exec-0004-sidecar-storage.md) — landed (`d47e255`, 2026-05-14)
5. [`exec-0005-comparison-view.md`](exec-0005-comparison-view.md) — landed (`397994d`, 2026-05-14)
6. [`exec-0006-local-html-ui.md`](exec-0006-local-html-ui.md) — landed (`bdf740d`, 2026-05-14)
7. [`exec-0007-readme-rewrite.md`](exec-0007-readme-rewrite.md) — landed (`7ce324c`, 2026-05-14)
8. [`exec-0008-stream-cleanup.md`](exec-0008-stream-cleanup.md) — drafted, ready to run

After `exec-0008` lands, phase 1 is closeable on its original list. A short closure Dialogue — likely `plan-0009-phase-1-close` — will audit [../../../handoff/current-state.md](../../../handoff/current-state.md), update [../../../handoff/phases.md](../../../handoff/phases.md), and name what comes next.

These are drafted one at a time, in planning threads (Dialogue), as each one approaches. Every pack assumes the rules in [../../execution-common.md](../../execution-common.md) are already read at the start of the session.
