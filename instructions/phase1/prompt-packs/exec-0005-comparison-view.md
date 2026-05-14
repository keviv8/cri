---
pack: exec-0005-comparison-view
phase: 1
created: 2026-05-14
produces:
  - threads/phase1/exec-0005-comparison-view.md
  - updated void_service/main.py
  - updated void_service/src/data_storage.py
  - updated handoff/current-state.md
related:
  - ../../../docs/cri_architectural_design_doctrine.md (§5.2, §7.3, §7.4)
  - ../../execution-common.md
  - ../pruning-plan.md
  - ../storage-decision.md
  - ../../../threads/phase1/plan-0005-draft-exec-0005.md
  - ../../../threads/phase1/exec-0004-sidecar-storage.md
---

# Execution: add a comparison view across session types

## You are

A Claude Code session running in the CRI repository as an **Execution** session ("Do"). **Before doing anything, read [../../execution-common.md](../../execution-common.md).** The rules there apply throughout this pack.

## Scope

The doctrine's minimal living core (§4.2) lists "compare baseline, meditative, and control sessions" alongside the other essentials. Up through `exec-0004`, V.O.I.D. can record sessions of each type and persist them honestly, but there is no way to look at them together. This pack adds that.

Two file changes, one new endpoint, descriptive stats only:

1. **`data_storage.py`** — new `compare_by_type()` function that walks `sessions/`, reads each `meta.json` for type and bit_count, reads each `sequence.csv` to count `"1"` rows, and returns aggregates grouped by `session_type` alongside per-session details sorted newest first.
2. **`main.py`** — import `compare_by_type`; add a new `GET /void/comparison` endpoint that returns its result.

**Response shape** the endpoint returns:

```json
{
  "by_type": {
    "baseline":   {"session_count": 2, "total_bits": 12, "ones_count": 6, "zeros_count": 6, "proportion_ones": 0.5},
    "meditative": {"session_count": 1, "total_bits": 6,  "ones_count": 4, "zeros_count": 2, "proportion_ones": 0.6667},
    "control":    {"session_count": 0, "total_bits": 0,  "ones_count": 0, "zeros_count": 0, "proportion_ones": null}
  },
  "sessions": [
    {"session_id": "verify-0005-meditative", "session_type": "meditative", "bit_count": 6, "ones_count": 4, "start_time": "..."},
    {"session_id": "verify-0005-baseline",   "session_type": "baseline",   "bit_count": 6, "ones_count": 3, "start_time": "..."},
    {"session_id": "verify-0004",            "session_type": "baseline",   "bit_count": 7, "ones_count": 3, "start_time": "..."}
  ]
}
```

Three properties of this shape worth recording in the exec thread's *Decisions*:

- **All three types are present in `by_type`** even when `session_count` is zero. Consistent structure beats sparse keys; a UI consuming this doesn't have to handle missing keys.
- **`proportion_ones` is `null` when `total_bits == 0`** — avoids divide-by-zero, and the explicit `null` is honest about "no data" vs `0.0` ("data exists, all zeros").
- **Per-session details are sorted by `start_time` descending** (newest first), matching how `GET /void/sessions` already sorts.

**Doctrine-aligned constraints**:

- **No significance labels, no p-values, no interpretation.** Per §7.3, "statistical significance is not the only form of significance" — and the doctrine specifically warns against the system collapsing experiential significance into statistical significance. This endpoint returns descriptive stats only; the participant interprets.
- **No claims, no commentary in the response.** Just counts and proportions.

**Out of scope** for this pack:

- A `GET /void/sessions/{session_id}` endpoint returning a single session's full state from disk. `exec-0006` or later, alongside the local HTML UI.
- Re-loading already-stopped sessions back into `rng_sessions` so `/visualization` works after container restart. Right concern, but the right place is when the UI in `exec-0006` actually consumes it.
- Removing `/session/stream`. Still deferred to an API-cleanup pack.
- Per-session standard deviation, t-tests, or anything beyond counts and proportions. Doctrine §7.3.

## Context to read before acting

1. [../../execution-common.md](../../execution-common.md) — common rules
2. [../../../docs/cri_architectural_design_doctrine.md](../../../docs/cri_architectural_design_doctrine.md) — §5.2, §7.3, §7.4
3. [../pruning-plan.md](../pruning-plan.md)
4. [../storage-decision.md](../storage-decision.md) — the trip-wire for "comparison takes >200ms" still applies
5. [../../../handoff/current-state.md](../../../handoff/current-state.md)
6. The two V.O.I.D. files you'll be editing:
   - [../../../void_service/main.py](../../../void_service/main.py)
   - [../../../void_service/src/data_storage.py](../../../void_service/src/data_storage.py)

