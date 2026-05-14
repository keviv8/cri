---
pack: exec-0002-fix-void-persistence
phase: 1
created: 2026-05-14
produces:
  - threads/phase1/exec-0002-fix-void-persistence.md
  - updated void_service/main.py
  - updated void_service/src/shared_state.py
  - updated void_service/src/data_storage.py
  - updated void_service/src/visualization.py
  - deleted void_service/src/rng_module.py
  - updated handoff/current-state.md
related:
  - ../../../docs/cri_architectural_design_doctrine.md (§4.5, §5.2, §5.3, §13.2)
  - ../../execution-common.md
  - ../pruning-plan.md
  - ../../../threads/phase1/plan-0001-pruning-and-scaffold.md
  - ../../../threads/phase1/exec-0001-archive-and-prune-compose.md
  - ../../../threads/phase1/plan-0002-draft-exec-0002.md
---

# Execution: fix V.O.I.D. persistence and session visualization

## You are

A Claude Code session running in the CRI repository as an **Execution** session ("Do"). **Before doing anything, read [../../execution-common.md](../../execution-common.md).** The rules there apply throughout this pack.

## Scope

The doctrine asks for an honest instrument. V.O.I.D. is currently dishonest in two specific ways: when a session is stopped, the saved CSV contains *freshly generated random bits* rather than the bits the session actually produced; and the visualization endpoint plots *another batch of throwaway bits* with labels that pre-assert a metaphysical claim ("Intended"). This pack fixes both.

Five concrete changes, all in `void_service/`:

1. `stop_session` saves the *actual* session bits (the ones accumulated in `rng_sessions` while the session ran), not a freshly generated batch.
2. The saved CSV's `timestamp` column carries *honest* per-second timestamps reconstructed from the session's start time, not `datetime.now()` repeated for every row.
3. The visualization endpoint is reshaped from `/void/visualizations` (no parameters) to `/void/session/{session_id}/visualization` and plots the *actual* session's bits, named `<session_id>.png`.
4. The plot labels and title are replaced with neutral language ("0", "1", "bit distribution"). The previous "0s (Random)" / "1s (Intended)" / "Intentional Influence on RNG" violates doctrine §13.2 by pre-asserting interpretation.
5. `stop_session` actually stops the bit-generation thread (a cooperative `stopped` flag on the session state), rather than leaving it running until `duration` elapses naturally.

Plus cleanup: the obsolete helpers (`rng_module.generate_rng_data`, `data_storage.save_to_csv`) and the now-empty `src/rng_module.py` file are deleted.

**Out of scope** for this pack (each has its own later pack):

- Session types — baseline / meditative / control. `exec-0003`.
- Intention text before / notes after. `exec-0003`.
- Switching persistence to per-session sidecar folders. `exec-0004`.
- Comparison view across sessions. `exec-0005`.
- Local HTML UI served by V.O.I.D. `exec-0006`.
- README rewrite. `exec-0007`.

If you find yourself touching any of those concerns, stop and surface it — they're separate threads.

## Context to read before acting

