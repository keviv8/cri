---
pack: exec-0004-sidecar-storage
phase: 1
created: 2026-05-14
produces:
  - threads/phase1/exec-0004-sidecar-storage.md
  - updated void_service/main.py
  - updated void_service/src/data_storage.py
  - updated void_service/src/visualization.py
  - updated .gitignore
  - updated handoff/current-state.md
related:
  - ../../../docs/cri_architectural_design_doctrine.md (§4.4, §6.1, §8.1, §12)
  - ../../execution-common.md
  - ../pruning-plan.md
  - ../storage-decision.md
  - ../../../threads/phase1/plan-0004-draft-exec-0004.md
  - ../../../threads/phase1/exec-0003-session-types-and-intention.md
---

# Execution: restructure storage to per-session sidecar folders

## You are

A Claude Code session running in the CRI repository as an **Execution** session ("Do"). **Before doing anything, read [../../execution-common.md](../../execution-common.md).** The rules there apply throughout this pack.

## Scope

The doctrine ([../storage-decision.md](../storage-decision.md)) settled storage as per-session sidecar folders: `void_service/data/sessions/<session_id>/` containing `sequence.csv`, `meta.json`, optional `notes.md`. Today's flat layout (`data/<id>.csv` + `data/<id>.meta.json` + `data/<id>.png`) is honest enough but not the canonical shape. This pack moves V.O.I.D. to the canonical shape and sweeps up the legacy flat-layout files.

Four file changes plus a filesystem sweep plus one new endpoint:

1. **`data_storage.py`** — three save functions write to `sessions/<id>/{sequence.csv, meta.json, notes.md}`. The `notes` field leaves `meta.json` and moves to its own `notes.md` (markdown, not JSON). A `_session_folder` helper handles `os.makedirs(..., exist_ok=True)` for the three save sites. New function `list_sessions_with_meta()` walks the folder and returns each session's meta as a dict, newest first.
2. **`visualization.py`** — writes to `sessions/<id>/visualization.png` (function shape otherwise unchanged).
3. **`main.py`** — `stop_session` now writes `notes.md` when notes are present (appended to the `saved_to` response list). New endpoint `GET /void/sessions` returns the on-disk session inventory with metadata.
4. **`.gitignore`** — the three current `void_service/data/*.csv` / `*.json` / `*.png` lines collapse to one `void_service/data/` rule covering both the legacy flat layout and the new sessions/ subfolder.
5. **Sweep** — `rm -f` of the eight named flat-layout orphans currently sitting in `void_service/data/`. These were all created by verification runs from `exec-0002` and `exec-0003`, or are pre-rename relics. None of them carry session data the participant cares about.

