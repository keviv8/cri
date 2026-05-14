---
pack: exec-0003-session-types-and-intention
phase: 1
created: 2026-05-14
produces:
  - threads/phase1/exec-0003-session-types-and-intention.md
  - updated void_service/main.py
  - updated void_service/src/shared_state.py
  - updated void_service/src/data_storage.py
  - updated void_service/src/visualization.py
  - updated .gitignore
  - updated handoff/current-state.md
related:
  - ../../../docs/cri_architectural_design_doctrine.md (§5.3, §5.4, §8.1, §13.2)
  - ../../execution-common.md
  - ../pruning-plan.md
  - ../../../threads/phase1/plan-0003-draft-exec-0003.md
  - ../../../threads/phase1/exec-0002-fix-void-persistence.md
---

# Execution: add session_type, intention, and notes to V.O.I.D.

## You are

A Claude Code session running in the CRI repository as an **Execution** session ("Do"). **Before doing anything, read [../../execution-common.md](../../execution-common.md).** The rules there apply throughout this pack.

## Scope

The doctrine asks for sessions that carry intentional structure (§5.4): "every session should ideally acknowledge what kind of session it is, what intention is held, what conditions apply, what happened observationally." V.O.I.D. currently records none of this. A run can be a baseline, a meditative, or a control session and the saved record is identical — which means comparison across types is impossible and the participant's intention is lost.

This pack adds three fields to the session model and persists them honestly:

1. **`session_type`** — `baseline` | `meditative` | `control`. Required at start. Validated as a `Literal`.
2. **`intention`** — optional free-form string captured at session start (e.g. "settle into stillness").
3. **`notes`** — optional free-form markdown captured at session stop (e.g. "felt steady; one moment of drift around 4 min").

The fields land in the in-memory session state and are persisted to a new JSON sidecar at `data/<session_id>.meta.json` alongside the existing `data/<session_id>.csv`. The plot title now includes `session_type` so a baseline plot is visually distinct from a meditative one.

Plus a small but real housekeeping change: `.gitignore` is extended to exclude `void_service/data/*.csv`, `*.json`, `*.png`. Session data is runtime/personal; per doctrine §8.1 (privacy) it should not enter version control. This also clears the perpetual `git status` noise from verification runs.