1. [../../execution-common.md](../../execution-common.md) — common rules for every Execution session
2. [../../../docs/cri_architectural_design_doctrine.md](../../../docs/cri_architectural_design_doctrine.md) — at least skim §4.5, §5.2, §5.3, §13.2
3. [../pruning-plan.md](../pruning-plan.md) — the durable plan this pack executes one step of
4. [../../../handoff/current-state.md](../../../handoff/current-state.md) — what runs today (you'll update it)
5. The four current V.O.I.D. files you'll be editing:
   - [../../../void_service/main.py](../../../void_service/main.py)
   - [../../../void_service/src/shared_state.py](../../../void_service/src/shared_state.py)
   - [../../../void_service/src/data_storage.py](../../../void_service/src/data_storage.py)
   - [../../../void_service/src/visualization.py](../../../void_service/src/visualization.py)
6. [../../../void_service/src/rng_module.py](../../../void_service/src/rng_module.py) — you'll be deleting this

## Pre-flight

Per [../../execution-common.md "Pre-flight: working-tree state"](../../execution-common.md):

- `git status` — should be clean after exec-0001 landed. If not, surface what's there before proceeding.
- `git branch --show-current` — should be `main`.
- `git log --oneline -3` — top commit should be `9f47da7 phase 1, exec-0001: archive platform layer and prune compose to V.O.I.D.-only` (or whatever exec-0001 actually landed as).
- `docker-compose ps -a` — `cri-void` should be `Up`. (Use `-a` so stopped containers don't hide.)
- `curl -s http://localhost:8001/` — should return the V.O.I.D. running message. Confirms the runtime exec-0001 left is still healthy.
- `ls void_service/data/` — note what's there. Existing files are stale; the new session you'll create for verification will get a fresh, distinct `<session_id>.csv` / `<session_id>.png`.

If anything surprises, report it to the user before proceeding.

## What to do

### 0. Prep commit (defensive fallback — usually a no-op)

Under the Dialogue close-out discipline ([../../dialogue-common.md](../../dialogue-common.md)), the working tree at the start of every Do session should be clean — Planning threads commit their own artifacts at close. **If pre-flight showed a clean tree, skip this step.**

If pre-flight showed uncommitted Planning artifacts (perhaps a Dialogue was interrupted before close-out), stage and commit them by name before proceeding. Stage exactly what `git status` showed; do not use `git add -u` or `git add -A`. Commit message: `prep: scaffold per plan-NNNN-<slug>` with the Co-Authored-By trailer. Note this in the thread file's *Decisions* section at the end.

Do **not** stage `void_service/data/*` files — those are runtime data, not Planning artifacts.

### 1. Update `void_service/src/shared_state.py`

The session state shape needs to carry `start_time`, the bit string, and a cooperative `stopped` flag. Replace the file's contents with:

```python
# Shape: {session_id: {"start_time": datetime, "bits": str, "stopped": bool}}
rng_sessions = {}
```

Bare dict, one line of contract documentation. No TypedDict, no Pydantic — per doctrine §4.4, don't introduce a type abstraction the project doesn't need.

### 2. Update `void_service/src/data_storage.py`

Replace the file's contents with:

```python
import csv
import datetime
import os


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
```

The old `save_to_csv(data, filename)` is gone — it was used only by the throwaway paths.

### 3. Update `void_service/src/visualization.py`

Replace the file's contents with:

```python
import os

import matplotlib.pyplot as plt


def plot_binary_distribution(bits: list[int], session_id: str) -> str:
    """Plot the session's bit distribution as a 0-vs-1 bar chart, saved as data/<session_id>.png."""
    ones = sum(bits)
    zeros = len(bits) - ones

    plt.figure(figsize=(6, 4))
    plt.bar(["0", "1"], [zeros, ones])
    plt.xlabel("Bit")
    plt.ylabel("Count")
    plt.title(f"Session {session_id} — bit distribution (n={len(bits)})")

    file_path = os.path.join("/app/data", f"{session_id}.png")
    plt.savefig(file_path)
    plt.close()
    return file_path
```

Key changes from before: the function now takes `session_id` instead of a free-form filename, derives the path from it, and the labels are neutral. No "Random" / "Intended" / "Intentional Influence."

### 4. Replace `void_service/main.py`

Replace the entire file's contents with:

```python
import datetime
import random
import threading
import time
from typing import Optional

from fastapi import APIRouter, FastAPI, HTTPException
from pydantic import BaseModel

from src.data_storage import save_session_to_csv
from src.shared_state import rng_sessions
from src.visualization import plot_binary_distribution

app = FastAPI(title="V.O.I.D. Service")
void_api = APIRouter(prefix="/void", tags=["V.O.I.D."])


class SessionStartRequest(BaseModel):
    session_id: str
    duration: Optional[int] = 60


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
def stop_session(session_id: str):
    session = rng_sessions.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found.")
    session["stopped"] = True
    path = save_session_to_csv(session_id, session["start_time"], session["bits"])
    return {"message": f"Session {session_id} stopped.", "saved_to": path}


@void_api.get("/session/{session_id}/visualization")
def visualize_session(session_id: str):
    session = rng_sessions.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found.")
    bits_as_ints = [int(b) for b in session["bits"]]
    path = plot_binary_distribution(bits_as_ints, session_id)
    return {"message": f"Visualization for {session_id} generated.", "saved_to": path}


app.include_router(void_api)


@app.get("/", tags=["V.O.I.D."])
def read_root():
    return {"message": "V.O.I.D. Service is Running!"}
```

Things worth noting about the design:

- The thread is daemonized so container shutdown doesn't block until `duration` elapses.
- After `stop_session`, the session entry stays in `rng_sessions` so the visualize endpoint can read it later in the same container lifetime. (This is in-memory only; a container restart loses it. Reading already-stopped sessions from disk is a concern for `exec-0004` when sidecar storage lands.)
- There's a tiny race window between `stopped = True` and the read of `session["bits"]` — at most one extra bit may be appended by the running thread. Acceptable for a single-user local instrument; would matter if this ever ran multi-user.
- `/session/stream` is retained intentionally even though it duplicates `/session/{session_id}/data`. Removing it is API design, not the persistence fix this pack covers.

### 5. Delete `void_service/src/rng_module.py`

```bash
git rm void_service/src/rng_module.py
```

After step 4, nothing imports `generate_rng_data` any more. The file is dead.

### 6. Restart the V.O.I.D. container

The bind mount means the file edits are already visible inside the container at `/app`, but `uvicorn` doesn't auto-reload, so the running process still has the old modules cached. Restart:

```bash
docker-compose restart void-service
```

Wait for the container to come back up, then re-curl the root:

```bash
docker-compose ps -a
curl -s http://localhost:8001/
```

`cri-void` should be `Up`. The curl should return the V.O.I.D. running message.

### 7. Verify with a real session

Pick a verification session id, e.g. `verify-0002`. Run:

```bash
# Start
curl -s -X POST -H "Content-Type: application/json" \
    -d '{"session_id":"verify-0002","duration":10}' \
    http://localhost:8001/void/start

# Wait a few seconds, watch bits accumulate
sleep 4
curl -s http://localhost:8001/void/session/verify-0002/data

# Stop after a few more seconds
sleep 2
curl -s -X POST "http://localhost:8001/void/session/stop?session_id=verify-0002"

# Inspect the saved CSV
docker exec cri-void cat /app/data/verify-0002.csv

# Generate the visualization
curl -s http://localhost:8001/void/session/verify-0002/visualization

# Confirm the PNG exists
docker exec cri-void ls -la /app/data/verify-0002.png
```

Expected:

- `/start` returns `{"message":"Session verify-0002 started."}`.
- `/data` returns a `sequence` with several `0`s and `1`s (length grows roughly linearly with wall time).
- `/stop` returns `{"message":"Session verify-0002 stopped.","saved_to":"/app/data/verify-0002.csv"}` and the bit sequence shown in the data endpoint should be a prefix of (or equal to) the final stored sequence — at most one extra bit due to the race window noted above.
- `verify-0002.csv` content (header + rows):
  - First row: `timestamp,value`
  - Subsequent rows: ISO timestamps that are exactly **1 second apart**, starting from the session start time. The `value` column is `0` or `1` for each row.
  - The number of data rows matches the length of the `sequence` you saw at stop time.
- `/visualization` returns `{"message":"Visualization for verify-0002 generated.","saved_to":"/app/data/verify-0002.png"}`.
- `verify-0002.png` exists on disk.

Open the PNG (e.g. `open void_service/data/verify-0002.png` on macOS) and confirm the labels are `0` / `1` on the x-axis, the title reads `Session verify-0002 — bit distribution (n=<count>)`, and **the word "Intended" appears nowhere**. If the labels still say "Intended" or the title says "Intentional Influence on RNG," the file edit in step 3 didn't land.

### 8. Update `handoff/current-state.md`

- Set *Last updated* to today's date and reference this thread (`exec-0002-fix-void-persistence`).
- Update *What's broken or dishonest*: remove or strike the two persistence/visualization bullets, since they're fixed. The session-type and intention/notes bullets stay (they're exec-0003).
- Update *What's planned — phase 1*: strike or mark done the persistence-bug fix bullet (`exec-0002`).
- *What runs*: V.O.I.D.'s endpoint list shifts slightly — `/void/visualizations` is gone, `/void/session/{session_id}/visualization` is new. Update the endpoint inventory.

Keep the rest of the file alone unless it's actually wrong.

### 9. Write the thread file

At `threads/phase1/exec-0002-fix-void-persistence.md`, using [../../../threads/_template.md](../../../threads/_template.md). The breadcrumb should name `exec-0003-session-types-and-intention` as the next pack.

### 10. Stage and commit

**Stage by name, not with `-A` or `-u`.** Per [../../execution-common.md](../../execution-common.md) Safety. This was the staging discipline `exec-0001` quietly violated; this pack honors it.

```bash
git add void_service/main.py
git add void_service/src/shared_state.py
git add void_service/src/data_storage.py
git add void_service/src/visualization.py
git rm void_service/src/rng_module.py   # was already removed in step 5; this is a no-op if so
git add handoff/current-state.md
git add threads/phase1/exec-0002-fix-void-persistence.md
git status   # sanity check; verify the staged set matches the expected scope
```

`git status` should show **only** the seven files above (four modifications, one deletion, two additions). If `void_service/data/*` files show as modified-and-staged, **unstage them** with `git restore --staged void_service/data/` — those are runtime artifacts from your verification run and don't belong in this commit.

Then commit:

```bash
git commit -m "$(cat <<'EOF'
phase 1, exec-0002: fix V.O.I.D. persistence and session visualization

Per docs/cri_architectural_design_doctrine.md §4.5, §5.2, §5.3, §13.2
and instructions/phase1/pruning-plan.md.

- stop_session now saves the actual session bits, not a freshly
  generated batch.
- CSV timestamps are reconstructed per-second from the session start
  time, replacing the prior all-same datetime.now() rows.
- Visualization moved from /void/visualizations to
  /void/session/{session_id}/visualization and plots the real session.
- Plot labels are neutral; the prior "Intended" / "Intentional
  Influence on RNG" pre-asserted an interpretation the doctrine defers.
- stop_session actually stops the bit-generation thread via a
  cooperative flag on session state.
- Dead helpers (generate_rng_data, save_to_csv, src/rng_module.py)
  removed.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

Do **not** push `main` without explicit user confirmation.

## What not to do

- Do not introduce session_type, intention, or notes fields. Those are `exec-0003`.
- Do not introduce sidecar folders, JSON metadata files, or any storage restructuring. Those are `exec-0004`.
- Do not change `/session/stream` or any other endpoint not listed in the scope. Cleaning up redundant endpoints is API-design work, separate from persistence.
- Do not add a database, SQLite, ORM, or vector store. `exec-0004` already settled storage; the answer is sidecars-only with a trip-wire.
- Do not add typing helpers (TypedDict, dataclasses, pydantic for session state). The bare-dict-with-comment shape is intentional per doctrine §4.4.
- Do not add validation, exception handlers, or input sanitization beyond what this pack specifies.
- Do not commit `void_service/data/<verification-session>.csv` or `.png` — those are runtime artifacts.
- Do not use `git add -A` or `git add -u`. Stage by name.
- Do not push `main` to the remote.
- If verification fails for any reason, **do not** commit; surface the failure to the user.

## Definition of done

All of these must be observably true:

- [ ] `void_service/src/shared_state.py` matches the target in step 1.
- [ ] `void_service/src/data_storage.py` matches the target in step 2. No `save_to_csv` function remains.
- [ ] `void_service/src/visualization.py` matches the target in step 3. No "Intended" / "Intentional Influence" strings remain in the file.
- [ ] `void_service/main.py` matches the target in step 4. No imports of `generate_rng_data` or `save_to_csv` remain; no `print(...)` debug statements remain.
- [ ] `void_service/src/rng_module.py` no longer exists.
- [ ] `docker-compose restart void-service` succeeded; `cri-void` is `Up`; root endpoint responds.
- [ ] A verification session (e.g. `verify-0002`) was started, observed, stopped, and visualized. The CSV at `void_service/data/verify-0002.csv` has the expected header, per-second timestamps starting from session start, and bit values matching the live stream. The PNG at `void_service/data/verify-0002.png` exists with neutral labels.
- [ ] `handoff/current-state.md` has been updated per step 8.
- [ ] `threads/phase1/exec-0002-fix-void-persistence.md` exists, with a real breadcrumb naming `exec-0003-session-types-and-intention` as the next pack.
- [ ] One commit on `main` with the message from step 10, staging only the seven files in scope. No `void_service/data/*` files committed.
- [ ] `main` not pushed without explicit user confirmation.

## What to write at the end

Per [../../execution-common.md](../../execution-common.md):

1. Thread file: `threads/phase1/exec-0002-fix-void-persistence.md`
2. Updated: [../../../handoff/current-state.md](../../../handoff/current-state.md)
3. No `output/phase1/` artifacts are expected from this pack — the diff and the verification commands speak for themselves
