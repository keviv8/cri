---
thread: plan-0003-draft-exec-0003
phase: 1
date: 2026-05-14
participants: author, Claude (Planning)
related:
  - ../../docs/cri_architectural_design_doctrine.md (§5.3, §5.4, §8.1, §13.2)
  - exec-0002-fix-void-persistence.md
  - ../../instructions/phase1/prompt-packs/exec-0003-session-types-and-intention.md
  - ../../instructions/execution-common.md
  - ../../instructions/dialogue-common.md
---

# Review exec-0002 and draft exec-0003

## Frame

Second application of the Dialogue close-out discipline. Do had landed `exec-0002` (`be6e52d`) cleanly, with the cooperative-stop flag implemented but not exercised in flight (the verification thread finished its 10 iterations before `/stop` arrived) and the API behavior of `/start` shifted from a silent message to a 409 Conflict. Working tree was clean apart from the two expected runtime artifacts (`verify-0002.csv`, `verify-0002.png`), confirming the prior Dialogue's close-out commit (`af5fe23`) did its job. The next pack — adding `session_type`, `intention`, and `notes` to the session model — needed to be drafted.

## What happened

- **Reviewed Do's exec-0002 output.** Code matches the pack target exactly. `shared_state.py`, `data_storage.py`, `visualization.py`, `main.py` rewritten as specified; `rng_module.py` deleted; the verification CSV has honest per-second timestamps; the PNG has neutral labels. The exec-0002 thread file is unusually well-written, naming the cooperative-flag observation and the API behavior shift honestly.
- **Confirmed close-out discipline held.** The Dialogue → Do handoff from `plan-0002` → `exec-0002` arrived clean for the first time. The discipline is now sticky for two Do sessions running.
- **Designed exec-0003.** Five files changed, narrow scope. Two are unchanged from exec-0002's targets except for new functions/fields (`data_storage.py`, `visualization.py`); two are extended (`shared_state.py`, `main.py`); one is a small `.gitignore` addition. Verification is built around exercising the cooperative-stop path that exec-0002 missed.

## Decisions

1. **`session_type` is a required `Literal["baseline", "meditative", "control"]`** on `SessionStartRequest`. Reason: doctrine §5.4 — every session should acknowledge what kind it is. Making it required forces the acknowledgement at start; making it Literal lets Pydantic enforce the three values automatically with a 422 for anything else.
2. **`intention` and `notes` are optional free-form strings.** Reason: §5.3 — the system should *support* reflection, not enforce it. Forcing intention text would violate §5.1's "contemplative instrument, not compulsion engine" stance.
3. **`/void/session/stop` switches from query parameter to JSON body** to accept optional `notes`. Reason: the `notes` field belongs in the body; trying to pass it as a query param would be ugly. The change is breaking but there are no clients yet (gateway is gone, dashboard is gone, the only consumer is curl).
4. **Persistence is a JSON sidecar at `data/<id>.meta.json` alongside the CSV.** Reason: the doctrine §5.4 expects the session record to carry its type, intention, and notes — losing them at restart would be dishonest. The flat layout (`<id>.csv` + `<id>.meta.json`) is a deliberately small step; the *per-session folder* restructure (`data/sessions/<id>/sequence.csv` + `meta.json` + `notes.md`) is `exec-0004`'s scope. This pack's halfway shape (flat files + meta) is enough to be honest now without forcing the full restructure on this pack.
5. **`ended_at` in meta JSON is reconstructed** as `start_time + bit_count seconds` rather than tracked separately. Reason: bits are produced at 1Hz, so `bit_count` IS the duration in seconds; a separate `stopped_at` would be redundant in nearly every case and the saved CSV's last row carries the same information.
6. **The plot title now includes `session_type`** so the chart for a baseline run is visually distinguishable from a meditative one. Reason: without this, comparison would have to happen by filename inspection. The title carries the type honestly.
7. **`.gitignore` extends to exclude `void_service/data/*.csv`, `*.json`, `*.png`.** Reason: doctrine §8.1 (privacy) — session data is personal and shouldn't enter version control. Side benefit: the perpetual `git status` noise from verification runs goes away.
8. **Verification deliberately exercises the cooperative-stop path.** Pack instructs Do to set `duration=60` and stop after ~6 seconds, so the saved `bit_count` will be ~6, not 60. Addresses the open question Do carried forward from exec-0002.
9. **A negative test confirms `session_type` validation.** Pack includes a quick curl with `session_type="chaos"` that should return 422 without creating state.
10. **Stale orphan files stay in place** (`binary_chart.png`, `histogram.png`, `rng_data.csv`, `verify-0002.csv`, `verify-0002.png`). The `.gitignore` rule makes them invisible to `git status`; physical cleanup is `exec-0004`'s job when storage restructures.

## Open questions

- The redundant `/session/stream` vs `/session/{session_id}/data` endpoints. Still deferred to a future API-cleanup pack.
- After `exec-0003` lands, V.O.I.D.'s in-memory state will carry session metadata that's also on disk. Re-reading already-stopped sessions from disk (so visualize works after container restart) is still `exec-0004`'s problem. The pack's *out of scope* section notes this explicitly.
- `main` is still 6 commits ahead of `origin/main` after `exec-0002`; this Dialogue's close-out will make it 7. Push timing remains the author's call.

## Breadcrumb

`exec-0003-session-types-and-intention` is drafted. This Dialogue closes out with its own commit (the second application of the close-out discipline), giving the next Do session a clean tree. Pack assumes V.O.I.D. is running from `exec-0002`'s state; pre-flight verifies.

After `exec-0003` lands, the next Dialogue drafts `exec-0004-sidecar-storage`: move from the flat `data/<id>.csv` + `data/<id>.meta.json` layout to per-session sidecar folders at `data/sessions/<id>/{sequence.csv, meta.json, notes.md}`, and sweep up the stale orphan files in the process.
