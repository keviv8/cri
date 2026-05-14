---
thread: plan-0008-draft-exec-0008
phase: 1
date: 2026-05-14
participants: author, Claude (Planning)
related:
  - ../../docs/cri_architectural_design_doctrine.md (§4.2, §12)
  - exec-0007-readme-rewrite.md
  - ../../instructions/phase1/prompt-packs/exec-0008-stream-cleanup.md
  - ../../instructions/dialogue-common.md
---

# Review exec-0007 and draft exec-0008

## Frame

Seventh application of the Dialogue close-out discipline. Do had landed `exec-0007` (`7ce324c`) — the root README now matches the doctrine, no acronym expansions, no obsolete service references, "Conscious Resonance Initiative" replacing "Collective Resonance Interface." Phase 1's original list is technically complete except for one acknowledged cleanup that has been deferred across every exec since `exec-0002`: retiring the `/void/session/stream` endpoint, redundant with `/void/session/{session_id}/data` in everything but URL shape. With the UI from `exec-0006` using `/data` exclusively, `/stream` is pure dead surface. This Dialogue drafts its removal.

## What happened

- **Reviewed Do's exec-0007 output.** README is exactly the target — six sections, working inquiry quoted verbatim from doctrine §3, no §13.2 violations. The `nats` grep that the pack listed as expected-empty correctly fired against the *What's deferred* section content (which §11.4 requires); Do recognized this as a pack-internal contradiction and surfaced cleanly. Author confirmed proceed; the README is doctrine-aligned as written, the grep was the wrong instrument.
- **Audited the repo for `/session/stream` references.** Live code at `void_service/main.py:92-97`; one mention in `handoff/current-state.md:13`'s endpoint inventory; many historical references in `instructions/phase1/prompt-packs/*.md` (correctly preserving the deferral status at the time); two references in `docs/status-baseline.md` and one in `docs/baseline/openapi/void-openapi.json` (frozen pre-doctrine baseline snapshots that should remain frozen). Pack scope is just the two live references.
- **Designed exec-0008 as the smallest substantive pack so far.** Six lines deleted from `main.py`, one comma-separated list trimmed in `current-state.md`, one new thread file. Verification is grep + curl + a small end-to-end smoke with `verify-0008` to confirm the surviving `/data` path still works for active sessions.
- **Folded Do's pack-verification-too-strict lesson into `dialogue-common.md`.** Three consecutive Do threads have caught small pack defects: exec-0004's tracked-deletion oversight (sweep targets that turned out to be in git), exec-0006's verify-0004 notes mismatch (recalled from summary instead of re-read), exec-0007's `nats` grep contradiction (verification check inconsistent with the pack's own target content). Each is a different shape of "verification command checks something the pack's content doesn't actually satisfy." The earlier bullets in *When drafting prompt packs* address two of these patterns; this adds a fifth bullet for the third.

## Decisions

1. **`/void/session/stream` is removed**, not deprecated or aliased. Reason: doctrine §4.2 (small honest core), §12 (more understandable by one careful builder). A deprecation period for a single-user local instrument with no external clients would be ceremony without benefit; the cleanup is overdue and clean.
2. **`GET /void/session/stream` will return 404 after removal**, FastAPI's default for unregistered paths. Reason: the path doesn't pattern-match any other registered route (it's not `/session/{id}/data` or `/session/stop`), so FastAPI returns 404 cleanly. No path-param ambiguity to worry about.
3. **Historical pack contents (`instructions/phase1/prompt-packs/*.md`) are left alone.** They correctly record what was deferred at the time. Editing them now would be revisionist — the open questions and *out-of-scope* sections in those packs were accurate when written.
4. **Pre-doctrine baseline snapshots (`docs/status-baseline.md`, `docs/baseline/openapi/void-openapi.json`) are left alone.** They're explicitly a frozen snapshot of phase 0. Updating them to reflect post-doctrine state would defeat the purpose of having a baseline.
5. **Verification includes a real end-to-end smoke with `verify-0008`.** Reason: removing an endpoint is a narrow change but the surviving `/data` endpoint *is* the one users will hit after this; running it once with a fresh session confirms the cleanup didn't disturb anything load-bearing.
6. **Pack uses `curl -s -w "%{http_code}"` rather than `curl -I`** for the 404 check on the removed endpoint, working around the HEAD-vs-GET wrinkle Do noted in `exec-0006`. The 404 expectation matters for the substance; the precise headers don't.
7. **Pack does not declare phase 1 closed.** Reason: that's a closure ceremony that deserves its own Dialogue (likely `plan-0009-phase-1-close`) — auditing `handoff/current-state.md` and `handoff/phases.md`, naming what comes next or what intentionally pauses. Conflating cleanup with closure would muddy both.

## Open questions

- **`plan-0009-phase-1-close` scope.** Loose sketch: audit `handoff/current-state.md` for any stragglers (e.g., "What's broken or dishonest" should be empty or struck-through after this pack), update `handoff/phases.md` to mark phase 1 done and phase 2 active or "intentional pause," update the prompt-packs README's status. Maybe also a brief reflection paragraph somewhere — the long night's instrument is now built; what was that like? The user mentioned they're holding the spectrum across positions over time; the closure thread is a natural moment to acknowledge the arc without overclaiming.
- **Push timing for `origin/main`.** Main is now 16 commits ahead. The user has held push for explicit confirmation throughout. After phase 1 closes might be the natural moment.
- **`docs/status-baseline.md` and `docs/baseline/openapi/void-openapi.json`** are pre-doctrine baselines that nothing currently references for current-state purposes (the live OpenAPI at `/docs` is authoritative; `handoff/current-state.md` is the human-readable inventory). They're harmless but might want a one-line note at the top of `status-baseline.md` saying "this is the pre-doctrine baseline; current state is in `handoff/current-state.md`." Could be a `plan-0009`-time cleanup or its own tiny pack. Optional.

## Breadcrumb

`exec-0008-stream-cleanup` is drafted; the smallest substantive pack in phase 1. Three files touch, end-to-end smoke included in verification, scope ruthlessly narrow. Dialogue close-out follows. `main` will be 17 commits ahead of `origin/main` after this lands.

After `exec-0008` lands, phase 1 is closeable on its original list. The next Dialogue — `plan-0009-phase-1-close` or whatever the user prefers to call it — does the closure ceremony: audits `handoff/current-state.md`, updates `handoff/phases.md` to mark phase 1 done, names what comes next (or what intentionally pauses), and possibly notes one or two lines about the arc.
