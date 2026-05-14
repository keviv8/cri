---
title: Phase 1 pruning plan
phase: 1
created: 2026-05-14
related:
  - ../../docs/cri_architectural_design_doctrine.md (§4.1, §4.2, §4.5, §11.4)
  - ../../threads/phase1/plan-0001-pruning-and-scaffold.md
status: active
---

# Phase 1 pruning plan

## Decision

Reduce the CRI runtime to V.O.I.D.-only. Archive — not delete — the gateway, M.I.N.D., backend, Neo4j, and separate dashboard services. Fix the two V.O.I.D. bugs that contradict the project's stated purpose. Add `session_type`, `intention`, and `notes` to the session model. Switch persistence to per-session sidecar folders. Serve a small local HTML page from V.O.I.D. itself.

## Reasoning

The doctrine says:

- §4.1 — V.O.I.D. must be independently meaningful before M.I.N.D. is architecturally central
- §4.2 — small honest core before sprawl
- §4.5 — instrumentation before mythology
- §11.4 — service sprawl, graph-first user models, astrology-led UX, and platform-scale architecture before local-loop stability are *not now*

The current codebase has roughly 150 lines of real work wrapped in six containers. The platform was built before the local loop. The doctrine is, in effect, asking for a pruning.

Archiving rather than deleting preserves the thinking. Re-running deferred work later, if and when it earns its place, becomes trivial.

## How to apply

### Cut from the runtime (remove from `docker-compose.yml`; archive on a branch)

- **`gateway/`** — hardcoded JWT secret, wildcard CORS, dummy auth, adds no value beyond a hop
- **`mind_service/`** — empty stubs (12 LOC); §4.1 forbids architectural centrality before V.O.I.D. is meaningful
- **`backend/` and `neo4j`** — orphan graph layer that stores nothing of value
- **`dashboard/` as a separate service** — collapse the local UI into V.O.I.D. as a `/` route

Archive these by creating a `platform-archive` branch from `main` *before* the prune, so the code is preserved at exactly the point it was running.

### Defer (off the runtime; not in the roadmap until V.O.I.D. is solid)

- All of the above service code, on the `platform-archive` branch
- NATS, vector stores, per-user AI agents, M.I.N.D. super agent — all under §11.4
- Astrological metadata in any form — §4.5

### Keep and strengthen — V.O.I.D.

- Real session types: `baseline | meditative | control`. Recorded on session start.
- Fix `stop_session` to persist the **actual** session bits, not throwaway data
- Fix `/visualizations` to plot the **actual** session, not throwaway data
- Add `intention` (pre-session, optional string) and `notes` (post-session, optional markdown)
- Per-session sidecar folder under `void_service/data/sessions/<session_id>/` containing `sequence.csv`, `meta.json`, optional `notes.md`. Details: [storage-decision.md](storage-decision.md)
- Comparison view — one endpoint returning summary stats grouped by `session_type` via a filesystem walk
- A small local HTML page served by V.O.I.D. at `/` — start, watch, stop, list sessions
- Rewrite the root [`README.md`](../../README.md) to match the doctrine's tone; drop the "Vibrational Oracle and Insight Device" expansion (doctrine §13.2 violation)

### Final docker-compose after pruning

```yaml
services:
  void:
    build: ./void_service
    ports: ["8001:8001"]
    volumes:
      - ./void_service/data:/app/data
```

## Suggested execution sequencing

Each step below is small enough to be its own Execution thread + prompt pack:

1. `exec-0001-archive-and-prune-compose` — create `platform-archive` branch from `main`, then on `main` reduce `docker-compose.yml` to V.O.I.D. only, remove neo4j volumes, confirm `docker-compose up --build` brings up only V.O.I.D.
2. `exec-0002-fix-void-persistence` — make `stop_session` and `/visualizations` use the live session bits, not throwaway data
3. `exec-0003-session-types-and-intention` — add `session_type`, `intention`, `notes` fields; record on start; persist on stop
4. `exec-0004-sidecar-storage` — switch persistence to per-session sidecar folders per [storage-decision.md](storage-decision.md)
5. `exec-0005-comparison-view` — endpoint that walks sidecars and returns summary stats by `session_type`
6. `exec-0006-local-html-ui` — minimal HTML page served by V.O.I.D. at `/`
7. `exec-0007-readme-rewrite` — repo-root README rewritten to match doctrine tone

## Trip-wire for revisit

Re-open this plan if **both**:

- V.O.I.D. has been independently meaningful for at least three months of regular use, AND
- the author has a concrete inquiry that cannot be done at the V.O.I.D. layer alone

The deferred layers should re-enter only as answers to specific questions, never speculatively.

## History

Initial decision: 2026-05-14, planning thread [`plan-0001-pruning-and-scaffold`](../../threads/phase1/plan-0001-pruning-and-scaffold.md).