**Behavior changes worth recording explicitly** (note these in the exec thread's *Decisions*):

- `meta.json` no longer contains a `notes` field. Anyone (human or code) reading the file should look for a sibling `notes.md` if they want the reflection text.
- The `saved_to` response from `/void/session/stop` now contains 2 or 3 paths (it contained 2 before). Three entries if and only if `notes` was provided and non-empty.
- A new endpoint `GET /void/sessions` exists. Returns `{"sessions": [meta_dict, ...]}` sorted by `start_time` descending. Skips any folder under `sessions/` that doesn't have a `meta.json` (e.g., a session where `/visualization` was called before `/stop` and the folder exists with only `visualization.png`).

**Out of scope** for this pack (each has its own later concern):

- A `GET /void/sessions/{session_id}` endpoint returning a single session's full state from disk. `exec-0005` or later, alongside comparison.
- Re-loading already-stopped sessions back into `rng_sessions` so visualize works after container restart. `exec-0005` or later.
- Removing the redundant `/session/stream` endpoint. Still deferred to an API-cleanup pack.
- Migrating existing flat-layout meta.json files to the new shape (the sweep deletes them; there's nothing to migrate).

If you find yourself touching any of those concerns, stop and surface it.

## Context to read before acting

1. [../../execution-common.md](../../execution-common.md) — common rules for every Execution session
2. [../storage-decision.md](../storage-decision.md) — the durable storage decision this pack implements
3. [../../../docs/cri_architectural_design_doctrine.md](../../../docs/cri_architectural_design_doctrine.md) — §4.4 (no premature abstraction), §6.1 (windows not containers), §8.1 (privacy), §12 (more understandable by one careful builder)
4. [../pruning-plan.md](../pruning-plan.md)
5. [../../../handoff/current-state.md](../../../handoff/current-state.md)
6. The current V.O.I.D. files you'll be editing (as left by exec-0003):
   - [../../../void_service/main.py](../../../void_service/main.py)
   - [../../../void_service/src/data_storage.py](../../../void_service/src/data_storage.py)
   - [../../../void_service/src/visualization.py](../../../void_service/src/visualization.py)
7. [../../../.gitignore](../../../.gitignore)

## Pre-flight

Per [../../execution-common.md "Pre-flight: working-tree state"](../../execution-common.md):

- `git status` — should be clean under the close-out discipline. The eight flat-layout files under `void_service/data/` are gitignored after exec-0003's `.gitignore` change, so they should be invisible. If they are visible, the gitignore change from exec-0003 didn't land — surface that before proceeding.
- `git branch --show-current` — should be `main`.
- `git log --oneline -5` — top commit should be exec-0003 (the precise hash on this machine may vary; the *message* matters). The plan-0004 close-out should sit just above it.
- `docker-compose ps -a` — `cri-void` should be `Up`.
- `curl -s http://localhost:8001/` — should return the V.O.I.D. running message.
- `ls void_service/data/` — should show the eight flat-layout files (`binary_chart.png`, `histogram.png`, `rng_data.csv`, `verify-0002.csv`, `verify-0002.png`, `verify-0003.csv`, `verify-0003.meta.json`, `verify-0003.png`). Confirms the sweep targets exist on disk.

If anything surprises, report it before proceeding.

## What to do

### 0. Prep commit (defensive fallback — usually a no-op)

Under the Dialogue close-out discipline ([../../dialogue-common.md](../../dialogue-common.md)), the working tree should be clean. **If pre-flight showed a clean tree, skip this step.**

If pre-flight showed uncommitted Planning artifacts, stage by name and commit with `prep: scaffold per plan-NNNN-<slug>` plus the Co-Authored-By trailer. Do *not* stage `void_service/data/*` files.

### 1. Update `void_service/src/data_storage.py`

Replace the file's contents with:

```python
import csv
import datetime
import json
import os
from typing import Optional


def _session_folder(session_id: str) -> str:
    """Return /app/data/sessions/<session_id>/, creating it if needed."""
    folder = os.path.join("/app/data/sessions", session_id)
    os.makedirs(folder, exist_ok=True)
    return folder


def save_session_to_csv(session_id: str, start_time: datetime.datetime, bits: str) -> str:
    """Write the session's bits to sessions/<session_id>/sequence.csv with per-second timestamps."""
    file_path = os.path.join(_session_folder(session_id), "sequence.csv")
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
    start_time: datetime.datetime,
    bits: str,
) -> str:
    """Write structured metadata to sessions/<session_id>/meta.json.
    Notes live in notes.md, not here."""
    file_path = os.path.join(_session_folder(session_id), "meta.json")
    meta = {
        "session_id": session_id,
        "session_type": session_type,
        "intention": intention,
        "start_time": start_time.isoformat(),
        "ended_at": (start_time + datetime.timedelta(seconds=len(bits))).isoformat(),
        "bit_count": len(bits),
    }
    with open(file_path, "w") as f:
        json.dump(meta, f, indent=2)
    return file_path


def save_session_notes(session_id: str, notes: str) -> str:
    """Write the participant's reflection notes to sessions/<session_id>/notes.md."""
    file_path = os.path.join(_session_folder(session_id), "notes.md")
    with open(file_path, "w") as f:
        f.write(notes)
    return file_path


def list_sessions_with_meta() -> list[dict]:
    """Walk sessions/ and return each session's meta.json as a dict, newest first.
    Skips folders without meta.json (e.g., a session where visualize was called before stop)."""
    sessions_dir = "/app/data/sessions"
    if not os.path.exists(sessions_dir):
        return []
    out = []
    for session_id in os.listdir(sessions_dir):
        meta_path = os.path.join(sessions_dir, session_id, "meta.json")
        if not os.path.exists(meta_path):
            continue
        with open(meta_path) as f:
            out.append(json.load(f))
    out.sort(key=lambda m: m["start_time"], reverse=True)
    return out
```

Key changes:

- New `_session_folder` private helper; called from all three save functions to keep the mkdir logic in one place.
- `save_session_meta` signature loses the `notes` parameter — five positional args instead of six. The meta JSON no longer carries `notes`.
- New `save_session_notes(session_id, notes)` function for the markdown sidecar.
- New `list_sessions_with_meta()` function for the inventory endpoint.

### 2. Update `void_service/src/visualization.py`

Replace the file's contents with:

```python
import os

import matplotlib.pyplot as plt


def plot_binary_distribution(bits: list[int], session_id: str, session_type: str) -> str:
    """Plot the session's bit distribution as a 0-vs-1 bar chart, saved as
    sessions/<session_id>/visualization.png. session_type appears in the title."""
    ones = sum(bits)
    zeros = len(bits) - ones

    plt.figure(figsize=(6, 4))
    plt.bar(["0", "1"], [zeros, ones])
    plt.xlabel("Bit")
    plt.ylabel("Count")
    plt.title(f"Session {session_id} — {session_type} — bit distribution (n={len(bits)})")

    folder = os.path.join("/app/data/sessions", session_id)
    os.makedirs(folder, exist_ok=True)
    file_path = os.path.join(folder, "visualization.png")
    plt.savefig(file_path)
    plt.close()
    return file_path
```

Only the file path changes — function signature is unchanged from exec-0003. The `os.makedirs` call is duplicated from `data_storage.py`; sharing a helper across modules isn't worth a new shared module for two calls.

### 3. Update `void_service/main.py`

Replace the file's contents with:

```python
import datetime
import random
import threading
import time
from typing import Literal, Optional

from fastapi import APIRouter, FastAPI, HTTPException
from pydantic import BaseModel

from src.data_storage import (
    list_sessions_with_meta,
    save_session_meta,
    save_session_notes,
    save_session_to_csv,
)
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

    paths = [
        save_session_to_csv(req.session_id, session["start_time"], session["bits"]),
        save_session_meta(
            req.session_id,
            session["session_type"],
            session["intention"],
            session["start_time"],
            session["bits"],
        ),
    ]
    if session["notes"]:
        paths.append(save_session_notes(req.session_id, session["notes"]))

    return {
        "message": f"Session {req.session_id} stopped.",
        "saved_to": paths,
    }


@void_api.get("/session/{session_id}/visualization")
def visualize_session(session_id: str):
    session = rng_sessions.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found.")
    bits_as_ints = [int(b) for b in session["bits"]]
    path = plot_binary_distribution(bits_as_ints, session_id, session["session_type"])
    return {"message": f"Visualization for {session_id} generated.", "saved_to": path}


@void_api.get("/sessions")
def list_sessions():
    """Return the on-disk session inventory, newest first."""
    return {"sessions": list_sessions_with_meta()}


app.include_router(void_api)


@app.get("/", tags=["V.O.I.D."])
def read_root():
    return {"message": "V.O.I.D. Service is Running!"}
```

Key changes from exec-0003's version:

- Imports: `save_session_notes` and `list_sessions_with_meta` added; multi-line import block.
- `stop_session`: `save_session_meta` is now called with five args (no `notes`). The notes file is written conditionally on `session["notes"]` being truthy; its path is appended to `paths` only if written. `paths` therefore has 2 entries normally, 3 entries when notes are present.
- New endpoint `GET /void/sessions` returning the inventory.
- Everything else is byte-identical to exec-0003's main.py.

### 4. Update `.gitignore`

Locate the block from exec-0003:

```gitignore
# V.O.I.D. session data — runtime/personal, not for version control (doctrine §8.1)
void_service/data/*.csv
void_service/data/*.json
void_service/data/*.png
```

Replace it with:

```gitignore
# V.O.I.D. session data — runtime/personal, not for version control (doctrine §8.1)
# Covers both the legacy flat layout and the per-session sidecar folders under sessions/.
void_service/data/
```

One directory rule replaces the three file-pattern rules. Simpler; covers `sessions/<id>/sequence.csv`, `meta.json`, `notes.md`, `visualization.png` and any other future runtime artifacts.

### 5. Restart V.O.I.D.

```bash
docker-compose restart void-service
docker-compose ps -a
curl -s http://localhost:8001/
```

`cri-void` should come back `Up` and the root endpoint should respond.

### 6. Verify with a real session in the new layout

Session id: `verify-0004`. Use `session_type=baseline` (different from exec-0003's meditative, exercises variety).

```bash
# Start a baseline session with intention; duration=60
curl -s -X POST -H "Content-Type: application/json" \
    -d '{"session_id":"verify-0004","session_type":"baseline","intention":"warming up","duration":60}' \
    http://localhost:8001/void/start

# Watch bits accumulate
sleep 4
curl -s http://localhost:8001/void/session/verify-0004/data

# Stop early with notes
sleep 2
curl -s -X POST -H "Content-Type: application/json" \
    -d '{"session_id":"verify-0004","notes":"steady baseline; no incidents"}' \
    http://localhost:8001/void/session/stop

# Inspect the new folder layout
docker exec cri-void ls -la /app/data/sessions/verify-0004/
docker exec cri-void cat /app/data/sessions/verify-0004/meta.json
docker exec cri-void cat /app/data/sessions/verify-0004/notes.md
docker exec cri-void head -3 /app/data/sessions/verify-0004/sequence.csv

# Generate the visualization
curl -s http://localhost:8001/void/session/verify-0004/visualization
docker exec cri-void ls -la /app/data/sessions/verify-0004/visualization.png
```

Expected:

- `/start` returns `{"message":"Session verify-0004 started."}`.
- `/data` returns a `sequence` with several bits.
- `/stop` returns `{"message":"Session verify-0004 stopped.","saved_to":["/app/data/sessions/verify-0004/sequence.csv","/app/data/sessions/verify-0004/meta.json","/app/data/sessions/verify-0004/notes.md"]}` — three paths because notes were provided.
- `sessions/verify-0004/` contains four files after the visualization call: `sequence.csv`, `meta.json`, `notes.md`, `visualization.png`.
- `meta.json` parses with six fields: `session_id`, `session_type` (`"baseline"`), `intention` (`"warming up"`), `start_time`, `ended_at`, `bit_count`. **No `notes` field** — notes have moved.
- `notes.md` contains exactly: `steady baseline; no incidents` (no JSON quoting; raw markdown).
- `sequence.csv` has the header `timestamp,value` and roughly six rows with one-second-spaced timestamps. `bit_count` in `meta.json` matches the row count.
- `visualization.png` exists and (on opening) shows the title `Session verify-0004 — baseline — bit distribution (n=<count>)`.

**Then verify the new endpoint:**

```bash
curl -s http://localhost:8001/void/sessions | python3 -m json.tool
```

Expected: `{"sessions": [<meta for verify-0004>]}`. The list should contain exactly one entry at this point (before the sweep that's about to happen). The entry should be the verify-0004 meta dict.

If any expectation fails, **stop**. Do not commit. Surface the failure.

### 7. Sweep up the flat-layout orphans

Eight files left over from earlier verification runs and pre-rename relics. They sit in `void_service/data/` at the top level (not inside `sessions/`). They are all gitignored already and contain nothing the participant cares about. Remove them by name with `rm -f`:

```bash
rm -f void_service/data/binary_chart.png
rm -f void_service/data/histogram.png
rm -f void_service/data/rng_data.csv
rm -f void_service/data/verify-0002.csv
rm -f void_service/data/verify-0002.png
rm -f void_service/data/verify-0003.csv
rm -f void_service/data/verify-0003.meta.json
rm -f void_service/data/verify-0003.png
```

Verify the sweep worked:

```bash
ls void_service/data/
# Expected: just `sessions/` and nothing else
ls void_service/data/sessions/
# Expected: verify-0004
```

`rm -f` swallows the "no such file" error, so if any file was already manually removed earlier, the command still proceeds.

Final inventory check:

```bash
curl -s http://localhost:8001/void/sessions | python3 -m json.tool
```

Should still show exactly one session (`verify-0004`). The sweep didn't touch `sessions/`, and the only session that existed before the sweep was `verify-0004` (the other ids were flat-layout files, not folder-layout sessions).

### 8. Update `handoff/current-state.md`

- Set *Last updated* to today's date and reference this thread (`exec-0004-sidecar-storage`).
- *What runs*: add `GET /void/sessions` to the endpoint inventory. Mention that persisted sessions live under `void_service/data/sessions/<id>/` with `sequence.csv`, `meta.json`, optional `notes.md`, and optional `visualization.png`.
- *What's planned — phase 1*: strike or mark done the `exec-0004` bullet.
- *What's broken or dishonest*: review. The persistence-honesty bullets should already be struck from exec-0003. If anything else in this section is now obsolete, strike it.

Keep the rest of the file as-is unless something is actually wrong.

### 9. Write the thread file

At `threads/phase1/exec-0004-sidecar-storage.md`, using [../../../threads/_template.md](../../../threads/_template.md). The breadcrumb should name `exec-0005-comparison-view` as the next pack.

Record explicitly in *Decisions*:

- The `meta.json` schema change (notes field removed).
- The `saved_to` response shape (2 or 3 paths).
- The new `GET /void/sessions` endpoint and what it returns.
- The sweep — how many files removed, no participant data lost.

### 10. Stage and commit

**Stage by name.** Per [../../execution-common.md](../../execution-common.md) Safety.

```bash
git add void_service/main.py
git add void_service/src/data_storage.py
git add void_service/src/visualization.py
git add .gitignore
git add handoff/current-state.md
git add threads/phase1/exec-0004-sidecar-storage.md
git status   # six files staged; nothing else
```

The sweep `rm -f` calls only affected gitignored files; they don't appear in `git status`. The verify-0004 session folder is also gitignored. So the staged set should be exactly those six files.

Then commit:

```bash
git commit -m "$(cat <<'EOF'
phase 1, exec-0004: restructure persistence to per-session sidecar folders

Per instructions/phase1/storage-decision.md and
docs/cri_architectural_design_doctrine.md §4.4, §6.1, §8.1, §12.

- Session artifacts move from flat data/<id>.csv + data/<id>.meta.json
  + data/<id>.png to per-session folders at
  data/sessions/<id>/{sequence.csv, meta.json, notes.md,
  visualization.png}.
- meta.json drops the notes field; notes move to notes.md (markdown).
- New endpoint GET /void/sessions returns the on-disk session
  inventory with metadata, newest first.
- .gitignore simplified: the three file-pattern rules collapse to one
  directory rule (void_service/data/).
- Eight legacy flat-layout files swept up (binary_chart.png,
  histogram.png, rng_data.csv, verify-0002.*, verify-0003.*). All
  gitignored; no participant data lost.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

Do **not** push `main` without explicit user confirmation.

## What not to do

- Do not add a `GET /void/sessions/{session_id}` endpoint or any single-session-read endpoint. That's a future concern.
- Do not add re-load-from-disk logic on container startup. In-memory `rng_sessions` stays empty after restart for now.
- Do not remove `/session/stream`. API cleanup is a separate concern.
- Do not delete `sessions/verify-0004/` after verification — it's the proof of the new layout and stays on disk (gitignored).
- Do not sweep files other than the eight named in step 7. If `ls void_service/data/` shows a file you don't recognize, surface it; don't delete.
- Do not introduce a database, SQLite, ORM, or vector store. The trip-wire in storage-decision.md hasn't fired.
- Do not add max-length validation or sanitization on notes. Free-form markdown.
- Do not add a shared paths module just to centralize `/app/data/sessions`. Two literal uses don't justify a new module.
- Do not use `git add -A` or `git add -u`.
- Do not push `main` to the remote.
- If verification fails, do not commit; surface the failure.

## Definition of done

All of these must be observably true:

- [ ] `void_service/src/data_storage.py` matches the target in step 1. `save_session_meta` has five parameters (no `notes`). `save_session_notes` and `list_sessions_with_meta` exist. `_session_folder` helper exists.
- [ ] `void_service/src/visualization.py` matches the target in step 2. Path is `sessions/<id>/visualization.png`.
- [ ] `void_service/main.py` matches the target in step 3. Stop endpoint writes notes.md when notes present; appends path to response. `GET /void/sessions` endpoint exists.
- [ ] `.gitignore` block under "V.O.I.D. session data" is one rule, `void_service/data/`, with the updated comment.
- [ ] `docker-compose restart void-service` succeeded; `cri-void` is `Up`; root endpoint responds.
- [ ] `verify-0004` session: started baseline with intention, stopped with notes, sessions/verify-0004/ contains four files (sequence.csv, meta.json, notes.md, visualization.png). meta.json has no notes field; notes.md contains the raw notes string. Plot title includes "baseline".
- [ ] `GET /void/sessions` returns `{"sessions": [<verify-0004 meta>]}` — exactly one entry after the sweep.
- [ ] Sweep removed the eight named files. `ls void_service/data/` now shows only `sessions/`.
- [ ] `handoff/current-state.md` updated per step 8.
- [ ] `threads/phase1/exec-0004-sidecar-storage.md` exists with a real breadcrumb naming `exec-0005-comparison-view` as the next pack. The schema and behavior changes are recorded in *Decisions*.
- [ ] One commit on `main` with the message from step 10, staging only the six files in scope.
- [ ] `main` not pushed without explicit user confirmation.

## What to write at the end

Per [../../execution-common.md](../../execution-common.md):

1. Thread file: `threads/phase1/exec-0004-sidecar-storage.md`
2. Updated: [../../../handoff/current-state.md](../../../handoff/current-state.md)
3. No `output/phase1/` artifacts expected from this pack
