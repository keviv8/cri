---
name: CRI storage decision — sidecars with trip-wire
description: Per-session sidecar folders are canonical; SQLite is explicitly deferred until a measurable trip-wire fires
type: project
originSessionId: 2dbd0099-184b-4465-8a9f-b23a7e85e34d
---
Decision (2026-05-13): CRI V.O.I.D. persists sessions as per-session sidecar folders under `void_service/data/sessions/<session_id>/`, each containing `sequence.csv`, `meta.json`, and optional `notes.md`. Comparison queries walk the filesystem. No database.

**Trip-wire for revisiting:** add SQLite as a derived index (rebuildable from sidecars) only if a comparison query takes more than ~200ms in dev, or if the comparison code starts reaching for ad-hoc caches/indexes.

**Why:** Doctrine §4.4 (don't design for hypothetical future requirements) and §12 (more understandable by one careful builder) outweigh the convenience of SQLite at current scale. Sidecars also keep the canonical artifact human-inspectable, which matches §6.1 ("windows, not containers"). The clever-middle option (sidecars + derived SQLite index) was considered and explicitly rejected as premature.

**How to apply:** When proposing storage code or comparison logic, default to filesystem walks. Don't introduce a database, an ORM, or a query layer unless the trip-wire has measurably fired and the user has confirmed the upgrade. If you find yourself wanting an index, surface that as a signal to discuss, not a change to make silently.
