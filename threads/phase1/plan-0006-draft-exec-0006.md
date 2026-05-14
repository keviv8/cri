---
thread: plan-0006-draft-exec-0006
phase: 1
date: 2026-05-14
participants: author, Claude (Planning)
related:
  - ../../docs/cri_architectural_design_doctrine.md (§4.2, §5.4, §6.1, §6.3, §6.4, §6.5, §13.2)
  - exec-0005-comparison-view.md
  - ../../instructions/phase1/prompt-packs/exec-0006-local-html-ui.md
  - ../../instructions/execution-common.md
  - ../../instructions/dialogue-common.md
---

# Review exec-0005 and draft exec-0006

## Frame

Fifth application of the Dialogue close-out discipline. Do had landed `exec-0005` (`397994d`) cleanly — comparison view returning honest descriptive stats with three response-shape principles verified, including an unexpected meditative `proportion_ones: 0.0` outcome (six bits, all zero) that Do handled without inventing a story. The doctrine's minimal living core (§4.2) is now backend-complete; the missing piece is a *window* — a UI a participant can actually open. That's `exec-0006`.

## What happened

- **Reviewed Do's exec-0005 output.** Code matches the pack target exactly. `compare_by_type` produces the expected shape; three sessions persisted under `sessions/` (verify-0004 baseline, verify-0005-baseline, verify-0005-meditative). Working tree clean. Dialogue close-out discipline has held for five consecutive Do sessions.
- **Took Do's exec-0005 carry-forward suggestions in full.** Three concerns Do flagged ("re-load-from-disk on container restart still missing"; "no `GET /void/sessions/{id}` single-session endpoint"; "the right home is `exec-0006` when the UI will want to drive a view-session-N interaction from disk state") map cleanly to backend work this pack should bundle with the UI. Folded all three in.
- **Designed exec-0006.** Three UI files, two materially changed Python files, one dependency add, one common-instructions adjustment. Verification splits cleanly into backend (Do can curl) and visual (user must manually open browser). Pack is explicit about that split.
- **Picked the UI's technological floor.** Vanilla HTML/CSS/JS. No framework, no build step. System fonts. No icons or emojis. Single `app.js` loaded directly. Doctrine §4.4 (no premature abstraction) and §12 (more understandable by one careful builder) both push this way. A Vue/Svelte/HTMX choice would be premature for an instrument used by one person and shared, much later, with a small circle.

## Decisions

