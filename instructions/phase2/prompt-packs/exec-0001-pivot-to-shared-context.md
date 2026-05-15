---
pack: exec-0001-pivot-to-shared-context
phase: 2
created: 2026-05-15
produces:
  - threads/phase2/exec-0001-pivot-to-shared-context.md
  - new memory/ directory mirroring ~/.claude/projects/.../memory/
  - removed top-level data/, src/, visualizations/ directories
  - updated docs/status-baseline.md (clarifying header)
  - updated handoff/start-here.md (link to memory/)
  - updated instructions/dialogue-common.md (close-out memory-mirror refresh step)
  - updated handoff/current-state.md (note the push and the memory mirror)
  - main pushed to origin
related:
  - ../../../docs/cri_architectural_design_doctrine.md
  - ../../execution-common.md
  - ../../dialogue-common.md
  - ../../../threads/phase2/plan-0001-phase-2-activation.md
  - ../../../threads/phase2/plan-0002-pivot-to-shared-context.md
---

# Execution: pivot to shared context — mirror memory, cleanup, push

## You are

A Claude Code session running in the CRI repository as an **Execution** session ("Do"). **Before doing anything, read [../../execution-common.md](../../execution-common.md).** The rules there apply throughout this pack.

This pack mirrors the Code-side Claude memory into the repo, does small cleanups, and pushes to GitHub. The motivating problem is the Code ↔ Chat parity gap: Claude Code keeps memory locally under `~/.claude/`; Claude Chat on web/mobile has no access to it. Mirroring into the repo gives any Claude conversation that can read GitHub a window into the same memory. There's an upstream feature request open for unified memory; this pack is the per-project workaround until that gap closes.

Read the pack through before starting — the push at the end is real.

## Scope

Five substantive moves, then commit and push:

1. **Mirror the Code-side memory** from `~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/` to `<repo>/memory/`. Straight copy, no curation, no editing. `MEMORY.md` plus the eight named memory files.
2. **Remove orphan top-level cruft** — the directories `data/`, `src/`, `visualizations/` at the repo root. They predate `exec-0001`'s restructure and are gitignored cruft.
3. **Add a one-line header to `docs/status-baseline.md`** clarifying it's a pre-doctrine reference, not current state. (Open question carried since `plan-0008`.)
4. **Add a one-line pointer in `handoff/start-here.md`** to the new `memory/` directory.
5. **Add one paragraph to `instructions/dialogue-common.md`** *Close-out* section: if memory was updated during a session, refresh the in-repo mirror before staging. Keeps the mirror current.

Then commit (one commit for steps 1–5), push, update `handoff/current-state.md`, commit (one more), push again.

**Behavior changes** worth recording in the thread file's *Decisions*:

- The repo now carries the Code-side Claude memory under `memory/`. It's a snapshot at the push moment; future Dialogues refresh it at close-out per the new `dialogue-common.md` rule.
- The repo is published to `https://github.com/keviv8/cri.git`. The long-night record at `threads/0000-the-long-night.md` is gitignored and remains absent from the remote.

**Out of scope**:

- Mirroring memory from any other Claude Code project. CRI-only.
- Adding any editorial / boundary-setting layer between the memory and Claude conversations (no `working-with-claude.md` or similar).
- License, badges, public-release signaling.

## Context to read before acting

1. [../../execution-common.md](../../execution-common.md)
2. [../../../docs/cri_architectural_design_doctrine.md](../../../docs/cri_architectural_design_doctrine.md) — at least skim
3. [../../../threads/phase2/plan-0002-pivot-to-shared-context.md](../../../threads/phase2/plan-0002-pivot-to-shared-context.md) — the Dialogue that produced this pack
4. Files you'll be updating: [../../../handoff/current-state.md](../../../handoff/current-state.md), [../../../handoff/start-here.md](../../../handoff/start-here.md), [../../../docs/status-baseline.md](../../../docs/status-baseline.md), [../../dialogue-common.md](../../dialogue-common.md)
5. [../../../.gitignore](../../../.gitignore) — confirm `threads/0000-the-long-night.md` is still ignored

