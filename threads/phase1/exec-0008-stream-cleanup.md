---
thread: exec-0008-stream-cleanup
phase: 1
date: 2026-05-15
participants: author, Claude (Execution)
related:
  - ../../instructions/phase1/prompt-packs/exec-0008-stream-cleanup.md
  - ../../instructions/phase1/pruning-plan.md
  - ../../docs/cri_architectural_design_doctrine.md
  - ../../handoff/current-state.md
  - plan-0008-draft-exec-0008.md
  - exec-0007-readme-rewrite.md
---

# Retire the `/session/stream` endpoint

## Frame

Eighth Do session of phase 1, and the smallest substantive one. `/void/session/stream` had been flagged as redundant by six consecutive Do threads since `exec-0002`. After `exec-0006`'s UI landed using `/void/session/{id}/data` exclusively, no client used `/stream`. This pack retired the dead surface — six lines of code deletion plus a one-token edit to `handoff/current-state.md`.

## What happened

- **Pre-flight clean.** Working tree empty; `cri-void` up for ~2 hours; `/healthz` returned the JSON message; `GET /void/session/stream?session_id=nothing-exists` returned 404 (the route was registered, the session was unknown — confirmed the route was live before removal). Dialogue close-out discipline held for the seventh Do session in a row.
- **`void_service/main.py`** — removed the six-line `stream_session` block (decorator + function). Neighboring endpoints (`/session/{id}/data` above and `/session/stop` below) now sit separated by one blank line, matching the file's convention.
- **Restart only, no rebuild** — code change, not dependency change. `docker-compose restart void-service`; `cri-void` came back `Up` in 3 seconds.
- **All seven verification checks passed:**
  - `/healthz` → JSON running-message ✓
  - `GET /void/session/stream?session_id=anything` → HTTP 404 (path no longer registered) ✓
  - `GET /` → HTTP 200, `text/html` ✓
  - `GET /static/app.js` → HTTP 200, `application/javascript` ✓
  - `GET /void/sessions` → JSON inventory ✓
  - `GET /void/comparison` → JSON with `by_type` and `sessions` ✓
  - `grep -n "session/stream\|stream_session" main.py` → no matches ✓
- **End-to-end smoke with `verify-0008`** (baseline, intention="cleanup verify", duration=10, notes="stream removed, data path still works"). `/start` → 200; `/data` at ~3s returned `"0101"`; `/stop` returned 200 with all three sidecar paths. The surviving `/data` path-param endpoint covers the full lifecycle that `/stream` was duplicating.
- **State files** — `handoff/current-state.md` updated: *Last updated* bumped to today, `/void/session/stream` removed from the API list in *What runs*. No other change — no runtime behavior shifted beyond the one endpoint disappearing. Wrote this thread.

## Decisions

1. **`/void/session/stream` is gone.** `GET` on the path now returns 404 (FastAPI's default for unregistered paths). For unknown session ids the response code is the same as before (404); for *active* sessions the alternate access path simply ceases to exist. The `/void/session/{session_id}/data` endpoint is the canonical way to read an active session's bits.
2. **Historical references preserved.** `instructions/phase1/prompt-packs/*.md` and `docs/baseline/*` still mention `/session/stream`. The pack's *What not to do* explicitly forbids touching them — they correctly preserve what was true at their time and are a historical record, not living docs. Honored.
3. **No rebuild required.** Restart-only path used (`docker-compose restart void-service`). The bind mount picks up the code change immediately; restart re-imports the module. Worth recording in case future packs need to choose between restart and rebuild — the rule is: dependency change (requirements.txt, Dockerfile) → rebuild; pure-Python edit → restart.
4. **The cooperative stop still fires correctly under the leaner endpoint surface.** `verify-0008` had `bit_count=4` against `duration=10` — stop arrived before the natural duration completion, just as in every Do thread since exec-0002.

## Open questions

- **`docs/baseline/openapi/void-openapi.json`** is a frozen pre-doctrine snapshot. It still references `/session/stream`. That's correct *as a historical record* — pre-doctrine baseline is what it was. If a future audit ever wants a fresh OpenAPI snapshot of the current API, that should be a separate generated artifact, not an edit to the baseline.
- **No new opens.** Six Do threads have flagged `/session/stream` since exec-0002; closing it closes the only open question that's been carried through every subsequent thread.

## Breadcrumb

Phase 1's technical work is done. The doctrine-aligned local loop is honest, complete, and lean: V.O.I.D. is one Docker container, the UI lives at `localhost:8001`, sessions persist as per-session sidecars, the comparison view is descriptive only, and there is no dead surface in the API.

What's left in phase 1 is closure, not implementation. Next: **`plan-0009-phase-1-close`** — a short Dialogue that audits `handoff/current-state.md` for stragglers, updates `handoff/phases.md` to mark phase 1 done and phase 2 as next, records the phase-1 retrospective (what landed, what surprised, what was deferred to phase 2), and decides whether to push `main` (currently 18 commits ahead of `origin/main`) before the close-out commit or as part of it.

After plan-0009 lands its close-out commit, phase 1 is officially complete. The local loop becomes the thing it always wanted to be — a small honest instrument — and the sharing arc (intimate circle → friends → web) begins under phase 2 and beyond.
