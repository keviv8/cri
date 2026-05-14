# Current state

A snapshot of where the project actually is. If this file is stale, that's a bug worth fixing.

**Last updated:** 2026-05-14 (planning thread; no code changes yet)

## What runs

`docker-compose up --build` brings up six services as configured today:

- gateway (8000), void (8001), mind (8002), backend (8003), neo4j (7474/7687), dashboard (8005)
- V.O.I.D. exposes `/void/start`, `/void/session/{id}/data`, `/void/session/stream`, `/void/session/stop`, `/void/visualizations`
- The gateway proxies a subset of V.O.I.D. and M.I.N.D. endpoints with a hardcoded JWT secret
- M.I.N.D. returns hardcoded placeholder strings (12 LOC total)
- The backend creates User and Session nodes in Neo4j, but nothing else in the system reads or writes that data

See [../README.md](../README.md) for the running-it details as they stand today.

## What's broken or dishonest

These are V.O.I.D. behaviors that contradict the project's stated purpose:

- `stop_session` discards the live bits from the running session and generates 60 fresh random bits to save instead — [../void_service/main.py:53](../void_service/main.py:53)
- `/visualizations` does the same — generates throwaway data rather than plotting what actually ran — [../void_service/main.py:59](../void_service/main.py:59)
- Session type (baseline / meditative / control) does not exist as a field; the doctrine requires it (§11.1)
- No intention capture, no post-session notes; the doctrine asks for both (§5.3, §5.4)

## What's planned — phase 1 (current)

Bring the running system into accord with the doctrine. The full plan: [../instructions/phase1/pruning-plan.md](../instructions/phase1/pruning-plan.md). In brief:

- Prune `docker-compose.yml` to V.O.I.D. only
- Archive gateway, M.I.N.D., backend, Neo4j, and the separate dashboard on a `platform-archive` branch
- Fix the persist/visualize bugs so a session is saved as itself
- Add `session_type`, `intention`, and `notes` to the session model
- Switch persistence to per-session sidecar folders ([../instructions/phase1/storage-decision.md](../instructions/phase1/storage-decision.md))
- Add a minimal comparison view across session types
- Serve a small local HTML page from V.O.I.D. itself; retire the separate dashboard service
- Rewrite the root [../README.md](../README.md) to match the doctrine's tone (the current acronym expansions break §13.2)

## What's deferred

Per doctrine §11.4 (*not now*):

- The gateway and its auth surface
- The backend and Neo4j
- The separate dashboard service
- M.I.N.D., cross-participant aggregation, cloud sync
- NATS, vector stores, per-user or super-agent LLMs
- Astrological metadata and any other interpretive overlays

Deferred ≠ deleted. The earlier code will remain on the `platform-archive` branch (to be created when phase-1 execution begins).

## What's "maybe never"

Per doctrine §11.5: the project does not require proving a Theory of Everything, validating all symbolic systems, becoming a massive platform, or carrying the metaphysical weight of all of consciousness research. If the local loop is honest and useful, the project succeeds.
