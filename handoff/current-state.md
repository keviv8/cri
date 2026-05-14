# Current state

A snapshot of where the project actually is. If this file is stale, that's a bug worth fixing.

**Last updated:** 2026-05-14 (exec-0006-local-html-ui)

## What runs

`docker-compose up --build` brings up a single service:

- V.O.I.D. on 8001 (container `cri-void`)
- `GET /` serves the local HTML UI (`void_service/ui/index.html`). `GET /healthz` carries the JSON running-message that pre-flight checks rely on. `/static/*` serves the UI's CSS and JS via Starlette's StaticFiles, mounted from `void_service/ui/`.
- V.O.I.D.'s API: `/void/start`, `/void/session/{id}/data`, `/void/session/stream`, `/void/session/stop`, `/void/session/{id}/visualization`, `/void/session/{id}/visualization-image`, `/void/sessions`, `/void/sessions/{id}`, `/void/comparison`
- `/void/start` requires `session_type` (`baseline` | `meditative` | `control`) and accepts an optional `intention` string. Missing or invalid `session_type` returns 422.
- `/void/session/stop` takes a JSON body `{"session_id": "...", "notes": "..."}` (notes optional). A stopped session writes per-session sidecar files under `void_service/data/sessions/<id>/`: `sequence.csv` (per-second timestamps from session start), `meta.json` (session_type, intention, start_time, ended_at, bit_count — notes are no longer in this file), and `notes.md` (raw markdown, written only when notes were provided).
- `/void/session/{id}/visualization` writes `sessions/<id>/visualization.png` with the session type in the title.
- `/void/sessions` returns the on-disk session inventory (`{"sessions": [meta_dict, ...]}`), newest first; folders without a `meta.json` are skipped.
- `/void/comparison` walks `sessions/` and returns descriptive stats grouped by `session_type` (`by_type` always contains all three types — counts of `null` for `proportion_ones` when `total_bits == 0`) plus per-session details (`session_id`, `session_type`, `bit_count`, `ones_count`, `start_time`) sorted newest-first. Descriptive only — no significance labels, no p-values, no interpretation (doctrine §7.3).
- `/void/sessions/{id}` returns full session detail from disk: `{meta, bits, notes}`. `bits` is the reconstructed 0/1 string; `notes` is `null` if no notes.md exists. The `/visualization` and `/visualization-image` endpoints both fall back to disk via `read_session_from_disk`, so stopped sessions remain visualizable after a container restart.
- The gateway, M.I.N.D., backend, Neo4j, and separate dashboard are no longer part of the runtime — see *What's deferred* below

See [../README.md](../README.md) for the running-it details as they stand today.

## What's broken or dishonest

These are V.O.I.D. behaviors that contradict the project's stated purpose:

- ~~`stop_session` discards the live bits from the running session and generates 60 fresh random bits to save instead~~ — fixed in `exec-0002`
- ~~`/visualizations` does the same — generates throwaway data rather than plotting what actually ran~~ — fixed in `exec-0002` (now `/void/session/{id}/visualization`)
- ~~Session type (baseline / meditative / control) does not exist as a field; the doctrine requires it (§11.1)~~ — added in `exec-0003`
- ~~No intention capture, no post-session notes; the doctrine asks for both (§5.3, §5.4)~~ — added in `exec-0003`

## What's planned — phase 1 (current)

Bring the running system into accord with the doctrine. The full plan: [../instructions/phase1/pruning-plan.md](../instructions/phase1/pruning-plan.md). In brief:

- ~~Prune `docker-compose.yml` to V.O.I.D. only~~ — done in `exec-0001`
- ~~Archive gateway, M.I.N.D., backend, Neo4j, and the separate dashboard on a `platform-archive` branch~~ — done in `exec-0001`
- ~~Fix the persist/visualize bugs so a session is saved as itself~~ — done in `exec-0002`
- ~~Add `session_type`, `intention`, and `notes` to the session model~~ — done in `exec-0003`
- ~~Switch persistence to per-session sidecar folders~~ — done in `exec-0004` (see [../instructions/phase1/storage-decision.md](../instructions/phase1/storage-decision.md))
- ~~Add a minimal comparison view across session types~~ — done in `exec-0005`
- ~~Serve a small local HTML page from V.O.I.D. itself; retire the separate dashboard service~~ — done in `exec-0006` (the separate dashboard was already archived in `exec-0001`; this pack delivered the page itself)
- Rewrite the root [../README.md](../README.md) to match the doctrine's tone (`exec-0007`; current acronym expansions break §13.2)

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
