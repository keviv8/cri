---
pack: exec-0008-stream-cleanup
phase: 1
created: 2026-05-14
produces:
  - threads/phase1/exec-0008-stream-cleanup.md
  - updated void_service/main.py
  - updated handoff/current-state.md
related:
  - ../../../docs/cri_architectural_design_doctrine.md (§4.2, §12)
  - ../../execution-common.md
  - ../pruning-plan.md
  - ../../../threads/phase1/plan-0008-draft-exec-0008.md
  - ../../../threads/phase1/exec-0007-readme-rewrite.md
  - ../../../threads/phase1/exec-0006-local-html-ui.md
---

# Execution: retire the `/session/stream` endpoint

## You are

A Claude Code session running in the CRI repository as an **Execution** session ("Do"). **Before doing anything, read [../../execution-common.md](../../execution-common.md).** The rules there apply throughout this pack.

This is the smallest substantive pack in phase 1. Read it through once — the work itself is six lines of deletion, but the verification is what makes it complete.

## Scope

The `/void/session/stream` endpoint has been redundant since `exec-0002`. It duplicates `/void/session/{session_id}/data` in everything but URL shape — same in-memory read, same return value modulo a key name (`bits` vs `sequence`). Six consecutive Do sessions have flagged it as overdue cleanup. Now that the UI from `exec-0006` is in place and uses `/data` exclusively, no client uses `/stream`. The endpoint is pure dead surface.

This pack retires it. Three files touch:

1. **`void_service/main.py`** — delete the six-line endpoint block (the `@void_api.get("/session/stream")` decorator and the `stream_session` function).
2. **`handoff/current-state.md`** — remove `/void/session/stream` from the comma-separated endpoint list in *What runs*.
3. **New thread file** recording the cleanup.

That's it. No other code changes, no schema migrations, no new endpoints, no UI changes.

**Behavior change worth recording** (note in the thread's *Decisions*): `GET /void/session/stream?session_id=...` now returns `404` (FastAPI's default for unregistered paths). It used to return either `200 {"bits": "..."}` (for an in-memory active session) or `404` (for unknown session). Same outcome for unknown sessions; the active-session case loses the alternate access path.

**Out of scope**:

- Touching historical references in `instructions/phase1/prompt-packs/*.md`. Those packs *correctly* preserved what was deferred at the time; they're a historical record, not living docs.
- Touching `docs/status-baseline.md` or `docs/baseline/openapi/void-openapi.json`. These are frozen pre-doctrine baseline snapshots; updating them would be revisionist.
- Declaring phase 1 closed. That's the next Dialogue's job (likely `plan-0009-phase-1-close`), with handoff/phases.md updates and a closure ceremony.
- Removing any other endpoint. `/data` and `/stream` were the only duplicate pair; no other redundancies have been flagged.

## Context to read before acting

1. [../../execution-common.md](../../execution-common.md)
2. [../../../docs/cri_architectural_design_doctrine.md](../../../docs/cri_architectural_design_doctrine.md) — §4.2 (small honest core) and §12 (more understandable by one careful builder) — both push toward this cleanup
3. [../pruning-plan.md](../pruning-plan.md)
4. [../../../handoff/current-state.md](../../../handoff/current-state.md) — you'll update this
5. [../../../void_service/main.py](../../../void_service/main.py) — the file you'll edit (specifically the `stream_session` function)

## Pre-flight

Per [../../execution-common.md](../../execution-common.md):