1. **`/` now serves the HTML page**; the JSON running-message moves to `/healthz`. Reason: a participant opening `http://localhost:8001/` in a browser should see the UI, not raw JSON. The relocation of the health-message is a behavior change for pre-flight checks across the project, so the pack also updates `execution-common.md` to reference `/healthz`.
2. **A disk-read primitive lands in this pack** (`read_session_from_disk`). Reason: Do has flagged the post-restart visualize gap in three previous threads (`exec-0002`, `exec-0004`, `exec-0005`). The UI is the first concrete consumer that *will* need this; deferring further would leave the UI half-broken after any container restart.
3. **The visualize endpoint extends to a memory-first-then-disk fallback** via a small `_bits_and_type_for` helper. Reason: keeps the disk fallback logic in one place; both `/visualization` (JSON) and `/visualization-image` (PNG) endpoints use it. Two callers, the helper saves duplication.
4. **A separate `/visualization-image` endpoint** returns the PNG file directly (for `<img src>` in the UI). Reason: HTML images load via plain GET; using the existing JSON `/visualization` endpoint from `<img>` wouldn't work, and a separate route is cleaner than content-negotiation gymnastics. Both endpoints share the same disk-fallback.
5. **Vanilla HTML/CSS/JS — no framework, no build.** Reason: doctrine §4.4 and §12; also avoids a tooling chain that would burden the next builder. A single `app.js` of ~180 lines does everything the UI needs.
6. **Five UI sections in a single page**: New session, Active session, Past sessions, Session detail, Comparison. Reason: matches the doctrine's minimal core (§4.2). All on one page so the participant doesn't navigate between routes — the instrument feels held together.
7. **Calm contemplative styling** per doctrine §6: warm off-white background, dark gray text, slate-blue accent, generous whitespace, system fonts, no shadows, no animations, no emojis. Headers are small-caps for restraint.
8. **Page title is "V.O.I.D." with subtitle "a local instrument."** Reason: §13.2 (avoid sensationalism, authority inflation). No "Vibrational Oracle and Insight Device." Keeps the README rewrite in `exec-0007` aligned.
9. **`aiofiles` added to `requirements.txt`.** Reason: Starlette's StaticFiles and FileResponse work without it on recent versions, but including it explicitly is cheap insurance; the alternative is discovering a missing dependency mid-execution and recovering. One line, one rebuild.
10. **Polling interval is 2 seconds** for the active session's bit-watching. Reason: bits arrive at 1Hz; sampling at half that rate (2s) catches every update in practice while halving the request volume. Faster polling would feel busier without showing more.
11. **Cache-buster on the visualization image URL** (`?ts=${Date.now()}`). Reason: re-opening a session detail without it would serve the browser-cached PNG even if the file on disk has been regenerated.
12. **No auto-resume of an in-flight session on page reload.** Reason: would need a "what's running now" endpoint, which is scope creep. Accepted limitation; the session keeps running server-side, the user reconnects by typing the same id (which currently 409s — known limitation flagged in *Open questions*).
13. **`/session/stream` is NOT removed in this pack.** Reason: scope discipline. After this pack lands, no client uses it; the standalone cleanup pack can remove it cheaply.
14. **The pack is honest about partial verification.** Do can curl all backend endpoints and confirm content-types and 200/404 responses; Do cannot click buttons or visually inspect the UI. The pack instructs Do to do the backend half and then explicitly hand off to the user for visual verification, recording the user's confirmation (or lack thereof) in *Decisions*.

## Open questions

- **Page-reload during a live session loses the active-session UI.** The session keeps running server-side; the UI just doesn't know to reconnect. Fixing this needs a "what's currently active" endpoint and localStorage on the client side. Defer.
- **`/session/stream` removal pack still owed.** Three Do threads in a row have flagged it. After `exec-0006` lands, no client uses it. The right next move is probably either (a) a tiny standalone removal pack between `exec-0006` and `exec-0007`, or (b) folding the removal into `exec-0007`'s README rewrite as a "tidy up at the edges" step. Decide in the next Dialogue.
- **Contemplative pauses (pre-session, post-stop) are deferred.** Doctrine §6.3 calls for silence as a design element. The minimum-viable UI in this pack doesn't include explicit "settling" or "reflection" screens. Worth a polish pack later, especially before sharing the instrument outside the author's own use.
- **No real visualization of the comparison.** The current comparison renders as a table. Bars or a side-by-side chart would be more revealing as more sessions accumulate. Defer; the table is enough for phase 1.
- **`main` will be 13 commits ahead of `origin/main` after this Dialogue's close-out**, then 14 after Do lands `exec-0006`. Push timing remains the author's call.

## Breadcrumb

`exec-0006-local-html-ui` is drafted. It's the largest pack to date (three new UI files plus backend extensions), but the scope is coherent: a window onto everything V.O.I.D. has been building toward. Verification is split — Do does the backend half, the author opens the browser for the visual half.

After `exec-0006` lands, phase 1 has one substantive pack left: **`exec-0007-readme-rewrite`** — replace the pre-doctrine README (which still calls V.O.I.D. the "Vibrational Oracle and Insight Device" in violation of §13.2) with something honest about what V.O.I.D. now is. That'll be the natural moment to also fold in the `/session/stream` removal, since the README rewrite will name the canonical endpoints anyway.

Phase 1 is close.
