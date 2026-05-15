---
thread: plan-0001-phase-2-activation
phase: 2
date: 2026-05-15
participants: author, Claude (Planning)
related:
  - ../../docs/cri_architectural_design_doctrine.md (§11.2)
  - ../phase1/plan-0009-phase-1-close.md
  - ../../handoff/phases.md
  - ../../handoff/current-state.md
---

# Activate phase 2

## Frame

Phase 1 closed on 2026-05-15 (see [../phase1/plan-0009-phase-1-close.md](../phase1/plan-0009-phase-1-close.md)). The author chose two simultaneous things: *just use the instrument for a while* and *activate phase 2*. These are not in tension. Phase 2 activation means "phase 2 is the active phase that draws items as they're earned by real use," not "drop everything and draft phase 2 packs now."

This Dialogue is the activation itself — first plan of phase 2, no pack drafted, the namespace opened so future phase-2 Dialogues have somewhere to live.

## What happened

- Marked phase 2 active in [`handoff/phases.md`](../../handoff/phases.md). Renamed the header from "(planned, not yet active)" to "(active — use-driven, from 2026-05-15)". Added a paragraph explaining the *use-driven* posture: §11.2 items are candidates, none are scheduled, each lands when earned.
- Updated [`handoff/current-state.md`](../../handoff/current-state.md) to reflect phase 2 active status. Replaced "No phase 2 work has started yet" with "Phase 2 is active but patient" — naming what's true and not pretending more is in motion than is.
- Created the phase 2 thread namespace (`threads/phase2/`) by writing this file. The sibling folders `instructions/phase2/` and `output/phase2/` will materialize when their first content lands; they don't pre-exist as empty placeholders.
- Numbering within phase 2 resets at `plan-0001` / `exec-0001`, per the `NNNN is monotonic within phase` convention in [`instructions/how-claude-code-works-here.md`](../../instructions/how-claude-code-works-here.md).

## Decisions

1. **Phase 2 is *use-driven*, not schedule-driven.** Items emerge from real use of the instrument. The doctrine §11.2 lists six candidates (live bit streaming, improved UI polish, exports, journaling support, richer charts, lightweight summaries). None get drafted speculatively.
2. **No phase 2 pack is drafted in this Dialogue.** Activation is the only output. The next phase 2 Dialogue happens when the participant has a concrete use-earned concern to translate into a pack.
3. **The author's parallel intent — "just use the instrument for a while" — is consistent with activation.** Phase 2 being active doesn't oblige any further building. The instrument is honest as-is; phase 2 packs are *responses to use*, not preconditions to use.
4. **Folder structure mirrors phase 1.** When the first phase 2 pack is drafted, it lands at `instructions/phase2/prompt-packs/exec-0001-<slug>.md`. The execution thread for it lands at `threads/phase2/exec-0001-<slug>.md`. Same conventions; the counter just lives in a new namespace.
5. **No phase 3 prep started in parallel.** The audience curve names the intimate circle (wife, daughter, mum, close friends) and eventually the web, but phase 3 is not auto-activated by phase 2's activation. Each phase is its own deliberate decision.
6. **No retroactive edits to phase 1 artifacts.** `instructions/phase1/`, `threads/phase1/`, and `instructions/phase1/prompt-packs/` are closed records. They stay accurate to their time.

## Open questions

- **Which phase 2 candidate gets drafted first?** Could be any of the six §11.2 items, or none for a while. The author's actual experience using V.O.I.D. will surface this. Likely candidates if a usage pattern emerges: *journaling support* (if reflections land outside `notes.md` more than expected), *richer charts* (if the existing bit-distribution plot stops carrying the comparison once more sessions accumulate), or *exports* (if a participant wants to take session bundles outside the local machine).
- **What's the right threshold for "use-earned"?** Probably when a concern survives a few days of real use without being a passing irritation — i.e., when the participant finds themselves wanting it consistently rather than once.
- **Does anything from phase 1 want a small follow-up?** Two open questions from `exec-0006`: (a) auto-resume of an in-flight session if the page is reloaded, (b) the `HEAD-returns-405` minor wrinkle. Neither is urgent. Both belong in phase 2 if and when they bother the participant in actual use.
- **`main` is 19 commits ahead of `origin/main`** (20 after this Dialogue's close-out). Push timing remains the author's call.

## Breadcrumb

Phase 2 is active and patient. The instrument is being used; phase 2 packs will be drafted as concerns are earned. The next Dialogue is not pre-named — it will be `threads/phase2/plan-0002-...` when there's something concrete to draft, or it may not come for a while.

Phase 2's posture: respond to use, don't anticipate it.
