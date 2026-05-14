---
thread: plan-0005-draft-exec-0005
phase: 1
date: 2026-05-14
participants: author, Claude (Planning)
related:
  - ../../docs/cri_architectural_design_doctrine.md (§5.2, §7.3, §7.4)
  - ../../instructions/phase1/storage-decision.md
  - exec-0004-sidecar-storage.md
  - ../../instructions/phase1/prompt-packs/exec-0005-comparison-view.md
  - ../../instructions/execution-common.md
  - ../../instructions/dialogue-common.md
---

# Review exec-0004 and draft exec-0005

## Frame

Fourth application of the Dialogue close-out discipline. Do had landed `exec-0004` (`d47e255`) with the storage restructure complete, the sweep applied, and a new `GET /void/sessions` endpoint live. One unanticipated complication surfaced during execution: three of the eight swept files were *tracked* in git (committed back in exec-0001's `git add -u` sweep, before that anti-pattern was caught), not just gitignored. Do paused, flagged it, and bundled the three deletions into the exec-0004 commit with author concurrence — a clean save. The doctrine's minimal living core (§4.2) still calls for comparison across session types; that's what `exec-0005` adds.

## What happened

- **Reviewed Do's exec-0004 output.** Code matches the pack target exactly. The new sidecar layout is on disk; verify-0004 has all four expected files (sequence.csv, meta.json, notes.md, visualization.png) with the right shapes (meta has six fields, no `notes`; notes.md is raw markdown). `GET /void/sessions` returns the verify-0004 inventory cleanly.
- **Folded one Do lesson into `dialogue-common.md`.** Packs that include filesystem sweeps should check `git ls-files` against the sweep target list while drafting, so the pack's expected staged set matches reality. Three of exec-0004's swept files turned out to be tracked, the pack said "expect six files staged," reality was nine. Easy save by Do, but a Dialogue-side hygiene rule prevents the surprise next time. Added a new section "When drafting prompt packs" to `dialogue-common.md` with three concrete rules.
- **Designed exec-0005.** Two file changes, one new endpoint, no schema migrations. Deliberately narrow scope; deliberately descriptive-only (no inferential statistics).

## Decisions

1. **Response shape**: `{by_type: {...}, sessions: [...]}`. `by_type` has all three keys (baseline, meditative, control) always present, even at zero. Reason: consistent structure beats sparse keys for any consumer (UI or scripts) — they don't have to handle "what if the key is missing." This is the same pattern as `list_sessions_with_meta` returning an empty list when no sessions exist, not raising.
2. **`proportion_ones` is `null` when `total_bits == 0`.** Reason: avoid divide-by-zero, and the explicit `null` is honest about "no data" — `0.0` would say "data exists, all were zeros," which would be misleading.
3. **Per-session details sorted by `start_time` descending** (newest first). Reason: matches how `GET /void/sessions` already sorts. A UI rendering both lists should expect the same ordering.
4. **`ones_count` is computed by walking `sequence.csv`**, not stored in `meta.json`. Reason: doctrine §4.4 — don't add a derived field to the schema for a use case that hasn't proven slow. The trip-wire from `storage-decision.md` (>200ms or ad-hoc indexes) is the right gate. At current scale (~3 sessions of ~6 bits each in verification), this is microseconds.
5. **`compare_by_type` lives in `data_storage.py`** alongside `list_sessions_with_meta`. Reason: both functions walk the same `sessions/` folder structure. Cohesive. Introducing a `comparison.py` or `analysis.py` module for one function is premature (§4.4).
6. **No significance labels, no p-values, no inferential stats.** Reason: doctrine §7.3 explicitly warns against collapsing experiential significance into statistical significance. The endpoint returns descriptive stats; the participant interprets. Adding `p < 0.05`-style labels would assert exactly what the doctrine refuses.
7. **Endpoint is `GET /void/comparison`**, not `/void/sessions/comparison`. Reason: a future `/void/sessions/{session_id}` endpoint would collide with the path-parameter shape. Keep the comparison at the top level.
8. **Response includes per-session details inline**, not a separate endpoint. Reason: for a small participant-scale dataset, returning the per-session detail with the aggregates is one round-trip and easy to consume. If the count ever grows large, the trip-wire applies.
9. **Defensive parsing** in `compare_by_type`: `meta.get(...)`, `next(reader, None)`, `len(row) >= 2`, and skip-unknown-types. Reason: the function reads disk; disk can have surprises (hand-edited files, legacy types, malformed rows). Skip rather than raise — the function should be informative, not brittle.
10. **Out-of-scope deferrals**: no `GET /void/sessions/{id}`, no re-hydration of `rng_sessions` from disk, no `/session/stream` removal. Reason: each is a separate concern; the right home is `exec-0006` (UI) or a later cleanup pack.

## Open questions

- **Re-hydration on container restart still pending.** A session stopped today and the container restarted will not be visualizable via `/session/{id}/visualization` — that endpoint reads `rng_sessions` in memory. `GET /void/comparison` reads disk, so it works across restarts. Different storage paths for different endpoints is acceptable for now; the UI work in `exec-0006` will likely resolve this by adding a disk-read primitive.
- **The `/session/stream` redundancy is now four packs deep.** Worth queuing a small standalone API-cleanup pack before phase 1 closes.
- **No `GET /void/sessions/{session_id}` for single-session disk reads.** Comparison gives aggregates plus a per-session summary; a UI wanting full session detail would still need to read disk directly. The `exec-0006` UI work is the natural moment to decide between a new endpoint and direct file access.

## Breadcrumb

`exec-0005-comparison-view` is drafted; verification is built around two new sessions plus the inherited verify-0004 to exercise the multi-type-with-empty-control case. Dialogue close-out follows. `main` will be ahead of `origin/main` by 11 commits after this lands; push timing remains the author's call.

After `exec-0005` lands, the next Dialogue drafts `exec-0006-local-html-ui` — a small HTML page served by V.O.I.D. itself that lets the participant start, stop, watch, and list sessions, and view the comparison. That pack will likely also land a disk-read primitive (or an explicit single-session endpoint) because the UI will need to display already-stopped sessions after a container restart.
