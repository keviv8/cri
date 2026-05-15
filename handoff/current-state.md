# Current state

A snapshot of where the project actually is. If this file is stale, that's a bug worth fixing.

**Last updated:** 2026-05-15 (exec-0001-pivot-to-shared-context — repo published; Claude memory mirrored)

## What runs

`docker-compose up --build` brings up a single service:

- V.O.I.D. on 8001 (container `cri-void`)
- `GET /` serves the local HTML UI (`void_service/ui/index.html`). `GET /healthz` carries the JSON running-message that pre-flight checks rely on. `/static/*` serves the UI's CSS and JS via Starlette's StaticFiles, mounted from `void_service/ui/`.
- V.O.I.D.'s API: `/void/start`, `/void/session/{id}/data`, `/void/session/stop`, `/void/session/{id}/visualization`, `/void/session/{id}/visualization-image`, `/void/sessions`, `/void/sessions/{id}`, `/void/comparison`
- `/void/start` requires `session_type` (`baseline` | `meditative` | `control`) and accepts an optional `intention` string. Missing or invalid `session_type` returns 422.
- `/void/session/stop` takes a JSON body `{"session_id": "...", "notes": "..."}` (notes optional). A stopped session writes per-session sidecar files under `void_service/data/sessions/<id>/`: `sequence.csv` (per-second timestamps from session start), `meta.json` (session_type, intention, start_time, ended_at, bit_count — notes are no longer in this file), and `notes.md` (raw markdown, written only when notes were provided).
- `/void/session/{id}/visualization` writes `sessions/<id>/visualization.png` with the session type in the title.
- `/void/sessions` returns the on-disk session inventory (`{"sessions": [meta_dict, ...]}`), newest first; folders without a `meta.json` are skipped.
- `/void/comparison` walks `sessions/` and returns descriptive stats grouped by `session_type` (`by_type` always contains all three types — `null` for `proportion_ones` when `total_bits == 0`) plus per-session details (`session_id`, `session_type`, `bit_count`, `ones_count`, `start_time`) sorted newest-first. Descriptive only — no significance labels, no p-values, no interpretation (doctrine §7.3).
- `/void/sessions/{id}` returns full session detail from disk: `{meta, bits, notes}`. `bits` is the reconstructed 0/1 string; `notes` is `null` if no notes.md exists. The `/visualization` and `/visualization-image` endpoints both fall back to disk via `read_session_from_disk`, so stopped sessions remain visualizable after a container restart.

The gateway, M.I.N.D., backend, Neo4j, and separate dashboard are no longer part of the runtime — see *What's deferred* below.

See [../README.md](../README.md) for the running-it details as they stand today.

## Phase status

**Phase 1 — *local loop honest* — closed on 2026-05-15.** The instrument now matches the doctrine:

- a single Docker container
- session types (baseline / meditative / control)
- intention captured at start, reflection notes at stop
- per-session sidecar folders for honest persistence
- a descriptive comparison view across types
- a small local HTML UI served from V.O.I.D. itself
- doctrine-aligned README and language throughout
- no dead-surface endpoints

For the eight-exec journey see [../threads/phase1/](../threads/phase1/) and [../instructions/phase1/](../instructions/phase1/).

**Phase 2 is active (from 2026-05-15) but patient.** Its posture is *use-driven*: §11.2 items (live bit streaming, UI polish, exports, journaling, richer charts, lightweight summaries — per [phases.md](phases.md)) will be drafted into Dialogue / Do packs only as real use surfaces concrete needs. The first phase-2 pack (`exec-0001-pivot-to-shared-context`) addressed a workflow concern rather than a §11.2 item: it mirrored the Code-side Claude memory into the repo and published the repo to GitHub so Claude conversations on phone/web see the same context as Claude Code. Sharing with the intimate circle (phase 3) remains a separate planning concern.

As of 2026-05-15, the repo is published to `https://github.com/keviv8/cri.git`. The Code-side Claude memory is mirrored at [`../memory/`](../memory/) so any Claude conversation that can read GitHub (phone, web) sees the same context as Claude Code. The mirror is refreshed at Dialogue close-out per [`../instructions/dialogue-common.md`](../instructions/dialogue-common.md). The long-night record at `threads/0000-the-long-night.md` is gitignored and remains private.

## What's deferred

Per doctrine §11.4 (*not now*):

- The gateway and its auth surface
- The backend and Neo4j
- The separate dashboard service
- M.I.N.D., cross-participant aggregation, cloud sync
- NATS, vector stores, per-user or super-agent LLMs
- Astrological metadata and any other interpretive overlays

Deferred ≠ deleted. The earlier code lives on the `platform-archive` branch, created in `exec-0001` at the commit just before the prune and pushed to `origin/platform-archive`. To read or revive any of it: `git checkout platform-archive -- <path>`.

## What's "maybe never"

Per doctrine §11.5: the project does not require proving a Theory of Everything, validating all symbolic systems, becoming a massive platform, or carrying the metaphysical weight of all of consciousness research. If the local loop is honest and useful, the project succeeds.
