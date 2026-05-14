---
thread: exec-0005-comparison-view
phase: 1
date: 2026-05-14
participants: author, Claude (Execution)
related:
  - ../../instructions/phase1/prompt-packs/exec-0005-comparison-view.md
  - ../../instructions/phase1/pruning-plan.md
  - ../../instructions/phase1/storage-decision.md
  - ../../docs/cri_architectural_design_doctrine.md
  - ../../handoff/current-state.md
  - plan-0005-draft-exec-0005.md
  - exec-0004-sidecar-storage.md
---

# Add a comparison view across session types

## Frame

Fifth Do session of phase 1. After `exec-0004` settled storage into per-session sidecar folders, the doctrine's minimal living core (§4.2 — "compare baseline, meditative, and control sessions") was still missing — V.O.I.D. could record and list sessions, but not look at them side by side. This pack added a single descriptive-stats endpoint that walks the sidecars and aggregates counts grouped by session type, plus per-session details. No significance labels, no interpretation — the doctrine (§7.3) is explicit that experiential significance is not statistical significance, and the system shouldn't collapse one into the other.

## What happened

- **Pre-flight clean.** Tree empty; one session (`verify-0004` baseline) on disk; cri-void Up. Dialogue close-out discipline held for the fourth Do session in a row.
- **`data_storage.py`** — appended `compare_by_type()` at the end. Walks `/app/data/sessions`, reads each child's `meta.json` for `session_type` and `bit_count`, reads each `sequence.csv` to count `"1"` rows directly. Two-pass shape: initialize empty buckets for all three types, accumulate, then post-process to compute `zeros_count` and `proportion_ones`. Defensive about empty CSVs (`next(reader, None)`), malformed rows (`len(row) >= 2`), and unknown session_types in legacy/hand-edited meta files (skip rather than aggregate). Existing functions byte-identical.
- **`main.py`** — added `compare_by_type` to the multi-line import (alphabetically first), added `GET /void/comparison` endpoint immediately after `/sessions`, before `app.include_router`. Everything else unchanged.
- **Restart and health check** — `docker-compose restart void-service`; `cri-void` came back `Up` in 3 seconds; root endpoint responded.
- **`verify-0005-baseline`** (baseline, intention="steady breath", notes="calm and uneventful", duration=60, stopped at ~6s). 7 bits saved, cooperative stop fired. Three sidecar files written under `sessions/verify-0005-baseline/`.
- **`verify-0005-meditative`** (meditative, intention="settle", notes="deeper than yesterday", duration=60, stopped at ~6s). 6 bits saved. All 6 were zero — an honest random-bit outcome with probability ~1/64.
- **`/void/comparison` returned the exact pack-specified shape.** Top-level `by_type` and `sessions`, nothing else. `by_type` carried all three types (control with `proportion_ones: null`, baseline with 0.357, meditative with 0.0). Per-session details listed three entries sorted by start_time descending (`verify-0005-meditative` → `verify-0005-baseline` → `verify-0004`), each with exactly the five expected keys. Self-consistency checks all passed: per-type bit_count sums matched `by_type.<type>.total_bits`; `ones_count + zeros_count == total_bits` for each bucket; proportions equal `ones_count/total_bits` where positive, `null` where zero.
- **`/void/sessions` unchanged** — three entries, six meta fields each (no `notes`, no derived counts).
- **State files** — updated `handoff/current-state.md` (Last updated, *What runs* — added `/void/comparison` with the one-line description, struck `exec-0005` from *What's planned*). Wrote this thread.

## Decisions

1. **Three response-shape principles, recorded as the pack required:**
   - **All three types are always present in `by_type`.** Even when `session_count == 0` the bucket exists with zeros. Consistent structure beats sparse keys — clients don't have to handle missing types.
   - **`proportion_ones` is `null` when `total_bits == 0`.** Avoids divide-by-zero and is honest: `null` says "no data," `0.0` says "data exists, all zeros" (which is exactly what the meditative entry shows in this verification — six bits, all zero, proportion `0.0` not `null`).
   - **`sessions` is sorted by `start_time` descending** (newest first), matching `GET /void/sessions`.
2. **No significance labels, no p-values, no interpretation.** Doctrine §7.3. The endpoint returns descriptive counts and proportions; the participant interprets. This is load-bearing — adding "p < 0.05 ❗" or "above baseline ⬆" later would silently change CRI from inquiry platform to claim engine.
3. **`ones_count` is computed by walking `sequence.csv`, not stored in `meta.json`.** No schema change to `meta.json`. Reading the CSV is honest about where the data lives; writing a derived count into meta would be redundant and would invite drift between the two. The storage-decision trip-wire (comparison >200ms) is the right escalation if walking the CSVs ever becomes slow — that hasn't fired and probably won't for a single-user instrument.
4. **Defensive walk handles three edge cases without crashing.** Empty CSV (`next(reader, None)` returns None safely), malformed row (`len(row) >= 2` skip), unknown `session_type` (skip rather than create a fourth bucket). All three failure modes return an unpopulated session row rather than a 500 — surfacing bad data as absence is more honest than synthesizing a default.

## Open questions

- **The "first real comparison" produced an honest oddity.** The single meditative session has `proportion_ones = 0.0` (six bits, all zero). For a single session that's just sampling variance, but it's the kind of result a participant would notice and worth knowing the endpoint returns it cleanly without inventing a story. Worth verifying that the response shape stays stable as more sessions accumulate.
- **`/session/stream` still duplicates `/session/{id}/data`.** Flagged in every Do thread since `exec-0002`. Probably the right time to address it is between `exec-0006` (HTML UI lands) and `exec-0007` (README) — the UI work will name which endpoints actually need to exist.
- **Re-load-from-disk on container restart still missing.** Visualize 404s for stopped sessions after a restart. Inventory + comparison work fine (they walk disk). Right concern for `exec-0006` when the UI will want to drive a "view session N" interaction from disk state.
- **No `GET /void/sessions/{id}` single-session endpoint yet.** Comparison gives summary stats per session; inventory gives meta; neither returns notes.md or the full sequence. Likely lands as part of `exec-0006`'s UI needs.

## Breadcrumb

V.O.I.D. now does the full doctrine §4.2 minimal core: session type + start + run + persist + visualize + compare. Three sessions on disk, comparison endpoint returning honest descriptive stats. `main` is ahead of `origin/main` by 12 commits and not pushed.

Next: **`exec-0006-local-html-ui`**. Serve a small local HTML page from V.O.I.D. at `/` (or similar) — start a session, watch bits accumulate, stop with notes, list past sessions, view the comparison. Will probably also land the disk-read primitive that fixes the post-restart visualize gap, plus the single-session endpoint the UI needs. Needs a Dialogue thread to draft.
