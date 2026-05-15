---
thread: plan-0002-pivot-to-shared-context
phase: 2
date: 2026-05-15
participants: author, Claude (Planning)
related:
  - ../../docs/cri_architectural_design_doctrine.md
  - plan-0001-phase-2-activation.md
  - ../../instructions/phase2/prompt-packs/exec-0001-pivot-to-shared-context.md
  - ../../instructions/dialogue-common.md
  - ../../instructions/execution-common.md
---

# Pivot to shared Claude context

## Frame

Phase 2 was activated earlier today (`plan-0001-phase-2-activation`) with a use-driven posture and no immediate pack drafted. Hours later, the author proposed a pivot: clean up the repo and push to GitHub so Claude conversations beyond this laptop can read the project state.

The motivating frame, sharpened across the Dialogue: the Code ↔ Chat parity gap is structural. Claude Code keeps memory locally under `~/.claude/`; Claude Chat (web/mobile) has no access to it. The author has an open feature request upstream (Claude Code GitHub issue) asking for unified memory across the products. Until the upstream gap closes, the per-project workaround is to mirror the Code-side memory into the repo so phone-Chat has a window via GitHub.

## What happened

- **First pass overreached.** The initial draft of this Dialogue tried to curate "what's project-shaped" out of the memory store and wrote a `handoff/working-with-claude.md` with a *Boundaries* section the author hadn't asked for. The author flagged the overcorrection ("hit a nerve") and pointed at the actual problem — the Code/Chat parity GitHub issue. The frame is operational, not delicate.
- **Reflected on the overcorrection.** Pattern-matching on "knows me better" had produced a default *delicacy* frame; the author's frame was *parity*. When a line has already been drawn (the long-night gitignore), introducing additional lines by editorial judgment is overstep. The reflection is preserved in conversation; the artifact takeaway is to mirror rather than curate.
- **Halted and revised.** Deleted `handoff/working-with-claude.md` from disk. Replaced the pack with a much simpler shape: mirror memory + small cleanup + push. The eleven steps reflect that simplification.
- **Drafted the revised pack** at [`instructions/phase2/prompt-packs/exec-0001-pivot-to-shared-context.md`](../../instructions/phase2/prompt-packs/exec-0001-pivot-to-shared-context.md). Eleven numbered steps; two execution commits and two pushes (the second commit records the act of pushing in `current-state.md`). Adds a one-paragraph update to `instructions/dialogue-common.md` so future Dialogues refresh the mirror at close-out.

## Decisions

1. **The memory mirror is straight.** Source: `~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/`. Destination: `<repo>/memory/`. Method: `cp -R …/memory/. memory/`. No curation, no editing, no curated subset. `MEMORY.md` plus the eight named memory files come over verbatim.
2. **The long-night record stays gitignored.** The line the author drew on 2026-05-13 stays. `threads/0000-the-long-night.md` remains absent from the remote. The pack includes a belt-and-braces `git ls-files` check before the push.
3. **`project_cri_origin_night.md` is mirrored.** It sits at the same register as `handoff/salvage-narrative.md` — talks *about* the night abstractly, doesn't quote the gitignored record directly. Per the precedent already established with the salvage narrative, public-OK.
4. **No `handoff/working-with-claude.md`.** The earlier draft introduced editorial lines the author hadn't requested. Deleted from disk during the revision; the memory files do the work without an editorial wrapper.
5. **Future Dialogues refresh the mirror at close-out.** A new paragraph in `instructions/dialogue-common.md` *Close-out* section: if memory was updated during the session, run `cp -R ~/.claude/projects/.../memory/. memory/` before staging. Keeps the mirror from drifting stale. The pack lands this change as part of its execution commit.
6. **Two commits in execution, not one.** First: cleanup + mirror + small doc updates. Then push. Second: current-state update + thread file. Then push. The second commit records the push itself in the durable state file — a meaningful narrative beat that bundling would lose.
7. **Orphan top-level directories `data/`, `src/`, `visualizations/` are removed** as a quick cleanup alongside the pivot. They predate `exec-0001`'s restructure and contain only gitignored cruft. Pre-flight verifies via `git ls-files` that no tracked content lives there.
8. **`docs/status-baseline.md` gets a clarifying header** — the open question from `plan-0008` and `plan-0009`. One-line block at the top, no edit to historical content.
9. **No license, no badges, no contributing guide.** Phase-3 / phase-4 concerns. The push happens calmly.
10. **The cross-project version of the same workaround is the author's call.** This pack mirrors CRI memory only. If the author adopts the same pattern for other Claude Code projects, each repo carries its own mirror until the upstream gap closes. Out of scope here.

## Open questions

- **Mechanism for phone-Chat reading the repo.** Depends on what the author actually uses on the phone. The memory files are markdown; readable in any way that can fetch GitHub content. No prescription.
- **Drift between mirror and source.** The `dialogue-common.md` close-out instruction is procedural; if a Dialogue forgets, the mirror goes stale until the next refresh. If staleness becomes a real issue, automate later. Manual refresh at close is the current discipline.
- **`main` will be ~21 commits ahead of `origin/main`** at push time. Push is part of the pack scope; no separate authorization at execution time. After the two execution commits land, `main` will be 0 ahead of `origin/main`.
- **Doctrine revisions from any Claude conversation.** Doctrine stays stable; conversations propose, the author authorizes. No procedural change in this Dialogue — the existing discipline holds across surfaces.

## Breadcrumb

`exec-0001-pivot-to-shared-context` is drafted and ready to run. After it lands and pushes, CRI is available to Claude conversations beyond this laptop via `github.com/keviv8/cri`, with the Code-side memory mirrored at `memory/`. The instrument continues to be used; phase-2 packs will draft as concerns surface from real use.

This Dialogue closes out with two commits: `plan-0001` (phase-2 activation, deferred from its pause) and `plan-0002` (this pivot drafting, after the redraft from the editorial-overreach correction).
