---
title: Phase 1 storage — sidecar folders with trip-wire
phase: 1
created: 2026-05-14
related:
  - ../../docs/cri_architectural_design_doctrine.md (§4.4, §6.1, §12)
  - ../../threads/phase1/plan-0001-pruning-and-scaffold.md
status: active
---

# Phase 1 storage decision

## Decision

V.O.I.D. persists sessions as per-session sidecar folders under `void_service/data/sessions/<session_id>/`, each containing:

- `sequence.csv` — the raw bit sequence with timestamps
- `meta.json` — session metadata: type, start time, duration, intention text, ended-at, summary stats
- `notes.md` — optional post-session reflection

Comparison queries walk the filesystem. No database. No ORM.

## Reasoning

Two real options were considered.

**SQLite** would make comparison cheap and joins trivial, at the cost of making the canonical artifact a binary blob that needs a tool to read. It would also import schema-discipline overhead onto a single careful builder.

**Sidecars** make the filesystem itself the database — each session is a tangible folder you can open, copy, hand to someone. The doctrine's "windows, not containers" posture (§6.1) maps directly onto this. The cost is that comparison gets slower at large scale, but at one-human, even-many-sessions-per-day-for-years scale (≈ 37k folders worst case), filesystem walks remain fast on modern hardware.

A clever-middle option — sidecars as source of truth with SQLite as a rebuildable derived index — was explicitly considered and rejected as premature. The doctrine asks (§4.4) not to design for hypothetical future requirements, and (§12) to prefer the path more understandable by one careful builder. Sidecars-only honors both.

## How to apply

- Every persisted session is a folder, not a row
- Comparison code walks `void_service/data/sessions/` and reads `meta.json` from each folder
- Don't add an ORM, a database driver, or a query layer to V.O.I.D.'s dependencies
- If you find yourself reaching for an index, lookup dict, or cache to make comparison fast, **stop** and surface the signal — the trip-wire is firing

## Trip-wire for revisit

Re-open this decision if **either** condition is observably true:

- a comparison query takes more than ~200ms in dev on the author's machine, OR
- the comparison code has started reaching for ad-hoc indexes, lookup dicts, or caches that exist only to make filesystem walking less painful

At that point, the right move is to add SQLite as a **derived** index — rebuildable from sidecars, never the source of truth. Sidecars stay canonical.

## History

Initial decision: 2026-05-14, planning thread [`plan-0001-pruning-and-scaffold`](../../threads/phase1/plan-0001-pruning-and-scaffold.md).
