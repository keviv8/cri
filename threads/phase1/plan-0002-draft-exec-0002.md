---
thread: plan-0002-draft-exec-0002
phase: 1
date: 2026-05-14
participants: author, Claude (Planning)
related:
  - ../../docs/cri_architectural_design_doctrine.md (§4.5, §5.2, §5.3, §12, §13.2)
  - exec-0001-archive-and-prune-compose.md
  - ../../instructions/phase1/prompt-packs/exec-0002-fix-void-persistence.md
  - ../../instructions/execution-common.md
  - ../../instructions/dialogue-common.md
  - ../../instructions/how-claude-code-works-here.md
---

# Review exec-0001 and draft exec-0002

## Frame

Do had just landed `exec-0001-archive-and-prune-compose`. The platform was archived on `origin/platform-archive`, the runtime was V.O.I.D.-only, two commits sat on `main` (prep + exec-0001) ahead of `origin/main` by four. The next pack — fixing V.O.I.D.'s persistence and visualization endpoints to be honest about what they save and plot — needed to be drafted from the durable plan in [`pruning-plan.md`](../../instructions/phase1/pruning-plan.md).

## What happened

- **Reviewed Do's output.** `git log`, `git branch -a`, `docker-compose ps -a`, and a curl confirmed the runtime is V.O.I.D.-only and healthy; `platform-archive` is present locally and on `origin`. The exec-0001 thread file is well-written, names its decisions, and surfaces three honest open questions.
- **Caught one drafting bug in exec-0001.** Step 9 instructed `git add -u`, which contradicts [`execution-common.md`](../../instructions/execution-common.md) Safety ("stage files by name, not `-A`/`-u`"). The consequence: the stale `void_service/data/binary_chart.png` and `void_service/data/rng_data.csv` got swept into the exec-0001 commit alongside the platform deletions. Effectively fine (they're overwritten by the new honest persistence anyway), but a pack-drafting error I'll avoid in exec-0002.
- **Adopted one lesson from Do's open questions.** `docker-compose ps` only shows running containers; stopped-but-not-removed containers are invisible until `docker-compose down`. Pre-flight in future packs should use `docker-compose ps -a`. Folded into [`execution-common.md`](../../instructions/execution-common.md).
- **Designed exec-0002.** Five honest fixes plus dead-code cleanup; deliberately narrow scope. The pack shows target file contents in full (each file is small) so Do can apply edits without ambiguity, while leaving verification framed as observable behavior rather than line-by-line checks.
- **Recurring friction surfaced; discipline revised.** Do session opened exec-0002, ran pre-flight, and paused on the same friction exec-0001 had hit: uncommitted Planning artifacts on disk because Dialogue threads weren't closing out their own commits. Diagnosed this as structural, not a one-off. The original rule "Planning produces files; Execution handles all git mechanics" conflated *purely reversible* with *no commits* — but commits are reversible too. Revised the rule on 2026-05-14: **every Dialogue ends with a close-out commit of its own artifacts**. Created [`instructions/dialogue-common.md`](../../instructions/dialogue-common.md) (parallel to [`execution-common.md`](../../instructions/execution-common.md)) as the durable record. Softened the prep-commit sections in [`execution-common.md`](../../instructions/execution-common.md) and `exec-0002`'s Step 0 to defensive-fallback rather than normal-path. Updated [`how-claude-code-works-here.md`](../../instructions/how-claude-code-works-here.md) to reference `dialogue-common.md`. This thread is the inaugural application of the rule — `plan-0002`'s close-out is the first Dialogue commit.

## Decisions

1. **Storage shape for in-memory sessions becomes a bare dict with a one-line shape comment**, not a TypedDict or pydantic model. Reason: doctrine §4.4 ("don't design for hypothetical future requirements") and §12 ("more understandable by one careful builder"). The shape is `{session_id: {"start_time": datetime, "bits": str, "stopped": bool}}`.
2. **`stop_session` does cooperative cancellation via a `stopped` flag on the session state**, not a `threading.Event` or `Lock`. Reason: single-user local instrument; the small race window (at most one bit between flag-set and read) is acceptable and noted in the pack.
3. **Visualization endpoint reshapes from `/void/visualizations` (no parameters) to `/void/session/{session_id}/visualization`**. Reason: §5.2 — outputs are representations of a specific run; an endpoint that visualizes "the session" with no parameter is dishonest by construction.
4. **Plot labels become neutral** — `0` / `1` / `bit distribution`, not `Random` / `Intended` / `Intentional Influence on RNG`. Reason: §13.2 ("avoid sensationalism, false certainty, authority inflation, pseudoscientific overstatement").
5. **`/session/stream` is left in place** even though it duplicates `/session/{session_id}/data`. Reason: removing it is API-design work, not persistence-fix work; out of scope for this pack.
6. **Thread is daemonized.** Reason: clean container shutdown without blocking for the full session duration.
7. **Dead code (`generate_rng_data`, `save_to_csv`, `src/rng_module.py`) is deleted, not commented out.** Reason: per the user's environment guidance — if certain it's unused, delete completely.
8. **Staging in exec-0002 is strictly by name** (no `-u`, no `-A`). Reason: aligns with `execution-common.md` Safety, and corrects the drafting bug from exec-0001.
9. **Dialogue threads now commit their own artifacts at close** (the close-out commit). Reason: two consecutive Do sessions hit the same pre-flight friction; the original "Planning doesn't commit" rule was an overcorrection — commits are reversible, so committing planning artifacts doesn't violate doctrine §12. Codified in `dialogue-common.md`; this Dialogue applies it as its own close-out.

## Open questions

- The redundant `/session/stream` vs `/session/{session_id}/data` endpoints. Pick one in a future API-cleanup pack (likely after exec-0006, when the local HTML UI defines which it actually uses).
- The orphan top-level directories at the repo root — `data/`, `src/`, `visualizations/` — predate the move to `void_service/`. They contain stale artifacts (`test_session.csv`, `test_session_histogram.png`, etc.). Already gitignored so they don't show in git, but they're cruft. A small cleanup pack after phase 1 lands.
- `main` is still 4 commits ahead of `origin/main`. Push timing remains the author's call. No urgency.
- The `void_service/data/` directory will start filling with one CSV + one PNG per session. Will need a cleanup posture before phase 1 ends — or it gets handled naturally by `exec-0004` when storage moves to per-session sidecar folders.

## Breadcrumb

`exec-0002-fix-void-persistence` is drafted and ready to run. The Dialogue close-out commit (this thread's close) gives the Do session a clean tree to start from. Pre-flight in Do should show `git status` clean; the pack's Step 0 will be a no-op under the new discipline.

After exec-0002 lands, the next Dialogue session drafts `exec-0003-session-types-and-intention` (adds `session_type` baseline/meditative/control, an optional `intention` field at start, and an optional `notes` field at stop). That Dialogue, like this one, ends with its own close-out commit.
