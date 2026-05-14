---
thread: exec-0004-sidecar-storage
phase: 1
date: 2026-05-14
participants: author, Claude (Execution)
related:
  - ../../instructions/phase1/prompt-packs/exec-0004-sidecar-storage.md
  - ../../instructions/phase1/pruning-plan.md
  - ../../instructions/phase1/storage-decision.md
  - ../../docs/cri_architectural_design_doctrine.md
  - ../../handoff/current-state.md
  - plan-0004-draft-exec-0004.md
  - exec-0003-session-types-and-intention.md
---

# Restructure storage to per-session sidecar folders

## Frame

Fourth Do session of phase 1. `exec-0003` made the session model honest (type, intention, notes), but the on-disk layout was still the flat `data/<id>.csv` + `data/<id>.meta.json` shape inherited from earlier work. The storage decision in `instructions/phase1/storage-decision.md` settled on per-session sidecar folders — `void_service/data/sessions/<id>/{sequence.csv, meta.json, notes.md, visualization.png}`. This pack moved V.O.I.D. to that canonical shape, swept the legacy flat-layout files, and added a `GET /void/sessions` endpoint that walks the folders for the inventory.

## What happened

- **Pre-flight clean.** Tree empty, eight flat-layout sweep targets present in `void_service/data/` as expected, `cri-void` Up. The Dialogue close-out discipline held for the third consecutive Do session.
- **`data_storage.py`** — introduced `_session_folder(session_id)` private helper that wraps `os.makedirs(..., exist_ok=True)` and returns the path. The three save functions (`save_session_to_csv`, `save_session_meta`, `save_session_notes`) all use it. `save_session_meta` lost its `notes` parameter and the `notes` key in the JSON output — notes now live in `notes.md` as raw markdown. `save_session_notes` is the new write function. `list_sessions_with_meta()` walks `/app/data/sessions/`, reads each child folder's `meta.json`, and returns the list sorted by `start_time` descending. Folders without a `meta.json` are skipped.
- **`visualization.py`** — path moved to `sessions/<id>/visualization.png`. Function signature unchanged from exec-0003. Duplicated the `os.makedirs` line from `data_storage.py` rather than introducing a shared paths module for two literal uses (per doctrine §4.4).
- **`main.py`** — added imports for `save_session_notes` and `list_sessions_with_meta`. `stop_session` builds `paths` as a list; appends the notes path only when `session["notes"]` is truthy. `saved_to` is now a 2- or 3-element list. New endpoint `GET /void/sessions` returns the inventory by calling `list_sessions_with_meta()`. Everything else byte-identical to exec-0003.
- **`.gitignore`** — three file-pattern rules under "V.O.I.D. session data" collapsed to one directory rule `void_service/data/`, with a comment noting it covers both the legacy flat layout and the per-session sidecar folders.
- **Restart and health check** — `docker-compose restart void-service`; `cri-void` came back `Up` in 3 seconds; root endpoint responded.
- **`verify-0004` exercised the new layout.** Started with `session_type=baseline`, `intention="warming up"`, `duration=60`. At t≈4s the data endpoint showed 5 bits; `/stop` at t≈6s with `notes="steady baseline; no incidents"`. The response `saved_to` had three paths — sequence.csv, meta.json, notes.md — exactly as the pack expected for a session with notes.
- **Folder inspection confirmed the canonical shape.** `sessions/verify-0004/` contained `sequence.csv`, `meta.json`, `notes.md`, and (after `/visualization`) `visualization.png`. `meta.json` had six fields with no `notes` key. `notes.md` contained the raw markdown string with no JSON quoting. `sequence.csv` had the per-second timestamps starting from session start. PNG opened cleanly with title `Session verify-0004 — baseline — bit distribution (n=7)`. `bit_count=7` confirms the cooperative stop still works under the restructure.
- **`GET /void/sessions`** returned exactly one entry (verify-0004), the only session present. Six fields, no `notes`.
- **Sweep** removed all eight named flat-layout files. After the sweep, `void_service/data/` contained only `sessions/`; `sessions/` contained only `verify-0004`. The inventory endpoint still returned the same one entry — the sweep didn't touch `sessions/`.
- **Unanticipated git state surfaced.** Three of the eight swept files were *tracked* by git, not just gitignored: `binary_chart.png`, `histogram.png`, `rng_data.csv`. They were committed back in exec-0001's `git add -u` sweep before the .gitignore rules were tightened. So the sweep produced three tracked deletions in `git status` that the pack's step 10 didn't anticipate. Paused, surfaced to the author, who chose to fold the three deletions into the exec-0004 commit rather than split them off. Final staged set was nine items, not the pack's stated six. Sweep is now durable in one commit, which is what `exec-0004` semantically wanted all along.
- **State files** — updated `handoff/current-state.md` (Last updated, *What runs* — added `/void/sessions` and the sidecar paths, struck `exec-0004` from *What's planned*). Wrote this thread.

## Decisions

1. **`meta.json` schema change: `notes` field removed.** Reason: notes are reflection text, which wants markdown — JSON quoting was wrong for the shape. Notes now live in a sibling `notes.md` (raw, no escaping). Anyone reading `meta.json` who needs the reflection should read the sibling file.
2. **`saved_to` response shape: 2 or 3 paths.** Returns 3 when `notes` was provided and non-empty; 2 otherwise. This is honest about what was actually written — a session without notes doesn't get a `notes.md` written and listed as if it does.
3. **`GET /void/sessions` endpoint shape.** Returns `{"sessions": [meta_dict, ...]}` sorted by `start_time` descending. Skips folders that lack a `meta.json` (e.g., a session where `/visualization` was called before `/stop` would have a folder containing only `visualization.png` and no meta). The endpoint surfaces what's on disk, not what's in memory — `rng_sessions` is irrelevant to it.
4. **`.gitignore` simplification.** Three patterns collapsed to one directory rule `void_service/data/`. Covers both the legacy flat layout (during the brief window where some pre-sweep files were still around) and all future runtime under `sessions/`. Doctrine §8.1 — session data is personal.
5. **Folded three tracked-file deletions into the exec-0004 commit.** Pack step 10 said the staged set would be six files; in practice the sweep generated three additional tracked deletions (`binary_chart.png`, `histogram.png`, `rng_data.csv`) the pack did not anticipate. Bundling them into the same commit keeps the sweep semantically coherent — `exec-0004` says "restructure storage and clean up the old layout"; splitting that across two commits would be churn. Documented this as the deviation from the pack per execution-common.md.
6. **Did not touch other items the pack listed as out of scope.** No single-session-read endpoint, no re-load-from-disk on container start, no `/session/stream` cleanup. Each gets its own pack.

## Open questions

- **Re-load-from-disk on container restart still missing.** A session stopped earlier today is in the inventory (the `GET /void/sessions` endpoint reads disk), but the visualize endpoint reads `rng_sessions` (in-memory). After a container restart, the in-memory state is empty, so `/session/{id}/visualization` will 404 even though the on-disk session exists. The pack acknowledged this as a future concern. The comparison view in `exec-0005` will probably need to read disk too, which makes the right shape a "disk read primitive" rather than a per-endpoint re-hydration.
- **No single-session-read endpoint yet.** `GET /void/sessions` returns the list; there's no `GET /void/sessions/{id}` that returns one session's full state (meta + notes + sequence). Coming in `exec-0005` or later.
- **`/session/stream` still duplicates `/session/{id}/data`.** Still deferred. Three Do sessions in a row have noted this; it might be worth a small standalone API-cleanup pack before phase 1 closes.
- **Three tracked deletions per the pack's blind spot.** Worth a one-line in `exec-common` or `plan-common` that future packs which sweep files should check `git ls-files` against the sweep list to know whether the files are tracked. The diagnostic was easy here — just `git status` after the sweep — but a Dialogue thread could codify this.

## Breadcrumb

Per-session sidecar folders are the canonical storage shape. The legacy flat-layout files are gone from disk and from history-going-forward (the three tracked ones are now deleted in `main`; the previous shape is still reachable via `git checkout <earlier-commit> -- void_service/data/`). `GET /void/sessions` gives a callable inventory. `main` is ahead of `origin/main` and not pushed.

Next: **`exec-0005-comparison-view`**. Add an endpoint that walks the sidecars and returns summary statistics grouped by `session_type` (counts of sessions, total bits per type, mean 1-rate per type, etc.). Probably also lands the disk-read primitive that lets visualize work after container restart. Needs a Dialogue thread to draft.
