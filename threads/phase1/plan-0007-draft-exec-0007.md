---
thread: plan-0007-draft-exec-0007
phase: 1
date: 2026-05-14
participants: author, Claude (Planning)
related:
  - ../../docs/cri_architectural_design_doctrine.md (§3, §11.4, §11.5, §13.2)
  - exec-0006-local-html-ui.md
  - ../../instructions/phase1/prompt-packs/exec-0007-readme-rewrite.md
  - ../../instructions/execution-common.md
  - ../../instructions/dialogue-common.md
---

# Review exec-0006 and draft exec-0007

## Frame

Sixth application of the Dialogue close-out discipline. Do had landed `exec-0006` (`bdf740d`) — V.O.I.D. now serves a local HTML UI at `/`, the disk-read primitive closes the post-restart visualize gap, the user confirmed visual UI verification end-to-end. Phase 1 has one substantive pack left on the original list: rewriting the pre-doctrine `README.md` (still calling V.O.I.D. the "Vibrational Oracle and Insight Device" — a §13.2 violation that has been on the open-questions list since `plan-0001`). The user has also confirmed that an `exec-0008` to retire `/session/stream` will follow, since six Do sessions in a row have flagged it as overdue.

## What happened

- **Reviewed Do's exec-0006 output.** Code matches the pack target exactly. Three UI files in `void_service/ui/`; `read_session_from_disk` and `_bits_and_type_for` in place; all new endpoints work via curl; user manually confirmed the visual half. Working tree clean.
- **Read the new memory note on the user's epistemic frame** — they hold CRI's eventual results across a spectrum, with both "true randomness" (itself contested) and "the universe is listening" held with equal awareness. This shapes the README's voice: hold the inquiry open without inflating *or* deflating it. The working-question quote from doctrine §3 carries exactly this open posture; the README uses it verbatim.
- **Designed exec-0007 as a single-file rewrite.** New README is ~60 lines. Uses "Conscious Resonance Initiative" (matching the doctrine, not the pre-doctrine "Collective Resonance Interface"). No acronym expansions. Describes what V.O.I.D. *actually does* today. Points cold readers at doctrine + handoff/ rather than restating what those files cover better.
- **Folded Do's exec-0006 drafting lesson into `dialogue-common.md`.** Pack expectation for `verify-0004` notes was wrong because the Dialogue (this Dialogue, in fact, drafting `exec-0006`) recalled from summary rather than re-reading the actual `exec-0004` thread. Worth a fourth bullet in the "When drafting prompt packs" section so it doesn't recur.

## Decisions

1. **The new name is "Conscious Resonance Initiative."** Reason: the doctrine itself uses this. The pre-doctrine README's "Collective Resonance Interface" was an older artifact from before the doctrine was authored. Aligning the README is one of the points of this pack.
2. **No acronym expansions in the README.** V.O.I.D. and M.I.N.D. appear as names only — never as "Vibrational Oracle and Insight Device" or "Metaconscious Integration and Nexus Device." Reason: doctrine §13.2 explicitly warns against authority inflation and sensationalism; this is the most visible place that violation lives in the repo.
3. **Working inquiry quoted verbatim from doctrine §3.** Reason: the inquiry's exact phrasing was carefully chosen on the long night — "Can conscious intention, observer state, or meditative coherence be studied in relation to probabilistic systems in a disciplined, repeatable, and meaningful way?" — and the litany of allowed-effects (strong, weak, ambiguous, null, psychologically-meaningful-but-statistically-subtle, statistically-interesting-but-interpretively-unresolved) is the doctrine's own framing for holding the question open. Quoting verbatim respects the source and the user's epistemic frame.
4. **README points to deeper docs rather than duplicating them.** Reason: the doctrine, the handoff folder, the instructions folder, and the threads folder all have their own well-tuned voices. Restating those in the README would either dilute them or invite drift. The README is a *front door*, not a primary source.
5. **"What's deferred" and "maybe never" both surface in the README.** Reason: §11.4 and §11.5 are first-order facts about the project. A cold reader (especially one expecting from the old README a microservices platform with AI agents) should see immediately that those layers are intentionally absent, not pending.
6. **No license section, no contributing section, no decorative chrome.** Reason: phase-4 concerns. Adding placeholders now would either age badly (a wrong license placeholder) or invite premature contributions before the project is ready.
7. **Voice closing line: "Personal in voice, public in care."** Reason: this is the operative principle for the entire repo, and the README is the only file most external readers will see. Landing the voice principle there shapes what they expect from the rest.
8. **Verification is grep-based.** Reason: a content rewrite has a small, well-defined set of "bad strings should not appear, good string should appear" checks. Eight greps catch the substantive failure modes. Visual rendering check is optional and user-side (markdown previews differ across tools).
9. **`exec-0008-stream-cleanup` is named as the next pack** in the breadcrumb. Reason: six Do sessions in a row have flagged `/session/stream` as overdue; with the UI landed and using `/data` instead, no client uses `/stream` anymore. The cleanup is finally trivial and should close phase 1.

## Open questions

- **Should the README mention the audience curve explicitly?** The current draft says "first its author, then a small intimate circle, eventually anyone on the open web." That's honest and gentle. An alternative would be silence on the audience. The current draft is the more honest of the two, especially because the salvage narrative names this explicitly in handoff/ — the README is consistent with that.
- **Should the README link to the doctrine's "windows, not containers" phrase or other resonant lines?** Currently it does not. The doctrine is one click away; the resonant lines are best discovered in context. The README is a front door, not a teaser.
- **`exec-0008-stream-cleanup` scope is still TBD.** A reasonable scope: remove the `/void/session/stream` endpoint from `main.py`, confirm nothing in `ui/app.js` references it (it doesn't), grep the rest of the repo for any straggling references. Verification: confirm 404 (or 405, depending on FastAPI's behavior) on the removed path. That's a 5-minute pack. The next Dialogue will draft it.
- **After `exec-0008`, what closes phase 1?** Per `handoff/phases.md`, phase 1 is "Local loop honest." Both `exec-0007` and `exec-0008` are the last items on the original list. Once they land, phase 1 is *done* in the sense the doctrine asks. A short Dialogue thread at that point — call it `plan-0009-phase-1-close` — could declare phase 1 complete in `handoff/phases.md`, audit `handoff/current-state.md` for any stragglers, and mark the entry into phase 2 territory (or a deliberate pause).

## Breadcrumb

`exec-0007-readme-rewrite` is drafted; small single-file pack with grep-based verification. Dialogue close-out follows. `main` will be 15 commits ahead of `origin/main` after this lands; push timing remains the author's call.

After `exec-0007` lands, the next Dialogue drafts `exec-0008-stream-cleanup` — retire the `/void/session/stream` endpoint that has been redundant since `exec-0002`. After *that* lands, phase 1 is closeable on its original list, and a `plan-0009-phase-1-close` Dialogue can do the closure ceremony (handoff/phases.md update, audit current-state, name what comes next or what pauses).
