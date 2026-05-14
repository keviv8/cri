---
pack: exec-0001-archive-and-prune-compose
phase: 1
created: 2026-05-14
produces:
  - threads/phase1/exec-0001-archive-and-prune-compose.md
  - updated docker-compose.yml
  - new git branch: platform-archive
  - updated handoff/current-state.md
related:
  - ../../../docs/cri_architectural_design_doctrine.md (§4.1, §4.2, §11.4)
  - ../../execution-common.md
  - ../pruning-plan.md
  - ../../../threads/phase1/plan-0001-pruning-and-scaffold.md
---

# Execution: archive the platform layer and prune docker-compose to V.O.I.D.-only

## You are

A Claude Code session running in the CRI repository as an **Execution** session ("Do"). **Before doing anything, read [../../execution-common.md](../../execution-common.md).** The rules there apply throughout this pack.

## Scope

Bring CRI's runtime into accord with the doctrine's §4.1, §4.2, and §11.4 by:

1. Creating a `platform-archive` branch from the current `main` so the pre-prune state is preserved at its exact commit
2. On `main`, reducing `docker-compose.yml` to a single V.O.I.D. service
3. On `main`, removing the source folders for the platform layer (`gateway/`, `mind_service/`, `backend/`, `dashboard/`) — they remain available on `platform-archive`
4. Removing the orphan Neo4j volumes from the local docker environment (the user has already confirmed no data needs retaining)
5. Bringing up the pruned stack and verifying V.O.I.D. responds

This pack does **not** touch V.O.I.D.'s code, fix its persistence bugs, add session types, change the README, or remove any code under `void_service/`. Those are separate packs (`exec-0002` onwards in [../pruning-plan.md](../pruning-plan.md)).

## Context to read before acting

1. [../../execution-common.md](../../execution-common.md) — common rules for every Execution session
2. [../../../docs/cri_architectural_design_doctrine.md](../../../docs/cri_architectural_design_doctrine.md) — at least skim §4 and §11
3. [../pruning-plan.md](../pruning-plan.md) — the durable plan this pack executes one step of
4. [../../../handoff/current-state.md](../../../handoff/current-state.md) — current snapshot; you'll update it at the end
5. [../../../docker-compose.yml](../../../docker-compose.yml) — the file you'll rewrite

## Pre-flight

Run these and report back to the user. Don't proceed if any of them surprise:

- `git status` — working tree should be reasonably clean. The doctrine doc and a few `void_service/data/` files may be modified; that's fine. Anything else, ask.
- `git branch --show-current` — should be `main`. If not, ask.
- `git remote -v` — note whether there's a remote configured. The archive branch will be pushed only if there is.
- `docker info | head -5` — confirm docker is running.
- `docker-compose ps` — note what's currently up.
- `docker volume ls | grep cri` — note any project volumes (probably `cri_neo4j_data` and `cri_neo4j_logs`).

If pre-flight clears, summarize the state in one short paragraph to the user before proceeding.

## What to do

### 0. Prep commit if Planning artifacts are uncommitted

`plan-0001-pruning-and-scaffold` produced a substantial set of Planning artifacts (the doctrine doc, `handoff/`, `instructions/`, `threads/`, `output/`, and a `.gitignore` change). Planning threads do not commit; the prep is Execution's job. Per [../../execution-common.md](../../execution-common.md) — "Pre-flight: working-tree state".

If pre-flight showed those files as untracked or modified, stage and commit them on `main` *before* creating the archive branch, so `platform-archive` carries the same state:

```bash
git add .gitignore
git add docs/cri_architectural_design_doctrine.md
git add handoff/ instructions/ output/ threads/
git status   # 0000-the-long-night.md should be excluded via .gitignore; verify
git commit -m "$(cat <<'EOF'
scaffold: doctrine, planning folders, gitignore long-night

Per plan-0001-pruning-and-scaffold. Adds the doctrine document, the
four planning folders (threads, instructions, handoff, output) with
phase 1 starter content, and a gitignore entry for the private
origin-night record. No service code is touched.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

Do **not** stage `void_service/data/binary_chart.png` or `void_service/data/rng_data.csv` — those are runtime data, not Planning artifacts.

If pre-flight showed the scaffold already committed, skip this step.

### 1. Create the archive branch

```bash
git checkout -b platform-archive
git checkout main
```

This leaves `main` and `platform-archive` pointing at the same commit. Future commits on `main` move it forward; `platform-archive` stays anchored to the pre-prune state.

If `git remote -v` showed a remote, push the branch:

```bash
git push -u origin platform-archive
```

If no remote, leave it local and note this in the thread file's *Decisions* section.

### 2. Stop the currently running compose stack

```bash
docker-compose down
```

If nothing is running, this is a no-op. Continue either way.

### 3. Rewrite docker-compose.yml

Replace the entire contents of [../../../docker-compose.yml](../../../docker-compose.yml) with:

```yaml
services:
  void-service:
    build:
      context: ./void_service
    container_name: cri-void
    ports:
      - "8001:8001"
    volumes:
      - ./void_service:/app
    restart: unless-stopped
