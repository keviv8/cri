---
title: Common rules for Execution sessions
applies_to: every prompt pack under instructions/*/prompt-packs/
created: 2026-05-14
---

# Common rules for Execution sessions

Every Execution Claude Code session in this repo ("Do") operates under these rules, in addition to whatever its specific prompt pack says. If a pack contradicts this file, the pack wins — but the contradiction must be noted in the thread file at the end.

## Before you act

1. Read [../docs/cri_architectural_design_doctrine.md](../docs/cri_architectural_design_doctrine.md), at least in skim. The doctrine is the spine — your work has to respect it.
2. Read [../handoff/current-state.md](../handoff/current-state.md). This is the ground truth for what runs and what doesn't right now.
3. Read your prompt pack fully, and every file the pack links to under "Context to read before acting," before making any change.
4. Note where you are in the phase sequence — [../handoff/phases.md](../handoff/phases.md) and the latest thread under [../threads/](../threads/).

## Pre-flight: working-tree state

Before running your pack's substantive steps, check the working tree.

**Normal case.** Planning threads commit their own artifacts at close (see [dialogue-common.md](dialogue-common.md) — *Close-out*). So the working tree at the start of every Execution session should be clean. If `git status` is clean, proceed to the pack's substantive steps.

**Defensive fallback.** If `git status` shows uncommitted Planning artifacts (files under `handoff/`, `instructions/`, `threads/`, `output/`, `docs/`, or `.gitignore` changes from a Planning thread), you've inherited a Dialogue close-out that didn't complete. Don't blame the prior session — just stabilize. Make a separate prep commit before proceeding to the pack's own work:

1. Stage by name (directories are fine): `git add handoff/ instructions/ ...`. Don't use `git add -A` or `git add .`.
2. Commit message: `prep: scaffold per plan-NNNN-<slug>` (or similar), with the Co-Authored-By trailer.
3. Note the prep commit in your thread file's *Decisions* section at the end.

Modified runtime artifacts (e.g., files under `void_service/data/`) are **not** Planning artifacts; leave them alone unless your pack says otherwise.

If your pack's "What to do" includes its own prep step, follow the pack.

When checking container state in pre-flight, prefer `docker-compose ps -a` over `docker-compose ps`. The latter only lists *running* containers; stopped-but-not-removed containers are invisible until `docker-compose down` is called, which can make the pre-prune state look cleaner than it actually is.

## Discipline

- An Execution session does code changes, compose edits, branch creation, file deletions, and commits. It does **not** do speculative refactors, drive-by improvements, or "while I'm here" cleanups outside the pack's scope.
- If you encounter something out of scope that's worth fixing, **flag it** in the thread file's open-questions section. Don't fix it.
- If you encounter something in the codebase that contradicts the pack's assumptions, **stop and surface it** before continuing. Better one paused turn than a wrong direction taken silently.
- Trust the doctrine over your defaults. If your instinct is to add a fallback, validation, abstraction, or future-proofing layer, ask whether the doctrine sanctions it (§4.4, §12, §13.2). If not, omit it.

## Safety

- Before any destructive action — `git reset --hard`, `git push --force`, deleting branches, `rm -rf`, `docker volume rm`, `docker system prune` — confirm with the user.
- Never `--no-verify`, `--no-gpg-sign`, or bypass hooks unless the pack explicitly says so.
- Don't commit `.env`, credentials, or files that look like secrets.
- Stage files by name (`git add <path>`), not `git add -A` / `git add .`.
- **Verify, don't assume.** Bring up services, curl endpoints, check actual output before claiming the work landed.

## Branching

- Phase-level pruning or destructive runtime changes get an **archive branch first** (e.g., `platform-archive` before pruning the platform). The branch captures the pre-change state at the exact commit.
- Day-to-day execution work happens on `main` unless the pack says otherwise.
- Push the archive branch to the remote if a remote is configured. If not, leave it local and note this in the thread file.

## What you must write at the end

Every Execution session ends with three things:

1. **A thread file** at `threads/phaseN/exec-NNNN-<slug>.md`, using [../threads/_template.md](../threads/_template.md). The breadcrumb at the bottom is mandatory — daily blocks with intermittent breaks make resumption-after-a-pause cheap only when the breadcrumb is honest.
2. **An update to [../handoff/current-state.md](../handoff/current-state.md)** if any of the snapshot changed (it almost always will). Update the "Last updated" line. Move items between *what runs*, *what's planned*, and *what's deferred* as appropriate.
3. **Any artifacts** under `output/phaseN/` if the work produced before/after diffs, screenshots, comparison reports, etc.

## What you should not write

- Don't restate the doctrine in your thread file or in code comments. Reference it.
- Don't write multi-paragraph commit messages. One-line title, optional short body, Co-Authored-By trailer if relevant.
- Don't write documentation that re-explains what the code already says.
- Don't write speculative TODOs into the code. Open questions belong in the thread file's open-questions section.

## Tone

The user is in the loop. Brief, specific updates between steps. Flag surprises early. The repo's writing aims for *personal in voice, public in care* — see [../handoff/start-here.md](../handoff/start-here.md). Match that.

## On memory

Read `~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/MEMORY.md` at start. Update memory files only when something has genuinely changed about the user, the project, or settled feedback — not as a session log. Anything that matters to future readers belongs in this repo, not only in memory.