- `git status` — should be clean.
- `git log --oneline -5` — top commit should be `exec-0007` (and the plan-0008 close-out from this Dialogue just above it).
- `docker-compose ps -a` — `cri-void` should be `Up`.
- `curl -s http://localhost:8001/healthz` — should return the JSON running-message.
- **Confirm the endpoint currently exists before removing it.** Run:
  ```bash
  curl -s -w "\nHTTP %{http_code}\n" "http://localhost:8001/void/session/stream?session_id=nothing-exists" -o /dev/null
  ```
  Expected: `HTTP 404` with the FastAPI 404 body for an unknown session id (the route is registered; the session isn't). This proves the route is currently live, so the removal will be a real change.

If anything surprises, report it before proceeding.

## What to do

### 0. Prep commit (defensive fallback — usually a no-op)

If pre-flight showed clean, skip.

### 1. Remove the `/session/stream` endpoint from `void_service/main.py`

Open [../../../void_service/main.py](../../../void_service/main.py). Locate this block (currently around line 92-97):

```python
@void_api.get("/session/stream")
def stream_session(session_id: str):
    session = rng_sessions.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found.")
    return {"bits": session["bits"]}
```

Delete the entire block including the decorator and any trailing blank line that becomes a duplicate gap. The neighboring endpoints (`/session/{session_id}/data` above and `/session/stop` below) should remain separated by exactly one blank line, matching the convention used elsewhere in the file.

No other changes to `main.py`. Do *not* touch any other endpoint, import, or helper.

### 2. Restart V.O.I.D.

```bash
docker-compose restart void-service
```

No rebuild needed — this is a code change, not a dependency change. The bind mount picks up the file edit immediately; the restart re-imports the module.

Wait a couple of seconds for `cri-void` to come back up, then proceed.

### 3. Verify the cleanup

Run these checks in order. **All must pass**:

```bash
# Container healthy
docker-compose ps -a
# Expected: cri-void Up

# Root health endpoint still works
curl -s http://localhost:8001/healthz
# Expected: {"message":"V.O.I.D. Service is Running!"}

# The removed endpoint now 404s
curl -s -w "\nHTTP %{http_code}\n" "http://localhost:8001/void/session/stream?session_id=anything" -o /dev/null
# Expected: HTTP 404 (path no longer registered)

# UI still loads
curl -s -o /dev/null -w "HTTP %{http_code} %{content_type}\n" http://localhost:8001/
# Expected: HTTP 200 text/html; charset=utf-8

# Static UI assets still serve
curl -s -o /dev/null -w "HTTP %{http_code} %{content_type}\n" http://localhost:8001/static/app.js
# Expected: HTTP 200 application/javascript (or text/javascript)

# Inventory and comparison still work
curl -s http://localhost:8001/void/sessions | python3 -m json.tool | head -10
# Expected: JSON with "sessions" key listing what's on disk

curl -s http://localhost:8001/void/comparison | python3 -m json.tool | head -10
# Expected: JSON with by_type and sessions keys

# Confirm no stragglers in the source file
grep -n "session/stream\|stream_session" void_service/main.py
# Expected: no matches
```

Also run a quick end-to-end smoke against a fresh session to confirm the live path still works:

```bash
curl -s -X POST -H "Content-Type: application/json" \
    -d '{"session_id":"verify-0008","session_type":"baseline","intention":"cleanup verify","duration":10}' \
    http://localhost:8001/void/start
# Expected: {"message":"Session verify-0008 started."}

sleep 3
curl -s http://localhost:8001/void/session/verify-0008/data
# Expected: {"sequence":"<2-3 bits>"} via the surviving /data endpoint

curl -s -X POST -H "Content-Type: application/json" \
    -d '{"session_id":"verify-0008","notes":"stream removed, data path still works"}' \
    http://localhost:8001/void/session/stop
# Expected: stopped message with saved_to list
```

If any expectation fails, **stop**. Do not commit. Surface the failure.

### 4. Update `handoff/current-state.md`

Find this line in *What runs* (around line 13):

```
- V.O.I.D.'s API: `/void/start`, `/void/session/{id}/data`, `/void/session/stream`, `/void/session/stop`, `/void/session/{id}/visualization`, `/void/session/{id}/visualization-image`, `/void/sessions`, `/void/sessions/{id}`, `/void/comparison`
```

Remove `/void/session/stream`, and the comma+space before it. The line becomes:

```
- V.O.I.D.'s API: `/void/start`, `/void/session/{id}/data`, `/void/session/stop`, `/void/session/{id}/visualization`, `/void/session/{id}/visualization-image`, `/void/sessions`, `/void/sessions/{id}`, `/void/comparison`
```

Update *Last updated* to today's date and reference `exec-0008-stream-cleanup`.

Don't touch anything else in the file. No runtime behavior changed besides the one endpoint disappearing; the rest of the snapshot is accurate.

### 5. Write the thread file

`threads/phase1/exec-0008-stream-cleanup.md`, using the template. Record explicitly in *Decisions*:

- That `/void/session/stream` is gone; `GET` on the path now returns 404.
- That the `/data` path-param endpoint remains the canonical way to read an active session's bits.
- That historical references in `instructions/phase1/prompt-packs/*.md` and `docs/baseline/*` were left alone (they're correctly preserving what was true at their time).
- That the surviving end-to-end flow was smoke-tested with `verify-0008`.

The breadcrumb names the next move as `plan-0009-phase-1-close` (or similar) — a short closure Dialogue that updates `handoff/phases.md` and audits `handoff/current-state.md` for stragglers before declaring phase 1 done.

### 6. Stage and commit

**Stage by name.**

```bash
git add void_service/main.py
git add handoff/current-state.md
git add threads/phase1/exec-0008-stream-cleanup.md
git status   # three files staged; nothing else
```

If `void_service/data/sessions/verify-0008/*` shows as staged or untracked, that's expected behavior. The `.gitignore` rule for `void_service/data/` covers it; it should show as nothing (already ignored). If somehow staged, **unstage** with `git restore --staged`.

Then commit:

```bash
git commit -m "$(cat <<'EOF'
phase 1, exec-0008: retire /void/session/stream

Per docs/cri_architectural_design_doctrine.md §4.2 (small honest core)
and §12 (more understandable by one careful builder).

The endpoint duplicated /void/session/{session_id}/data in everything
but URL shape (path param vs. query param, "bits" vs. "sequence" key)
and has been flagged as redundant in six consecutive exec threads
since exec-0002. After exec-0006's UI landed using /data exclusively,
no client uses /stream — pure dead surface.

GET /void/session/stream now returns 404 (FastAPI's default for
unregistered paths). The /data endpoint is the canonical way to read
an active session's bits.

Historical references in instructions/phase1/prompt-packs/*.md and
docs/baseline/* are left alone — they correctly preserve what was
true at their time.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

Do **not** push `main` without explicit user confirmation.

## What not to do

- Do not modify any endpoint other than removing `/session/stream`.
- Do not modify imports, helpers, request models, or anything else in `main.py`.
- Do not touch `void_service/src/*.py`, `void_service/ui/*`, `void_service/requirements.txt`, or the Dockerfile.
- Do not touch historical pack contents under `instructions/phase1/prompt-packs/*.md` — they correctly preserve what was deferred at their time.
- Do not touch `docs/status-baseline.md` or `docs/baseline/openapi/void-openapi.json` — frozen pre-doctrine baseline snapshots.
- Do not declare phase 1 closed or modify `handoff/phases.md`. That's the next Dialogue's job.
- Do not push `main`.
- Do not use `git add -A` or `git add -u`. Stage by name.

## Definition of done

All of these must be observably true:

- [ ] `void_service/main.py` no longer contains the `stream_session` function or its decorator. `grep -n "session/stream\|stream_session" void_service/main.py` returns no matches.
- [ ] `docker-compose restart void-service` succeeded; `cri-void` is `Up`; `/healthz` responds.
- [ ] `GET /void/session/stream?session_id=anything` returns HTTP 404.
- [ ] `GET /void/session/{session_id}/data` still works on an active session.
- [ ] `GET /void/sessions` and `GET /void/comparison` both return their usual shapes.
- [ ] `GET /` still returns the HTML page (200 + text/html).
- [ ] `verify-0008` end-to-end smoke (start → data → stop) all responded as expected.
- [ ] `handoff/current-state.md` no longer lists `/void/session/stream` in the endpoint inventory; *Last updated* line bumped to today.
- [ ] `threads/phase1/exec-0008-stream-cleanup.md` exists with a real breadcrumb naming `plan-0009-phase-1-close` (or equivalent) as the next move.
- [ ] One commit on `main` with the message from step 6, staging exactly three files.
- [ ] `main` not pushed without explicit user confirmation.

## What to write at the end

Per [../../execution-common.md](../../execution-common.md):

1. Thread file: `threads/phase1/exec-0008-stream-cleanup.md`
2. Updated: [../../../handoff/current-state.md](../../../handoff/current-state.md)
3. No `output/phase1/` artifacts expected.