```

Notes:
- The `volumes: - ./void_service:/app` mount is preserved from the previous configuration so local edits to V.O.I.D.'s code are picked up without rebuild.
- The top-level `volumes:` section (which held `neo4j_data` and `neo4j_logs`) is gone — nothing needs a named volume after this prune.
- `container_name: cri-void` gives the V.O.I.D. container a predictable name.

### 4. Remove the platform-layer source folders from main

```bash
git rm -r gateway mind_service backend dashboard
```

These remain available on `platform-archive`. If a future builder wants to read or revive them, `git checkout platform-archive -- <path>` works.

Do **not** delete `void_service/` or `docs/`, and do **not** touch `threads/`, `instructions/`, `handoff/`, `output/`, the root `README.md`, or `.gitignore`.

### 5. Remove the orphan Neo4j volumes from local docker

The user has confirmed no Neo4j data needs retaining:

```bash
docker volume rm cri_neo4j_data cri_neo4j_logs
```

If either volume doesn't exist, docker will report it; that's fine — proceed.

### 6. Build and bring up the pruned stack

```bash
docker-compose up --build -d
```

Wait for the container to be healthy, then verify:

```bash
docker-compose ps
curl -s http://localhost:8001/
```

Expected:
- `docker-compose ps` shows exactly one container: `cri-void`, state `Up`
- `curl` returns `{"message":"V.O.I.D. Service is Running!"}`

If either check fails, **stop**. Do not commit. Surface the failure to the user.

### 7. Update handoff/current-state.md

Per [../../execution-common.md](../../execution-common.md):

- Set "Last updated" to today's date and note this thread (`exec-0001-archive-and-prune-compose`)
- Under *What runs*: reduce to V.O.I.D. only on port 8001; remove the gateway, mind, backend, neo4j, and dashboard entries
- Under *What's planned — phase 1*: strike or update the "prune the docker-compose" bullet to reflect that it's done
- Under *What's deferred*: add a note that the archive branch `platform-archive` now exists locally (and on remote, if pushed)

Keep the file's tone and structure; don't rewrite sections that didn't change.

### 8. Write the thread file

At `threads/phase1/exec-0001-archive-and-prune-compose.md`, using [../../../threads/_template.md](../../../threads/_template.md). Fill it honestly — what actually happened, including any surprises, deviations, or things you noticed out of scope (in *Open questions*, not in code).

The breadcrumb at the end should name the next natural pack: `exec-0002-fix-void-persistence`.

### 9. Stage and commit

```bash
git add docker-compose.yml
git add -u                                                        # picks up the deletions from step 4
git add handoff/current-state.md
git add threads/phase1/exec-0001-archive-and-prune-compose.md
git status                                                        # sanity check before committing
```

Confirm the staged set matches the expected scope, then commit using a HEREDOC:

```bash
git commit -m "$(cat <<'EOF'
phase 1, exec-0001: archive platform layer and prune compose to V.O.I.D.-only

Per docs/cri_architectural_design_doctrine.md §4.1, §4.2, §11.4 and
instructions/phase1/pruning-plan.md. Gateway, M.I.N.D., backend, Neo4j,
and the separate dashboard have been archived on the platform-archive
branch and removed from main. The runtime is now V.O.I.D.-only.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

Do **not** push `main` unless the user explicitly asks. The archive branch may be pushed (step 1), but `main` waits for the user's word.

## What not to do

- Do not modify any file under `void_service/`. The bugs there (the persistence and visualization endpoints discarding live session data) are real and acknowledged — fixing them is `exec-0002`.
- Do not touch the root `README.md` — it's still pre-doctrine and needs a rewrite, but that's `exec-0007`.
- Do not delete `void_service/data/` or anything inside it.
- Do not force-push, amend prior commits, or rewrite history.
- Do not introduce any new dependency, abstraction, or scaffolding in this pack. This pack is about *removal*.
- Do not push `main` to the remote without explicit user confirmation.
- If `docker-compose up --build` fails, do not push, do not commit; surface the failure and stop.

## Definition of done

All of these must be observably true:

- [ ] Branch `platform-archive` exists locally, anchored at the pre-prune commit (pushed to remote iff a remote is configured).
- [ ] On `main`, `docker-compose.yml` contains only the V.O.I.D. service as specified in step 3.
- [ ] On `main`, the folders `gateway/`, `mind_service/`, `backend/`, and `dashboard/` no longer exist.
- [ ] `docker volume ls | grep cri` returns no `cri_neo4j_*` volumes.
- [ ] `docker-compose ps` shows exactly one container: `cri-void`, state `Up`.
- [ ] `curl -s http://localhost:8001/` returns `{"message":"V.O.I.D. Service is Running!"}`.
- [ ] [../../../handoff/current-state.md](../../../handoff/current-state.md) has been updated per step 7.
- [ ] `threads/phase1/exec-0001-archive-and-prune-compose.md` exists, written from the template, with a real breadcrumb naming `exec-0002-fix-void-persistence` as the next pack.
- [ ] One commit on `main` with the message from step 9. No `main` push without explicit user confirmation.

## What to write at the end

Per [../../execution-common.md](../../execution-common.md):

1. Thread file: `threads/phase1/exec-0001-archive-and-prune-compose.md`
2. Updated: [../../../handoff/current-state.md](../../../handoff/current-state.md)
3. No `output/phase1/` artifacts are expected from this pack — there's nothing to capture beyond the diff itself
