---
thread: exec-0007-readme-rewrite
phase: 1
date: 2026-05-14
participants: author, Claude (Execution)
related:
  - ../../instructions/phase1/prompt-packs/exec-0007-readme-rewrite.md
  - ../../instructions/phase1/pruning-plan.md
  - ../../docs/cri_architectural_design_doctrine.md
  - ../../handoff/current-state.md
  - plan-0007-draft-exec-0007.md
  - exec-0006-local-html-ui.md
---

# Rewrite README.md to match the doctrine

## Frame

Seventh Do session of phase 1, and the last on the original phase-1 list. The root `README.md` had been pre-doctrine for the entire run of execs to date — it still called the project "Collective Resonance Interface," expanded V.O.I.D. and M.I.N.D. into acronyms the doctrine §13.2 explicitly forbids, and described a six-service microservices platform that hasn't existed since `exec-0001`. This pack replaced it with a calm, doctrine-aligned README that describes only what runs today and points cold readers at the canonical documents.

## What happened

- **Pre-flight clean.** Working tree empty; `cri-void` healthy; `/healthz` returned the JSON message; `README.md` was 99 lines of pre-doctrine over-architecture. Dialogue close-out discipline held for the sixth Do session in a row.
- **`README.md` replaced** with the pack's target content. New file is ~60 lines, six sections: title and working inquiry, *What runs today*, *Running it*, *Reading the repo*, *What's deferred*, *Voice*. Working inquiry is quoted from doctrine §3. The deferred section names §11.4 items explicitly (NATS, vector stores, M.I.N.D., astrological metadata, AI agents, cross-participant aggregation) and points at §11.5 ("maybe never") so readers see both deferrals in their proper register.
- **Verification (grep, nine of ten clean):**
  - `vibrational`, `metaconscious`, `oracle and insight`, `integration and nexus` → no matches ✓ (acronym expansions gone)
  - `Collective Resonance Interface` → no matches ✓ (pre-doctrine name gone)
  - `neo4j`, `gateway`, `mind service`, `dashboard` → no matches ✓ (no obsolete service refs)
  - `Conscious Resonance Initiative` → matches at line 1 ✓
  - `nats` → **one match** at line 54, in the *What's deferred* section: `"...NATS messaging, vector stores..."`
- **The `nats` match was a pack-internal contradiction**, not a defect in the artifact. The pack's *target README content* (which the pack required to be written verbatim) names NATS in the deferred list, and the pack's *What the new README must do* item 6 requires explicit naming of what's deferred per §11.4. But the pack's verification step listed `grep -in "nats"` as expected-empty. The two requirements conflict. Surfaced to the author; chose option 1 (treat as pack defect and proceed; the README is doctrine-aligned as written). Recorded in *Decisions* below; surface for any future verification step that wants to enforce "no mention of deferred items by name."
- **`handoff/current-state.md`** updated: *Last updated* line bumped, the `exec-0007` README-rewrite bullet struck from *What's planned*. No runtime change so the rest of the file is unchanged.
- **Thread file written** (this file). Breadcrumb names `exec-0008-stream-cleanup` as the next pack.

## Decisions

1. **"Conscious Resonance Initiative"** is the canonical name now, matching the doctrine. The pre-doctrine README had "Collective Resonance Interface" — different word, slightly different shape, and worth changing for alignment.
2. **No acronym expansions.** V.O.I.D. and M.I.N.D. appear as names only. Doctrine §13.2.
3. **The working inquiry is quoted from doctrine §3 verbatim**, including the long list of allowed result types ("strong effects, weak effects, ambiguous effects, null effects..."). This is the most load-bearing line in the README — the project's stance on what counts as a meaningful outcome.
4. **NATS is named in the deferred section** despite the pack's `grep -in "nats"` verification check listing it as expected-empty. The pack's own target content names it, and the doctrine's §11.4 names it. The grep check is the wrong instrument — it doesn't distinguish "mentioned as currently built" from "mentioned as explicitly deferred." Author confirmed option 1 (proceed with the README as written; treat the grep contradiction as a pack defect).
5. **No license section, no contributing section, no screenshots, no badges.** The pack lists each as out of scope. License is a phase-4 concern; contributing is downstream of that.
6. **Pointer-style, not restate-style.** The README points at `docs/cri_architectural_design_doctrine.md`, `handoff/start-here.md`, `handoff/what-is-cri.md`, `handoff/current-state.md`, `handoff/phases.md`, `instructions/`, and `threads/` rather than restating what those documents already cover. The README's job is to orient, not to be the canonical source on anything.

## Open questions

- **`/session/stream` cleanup.** Seven Do sessions in a row have now flagged this. `exec-0008` (the next pack to draft) is the right home.
- **The pack-verification-too-strict pattern.** This is the third Do-session in a row that found a small pack defect (exec-0004's tracked-deletion oversight, exec-0006's HEAD-vs-GET artifact and verify-0004-notes mismatch, exec-0007's `nats` grep). The Dialogue close-out discipline closed the *handoff* gap; a parallel discipline for verification expectations would close this one. A small note in `dialogue-common.md` along the lines of *"verification commands should be checked against the pack's own target content before merge"* would help.
- **README render-check is the author's call.** Do can `cat README.md` to confirm raw content, but the rendered look-and-feel (line breaks, blockquote styling, link rendering) is best confirmed by the author in a markdown renderer. The pack acknowledged this; flagging here as a soft handoff.

## Breadcrumb

The README is now doctrine-aligned. CRI's most-visited file no longer carries pre-doctrine baggage. `main` is ahead of `origin/main` by 16 commits and not pushed.

Phase 1's original roadmap is complete on the technical side. One cleanup item remains before phase 1 closes:

Next: **`exec-0008-stream-cleanup`** — retire the redundant `/session/stream` endpoint. No client uses it after `exec-0006`'s UI landed; the cleanup is small and overdue. Needs a Dialogue thread to draft, but the scope is narrow enough that the pack will be short.

After exec-0008, phase 1 closes. The doctrine-aligned local loop will be honest, complete, and ready for the first sharing arc (intimate circle → friends → web) per `handoff/phases.md`.
