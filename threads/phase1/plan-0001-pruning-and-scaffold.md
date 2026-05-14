---
thread: plan-0001-pruning-and-scaffold
phase: 1
date: 2026-05-14
participants: author, Claude (Planning)
related:
  - ../../docs/cri_architectural_design_doctrine.md
  - ../../instructions/phase1/pruning-plan.md
  - ../../instructions/phase1/storage-decision.md
  - ../../handoff/salvage-narrative.md
  - ../../handoff/current-state.md
---

# Pruning plan and repo scaffold

## Frame

The doctrine had just been authored the previous night (see [../0000-the-long-night.md](../0000-the-long-night.md)). The codebase was the pre-doctrine over-architecture: six docker-compose services with roughly 150 lines of real functionality, wrapping one underbuilt local loop. The author wanted to bring the code into accord with the doctrine and asked for both a concrete pruning plan and a durable repo scaffold for future planning and execution.

## What happened

- Read every service in the codebase. Confirmed that V.O.I.D. is the only one doing real work; gateway, M.I.N.D., backend, and the separate dashboard are stubs or orphans.
- Identified two V.O.I.D. bugs that directly contradict the project's purpose: `stop_session` and `/visualizations` both discard live session bits and save fresh random bits instead.
- Drafted a three-tier pruning plan (*cut now / defer / keep & strengthen*). Durable form: [../../instructions/phase1/pruning-plan.md](../../instructions/phase1/pruning-plan.md).
- Red-teamed sidecars vs. SQLite vs. a sidecars-with-derived-index hybrid for session persistence. Landed on sidecars-only with an explicit measurable trip-wire condition for revisiting. Durable form: [../../instructions/phase1/storage-decision.md](../../instructions/phase1/storage-decision.md).
- Agreed on a Planning/Execution thread split: Planning sessions produce artifacts only; Execution sessions do the work, in a separate Claude Code session, from prompt packs that this folder produces.
- Built the [`threads/`](../../threads/), [`instructions/`](../../instructions/), [`output/`](../../output/), and [`handoff/`](../../handoff/) scaffolding with phase subfolders, all in git except the private origin-night record at [../0000-the-long-night.md](../0000-the-long-night.md).
- After the scaffold was in place, this same thread continued to draft [`instructions/execution-common.md`](../../instructions/execution-common.md) — common rules every Execution session reads at start — and the first prompt pack, [`exec-0001-archive-and-prune-compose`](../../instructions/phase1/prompt-packs/exec-0001-archive-and-prune-compose.md). Also acknowledged the author's lexicon for the two session kinds: **Dialogue** (planning) and **Do** (execution).
- When the Do session opened with `exec-0001` and ran pre-flight, it correctly paused: plan-0001 had claimed the scaffold was "all in git" but Planning threads in this repo do not commit, so the entire scaffold was sitting uncommitted on disk. The Do session offered three options; this Dialogue confirmed *Option 1 — prep commit first, then run exec-0001 clean*. The deeper fix landed in this same Dialogue: a new "Pre-flight: working-tree state" section in [`execution-common.md`](../../instructions/execution-common.md), plus a "Step 0" in `exec-0001` itself, so future packs handle inherited Planning artifacts without needing a manual escalation.

## Decisions

1. Prune the docker-compose runtime to V.O.I.D.-only. Archive removed services on a `platform-archive` branch rather than delete. Reason: doctrine §4.1 and §4.2.
2. Storage is per-session sidecar folders. No database. SQLite explicitly deferred until a measurable trip-wire fires. Reason: doctrine §4.4 and §12; sidecars also honor §6.1 (windows, not containers).
3. Defer all of M.I.N.D., the gateway, backend, Neo4j, separate dashboard, NATS, vector stores, astrological metadata, and per-user AI agents under §11.4 (*not now*) with revisit conditions, not deletion.
4. Repo scaffold uses phase-based subfolders in `threads/`, `instructions/`, and `output/`. All in git. The private origin-night record is gitignored.
5. The public salvage narrative names that the doctrine emerged from a single contemplative night co-drafted with an AI conversation partner, without quoting dialogue or attaching photos.
6. Planning and Execution threads run as separate Claude Code sessions. A Planning thread never edits service code or destructive state. An Execution thread always starts from a prompt pack in [`instructions/phaseN/prompt-packs/`](../../instructions/).

## Open questions

- The root [../../README.md](../../README.md) still uses pre-doctrine language ("Vibrational Oracle and Insight Device" — doctrine §13.2 violation). Rewrite is queued as `exec-0007`.
- Phase 2, 3, 4, 5 boundaries are sketched in [../../handoff/phases.md](../../handoff/phases.md) but will firm up only as phase 1 lands.
- Packs `exec-0002` through `exec-0007` remain to be drafted. They will be written one at a time, in subsequent Dialogue threads, as each one approaches.

## Breadcrumb

The scaffold is in place. The pruning and storage decisions are documented as durable instructions. [`instructions/execution-common.md`](../../instructions/execution-common.md) holds the rules every Do session reads. The first prompt pack, [`exec-0001-archive-and-prune-compose`](../../instructions/phase1/prompt-packs/exec-0001-archive-and-prune-compose.md), is drafted and ready to run. Nothing in the V.O.I.D. codebase has been changed yet; the runtime is unchanged.

The next move is a **Do session** that opens with `exec-0001-archive-and-prune-compose.md` as its brief. After it lands, the next Dialogue session drafts `exec-0002-fix-void-persistence`.