## Pre-flight

Per [../../execution-common.md "Pre-flight: working-tree state"](../../execution-common.md):

- `git status` — should be clean.
- `git log --oneline -5` — top commit should be `exec-0004` (and the plan-0005 close-out from this Dialogue just above it).
- `docker-compose ps -a` — `cri-void` should be `Up`.
- `curl -s http://localhost:8001/` — should return the V.O.I.D. running message.
- `ls void_service/data/sessions/` — should show `verify-0004` (the only session present after exec-0004's sweep).
- `curl -s http://localhost:8001/void/sessions | python3 -m json.tool` — should return one session (verify-0004 with `session_type=baseline`).

If anything surprises, report it before proceeding.

## What to do

### 0. Prep commit (defensive fallback — usually a no-op)

Under the Dialogue close-out discipline ([../../dialogue-common.md](../../dialogue-common.md)), the working tree should be clean. **If pre-flight showed clean, skip this step.**

### 1. Update `void_service/src/data_storage.py`

Add the following function at the end of the file (after `list_sessions_with_meta`). Leave the existing functions exactly as they are.

```python
def compare_by_type() -> dict:
    """Walk sessions/ and aggregate descriptive stats grouped by session_type.

    Returns a dict with two keys:
      - "by_type": one entry per session type with session_count, total_bits,
        ones_count, zeros_count, and proportion_ones (null when total_bits == 0).
      - "sessions": per-session details sorted by start_time descending.

    Reads each session's meta.json for type/bit_count and each sequence.csv
    to count the actual ones. No interpretation, no significance labels."""
    sessions_dir = "/app/data/sessions"
    types = ["baseline", "meditative", "control"]
    by_type = {
        t: {"session_count": 0, "total_bits": 0, "ones_count": 0}
        for t in types
    }
    sessions_detail: list[dict] = []

    if not os.path.exists(sessions_dir):
        for t in types:
            by_type[t]["zeros_count"] = 0
            by_type[t]["proportion_ones"] = None
        return {"by_type": by_type, "sessions": sessions_detail}

    for session_id in os.listdir(sessions_dir):
        meta_path = os.path.join(sessions_dir, session_id, "meta.json")
        csv_path = os.path.join(sessions_dir, session_id, "sequence.csv")
        if not os.path.exists(meta_path) or not os.path.exists(csv_path):
            continue

        with open(meta_path) as f:
            meta = json.load(f)

        session_type = meta.get("session_type")
        if session_type not in by_type:
            continue

        with open(csv_path) as f:
            reader = csv.reader(f)
            next(reader, None)  # skip header
            ones = sum(1 for row in reader if len(row) >= 2 and row[1] == "1")

        bit_count = meta.get("bit_count", 0)
        by_type[session_type]["session_count"] += 1
        by_type[session_type]["total_bits"] += bit_count
        by_type[session_type]["ones_count"] += ones

        sessions_detail.append({
            "session_id": meta["session_id"],
            "session_type": session_type,
            "bit_count": bit_count,
            "ones_count": ones,
            "start_time": meta["start_time"],
        })

    for t in types:
        bucket = by_type[t]
        bucket["zeros_count"] = bucket["total_bits"] - bucket["ones_count"]
        bucket["proportion_ones"] = (
            bucket["ones_count"] / bucket["total_bits"]
            if bucket["total_bits"] > 0
            else None
        )

    sessions_detail.sort(key=lambda s: s["start_time"], reverse=True)
    return {"by_type": by_type, "sessions": sessions_detail}
```

Notes:

- The `next(reader, None)` form is defensive in case a CSV is empty (the call returns None instead of raising StopIteration).
- The `len(row) >= 2` check is defensive in case a row is malformed; it skips garbage rather than crashing.
- `meta.get("session_type")` followed by an `if session_type not in by_type` skip handles legacy or hand-edited meta files with unknown types gracefully (skip, don't aggregate).
- The two-pass shape (initialize empty buckets, walk and accumulate, then compute zeros and proportion) keeps the inner loop fast and the post-processing readable. Don't refactor to compute proportions inline in the loop — it doesn't read better.

No other changes to `data_storage.py`. Don't touch `_session_folder`, the four save functions, or `list_sessions_with_meta`.

### 2. Update `void_service/main.py`

Two changes:

**Change A: import `compare_by_type`.** Locate the existing import block:

```python
from src.data_storage import (
    list_sessions_with_meta,
    save_session_meta,
    save_session_notes,
    save_session_to_csv,
)
```

Replace with:

```python
from src.data_storage import (
    compare_by_type,
    list_sessions_with_meta,
    save_session_meta,
    save_session_notes,
    save_session_to_csv,
)
```

**Change B: add the comparison endpoint.** Locate the existing `list_sessions` endpoint:

```python
@void_api.get("/sessions")
def list_sessions():
    """Return the on-disk session inventory, newest first."""
    return {"sessions": list_sessions_with_meta()}
```

Add the new endpoint **immediately after it**, before the `app.include_router(void_api)` line:

```python
@void_api.get("/comparison")
def comparison():
    """Return descriptive stats grouped by session_type plus per-session details.
    Walks the sessions/ folder; no interpretation, no significance labels."""
    return compare_by_type()
```

No other changes to `main.py`. Don't touch any other endpoint, request model, or imports.

### 3. Restart V.O.I.D.

```bash
docker-compose restart void-service
docker-compose ps -a
curl -s http://localhost:8001/
```

`cri-void` should come back `Up` and the root endpoint should respond.

### 4. Verify with two new sessions and a comparison call

Create two fresh sessions to populate the comparison with multiple types.

**Session A — baseline:**

```bash
curl -s -X POST -H "Content-Type: application/json" \
    -d '{"session_id":"verify-0005-baseline","session_type":"baseline","intention":"steady breath","duration":60}' \
    http://localhost:8001/void/start

sleep 6
curl -s -X POST -H "Content-Type: application/json" \
    -d '{"session_id":"verify-0005-baseline","notes":"calm and uneventful"}' \
    http://localhost:8001/void/session/stop
```

**Session B — meditative:**

```bash
curl -s -X POST -H "Content-Type: application/json" \
    -d '{"session_id":"verify-0005-meditative","session_type":"meditative","intention":"settle","duration":60}' \
    http://localhost:8001/void/start

sleep 6
curl -s -X POST -H "Content-Type: application/json" \
    -d '{"session_id":"verify-0005-meditative","notes":"deeper than yesterday"}' \
    http://localhost:8001/void/session/stop
```

**Comparison call:**

```bash
curl -s http://localhost:8001/void/comparison | python3 -m json.tool
```

Expected response shape (counts and proportions will vary with the random bits, but the *structure* must match exactly):

- Top-level keys: `by_type` and `sessions`. Nothing else.
- `by_type` has exactly three keys: `baseline`, `meditative`, `control`.
- `by_type.baseline.session_count == 2` (verify-0004 + verify-0005-baseline).
- `by_type.meditative.session_count == 1` (verify-0005-meditative).
- `by_type.control.session_count == 0` and `by_type.control.proportion_ones == null` (or `None` in Python serialization — JSON `null`).
- For baseline and meditative, `proportion_ones` is a number in `[0.0, 1.0]`. Self-consistency: `ones_count + zeros_count == total_bits`.
- `sessions` is a list of exactly three entries, sorted by `start_time` descending. The two `verify-0005-*` sessions appear before `verify-0004`.
- Each `sessions` entry has exactly these five keys: `session_id`, `session_type`, `bit_count`, `ones_count`, `start_time`.

**Self-consistency spot check:** sum the `bit_count` values across all entries in `sessions` for `session_type=baseline`. That sum should equal `by_type.baseline.total_bits`. Same for meditative and control.

**Verify inventory still works** (unchanged endpoint):

```bash
curl -s http://localhost:8001/void/sessions | python3 -m json.tool
```

Should return `{"sessions": [<3 meta entries>]}`, also sorted by start_time descending. Each entry has the six meta fields (no `notes`, no derived counts).

If any expectation fails, **stop**. Do not commit. Surface the failure.

### 5. Update `handoff/current-state.md`

- Set *Last updated* to today's date and reference this thread.
- *What runs*: add `GET /void/comparison` to the endpoint list. Brief one-line description of what it returns.
- *What's planned — phase 1*: strike or mark done the `exec-0005` bullet.

Don't touch the rest of the file unless something is actually stale.

### 6. Write the thread file

At `threads/phase1/exec-0005-comparison-view.md`, using [../../../threads/_template.md](../../../threads/_template.md). The breadcrumb should name `exec-0006-local-html-ui` as the next pack.

Record in *Decisions*:
- The response shape and the three principles (all-types-present, proportion_ones-null-when-zero, sorted-newest-first).
- That no significance labels were added (doctrine §7.3).
- That ones_count is computed by walking `sequence.csv` rather than stored in `meta.json` (no schema change).

### 7. Stage and commit

**Stage by name.**

```bash
git add void_service/main.py
git add void_service/src/data_storage.py
git add handoff/current-state.md
git add threads/phase1/exec-0005-comparison-view.md
git status   # exactly four files staged; nothing else
```

If `void_service/data/sessions/verify-0005-*` shows as staged, **unstage** with `git restore --staged`. The `.gitignore` rule for `void_service/data/` should prevent this, but verify by eye.

Then commit:

```bash
git commit -m "$(cat <<'EOF'
phase 1, exec-0005: add comparison view across session types

Per docs/cri_architectural_design_doctrine.md §5.2, §7.3, §7.4 and
instructions/phase1/pruning-plan.md.

- New function compare_by_type() in data_storage walks sessions/,
  reads each meta.json for type and bit_count, reads each sequence.csv
  to count ones, returns aggregates grouped by session_type plus
  per-session details newest-first.
- New endpoint GET /void/comparison returns the comparison.
- Aggregates per type: session_count, total_bits, ones_count,
  zeros_count, proportion_ones (null when total_bits=0). No
  significance labels, no p-values, no interpretation — descriptive
  only per doctrine §7.3.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

Do **not** push `main` without explicit user confirmation.

## What not to do

- Do not add `ones_count` (or any other derived field) to `meta.json`'s schema. The meta shape is stable from exec-0004. The comparison reads `sequence.csv` directly.
- Do not add a `GET /void/sessions/{session_id}` endpoint. Defer.
- Do not add a `load_session_from_disk` primitive or re-hydrate `rng_sessions` from disk at container start. Defer.
- Do not add standard deviation, variance, p-values, chi-square, significance labels, or any inferential statistics. Descriptive only.
- Do not add visualization for the comparison (e.g., a side-by-side bar chart). The endpoint returns data; visualization comes with the UI work in exec-0006.
- Do not modify or remove `/session/stream`, `list_sessions`, or any other endpoint.
- Do not introduce a comparison module. Two functions in `data_storage.py` is fine.
- Do not use `git add -A` or `git add -u`. Stage by name.
- Do not push `main` to the remote.
- If verification fails, do not commit; surface the failure.

## Definition of done

All of these must be observably true:

- [ ] `void_service/src/data_storage.py` has the new `compare_by_type()` function at the end. The four existing save functions and `list_sessions_with_meta()` are byte-identical to before.
- [ ] `void_service/main.py` has `compare_by_type` in the multi-line import and a new `@void_api.get("/comparison")` endpoint immediately after the `list_sessions` endpoint. No other changes.
- [ ] `docker-compose restart void-service` succeeded; `cri-void` is `Up`; root endpoint responds.
- [ ] Verification created `verify-0005-baseline` and `verify-0005-meditative` sessions; both completed and persisted.
- [ ] `GET /void/comparison` returned the expected structure: three types in `by_type`; baseline session_count=2, meditative=1, control=0; control.proportion_ones=null; per-session sum of bit_count by type matches the by_type totals; sessions array has 3 entries sorted by start_time descending.
- [ ] `GET /void/sessions` still returns the inventory unchanged.
- [ ] `handoff/current-state.md` updated.
- [ ] `threads/phase1/exec-0005-comparison-view.md` exists with a real breadcrumb naming `exec-0006-local-html-ui` as the next pack. The three response-shape decisions and the §7.3 stance are recorded.
- [ ] One commit on `main` with the message from step 7, staging only the four files in scope.
- [ ] `main` not pushed without explicit user confirmation.

## What to write at the end

Per [../../execution-common.md](../../execution-common.md):

1. Thread file: `threads/phase1/exec-0005-comparison-view.md`
2. Updated: [../../../handoff/current-state.md](../../../handoff/current-state.md)
3. No `output/phase1/` artifacts expected from this pack