## Pre-flight

Per [../../execution-common.md](../../execution-common.md):

- `git status` — should be clean.
- `git log --oneline -6` — top two commits should be `plan-0002` and `plan-0001` of phase 2.
- `git branch --show-current` — `main`.
- `git remote -v` — `origin → https://github.com/keviv8/cri.git`.
- `docker-compose ps -a` — `cri-void` should be `Up`.
- `curl -s http://localhost:8001/healthz` — JSON running-message.
- `ls ~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/` — should list `MEMORY.md` and eight other `.md` files. Count must match (the source directory's exact composition is what's being mirrored).
- `ls -la` (in repo root) — `data/`, `src/`, `visualizations/` directories should exist with only gitignored contents.
- `git ls-files data/ src/ visualizations/ 2>/dev/null` — should return no tracked files.
- `git ls-files threads/0000-the-long-night.md` — should return no output (gitignored).
- `ls memory/ 2>/dev/null` — should fail or be empty (directory doesn't exist yet).
- `ls handoff/working-with-claude.md 2>/dev/null` — should fail (file was removed during the Dialogue's revision).

If anything surprises, report before proceeding.

## What to do

### 0. Prep commit (defensive fallback — usually a no-op)

If pre-flight showed clean, skip.

### 1. Mirror the Claude memory

```bash
mkdir -p memory
cp -R ~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/. memory/
ls memory/
```

The trailing `/.` on the source path copies the *contents* of the source directory, not the directory itself. The destination ends up as `<repo>/memory/MEMORY.md`, `<repo>/memory/user_cri_orientation.md`, etc.

Expected `ls memory/`: `MEMORY.md`, `user_cri_orientation.md`, `user_cri_voice_and_circle.md`, `user_cri_lexicon.md`, `user_cri_epistemic_frame.md`, `project_cri_doctrine_vs_code.md`, `project_cri_origin_night.md`, `feedback_planning_execution_split.md`, `project_cri_storage_decision.md`. Nine files.

If the count is off (extra or missing files), surface before proceeding. **Do not edit the mirrored files.** The mirror is straight; the local store stays the source of truth.

### 2. Remove orphan top-level directories

These three predate `exec-0001`'s restructure and contain only gitignored cruft (verified by `git ls-files` in pre-flight returning empty).

```bash
rm -rf data
rm -rf src
rm -rf visualizations
ls
```

Expected `ls` result: `README.md`, `docker-compose.yml`, `docs`, `env`, `handoff`, `instructions`, `memory`, `output`, `threads`, `void_service` (plus any other top-level items that should be there). The three removed should not appear; the new `memory` should.

### 3. Add a clarifying header to `docs/status-baseline.md`

Open [../../../docs/status-baseline.md](../../../docs/status-baseline.md). Read the first few lines to understand structure.

Insert this block at the very top (before the existing first line, with a blank line between it and the original content):

```markdown
> **This is a pre-doctrine baseline reference.** It describes the project state from before the doctrine of 2026-05-13 was authored, captured as a snapshot from that point. It is *not* current state — see [`../handoff/current-state.md`](../handoff/current-state.md) for what runs today.

```

Do not modify the existing content. The historical snapshot is what it is.

### 4. Add a one-line pointer to `handoff/start-here.md`

Open [../../../handoff/start-here.md](../../../handoff/start-here.md). Find the *Where to read next* section. Add this bullet in a position that reads naturally — likely after the *what is CRI* bullet:

```markdown
- For the *Claude memory* mirrored from Claude Code: [`../memory/`](../memory/) — orientation, voice, lexicon, epistemic frame, project memory, feedback. Read at the start of any Claude conversation on CRI.
```

No other changes to `start-here.md`.

### 5. Add the memory-mirror refresh paragraph to `instructions/dialogue-common.md`

Open [../../dialogue-common.md](../../dialogue-common.md). Find the *Close-out* section. After the three existing numbered steps (write thread, commit, confirm clean), add this paragraph:

```markdown
**Keep the memory mirror current.** If you wrote to `~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/` during the session (via the Write or Edit tool), refresh the in-repo mirror at `memory/` before staging:

```bash
cp -R ~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/. memory/
```

This keeps phone-Chat (and any Claude reading the repo) current with Code memory. The mirror is a snapshot, not a live link.
```

No other changes to `dialogue-common.md`.

### 6. Smoke test V.O.I.D.

The cleanup and the mirror don't touch runtime, but confirm:

```bash
docker-compose ps -a
curl -s http://localhost:8001/healthz
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://localhost:8001/
```

Expected: `cri-void` Up; `/healthz` returns the JSON running-message; `/` returns HTTP 200.

If anything is off, stop and surface.

### 7. Stage and commit the cleanup + mirror + small updates

**Stage by name.**

```bash
git add memory
git add docs/status-baseline.md
git add handoff/start-here.md
git add instructions/dialogue-common.md
git status
```

Expected staged set (12 entries):

- `memory/MEMORY.md` plus the eight named memory files under `memory/` — nine new files
- `docs/status-baseline.md` (modified)
- `handoff/start-here.md` (modified)
- `instructions/dialogue-common.md` (modified)

The orphan-dir removals (step 2) don't appear in `git status` — those directories weren't tracked.

If anything unexpected shows as staged (e.g., a `void_service/data/sessions/*` file), unstage with `git restore --staged`.

Then commit:

```bash
git commit -m "$(cat <<'EOF'
phase 2, exec-0001 (1/2): mirror Claude memory, cleanup orphans, baseline header

Per instructions/phase2/prompt-packs/exec-0001-pivot-to-shared-context.md.

- Mirrors the Code-side Claude memory from
  ~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/ to
  <repo>/memory/. Straight copy: MEMORY.md plus eight named memory
  files. No curation, no editing. Gives any Claude reading the repo
  (phone, web) the same context as Claude Code.
- Removes top-level data/, src/, visualizations/ directories that
  predated exec-0001's restructure. All gitignored cruft. Filesystem
  cleanup, no git deletion.
- Adds a clarifying header to docs/status-baseline.md noting it's a
  pre-doctrine baseline reference, not current state.
- Adds a pointer to memory/ in handoff/start-here.md.
- Updates instructions/dialogue-common.md to require a memory-mirror
  refresh at Dialogue close-out if memory was written during the
  session. Keeps the mirror current.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

### 8. Push `main` to `origin/main`

Before pushing, confirm the long-night gitignore is intact:

```bash
git ls-files threads/0000-the-long-night.md
# Expected: no output (file is gitignored, not tracked)
```

If that returns any output, **stop**. Do not push. Surface.

If clean:

```bash
git push origin main
```

Verify:

```bash
git log origin/main..main --oneline
# Expected: no output (main no longer ahead of origin/main)
```

Optionally browse `https://github.com/keviv8/cri` to confirm:
- README renders cleanly.
- `memory/` is present at root with the nine files.
- `threads/` does NOT contain `0000-the-long-night.md`.

### 9. Update `handoff/current-state.md`

- Set *Last updated* to today's date with reference to `exec-0001-pivot-to-shared-context`.
- Add a short note (in the *Phase status* section, or as a new short subsection nearby) saying the repo is published at `https://github.com/keviv8/cri.git`, that Claude memory is mirrored at `memory/`, and that the long-night record is gitignored.

Suggested phrasing (adjust as needed):

> As of 2026-05-15, the repo is published to `https://github.com/keviv8/cri.git`. The Code-side Claude memory is mirrored at [`../memory/`](../memory/) so any Claude conversation that can read GitHub (phone, web) sees the same context as Claude Code. The mirror is refreshed at Dialogue close-out per [`../instructions/dialogue-common.md`](../instructions/dialogue-common.md). The long-night record at `threads/0000-the-long-night.md` is gitignored and remains private.

Keep the rest of the file as-is.

### 10. Write the thread file

`threads/phase2/exec-0001-pivot-to-shared-context.md`, using [../../../threads/_template.md](../../../threads/_template.md).

Breadcrumb names the next move as: *the instrument is being used; phone-Chat now has read access to the same Claude memory; phase 2 packs draft as concerns emerge from real use*.

Record in *Decisions*:
- The memory mirror was created straight, no curation.
- The orphan top-level dirs were removed (with file count from pre-flight verification).
- The push succeeded; GitHub URL is `https://github.com/keviv8/cri.git`.
- The long-night record was confirmed gitignored and absent from the remote.
- `dialogue-common.md` updated to require memory mirror refresh at close-out.

### 11. Commit the current-state update + thread file, push the follow-up

```bash
git add handoff/current-state.md
git add threads/phase2/exec-0001-pivot-to-shared-context.md
git status   # exactly two files staged
```

Then:

```bash
git commit -m "$(cat <<'EOF'
phase 2, exec-0001 (2/2): record the push and memory mirror in current-state

Per instructions/phase2/prompt-packs/exec-0001-pivot-to-shared-context.md.

Updates handoff/current-state.md with the GitHub URL, the memory mirror
note, and the long-night gitignore confirmation. Adds the exec thread.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"

git push origin main
```

The follow-up push lands the recording-of-the-push on the remote, including a fresh memory mirror state (if any memory was updated during this Dialogue → Do session pair, the close-out discipline takes care of it). Symmetry: the remote sees what happened, including the moment of the push.

## What not to do

- **Do not edit the contents of any mirrored memory file.** The mirror is straight. If memory needs to change, change the source at `~/.claude/projects/.../memory/` and re-mirror.
- **Do not add `handoff/working-with-claude.md` or any other editorial layer** between memory and Claude conversations. The memory files do the work without curation. The previous Dialogue draft of that file was deleted deliberately.
- Do not modify the doctrine, the pruning-plan, the storage-decision, or any phase-1 thread or pack. Closed records.
- Do not add a license, badges, contributing guide, or any public-release-signaling content.
- Do not announce the push anywhere.
- Do not push tags, force-push, or rewrite history.
- Do not use `git add -A` or `git add -u`. Stage by name.
- If the push fails (hook, network, rejected), do not retry blindly. Surface.

## Definition of done

All observably true:

- [ ] `memory/` exists at the repo root with `MEMORY.md` and eight named memory files matching the source (`ls memory/ | wc -l` returns 9).
- [ ] Top-level `data/`, `src/`, `visualizations/` directories no longer exist on the local filesystem.
- [ ] `docs/status-baseline.md` has the clarifying header at the top; original content intact.
- [ ] `handoff/start-here.md` includes a link to `memory/` in its *Where to read next* section.
- [ ] `instructions/dialogue-common.md` *Close-out* section includes the memory-mirror refresh paragraph.
- [ ] V.O.I.D. still runs; `/healthz` and `/` respond correctly.
- [ ] One commit on `main` for the mirror + cleanup + small updates (step 7).
- [ ] `git push origin main` succeeded; `git log origin/main..main` returns empty.
- [ ] `git ls-files threads/0000-the-long-night.md` returns no output.
- [ ] `https://github.com/keviv8/cri` displays the README, the `memory/` directory, and does NOT contain `threads/0000-the-long-night.md`.
- [ ] `handoff/current-state.md` updated with the GitHub URL, memory mirror note, and *Last updated* bump.
- [ ] `threads/phase2/exec-0001-pivot-to-shared-context.md` exists with a real breadcrumb.
- [ ] Follow-up commit on `main` (step 11), pushed.

## What to write at the end

Per [../../execution-common.md](../../execution-common.md):

1. Thread file: `threads/phase2/exec-0001-pivot-to-shared-context.md`
2. Updated: [../../../handoff/current-state.md](../../../handoff/current-state.md)
3. No `output/phase2/` artifacts expected.
