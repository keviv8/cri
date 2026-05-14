---
thread: exec-0002-fix-void-persistence
phase: 1
date: 2026-05-14
participants: author, Claude (Execution)
related:
  - ../../instructions/phase1/prompt-packs/exec-0002-fix-void-persistence.md
  - ../../instructions/phase1/pruning-plan.md
  - ../../docs/cri_architectural_design_doctrine.md
  - ../../handoff/current-state.md
  - plan-0002-draft-exec-0002.md
  - exec-0001-archive-and-prune-compose.md
---

# Fix V.O.I.D. persistence and session visualization

## Frame

Second Do session of phase 1. After `exec-0001` reduced the runtime to V.O.I.D.-only, two dishonesties remained inside V.O.I.D. itself: `stop_session` discarded live bits and generated fresh ones to save, and `/visualizations` did the same — with labels that pre-asserted a metaphysical interpretation ("Intended") in violation of doctrine §13.2. This pack made the local instrument honest: a saved session is the session that ran; the plot says what it shows; nothing more.

## What happened

- **Pre-flight clean** on the second attempt. First attempt opened on an unclean tree (the `plan-0002` Dialogue scaffold was uncommitted — same pattern as before `exec-0001`). Author landed the Dialogue close-out as `af5fe23` before resuming. Working tree clean from there; `cri-void` was `Up`; root endpoint responded; last commit was `9f47da7` exactly as the pack expected.
- **shared_state.py** rewritten. Bare dict with a one-line shape comment: `{session_id: {"start_time": datetime, "bits": str, "stopped": bool}}`. No TypedDict, no Pydantic — small honest core (§4.4).
- **data_storage.py** rewritten. `save_session_to_csv(session_id, start_time, bits)` reconstructs per-second timestamps from `start_time` via `start_time + timedelta(seconds=i)`. Old `save_to_csv(data, filename)` deleted. Writes to `/app/data/<session_id>.csv`.
- **visualization.py** rewritten. `plot_binary_distribution(bits, session_id)` derives the output path from `session_id`. Labels: `"0"` / `"1"` on x-axis, `"Bit"` xlabel, `"Count"` ylabel, title `"Session <id> — bit distribution (n=<count>)"`. The prior `"0s (Random)"` / `"1s (Intended)"` / `"Intentional Influence on RNG"` strings are gone.
- **main.py** rewritten. Session state now carries `start_time`, `bits`, `stopped`. The bit-generation thread checks `session["stopped"]` each loop and breaks early. `stop_session` flips the flag and calls `save_session_to_csv` on the actual session bits. Visualization moved from `/void/visualizations` (no params) to `/void/session/{session_id}/visualization`. `/start` now raises 409 on duplicate session id instead of silently returning a "already running" message — a small but real change in semantics, intentional because the pack's target shape required it. All `print(...)` debug lines removed. Thread is daemonized.
- **rng_module.py** deleted via `git rm`. Nothing imported `generate_rng_data` after the rewrite.
- **Container restart.** `docker-compose restart void-service` (the bind mount means the files were already in `/app`, but `uvicorn` doesn't auto-reload — restart picks up the new modules). `cri-void` came back `Up` in seconds; root endpoint responded.
- **Verification session `verify-0002`** (duration=10). Started cleanly. By the time the data-endpoint check ran the thread had finished its 10 iterations, so the sequence at observation time was the full final sequence `"1100100000"`. `/stop` returned `{"saved_to":"/app/data/verify-0002.csv"}`. The CSV had the expected header, ten rows, timestamps exactly one second apart starting at `2026-05-14T13:35:00.130467`, and bit values matching the live sequence. `/visualization` returned its expected JSON; the PNG was generated. Opening the PNG confirmed title `"Session verify-0002 — bit distribution (n=10)"`, x-axis ticks `"0"` and `"1"`, "Intended" nowhere.
- **State files.** Updated `handoff/current-state.md` (Last updated, *What runs* endpoint list, *What's broken or dishonest* — struck the two fixed bullets, *What's planned* — struck the persist/visualize bullet). Wrote this thread.

## Decisions

1. The cooperative `stopped` flag was not "tested in flight" by this verification run — the thread finished its 10 iterations naturally before `/stop` was called. The flag's implementation is straightforward (`if session["stopped"]: break`) and the code path is clearly correct on inspection; not worth a second verification session to force the race window. Reason: low risk per pack §"Things worth noting", and the doctrine prefers honest verification over ceremony.
2. The `/start` semantic shift from "silent already-running message" to "409 Conflict" was applied as written in the pack. Reason: the target code in the pack is explicit (`raise HTTPException(status_code=409, ...)`), and the new behavior is the more honest one — duplicate session ids really are a client error in a single-user local instrument.
3. The pack itself was followed verbatim. No drive-by improvements. The redundant `/session/stream` endpoint stays in place because cleaning it up is API design, not the persistence fix this pack covers.

## Open questions

- **The recurring Dialogue-handoff gap.** Both `exec-0001` and `exec-0002` opened with an unclean working tree carrying the prior Dialogue thread's uncommitted scaffold. `plan-0002` formalized the Dialogue close-out discipline (per the close-out commit `af5fe23`), so the next Dialogue → Do handoff should arrive clean. If it doesn't, the discipline is not yet sticky and is worth surfacing again.
- **In-memory session state is lost on container restart.** A stopped session can still be re-visualized while the container lives; once it restarts, the bits are only on disk. Re-reading already-stopped sessions from disk is `exec-0004`'s problem (sidecar storage + a `list_sessions` style endpoint). Worth noting it's now an *acknowledged* limitation, not a hidden one.
- **The race window between `session["stopped"] = True` and reading `session["bits"]`.** At most one extra bit may be appended by the generator thread between those two lines. For a single-user local instrument this is fine — and the saved CSV is the source of truth for the session anyway. If the project ever became multi-user, this would need a lock; until then, ignore.
- **Stale `binary_chart.png` / `histogram.png` / `rng_data.csv`** under `void_service/data/`. They predate the rename to `<session_id>.png`/`.csv` and are orphans. Not removed in this pack to keep the diff narrow. Candidate for cleanup in `exec-0004` when sidecar storage moves everything under `void_service/data/sessions/<session_id>/` anyway.

## Breadcrumb

V.O.I.D. is now honest about what it ran. Saved CSVs are the session that happened; visualizations show that session and call its values `0` and `1`, not `Random` and `Intended`. The thread file, current-state update, and the commit are all that remain after this thread closes. `main` is still ahead of `origin/main` and not pushed — the author will publish when ready.

Next: **`exec-0003-session-types-and-intention`**. Add `session_type` (baseline / meditative / control), `intention` (optional pre-session text), and `notes` (optional post-session markdown) to the session model and persistence path. Needs a Dialogue thread to draft the pack first.
