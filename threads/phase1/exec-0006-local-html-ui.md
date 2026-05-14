---
thread: exec-0006-local-html-ui
phase: 1
date: 2026-05-14
participants: author, Claude (Execution)
related:
  - ../../instructions/phase1/prompt-packs/exec-0006-local-html-ui.md
  - ../../instructions/phase1/pruning-plan.md
  - ../../docs/cri_architectural_design_doctrine.md
  - ../../handoff/current-state.md
  - plan-0006-draft-exec-0006.md
  - exec-0005-comparison-view.md
---

# Serve a local HTML UI from V.O.I.D.

## Frame

Sixth Do session of phase 1, and the largest. After `exec-0005` finished the API layer of the doctrine's minimal living core, V.O.I.D. was complete as an instrument but still inaccessible without `curl`. This pack put a window on the instrument (§6.1): a single local HTML page served by V.O.I.D. itself, with five sections covering the full session lifecycle. Along the way, the pack also landed the disk-read primitive Do has been flagging across `exec-0002`, `exec-0004`, and `exec-0005`, plus the single-session-read endpoint the UI needed.

## What happened

- **Pre-flight clean.** Working tree empty, three sessions on disk, `cri-void` Up, `ui/` did not yet exist. Dialogue close-out discipline held for the fifth Do session in a row.
- **Three UI files created** under `void_service/ui/` — `index.html`, `app.css`, `app.js`. Vanilla HTML/CSS/JS, no framework, no build step. Five sections: New session, Active session (hidden until in flight), Past sessions, Session detail (hidden until a session is clicked), Comparison. Polling every 2 seconds during an active session. `encodeURIComponent` on session ids in URLs. Cache-buster `?ts=Date.now()` on the visualization image so re-opening a session shows the current PNG.
- **Disk-read primitive landed.** `read_session_from_disk(session_id)` in `data_storage.py` returns `{meta, bits, notes}` by reading `meta.json` + reconstructing bits from `sequence.csv` + reading `notes.md` if present. Returns `None` when meta.json is missing.
- **`main.py` rewritten** to integrate the UI and the new endpoints. New imports: `os`, `FileResponse`, `StaticFiles`, `read_session_from_disk`. New `_bits_and_type_for(session_id)` helper that does memory-first-then-disk lookup, shared between the two visualize endpoints. `/visualization` extended with the disk fallback. New `/session/{id}/visualization-image` returns the PNG file (regenerating from disk if missing). New `/sessions/{session_id}` returns full disk detail. New `/healthz` carries the JSON running-message; `/` now returns `FileResponse("ui/index.html")`. StaticFiles mounted at `/static`.
- **`requirements.txt`** gained `aiofiles`. Required a full `docker-compose up --build -d` rather than a restart. Build took ~5 minutes (cold pip install pulled in starlette, anyio, h11, contourpy, fonttools, pillow, numpy and the rest as transitive deps; the existing image's pip layer was invalidated by the requirements change).
- **Step 7 was a no-op.** `grep` on `execution-common.md` found no `http://localhost:8001/` reference to update; the file's pre-flight section refers to `curl` health checks generically. The pack anticipated this and said skip in that case. Staged set therefore eight files, not nine.
- **Backend verification (curl).** All real-GET checks passed: `/` returns `text/html`, `/static/app.css` and `/static/app.js` return 200 with correct content-types, `/healthz` returns the JSON message, `/void/sessions/<id>` returns the full meta+bits+notes shape (bits correctly reconstructed from `sequence.csv`; e.g. verify-0004 returned the 7-character string `"0110000"`), `/void/session/<id>/visualization-image` returns a valid PNG (600×400, 8-bit RGBA), and a non-existent session id returns 404.
- **User confirmed manual UI verification** in the browser. All six pack-listed expectations were observed: header and subtitle present, three default-visible cards, past-sessions list correctly sorted newest first, click-to-open-detail working, comparison table rendering, and the full new-session → active → stop → list/comparison-refresh flow exercised live across multiple sessions. The styling read as calm and sober, matching the §6.5 aim (precision without sterility); the author noted some longer-term visual direction will land later as a polish pack, separate from phase 1.
- **State files** — updated `handoff/current-state.md` (Last updated, *What runs* — added `/`, `/healthz`, `/static/*`, `/sessions/{id}`, `/visualization-image`, and the disk-fallback note; struck `exec-0006` from *What's planned* with a note that the dashboard service was already archived in `exec-0001`).

## Decisions

1. **`/` no longer returns JSON; `/healthz` does.** Behavior change. Future packs' pre-flight checks must use `/healthz` to verify the runtime is healthy. The pack tried to patch `execution-common.md` proactively but found no reference there to change; future packs that draft their own pre-flight bash should remember this on their own.
2. **`aiofiles` added to `requirements.txt`.** Required a rebuild (`docker-compose up --build -d`), not just a restart. Worth recording so future packs that touch `requirements.txt` know to use the build path.
3. **Disk-read primitive (`read_session_from_disk`) is now in place.** The "stopped session disappears after container restart" gap that Do has flagged since `exec-0002` is closed. Both visualize endpoints share one helper (`_bits_and_type_for`) that does memory-first-then-disk. The new `/sessions/{id}` endpoint exposes the disk read directly for the UI.
4. **`/session/stream` was not removed.** Still flagged. Now that the UI exists, no client uses `/session/stream` — it's pure dead surface. A standalone API-cleanup pack is the right shape; bundling it with this UI pack would have muddied scope.
5. **HEAD requests return 405 on `/` and `/visualization-image`.** FastAPI's `@app.get` only registers GET; HEAD isn't auto-added. The pack's verification used `curl -I` (HEAD), which returns 405 — verified that real GET works fine (browsers navigate via GET; `<img src>` issues GET). Not a bug; an artifact of the pack using `-I` for header inspection. Future packs that want headers should `curl -sIX GET` or `curl -sD - -o /dev/null`.
6. **Pack expectation mismatch on `verify-0004` notes.** Pack step 9 annotated `notes: null` for verify-0004; the actual response showed `"steady baseline; no incidents"`. The annotation in plan-0006 was wrong — verify-0004 was created with notes in `exec-0004`'s verification. The endpoint behaved correctly; the pack's expectation was the error. Worth a one-line in dialogue-common for future Dialogues: when drafting verification expectations, re-read the prior exec thread's verification section rather than recalling from summary.
7. **No frontend framework, no build step, system fonts.** Vanilla JS, single CSS file with CSS variables for the palette. Doctrine §6.3 (silence as design element) and §6.5 (precision without sterility) shaped the choices: cards with generous padding, no animations, sober palette, monospace bit display.
8. **User confirmed the look-and-feel as right for a first draft.** Longer-term visual evolution is a future polish concern, explicitly out of scope for the rest of phase 1.

## Open questions

- **`/session/stream` cleanup** is now the most-overdue item in the codebase. Six Do sessions have flagged it. A small standalone pack between exec-0007 and the end of phase 1 would close it.
- **The HEAD-returns-405 thing on the FastAPI routes** is a minor real wrinkle. If anything cares about HEAD on `/` or `/visualization-image`, the routes would need `methods=["GET", "HEAD"]`. Nothing currently cares. Worth knowing.
- **Auto-resume of an in-flight session if the page is reloaded** is not supported — refreshing the browser during an active session abandons the UI's tracking (the backend's thread continues; the session will reach its natural duration and persist). A "what's currently running" endpoint would unblock this, but it's deferred; first-draft UI doesn't need it.
- **The UI generates a `visualization.png` on first `/visualization-image` request** for any session that doesn't already have one (e.g., a session stopped via API where `/visualization` was never explicitly called). This works because `plot_binary_distribution` is idempotent — but it means the PNG can be slightly out of date in one rare scenario: if `notes.md` was added after a PNG already existed, the PNG isn't regenerated. Notes don't appear in the PNG, so this is a no-op in practice; flagging in case the plot ever starts caring about notes.

## Breadcrumb

V.O.I.D. is now usable from a browser. The five-section UI covers the full session lifecycle. Disk read closes the post-restart gap. `main` is ahead of `origin/main` by 14 commits, not pushed. Phase 1 has one technical pack left and one cleanup item:

Next: **`exec-0007-readme-rewrite`** — rewrite the root `README.md` to match the doctrine's tone (the current acronym expansions break §13.2). After that, an `exec-0008-stream-cleanup`-or-similar pack to remove `/session/stream` would close phase 1. Both need Dialogue threads to draft.
