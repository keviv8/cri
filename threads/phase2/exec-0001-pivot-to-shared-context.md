---
thread: exec-0001-pivot-to-shared-context
phase: 2
date: 2026-05-15
participants: author, Claude (Execution)
related:
  - ../../instructions/phase2/prompt-packs/exec-0001-pivot-to-shared-context.md
  - ../../instructions/execution-common.md
  - ../../instructions/dialogue-common.md
  - ../../docs/cri_architectural_design_doctrine.md
  - ../../handoff/current-state.md
  - ../../memory/
  - plan-0001-phase-2-activation.md
  - plan-0002-pivot-to-shared-context.md
---

# Pivot to shared context — mirror memory, cleanup, push

## Frame

First Do session of phase 2. Phase 1 closed yesterday; the instrument is meant to be used while it earns its place. But before any §11.2 polish work begins, a workflow concern needed addressing: the Code-side Claude memory at `~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/` is local to Claude Code, and Claude conversations on phone/web (which the author uses for thinking on the move) had no access to it. The fix is to mirror the memory into the repo and publish the repo to GitHub. This pack did that, plus three small cleanups, plus the first push of `main` to origin in the project's history.

## What happened

- **Pre-flight clean across all eleven checks.** Working tree empty; `cri-void` Up; `/healthz` JSON; remote `origin → https://github.com/keviv8/cri.git`; source memory dir had the expected 9 files; the three top-level orphan dirs (`data/`, `src/`, `visualizations/`) existed but had no tracked files; the long-night record was gitignored; `memory/` did not yet exist; `handoff/working-with-claude.md` did not exist (deleted in a prior Dialogue revision). Dialogue close-out discipline held for the eighth Do session in a row.
- **Memory mirrored straight.** `cp -R ~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/. memory/` produced a 9-file mirror at the repo root: `MEMORY.md`, `user_cri_orientation.md`, `user_cri_voice_and_circle.md`, `user_cri_lexicon.md`, `user_cri_epistemic_frame.md`, `project_cri_doctrine_vs_code.md`, `project_cri_origin_night.md`, `feedback_planning_execution_split.md`, `project_cri_storage_decision.md`. No curation. No editing. The source remains the source of truth; the mirror is a snapshot.
- **Three orphan dirs removed.** `rm -rf data src visualizations`. None were tracked (confirmed in pre-flight); they were filesystem-only cruft predating the `exec-0001` restructure. Top-level now reads cleanly: `README.md`, `docker-compose.yml`, `docs/`, `env/`, `handoff/`, `instructions/`, `memory/`, `output/`, `threads/`, `void_service/`.
- **Three doc additions:**
  - `docs/status-baseline.md` gained a clarifying header at the top calling out that it's a pre-doctrine baseline reference, not current state, with a pointer to `handoff/current-state.md`. Resolves the question that had been carried since `plan-0008`.
  - `handoff/start-here.md` *Where to read next* gained a bullet pointing at `memory/` between the *why* and *how the project came to be this shape* bullets. Cold readers (and Claude conversations starting up) see the memory mirror in the reading list.
  - `instructions/dialogue-common.md` *Close-out* section gained a paragraph requiring a `cp -R` memory-mirror refresh when memory was written during a session. The mechanism that keeps the mirror current.
- **V.O.I.D. smoke clean.** None of the changes touch runtime; `cri-void` stayed Up; `/healthz` and `/` both responded as expected.
- **First commit landed** at `d8ce996`: 12 staged entries (3 mods + 9 new memory files). Exactly the predicted staged set.
- **Long-night gitignore confirmed intact** before the push. `git ls-files threads/0000-the-long-night.md` returned no output.
- **Push succeeded.** `git push origin main` ran the full 22-commit chain (from the pre-doctrine baseline `45ab97e` through `d8ce996`) up to GitHub. The repo is now visible at `https://github.com/keviv8/cri.git`. `git log origin/main..main` returned empty — `main` no longer ahead of `origin/main` at this commit.
- **State files** — updated `handoff/current-state.md` with the push, the memory mirror note, and the gitignore confirmation. Bumped *Last updated*.

## Decisions

1. **The memory mirror is straight, not curated.** The pack was explicit that there's no editorial layer between memory and Claude conversations; the previous Dialogue draft of `handoff/working-with-claude.md` was deleted deliberately. If memory needs to change, the source at `~/.claude/projects/.../memory/` changes and the mirror is refreshed — not the other way around.
2. **`dialogue-common.md` close-out now requires a memory mirror refresh** when memory was written during the session. This is the mechanism that keeps the mirror current; without it, the snapshot drifts. The refresh is a single `cp -R` command.
3. **The push is the first publication of `main`.** Through phase 1, `main` was held ahead of `origin/main` and only the `platform-archive` branch had been pushed (back in `exec-0001`). This pack chose to publish in two commits: the substantive cleanup + mirror first, then a follow-up commit that records the publication itself in `current-state.md` and lands the exec thread. Symmetry: the remote sees the moment of the push, including the recording-of-the-push.
4. **The long-night record stays private.** `threads/0000-the-long-night.md` is gitignored. Confirmed not tracked before the push; will not appear at the public URL. The doctrine emerged on 2026-05-13/14; the night itself stays off the public record per `plan-0001-pruning-and-scaffold`'s original decision.
5. **Top-level cleanup is filesystem-only.** `data/`, `src/`, `visualizations/` had no tracked content, so removing them did not produce git deletions. The `.gitignore` patterns for those paths (`data/*.csv`, `visualizations/*.png`) remain in the file; they're harmless no-ops now and worth leaving rather than tightening for its own sake.

## Open questions

- **The `dialogue-common.md` refresh rule applies to Dialogue, not Execution.** This Do session itself created the rule but doesn't run it — Execution sessions don't typically write to memory (that's a Dialogue concern). Worth knowing if a future Do session ever does write to memory: the same refresh would apply, but no current pack does this.
- **Repo visibility.** The remote is public on GitHub (the URL has no auth gate beyond push). Anyone with the URL can now read the repo. The doctrine, planning logs, thread files, and the V.O.I.D. service are all on public display. The author noted this is intentional under the unfolding-audience principle in `handoff/start-here.md` (personal in voice, public in care). Future packs that touch repo content should remember that *every commit lands on a public surface*.
- **No phase-2 §11.2 work has been drafted.** The phase-2 posture is patient/use-driven. This pack addressed a workflow gap rather than a §11.2 polish item. The next phase-2 Dialogue will probably be triggered by something concrete the author notices during real use, not by a roadmap obligation.

## Breadcrumb

The instrument exists, runs, and is now reachable from phone-Chat with the same memory context that Claude Code has. The repo is published. `main` matches `origin/main` after the follow-up push. Phase 2 stays patient.

Next move: **use the instrument**. The next phase-2 pack arrives when real use surfaces a concrete need — perhaps a UI polish item, perhaps a journaling affordance, perhaps an export shape, perhaps something not in §11.2 at all. The roadmap doesn't drive phase 2; the inquiry does.

If a need surfaces, the workflow is unchanged: Dialogue thread to draft the pack (close-out commit per the new memory-mirror discipline), then a Do session to run it. The first phase-3 work (sharing with the intimate circle) is also a separate planning concern that can begin when phase 2 has felt sufficient.
