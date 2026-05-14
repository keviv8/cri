---
thread: plan-0004-draft-exec-0004
phase: 1
date: 2026-05-14
participants: author, Claude (Planning)
related:
  - ../../docs/cri_architectural_design_doctrine.md (§4.4, §6.1, §8.1, §12)
  - ../../instructions/phase1/storage-decision.md
  - exec-0003-session-types-and-intention.md
  - ../../instructions/phase1/prompt-packs/exec-0004-sidecar-storage.md
  - ../../instructions/execution-common.md
  - ../../instructions/dialogue-common.md
---

# Review exec-0003 and draft exec-0004

## Frame

Third application of the Dialogue close-out discipline. Do had landed `exec-0003` (`1af0ebf`) cleanly, the cooperative-stop flag was verified in flight for the first time (bit_count=7 with duration=60), and `/start` plus `/stop` had their request shapes adjusted per the doctrine's §5.4. The next pack moves persistence into per-session sidecar folders, per the durable [storage-decision.md](../../instructions/phase1/storage-decision.md) ratified back in `plan-0001`.

## What happened

- **Reviewed Do's exec-0003 output.** Code matches the pack target exactly. `shared_state.py` carries the three new fields; `data_storage.py` writes `save_session_meta` with the full seven-field JSON including notes; `visualization.py` carries `session_type` through to the title; `main.py` has the new request models and the 409/422 behaviors. The thread file is unusually clear about decisions, including the small detail that the pre-flight hash expectation was off by one (the plan-0003 close-out sits above exec-0002).
- **Confirmed close-out discipline is sticky.** Two consecutive Do sessions have inherited clean working trees. The recurring pre-flight friction from before plan-0002 is gone.
- **Took Do's recommendation on `list_sessions`.** Do's exec-0003 breadcrumb suggested adding a `list_sessions` endpoint to exec-0004's scope alongside the storage restructure. Reasoning is sound — without it, the new sidecar folders are write-only from the API's perspective, and there's no way to know what's persisted. Added to scope. Implementation lives in `data_storage.py` (data-layer concern), exposed as `GET /void/sessions` in main.py.
- **Designed exec-0004.** Four file changes plus a filesystem sweep plus one new endpoint. The pack shows target file contents in full for the three Python files (each is small) and explicit before/after for the .gitignore block. Verification creates `verify-0004` (baseline this time, for variety) in the new layout, then sweeps the eight named flat-layout orphans, then confirms `GET /void/sessions` returns exactly one entry.

## Decisions

1. **Per-session folder layout** is `sessions/<session_id>/` with `sequence.csv`, `meta.json`, optional `notes.md`, and optional `visualization.png`. Matches [storage-decision.md](../../instructions/phase1/storage-decision.md) and doctrine §6.1 ("windows, not containers") — each session is a tangible folder you can open, copy, or hand to someone.
2. **`notes` field is dropped from `meta.json`**; notes live in their own `notes.md`. Reason: structured metadata belongs in JSON; free-form reflection belongs in markdown. Splitting respects the medium and lets the participant edit notes with a text editor without going through JSON quoting.
3. **`meta.json` schema becomes six fields**: `session_id`, `session_type`, `intention`, `start_time`, `ended_at`, `bit_count`. Drops `notes`. Reason: see #2.
4. **`save_session_meta` signature loses the `notes` parameter** (five positional args instead of six). Reason: it no longer writes notes; the caller in main.py calls `save_session_notes` separately.
5. **`save_session_notes` is conditional in `stop_session`** — only called when `session["notes"]` is truthy. Reason: an empty `notes.md` would be noise. Empty string or None → no file written.
6. **`saved_to` in the `/stop` response is a list of 2 or 3 paths.** Two entries normally; three when notes were provided. Reason: honest enumeration of what was actually written; the participant can see exactly what landed on disk.
7. **`list_sessions_with_meta()` returns sessions sorted by `start_time` descending** — newest first. Reason: matches how a "my sessions" view would naturally show them. One line of sort logic, worth doing now rather than leaving alphabetical-by-id.
8. **`list_sessions_with_meta` skips folders without `meta.json`.** Reason: a session folder might exist with just `visualization.png` if someone called `/visualization` before `/stop`. That's not a "persisted session" in the meaningful sense. Skip it from the inventory rather than returning a half-record.
9. **`.gitignore` simplifies from three file-pattern rules to one directory rule.** `void_service/data/` covers everything under the data dir. Reason: the file-pattern rules were specific to the flat layout; the directory rule covers both legacy flat and new sidecar layouts. Cleaner.
10. **`_session_folder` helper inside `data_storage.py`** centralizes the `os.makedirs(..., exist_ok=True)` pattern for three call sites. Borderline abstraction (§4.4) but it serves present need, not hypothetical future. The matching pattern in `visualization.py` is *not* extracted to a shared module — two callers don't justify a new module.
11. **The sweep removes eight named files** via `rm -f` (idempotent if any are already missing). All gitignored, none retained participant data. Listed by name rather than glob so the user can see exactly what gets deleted when reading the pack.
12. **No `get_session` endpoint, no re-load-from-disk on restart.** Both are useful but separate concerns. Each gets its own pack, likely `exec-0005` or later.
13. **No removal of `/session/stream`.** Still deferred to a future API-cleanup pack.

## Open questions

- **In-memory state is still lost on container restart.** After exec-0004, the data is durably on disk in honest folder shape — but `rng_sessions` still starts empty on each container boot, so the visualize endpoint can't operate on stopped sessions unless the container has been running continuously since stop. Reading already-stopped sessions back into memory (or having the visualize endpoint fall back to disk) is `exec-0005`'s territory.
- **`list_sessions` returns every session's full meta**, which could become noisy as the participant accumulates sessions. For one human, even years of daily sessions stays small enough that this is fine. The trip-wire is the same as for storage: if the endpoint feels slow (>200ms), revisit pagination.
- **The `/session/stream` redundancy is now three packs deep.** Worth scheduling a Dialogue thread to decide its fate after phase 1's core packs land — likely after `exec-0006` (the local HTML UI) defines which endpoint the UI actually uses.
- **`main` is now 8 commits ahead of `origin/main`.** This Dialogue's close-out will make it 9. Push timing remains the author's call.

## Breadcrumb

`exec-0004-sidecar-storage` is drafted. Dialogue close-out follows. After Do lands `exec-0004`, the on-disk shape will finally match the durable [storage-decision.md](../../instructions/phase1/storage-decision.md), and `GET /void/sessions` will give the participant a way to see what they've saved. The legacy flat-layout orphans go away in the same pack.

After `exec-0004` lands, the next Dialogue drafts `exec-0005-comparison-view`: walk the sidecar folders, aggregate summary stats grouped by `session_type`, and surface the comparison through a new endpoint. That pack will also be the natural place to add a `GET /void/sessions/{session_id}` endpoint if the simple inventory turns out to be insufficient.
