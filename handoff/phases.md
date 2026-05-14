# Phases

Phases organize the salvage and growth of CRI into legible milestones. They are revisable. The boundaries between phases are about *coherence of the system at each step*, not calendar dates.

Phase numbers don't imply hard chronology, but they do imply coherence: phase N is not allowed to depend on something phase N−1 hasn't earned.

## Phase 1 — Local loop honest (current)

Bring V.O.I.D. into accord with the doctrine. At the end of phase 1, V.O.I.D. runs as a single local app and is honest:

- session types: baseline / meditative / control
- start, run, stop, and persist the actual session (not throwaway data)
- intention capture before; reflection note after
- per-session sidecar folders under `void_service/data/sessions/`
- comparison view across session types
- a small local HTML page served by V.O.I.D. itself
- root README rewritten to match the doctrine's tone

The platform layer (gateway, M.I.N.D., backend, Neo4j, separate dashboard) is removed from `docker-compose.yml` and archived on a branch.

Reference: [../instructions/phase1/pruning-plan.md](../instructions/phase1/pruning-plan.md), [../instructions/phase1/storage-decision.md](../instructions/phase1/storage-decision.md).

## Phase 2 — Local loop polished (planned)

Things the doctrine §11.2 lists as *optional*. Earned only after phase 1 is durable through real use:

- live bit streaming
- improved UI polish
- exports
- journaling support
- richer charts
- lightweight summaries

## Phase 3 — Sharing with the intimate circle (planned)

Preparing for use by the author's wife, daughter, mum, and close friends. Includes:

- onboarding instructions written for non-developers
- privacy-by-default — each participant's data stays on their device
- explicit consent language for any data sharing
- a simple install path that doesn't require Docker familiarity

## Phase 4 — Public release (planned, distant)

Open release. The project becomes something anyone on the web can take and make their own. Includes:

- license selection
- contributor guidance
- a public-facing site or readme that reflects the doctrine without inflation
- ethical-use guidance for downstream forks

## Phase 5+ — Possibly M.I.N.D. (deferred under doctrine §4.1)

Cross-participant aggregation may eventually become architecturally central, but only after V.O.I.D. has been independently meaningful for long enough that there is a real reason to coordinate across participants — not before.

---

If a phase needs to be split, merged, or reordered as the project moves, that's a decision worth recording in a planning thread before changing this file.