**Behavior changes worth noting up front** (record these in the exec thread file's *Decisions* section):

- `/void/start` now requires `session_type`. Calls missing it return `422 Unprocessable Entity`.
- `/void/session/stop` now accepts a JSON body, not a query parameter. The body shape is `{"session_id": "...", "notes": "..."}` (notes optional). The old query-string form returns `422`.

Both shifts are doctrinaire: §5.4 forces the session-type acknowledgement at start; §5.3 puts the reflection note where it belongs (on the session) rather than as orphan participant memory.

**Out of scope** for this pack (each has its own later pack):

- Switching `data/<id>.csv` + `data/<id>.meta.json` flat layout to per-session sidecar folders. **`exec-0004`** — and that's where the meta.json conceptually lives long-term, but the flat layout here is honest enough until then.
- Comparison view across session types. `exec-0005`.
- Local HTML UI. `exec-0006`.
- README rewrite. `exec-0007`.
- Cleaning up stale orphan files (`binary_chart.png`, `histogram.png`, `rng_data.csv`, `verify-0002.csv`, `verify-0002.png`) under `void_service/data/`. These will get swept up by `exec-0004` when storage restructures.

If you find yourself touching any of those concerns, stop and surface it.

## Context to read before acting

1. [../../execution-common.md](../../execution-common.md) — common rules for every Execution session
2. [../../../docs/cri_architectural_design_doctrine.md](../../../docs/cri_architectural_design_doctrine.md) — at least skim §5.3, §5.4, §8.1
3. [../pruning-plan.md](../pruning-plan.md) — the durable plan this pack executes one step of
4. [../../../handoff/current-state.md](../../../handoff/current-state.md) — what runs today (you'll update it)
5. The four V.O.I.D. files you'll be editing, as left by `exec-0002`:
   - [../../../void_service/main.py](../../../void_service/main.py)
   - [../../../void_service/src/shared_state.py](../../../void_service/src/shared_state.py)
   - [../../../void_service/src/data_storage.py](../../../void_service/src/data_storage.py)
   - [../../../void_service/src/visualization.py](../../../void_service/src/visualization.py)
6. [../../../.gitignore](../../../.gitignore)

## Pre-flight

Per [../../execution-common.md "Pre-flight: working-tree state"](../../execution-common.md):

- `git status` — should be clean under the new Dialogue close-out discipline. The two `verify-0002.*` files under `void_service/data/` are runtime artifacts left by exec-0002's verification; they may show as untracked. That's expected — leave them alone. Anything else uncommitted, surface it.
- `git branch --show-current` — should be `main`.
- `git log --oneline -5` — top commit should be `be6e52d phase 1, exec-0002: fix V.O.I.D. persistence and session visualization` (the precise hash on this machine may vary; the *message* is what matters).
- `docker-compose ps -a` — `cri-void` should be `Up`.
- `curl -s http://localhost:8001/` — should return the V.O.I.D. running message.

If anything surprises, report it before proceeding.

## What to do

### 0. Prep commit (defensive fallback — usually a no-op)

Under the Dialogue close-out discipline ([../../dialogue-common.md](../../dialogue-common.md)), the working tree at the start of every Do session should be clean. **If pre-flight showed a clean tree, skip this step.**

If pre-flight showed uncommitted Planning artifacts, stage them by name and commit with message `prep: scaffold per plan-NNNN-<slug>` plus the Co-Authored-By trailer. Do *not* stage `void_service/data/*` files — they're runtime, not Planning artifacts.

### 1. Update `void_service/src/shared_state.py`

Replace the file's contents with:

```python
# Shape: {session_id: {
#   "session_type": "baseline" | "meditative" | "control",
#   "intention": str | None,
#   "notes": str | None,
#   "start_time": datetime,
#   "bits": str,
#   "stopped": bool,
# }}
rng_sessions = {}
```

Three new fields on top of the exec-0002 shape. Still a bare dict — no TypedDict, no Pydantic — per doctrine §4.4.

### 2. Update `void_service/src/data_storage.py`

Replace the file's contents with:

```python
import csv
import datetime
import json
import os
from typing import Optional


def save_session_to_csv(session_id: str, start_time: datetime.datetime, bits: str) -> str:
    """Write the session's bits to data/<session_id>.csv with per-second timestamps
    reconstructed from start_time."""
    file_path = os.path.join("/app/data", f"{session_id}.csv")
    with open(file_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "value"])
        for i, bit in enumerate(bits):
            ts = start_time + datetime.timedelta(seconds=i)
            writer.writerow([ts.isoformat(), bit])
    return file_path


def save_session_meta(
    session_id: str,
    session_type: str,
    intention: Optional[str],
    notes: Optional[str],
    start_time: datetime.datetime,
    bits: str,
) -> str:
    """Write a JSON sidecar at data/<session_id>.meta.json with the session's metadata —
    type, intention, notes, start_time, ended_at (reconstructed), and bit_count."""
    file_path = os.path.join("/app/data", f"{session_id}.meta.json")
    meta = {
        "session_id": session_id,
        "session_type": session_type,
        "intention": intention,
        "notes": notes,
        "start_time": start_time.isoformat(),
        "ended_at": (start_time + datetime.timedelta(seconds=len(bits))).isoformat(),
        "bit_count": len(bits),
    }
    with open(file_path, "w") as f:
        json.dump(meta, f, indent=2)
    return file_path
```

`save_session_to_csv` is unchanged from exec-0002. `save_session_meta` is the new function. `ended_at` is reconstructed as `start_time + bit_count seconds` because bits are produced at 1Hz; this is honest about *when the session actually ended* (whether by cooperative stop or natural duration completion).

### 3. Update `void_service/src/visualization.py`

Replace the file's contents with:

```python
import os

import matplotlib.pyplot as plt


def plot_binary_distribution(bits: list[int], session_id: str, session_type: str) -> str:
    """Plot the session's bit distribution as a 0-vs-1 bar chart, saved as data/<session_id>.png.
    The session_type appears in the title so plots from different types are visually distinguishable."""
    ones = sum(bits)
    zeros = len(bits) - ones

    plt.figure(figsize=(6, 4))
    plt.bar(["0", "1"], [zeros, ones])
    plt.xlabel("Bit")
    plt.ylabel("Count")
    plt.title(f"Session {session_id} — {session_type} — bit distribution (n={len(bits)})")

    file_path = os.path.join("/app/data", f"{session_id}.png")
    plt.savefig(file_path)
    plt.close()
    return file_path
```

One new parameter (`session_type`); title now reads `Session <id> — <type> — bit distribution (n=<count>)`.

### 4. Update `void_service/main.py`

Replace the file's contents with:

```python
import datetime
import random
import threading
import time
from typing import Literal, Optional

from fastapi import APIRouter, FastAPI, HTTPException
from pydantic import BaseModel

from src.data_storage import save_session_meta, save_session_to_csv
from src.shared_state import rng_sessions
from src.visualization import plot_binary_distribution

app = FastAPI(title="V.O.I.D. Service")
void_api = APIRouter(prefix="/void", tags=["V.O.I.D."])


SessionType = Literal["baseline", "meditative", "control"]


class SessionStartRequest(BaseModel):
    session_id: str
    session_type: SessionType
    intention: Optional[str] = None
    duration: Optional[int] = 60


class SessionStopRequest(BaseModel):
    session_id: str
    notes: Optional[str] = None


def generate_rng_live(session_id: str, duration: int) -> None:
    session = rng_sessions[session_id]
    for _ in range(duration):
        if session["stopped"]:
            break
        session["bits"] += random.choice(["0", "1"])
        time.sleep(1)


@void_api.post("/start")
def start_session(req: SessionStartRequest):
    if req.session_id in rng_sessions:
        raise HTTPException(status_code=409, detail=f"Session {req.session_id} already exists.")
    rng_sessions[req.session_id] = {
        "session_type": req.session_type,
        "intention": req.intention,
        "notes": None,
        "start_time": datetime.datetime.now(),
        "bits": "",
        "stopped": False,
    }
    threading.Thread(
        target=generate_rng_live,
        args=(req.session_id, req.duration or 60),
        daemon=True,
    ).start()
    return {"message": f"Session {req.session_id} started."}


@void_api.get("/session/{session_id}/data")
def get_live_rng_data(session_id: str):
    session = rng_sessions.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found.")
    return {"sequence": session["bits"]}


@void_api.get("/session/stream")
def stream_session(session_id: str):
    session = rng_sessions.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found.")
    return {"bits": session["bits"]}


@void_api.post("/session/stop")
def stop_session(req: SessionStopRequest):
    session = rng_sessions.get(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session {req.session_id} not found.")
    session["stopped"] = True
    if req.notes is not None:
        session["notes"] = req.notes
    csv_path = save_session_to_csv(req.session_id, session["start_time"], session["bits"])
    meta_path = save_session_meta(
        req.session_id,
        session["session_type"],
        session["intention"],
        session["notes"],
        session["start_time"],
        session["bits"],
    )
    return {
        "message": f"Session {req.session_id} stopped.",
        "saved_to": [csv_path, meta_path],
    }


@void_api.get("/session/{session_id}/visualization")
def visualize_session(session_id: str):
    session = rng_sessions.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found.")
    bits_as_ints = [int(b) for b in session["bits"]]
    path = plot_binary_distribution(bits_as_ints, session_id, session["session_type"])
    return {"message": f"Visualization for {session_id} generated.", "saved_to": path}


app.include_router(void_api)


@app.get("/", tags=["V.O.I.D."])
def read_root():
    return {"message": "V.O.I.D. Service is Running!"}
```

Notes:

- `SessionType` is a module-level alias for the Literal — keeps both request models tidy.
- `SessionStopRequest` is the new body shape for `/session/stop`. The endpoint signature changes from `(session_id: str)` (query param) to `(req: SessionStopRequest)` (body). This is a breaking API change; intentional.
- `stop_session` writes both the CSV and the meta JSON. The response `saved_to` becomes a list of two paths.
- `visualize_session` now passes `session["session_type"]` through to the plot.

### 5. Update `.gitignore`

Append the following block at the end of [../../../.gitignore](../../../.gitignore) (keep existing content above):

```gitignore

# V.O.I.D. session data — runtime/personal, not for version control (doctrine §8.1)
void_service/data/*.csv
void_service/data/*.json
void_service/data/*.png
```

After this lands, the stale orphans (`binary_chart.png`, `histogram.png`, `rng_data.csv`) and exec-0002's verification artifacts (`verify-0002.csv`, `verify-0002.png`) will stop showing in `git status`. They remain physically on disk; cleanup is `exec-0004`'s job.

### 6. Restart V.O.I.D.

```bash
docker-compose restart void-service
docker-compose ps -a
curl -s http://localhost:8001/
```

`cri-void` should come back `Up` and the root endpoint should respond.

### 7. Verify with a real session — and exercise the cooperative stop

This time the verification *forces* the cooperative-stop path that exec-0002's verification couldn't exercise (its 10-iteration thread finished naturally before stop arrived). Set `duration=60`, stop after ~6 seconds, and check that `bit_count` in the meta JSON is ~6, not 60.

Session id: `verify-0003`. Pick `session_type=meditative` for the test.

```bash
# Start a meditative session with intention; duration=60
curl -s -X POST -H "Content-Type: application/json" \
    -d '{"session_id":"verify-0003","session_type":"meditative","intention":"settle into stillness","duration":60}' \
    http://localhost:8001/void/start

# Watch bits accumulate
sleep 4
curl -s http://localhost:8001/void/session/verify-0003/data

# Stop early — well before duration=60 elapses
sleep 2
curl -s -X POST -H "Content-Type: application/json" \
    -d '{"session_id":"verify-0003","notes":"felt steady; brief drift around the 3-second mark"}' \
    http://localhost:8001/void/session/stop

# Inspect the saved files
docker exec cri-void cat /app/data/verify-0003.csv
docker exec cri-void cat /app/data/verify-0003.meta.json

# Generate the visualization
curl -s http://localhost:8001/void/session/verify-0003/visualization

# Confirm the PNG exists
docker exec cri-void ls -la /app/data/verify-0003.png
```

Expected outcomes:

- `/start` returns `{"message":"Session verify-0003 started."}`.
- `/data` returns a `sequence` of ~4 bits.
- `/stop` returns `{"message":"Session verify-0003 stopped.","saved_to":["/app/data/verify-0003.csv","/app/data/verify-0003.meta.json"]}`.
- `verify-0003.csv` has the header + roughly 6 rows (not 60) — this is the cooperative-stop verification.
- `verify-0003.meta.json` parses as JSON with these fields:
  - `session_id: "verify-0003"`
  - `session_type: "meditative"`
  - `intention: "settle into stillness"`
  - `notes: "felt steady; brief drift around the 3-second mark"`
  - `start_time`: an ISO timestamp
  - `ended_at`: an ISO timestamp roughly 6 seconds after `start_time`
  - `bit_count`: a small integer (~6), **not 60**
- `/visualization` returns success.
- Opening `verify-0003.png` shows title `Session verify-0003 — meditative — bit distribution (n=<count>)` where `<count>` matches `bit_count`.

**Also run a quick negative test** — invalid session_type should be rejected:

```bash
curl -s -X POST -H "Content-Type: application/json" \
    -d '{"session_id":"verify-0003-bad","session_type":"chaos","duration":5}' \
    http://localhost:8001/void/start
```

Expected: a `422` response from FastAPI's Pydantic validation with a clear error indicating `session_type` is not one of `"baseline" | "meditative" | "control"`. The session must *not* appear in subsequent state.

If any of these expectations fail, **stop**. Do not commit. Surface the failure.

### 8. Update `handoff/current-state.md`

- Set *Last updated* to today's date and reference this thread (`exec-0003-session-types-and-intention`).
- Update *What's broken or dishonest*: remove or strike the two bullets about session_type and intention/notes (they're now addressed).
- Update *What's planned — phase 1*: strike or mark done the `exec-0003` bullet.
- Update *What runs*: V.O.I.D.'s endpoint list and request shapes have changed slightly — `/void/start` now requires `session_type`; `/void/session/stop` now takes a JSON body. Adjust the inventory accordingly.

Keep the rest of the file as-is unless something else is actually wrong.

### 9. Write the thread file

At `threads/phase1/exec-0003-session-types-and-intention.md`, using [../../../threads/_template.md](../../../threads/_template.md). The breadcrumb should name `exec-0004-sidecar-storage` as the next pack.

Record explicitly in *Decisions*:

- That `/void/start` now returns 422 if `session_type` is missing or invalid — this is a behavior change.
- That `/void/session/stop` now takes a JSON body rather than a query parameter — this is a behavior change.
- The cooperative-stop result from verification (saved bit_count vs. configured duration), which addresses the open question carried from exec-0002.

### 10. Stage and commit

**Stage by name.** Per [../../execution-common.md](../../execution-common.md) Safety.

```bash
git add void_service/main.py
git add void_service/src/shared_state.py
git add void_service/src/data_storage.py
git add void_service/src/visualization.py
git add .gitignore
git add handoff/current-state.md
git add threads/phase1/exec-0003-session-types-and-intention.md
git status   # exactly seven files staged; no void_service/data/* files
```

If `void_service/data/verify-0003.*` or any other runtime files show as staged, **unstage them** with `git restore --staged <path>`. The `.gitignore` change should prevent this once committed, but at the moment you run `git status` here, the new ignore rules may or may not be loaded yet — the safe move is to verify the staged list by eye.

Then commit:

```bash
git commit -m "$(cat <<'EOF'
phase 1, exec-0003: add session_type, intention, and notes to V.O.I.D.

Per docs/cri_architectural_design_doctrine.md §5.3, §5.4, §8.1 and
instructions/phase1/pruning-plan.md.

- /void/start now requires session_type (baseline | meditative | control)
  and accepts an optional intention string. Missing or invalid
  session_type returns 422.
- /void/session/stop now takes a JSON body with session_id and optional
  notes (the prior query-parameter form is gone). Saves both the CSV
  and a new <id>.meta.json sidecar with session_type, intention, notes,
  start_time, ended_at, and bit_count.
- Plot title now includes session_type so plots from different types
  are visually distinguishable.
- .gitignore extended to exclude void_service/data/*.csv / *.json /
  *.png — session data is runtime/personal per doctrine §8.1.

Verification exercised the cooperative stop flag for the first time
(stop arrived before natural duration completion).

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

Do **not** push `main` without explicit user confirmation.

## What not to do

- Do not switch to per-session sidecar folders. That's `exec-0004`. This pack keeps the flat `data/<id>.csv` + `data/<id>.meta.json` layout.
- Do not add a comparison endpoint or any cross-session aggregation. That's `exec-0005`.
- Do not remove or modify the `/session/stream` endpoint — cleaning up redundant endpoints is API design, separate work.
- Do not delete the stale `binary_chart.png` / `histogram.png` / `rng_data.csv` / `verify-0002.*` files. They will get swept up in `exec-0004`'s restructure.
- Do not add max-length validation, regex constraints, or sanitization on `intention` / `notes`. They're free-form strings; per doctrine §4.4 don't add validation the project doesn't need.
- Do not add typing helpers (TypedDict, dataclasses, pydantic for session state). The bare-dict-with-comment shape is intentional.
- Do not commit `void_service/data/verify-0003.*` or any other runtime files. Stage by name.
- Do not use `git add -A` or `git add -u`.
- Do not push `main` to the remote.
- If verification fails for any reason, do not commit; surface the failure.

## Definition of done

All of these must be observably true:

- [ ] `void_service/src/shared_state.py` matches the target in step 1.
- [ ] `void_service/src/data_storage.py` matches the target in step 2. `save_session_to_csv` is unchanged from exec-0002; `save_session_meta` is added.
- [ ] `void_service/src/visualization.py` matches the target in step 3. `plot_binary_distribution` takes `session_type` and includes it in the title.
- [ ] `void_service/main.py` matches the target in step 4. `SessionStartRequest` has `session_type` (required) and `intention` (optional); `SessionStopRequest` exists with `session_id` and optional `notes`; `stop_session` writes both CSV and meta JSON; `visualize_session` passes `session_type` through.
- [ ] `.gitignore` includes the three new `void_service/data/*` lines.
- [ ] `docker-compose restart void-service` succeeded; `cri-void` is `Up`; root endpoint responds.
- [ ] Verification session `verify-0003`: started with session_type=meditative and intention text, stopped early with notes text. The CSV has ~6 rows. The meta.json has all six fields populated correctly. `bit_count` is much smaller than the configured `duration=60`, demonstrating cooperative stop. The PNG title includes "meditative".
- [ ] Negative test: invalid `session_type=chaos` returned `422` and did not create a session.
- [ ] `handoff/current-state.md` updated per step 8.
- [ ] `threads/phase1/exec-0003-session-types-and-intention.md` exists, with a real breadcrumb naming `exec-0004-sidecar-storage` as the next pack. The two behavior changes and the cooperative-stop verification are explicitly noted in *Decisions*.
- [ ] One commit on `main` with the message from step 10, staging only the seven files in scope. No `void_service/data/*` files committed.
- [ ] `main` not pushed without explicit user confirmation.

## What to write at the end

Per [../../execution-common.md](../../execution-common.md):

1. Thread file: `threads/phase1/exec-0003-session-types-and-intention.md`
2. Updated: [../../../handoff/current-state.md](../../../handoff/current-state.md)
3. No `output/phase1/` artifacts expected from this pack
