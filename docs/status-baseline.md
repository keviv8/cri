# Status Baseline (Work Order 0 — Phase 0)

## Baseline Context
- Commit: 45ab97e28b520960436e61ebfccbf8985ebb0ffa (main)
- Timestamp (UTC): 2026-01-28 17:15:43
- Environment: local Docker Desktop; ports published via docker-compose; host network access required escalated (non-sandboxed) curls to reach containers.

## Services & Current Gaps
- Gateway (8000) — running; reachable after enabling host network access.
- V.O.I.D. service (8001) — running; reachable after enabling host network access.
- M.I.N.D. service (8002) — running; reachable after enabling host network access.
- Backend (8003) — running; reachable after enabling host network access.
- Neo4j (7474/7687) — healthy but logs spam “no procedure dbms.licenseAgreementDetails”; not addressed per instruction.
- Dashboard (8005) — container crashes on startup: `RuntimeError: Directory '/app/static' does not exist`; treated as non-operational (not fixed).

## Host Connectivity Diagnosis and Fix
- Initial host curls to 8000/8001/8002/8003/8005 returned connection refused.
- Root cause: host-side network sandbox blocked localhost access; containers themselves were listening on 0.0.0.0 and reachable internally.
- Evidence: In-container HTTP checks returned 200 for gateway/void/mind/backend.
- Minimal fix applied: re-ran host curls with escalated (non-sandboxed) network permissions; no code or compose changes.

## Health Checks (post-fix, via host)
- `GET http://localhost:8000/` → 200, body `{"message":"Welcome to the CRI Gateway"}`.
- `GET http://localhost:8001/` → 200, body `{"message":"V.O.I.D. Service is Running!"}`.
- `GET http://localhost:8002/insights` → 200, body `{"insights":"Example aggregated insights"}`.
- `GET http://localhost:8003/` → 200, body `{"message":"CRI Backend is up!"}`.
- `HEAD http://localhost:8005/` → connection refused (dashboard down).
- Token flow: `GET /token` → 200 with JWT; `GET /mind/insights` with `Authorization: Bearer <token>` → 200, same insights payload.

## Notes
- No application logic changes were made; only host network access was adjusted for curls.
- Dashboard remains non-operational and Neo4j warning remains as-is per instruction.

## API Surface Summary (Observed)
- OpenAPI: `/docs`, `/openapi.json`, `/redoc` return 200 for gateway (8000), void (8001), mind (8002), backend (8003); specs saved to `docs/baseline/openapi/`.

**Gateway (8000)**
- GET `/` (no auth) → 200 `{"message":"Welcome to the CRI Gateway"}`.
- GET `/token` (no auth) → 200 JWT payload.
- GET `/mind/insights` (JWT required) → 200 `{"insights":"Example aggregated insights"}`.
- POST `/mind/collect` (JWT required, body JSON) → 200 `{"message":"Data collected successfully"}`.
- GET `/void/visualizations` (JWT required) → 200 `{"message":"Visualization generated"}`.
- POST `/void/session/start` (no auth, body `session_id`, optional `duration`) → 200 `{"message":"Session gateway_baseline started."}`.

**V.O.I.D. Service (8001)**
- GET `/` → 200 `{"message":"V.O.I.D. Service is Running!"}`.
- POST `/void/start` (body `session_id`, optional `duration`) → 200 `{"message":"Session void_baseline started."}`; spawns RNG thread in shared memory.
- GET `/void/session/{session_id}/data` → 200 with live sequence (e.g., `"10"`).
- GET `/void/session/stream?session_id=...` → 200 with `bits` echo (e.g., `"10"`).
- POST `/void/session/stop` (query `session_id`) → 500 Internal Server Error (fails while saving CSV to `/app/data`).
- GET `/void/visualizations` → 200 `{"message":"Visualization generated"}` (side effects: generates RNG data, saves CSV/plot under `/app/data`).

**M.I.N.D. Service (8002)**
- GET `/insights` → 200 `{"insights":"Example aggregated insights"}`.
- POST `/collect` (body JSON) → 200 `{"message":"Data collected successfully"}`.

**Backend (8003)**
- GET `/` → 200 `{"message":"CRI Backend is up!"}`.
- POST `/users/?username=...` → 200 `{"message":"User '<name>' created."}`.
- POST `/sessions/?session_id=...&username=...` → 200 `{"message":"Session '<id>' started."}` (requires existing user).
- GET `/users/{username}/sessions` → 200 JSON array of session nodes (includes Neo4j datetime structure).
