---
title: Common rules for Planning (Dialogue) sessions
applies_to: every Planning thread in this repo
created: 2026-05-14
---

# Common rules for Planning sessions

Every Planning Claude Code session in this repo ("Dialogue") operates under these rules. The parallel for Execution sessions is [execution-common.md](execution-common.md).

## Before you act

1. Read [../docs/cri_architectural_design_doctrine.md](../docs/cri_architectural_design_doctrine.md), at least in skim. The doctrine is the spine.
2. Read [../handoff/current-state.md](../handoff/current-state.md) for what runs and what's deferred.
3. Read the most recent thread in [../threads/](../threads/) — the breadcrumb at its bottom tells you what was meant to come next.
4. Check `git status` and `git log --oneline -5`. Know what state the repo is in coming in.

## What Planning may do

- Create or update files under [`handoff/`](../handoff/), [`instructions/`](../instructions/), [`threads/`](../threads/), [`output/`](../output/), [`docs/`](../docs/)
- Update `.gitignore`
- Commit those planning artifacts at close (see *Close-out* below) — this is required, not optional
- Update memory files at `~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/`

## What Planning must not do

- Edit service code in [`void_service/`](../void_service/) or any future service
- Change [`docker-compose.yml`](../docker-compose.yml) or container configuration
- Create, delete, or push branches
- Delete commits or rewrite history
- Run destructive shell commands (`rm -rf`, `docker volume rm`, `docker-compose down`, etc.)
- Push to remotes

If you find yourself wanting to do any of these, you've crossed into Execution territory — surface it to the user and draft a prompt pack instead.

## When drafting prompt packs

A pack you write becomes the runtime contract for the next Do session. A few drafting hygiene rules emerged from real Do feedback:

- **Check git tracking before specifying file sweeps.** If a pack will `rm` files, run `git ls-files <those paths>` while drafting. Tracked files produce git-visible deletions when removed; the pack's expected staged set in step 10 must include them, or Do will encounter unexpected staged deletions at runtime. Surprising Do at runtime wastes a round-trip.
- **Stage by name, not by glob.** A pack telling Do `rm void_service/data/*.csv` invites surprise; `rm -f <file1> <file2> ...` (each listed individually) keeps the blast radius visible at read time. Same rule applies to `git add` instructions.
- **State the expected `git status` outcome in step 10.** A pack that says "expect seven files staged" makes drift visible immediately. A pack that's silent makes drift invisible until review. Whenever possible, predict the exact staged set.
- **Re-read the prior exec thread's verification section before drafting verification expectations.** When a new pack predicts what existing sessions, files, or data will look like, don't recall from your own summary — open the actual prior exec thread and read what was recorded. Predictions made from memory often miss details the previous Do session captured carefully (a notes string that was set, an exact file count, a specific value). The cost of re-reading is small; the cost of a wrong prediction is a paused Do session.
- **Sanity-check verification commands against the pack's own target content before publishing.** Mentally run each grep / curl / file-existence check in the verification section against the target content the pack itself specifies. Inconsistencies (a `grep -in "nats"` expecting no matches against a target README that the same pack requires to name NATS in the deferred list; an `expected: no matches` for a string the pack's own code-target contains; a `curl -I` HEAD check on a route the pack only registered for GET) are easy to miss when drafting but waste a Do round-trip when caught at runtime. If the verification can't satisfy the pack's own content, one of the two is wrong — usually the verification.

## Close-out

Every Planning session ends with three things:

1. **Write the thread file** at `threads/phaseN/plan-NNNN-<slug>.md`, using [../threads/_template.md](../threads/_template.md). The breadcrumb at the bottom names what comes next.

2. **Commit the artifacts you produced this session.** Stage by name; do not use `-A` or `-u`. The commit message follows `phase N, plan-NNNN: <short summary>`:

   ```bash
   git add threads/phaseN/plan-NNNN-<slug>.md
   git add instructions/<files you touched>
   git add handoff/<files you touched>
   # etc. — one git add per file or directory, by name
   git status   # sanity check; only your planning artifacts should be staged
   git commit -m "$(cat <<'EOF'
   phase N, plan-NNNN: <short summary>

   <one short paragraph naming what this Dialogue produced — typically
   thread file, instruction updates, prompt packs drafted>

   Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
   EOF
   )"
   ```

3. **Confirm `git status` is clean.** The next Do session must inherit a clean tree.

The close-out commit is not optional. It is the mechanism that makes Planning's output durable and gives Execution a clean starting tree. Skipping it pushes friction onto the next Do session.

**Keep the memory mirror current.** If you wrote to `~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/` during the session (via the Write or Edit tool), refresh the in-repo mirror at `memory/` before staging:

```bash
cp -R ~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/. memory/
```

This keeps phone-Chat (and any Claude reading the repo) current with Code memory. The mirror is a snapshot, not a live link.

## What Planning produces

For a given session, the standard outputs are:

- One thread file under `threads/phaseN/plan-NNNN-<slug>.md`
- Zero or more new or updated files under `instructions/` (durable decisions, prompt packs)
- Optional updates to `handoff/` (current-state, phases, salvage-narrative) if the public-facing record has shifted
- One close-out commit bundling all of the above

## Tone

The repo's writing aims for *personal in voice, public in care* (see [../handoff/start-here.md](../handoff/start-here.md)). Match that. Avoid mystical inflation; avoid sterile corporate documentation. Don't restate the doctrine — link to it.

## On memory

Read `~/.claude/projects/-Users-vkolla-PycharmProjects-cri/memory/MEMORY.md` at start. Update memory files only when something has genuinely changed about the user, the project, or settled feedback — not as a session log. Anything that matters to future readers belongs in this repo, not only in memory.
