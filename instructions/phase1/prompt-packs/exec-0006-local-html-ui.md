---
pack: exec-0006-local-html-ui
phase: 1
created: 2026-05-14
produces:
  - threads/phase1/exec-0006-local-html-ui.md
  - new void_service/ui/index.html
  - new void_service/ui/app.css
  - new void_service/ui/app.js
  - updated void_service/main.py
  - updated void_service/src/data_storage.py
  - updated void_service/requirements.txt
  - updated instructions/execution-common.md
  - updated handoff/current-state.md
related:
  - ../../../docs/cri_architectural_design_doctrine.md (§4.2, §5.4, §6.1, §6.3, §6.4, §6.5, §13.2)
  - ../../execution-common.md
  - ../pruning-plan.md
  - ../../../threads/phase1/plan-0006-draft-exec-0006.md
  - ../../../threads/phase1/exec-0005-comparison-view.md
---

# Execution: serve a local HTML UI from V.O.I.D.

## You are

A Claude Code session running in the CRI repository as an **Execution** session ("Do"). **Before doing anything, read [../../execution-common.md](../../execution-common.md).** The rules there apply throughout this pack.

This is the largest pack to date. Three UI files, two Python files materially changed, three new endpoints, and a small dependency add. Read the whole pack before you start; the order of operations matters because the bind mount means new files appear immediately but `requirements.txt` changes need a rebuild.

## Scope

This is the first pack that turns V.O.I.D. from a curl-driven API into something a participant can actually *open in a browser*. The doctrine's minimal living core (§4.2) already exists at the API layer — start, run, persist, visualize, compare. This pack puts a window on it (§6.1).

Five concrete things land:

1. **A small HTML UI** under `void_service/ui/` (index.html, app.css, app.js), served at `http://localhost:8001/`. Five sections: New session, Active session (live-polls bits), Past sessions, Session detail, Comparison. Vanilla HTML/CSS/JS — no framework, no build step.
2. **A disk-read primitive** — `read_session_from_disk(session_id)` in `data_storage.py` — that returns `{meta, bits, notes}` for any persisted session, or `None` if it doesn't exist on disk.
3. **A new endpoint `GET /void/sessions/{session_id}`** returning full session detail from disk (meta + bits + notes). The UI uses this for the session-detail view; it also fixes the gap Do has flagged across `exec-0002`, `exec-0004`, and `exec-0005` (stopped sessions become unreadable after a container restart).
4. **A new endpoint `GET /void/session/{session_id}/visualization-image`** returning the PNG file. Generates the plot from disk if it doesn't already exist (so visualization works for past sessions even after container restart). The existing JSON `/visualization` endpoint also gains the same disk-fallback for consistency.
5. **`GET /healthz`** as the new JSON health endpoint. The current `GET /` will start serving the HTML page; `/healthz` keeps the `{"message": "V.O.I.D. Service is Running!"}` shape that pre-flight checks across the project rely on.

Plus two adjustments:

- **`requirements.txt`** gains `aiofiles` (used by Starlette's StaticFiles and FileResponse for async I/O; safer to include than to discover at runtime that the current version needs it). This requires a `docker-compose up --build` rather than a plain restart.
- **`instructions/execution-common.md`** — *Pre-flight: working-tree state* gets a one-line update naming `/healthz` as the V.O.I.D.-running check (because `/` now returns HTML). Future packs inherit the correction.

**Doctrine alignment that should shape the UI**:

- **§6.1 — windows, not containers.** UI should orient, not dominate. Minimal chrome.
- **§6.3 — silence is a design element.** Generous whitespace; no animations; no notifications; restraint in visual stimulation.
- **§6.4 — don't convert mystery into vagueness.** UI must remain understandable and clear — calm but usable.
- **§6.5 — precision without sterility, mystery without obscurity.** Subtle warmth in palette; sober typography.
- **§13.2 — avoid sensationalism, authority inflation.** The page title is "V.O.I.D." with subtitle "a local instrument." No "Vibrational Oracle and Insight Device," no badges, no hype.

**Out of scope** for this pack:

- Removing the `/session/stream` endpoint (still deferred to a standalone API-cleanup pack — but after this lands, no client uses it).
- Pre/post-session contemplative pauses ("settling" screens, etc.). Doctrine-aligned and worth doing eventually; defer to a polish pack.
- Visualization of the comparison as a chart (the simple table is enough for phase 1).
- Auto-resume of an in-flight session if the page is reloaded (would need a "what's running now" endpoint; defer).
- Auth, multi-user, CSRF protection (single-user local instrument; not needed).
- README rewrite (`exec-0007`).

## Context to read before acting

1. [../../execution-common.md](../../execution-common.md)
2. [../../../docs/cri_architectural_design_doctrine.md](../../../docs/cri_architectural_design_doctrine.md) — at least skim §4.2, §5.4, §6, §13.2
3. [../pruning-plan.md](../pruning-plan.md)
4. [../../../handoff/current-state.md](../../../handoff/current-state.md)
5. The two Python files you'll be editing:
   - [../../../void_service/main.py](../../../void_service/main.py)
   - [../../../void_service/src/data_storage.py](../../../void_service/src/data_storage.py)
6. [../../../void_service/requirements.txt](../../../void_service/requirements.txt)
7. [../../../void_service/Dockerfile](../../../void_service/Dockerfile) — read but don't change

## Pre-flight

Per [../../execution-common.md](../../execution-common.md):

- `git status` — should be clean.
- `git log --oneline -5` — top commit should be `exec-0005` (and the plan-0006 close-out from this Dialogue just above it).
- `docker-compose ps -a` — `cri-void` should be `Up`.
- `curl -s http://localhost:8001/` — should currently return the JSON running-message. (This is the *last time* this URL returns JSON; after this pack, `/` returns HTML and `/healthz` carries the JSON.)
- `ls void_service/data/sessions/` — should show three sessions (`verify-0004`, `verify-0005-baseline`, `verify-0005-meditative`).
- `curl -s http://localhost:8001/void/comparison | python3 -m json.tool | head -20` — should return the comparison structure from exec-0005.
- `ls void_service/ui/` — should fail (no such directory yet). If it succeeds, surface it.

If anything surprises, report it before proceeding.

## What to do

### 0. Prep commit (defensive fallback — usually a no-op)

If pre-flight showed clean, skip.

### 1. Create `void_service/ui/index.html`

Create a new directory `void_service/ui/` and place `index.html` inside with this content:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>V.O.I.D.</title>
  <link rel="stylesheet" href="/static/app.css">
</head>
<body>
  <main>
    <header>
      <h1>V.O.I.D.</h1>
      <p class="subtitle">a local instrument</p>
    </header>

    <section id="new-session" class="card">
      <h2>New session</h2>
      <form id="start-form">
        <label>
          Session id
          <input type="text" name="session_id" required>
        </label>
        <label>
          Type
          <select name="session_type" required>
            <option value="baseline">baseline</option>
            <option value="meditative">meditative</option>
            <option value="control">control</option>
          </select>
        </label>
        <label>
          Intention
          <input type="text" name="intention" placeholder="(optional)">
        </label>
        <label>
          Duration (seconds)
          <input type="number" name="duration" value="60" min="1">
        </label>
        <button type="submit">Start</button>
      </form>
    </section>

    <section id="active-session" class="card hidden">
      <h2>Active session</h2>
      <p class="meta">
        <span id="active-id"></span>
        <span class="dot">·</span>
        <span id="active-type"></span>
        <span class="dot">·</span>
        <span id="active-elapsed">0</span><span class="muted">s</span>
        <span class="dot">·</span>
        <span id="active-bitcount">0</span><span class="muted"> bits</span>
      </p>
      <pre id="active-bits"></pre>
      <form id="stop-form">
        <label>
          Notes
          <textarea name="notes" rows="3" placeholder="(optional reflection)"></textarea>
        </label>
        <button type="submit">Stop</button>
      </form>
    </section>

    <section id="past-sessions" class="card">
      <h2>Past sessions</h2>
      <button id="refresh-sessions" class="secondary">Refresh</button>
      <ul id="sessions-list"></ul>
    </section>

    <section id="session-detail" class="card hidden">
      <h2>Session detail</h2>
      <p id="detail-summary" class="meta"></p>
      <pre id="detail-meta"></pre>
      <div id="detail-notes-wrapper" class="hidden">
        <h3>Notes</h3>
        <div id="detail-notes"></div>
      </div>
      <img id="detail-png" alt="">
      <button id="close-detail" class="secondary">Close</button>
    </section>

    <section id="comparison" class="card">
      <h2>Comparison</h2>
      <button id="refresh-comparison" class="secondary">Refresh</button>
      <div id="comparison-content"></div>
    </section>

    <footer>
      <p>
        <a href="/healthz" target="_blank">health</a>
        <span class="dot">·</span>
        <a href="/docs" target="_blank">api</a>
      </p>
    </footer>
  </main>
  <script src="/static/app.js"></script>
</body>
</html>
```

### 2. Create `void_service/ui/app.css`

```css
:root {
  --bg: #fafaf7;
  --fg: #2d2d2d;
  --muted: #6b6b6b;
  --accent: #4a5570;
  --card-bg: #ffffff;
  --border: #e5e3df;
  --code-bg: #f4f3ef;
}

* {
  box-sizing: border-box;
}

html, body {
  margin: 0;
  padding: 0;
}

body {
  background: var(--bg);
  color: var(--fg);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  font-size: 16px;
  line-height: 1.65;
  padding: 2.5rem 1rem;
}

main {
  max-width: 760px;
  margin: 0 auto;
}

header {
  text-align: center;
  margin-bottom: 3rem;
}

header h1 {
  font-size: 1.75rem;
  font-weight: 400;
  letter-spacing: 0.18em;
  margin: 0;
}

.subtitle {
  color: var(--muted);
  font-size: 0.9rem;
  font-style: italic;
  margin: 0.4rem 0 0;
}

.card {
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 4px;
  padding: 2rem;
  margin-bottom: 1.5rem;
}

.card h2 {
  font-size: 0.95rem;
  font-weight: 500;
  margin: 0 0 1.5rem;
  color: var(--fg);
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.card h3 {
  font-size: 0.85rem;
  font-weight: 500;
  margin: 1.5rem 0 0.5rem;
  color: var(--muted);
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.hidden {
  display: none;
}

label {
  display: block;
  margin-bottom: 1rem;
  color: var(--muted);
  font-size: 0.9rem;
}

input, select, textarea {
  display: block;
  width: 100%;
  padding: 0.6rem 0.8rem;
  border: 1px solid var(--border);
  border-radius: 3px;
  font-size: 1rem;
  font-family: inherit;
  color: var(--fg);
  background: var(--bg);
  margin-top: 0.35rem;
}

input:focus, select:focus, textarea:focus {
  outline: none;
  border-color: var(--accent);
}

textarea {
  resize: vertical;
  min-height: 4rem;
}

button {
  background: var(--accent);
  color: white;
  border: none;
  padding: 0.6rem 1.4rem;
  border-radius: 3px;
  font-size: 0.95rem;
  font-family: inherit;
  cursor: pointer;
  letter-spacing: 0.04em;
}

button:hover {
  opacity: 0.92;
}

button.secondary {
  background: transparent;
  color: var(--accent);
  border: 1px solid var(--border);
}

button.secondary:hover {
  border-color: var(--accent);
}

pre {
  font-family: "SF Mono", Menlo, Monaco, Consolas, "Courier New", monospace;
  font-size: 0.8rem;
  line-height: 1.5;
  background: var(--code-bg);
  padding: 1rem;
  border-radius: 3px;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-all;
  color: var(--fg);
  margin: 0.5rem 0;
}

.meta {
  color: var(--muted);
  font-size: 0.9rem;
  margin: 0 0 1rem;
}

.dot {
  color: var(--border);
  margin: 0 0.4rem;
}

.muted {
  color: var(--muted);
}

#sessions-list {
  list-style: none;
  padding: 0;
  margin: 1rem 0 0;
}

#sessions-list li {
  padding: 0.8rem 0;
  border-bottom: 1px solid var(--border);
  cursor: pointer;
  display: flex;
  align-items: baseline;
  gap: 0.7rem;
}

#sessions-list li:hover .session-id {
  color: var(--accent);
}

#sessions-list li:last-child {
  border-bottom: none;
}

.session-id {
  font-weight: 500;
}

.session-type {
  color: var(--muted);
  font-size: 0.85rem;
}

.session-time {
  color: var(--muted);
  font-size: 0.85rem;
  margin-left: auto;
}

.empty {
  color: var(--muted);
  font-style: italic;
  padding: 0.5rem 0;
}

#detail-notes {
  background: var(--code-bg);
  padding: 1rem;
  border-radius: 3px;
  white-space: pre-wrap;
  font-size: 0.9rem;
  color: var(--fg);
}

img#detail-png {
  max-width: 100%;
  border: 1px solid var(--border);
  border-radius: 3px;
  display: block;
  margin: 1.5rem 0;
}

table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
  font-size: 0.9rem;
}

th, td {
  text-align: left;
  padding: 0.6rem 0.8rem;
  border-bottom: 1px solid var(--border);
}

th {
  color: var(--muted);
  font-weight: 500;
  font-size: 0.8rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

tbody tr:last-child td {
  border-bottom: none;
}

td.numeric {
  font-variant-numeric: tabular-nums;
  text-align: right;
}

footer {
  text-align: center;
  margin-top: 4rem;
  color: var(--muted);
  font-size: 0.85rem;
}

footer a {
  color: var(--muted);
  text-decoration: none;
}

footer a:hover {
  color: var(--accent);
  text-decoration: underline;
}
```

### 3. Create `void_service/ui/app.js`

```javascript
"use strict";

const $ = (id) => document.getElementById(id);

let activeSessionId = null;
let activeSessionType = null;
let activeStartTime = null;
let pollIntervalId = null;

async function startSession(event) {
  event.preventDefault();
  const form = event.target;
  const payload = {
    session_id: form.session_id.value.trim(),
    session_type: form.session_type.value,
    intention: form.intention.value.trim() || null,
    duration: parseInt(form.duration.value, 10),
  };
  const response = await fetch("/void/start", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    alert(`Could not start: ${err.detail || response.statusText}`);
    return;
  }
  activeSessionId = payload.session_id;
  activeSessionType = payload.session_type;
  activeStartTime = Date.now();
  form.reset();
  form.duration.value = "60";
  $("new-session").classList.add("hidden");
  $("active-session").classList.remove("hidden");
  $("active-id").textContent = activeSessionId;
  $("active-type").textContent = activeSessionType;
  pollActive();
  pollIntervalId = setInterval(pollActive, 2000);
}

async function pollActive() {
  if (!activeSessionId) return;
  try {
    const response = await fetch(`/void/session/${encodeURIComponent(activeSessionId)}/data`);
    if (!response.ok) return;
    const data = await response.json();
    const seq = data.sequence || "";
    const elapsed = Math.floor((Date.now() - activeStartTime) / 1000);
    $("active-elapsed").textContent = elapsed;
    $("active-bitcount").textContent = seq.length;
    $("active-bits").textContent = seq;
  } catch (e) {
    // tolerate transient network errors during polling
  }
}

async function stopSession(event) {
  event.preventDefault();
  if (!activeSessionId) return;
  const notes = event.target.notes.value.trim() || null;
  const response = await fetch("/void/session/stop", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: activeSessionId, notes }),
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    alert(`Could not stop: ${err.detail || response.statusText}`);
    return;
  }
  clearInterval(pollIntervalId);
  pollIntervalId = null;
  activeSessionId = null;
  activeSessionType = null;
  activeStartTime = null;
  event.target.reset();
  $("active-session").classList.add("hidden");
  $("new-session").classList.remove("hidden");
  await refreshSessions();
  await refreshComparison();
}

async function refreshSessions() {
  const response = await fetch("/void/sessions");
  if (!response.ok) return;
  const data = await response.json();
  const list = $("sessions-list");
  list.innerHTML = "";
  if (!data.sessions || !data.sessions.length) {
    const li = document.createElement("li");
    li.className = "empty";
    li.textContent = "No sessions yet.";
    list.appendChild(li);
    return;
  }
  for (const meta of data.sessions) {
    const li = document.createElement("li");
    const idEl = document.createElement("span");
    idEl.className = "session-id";
    idEl.textContent = meta.session_id;
    const typeEl = document.createElement("span");
    typeEl.className = "session-type";
    typeEl.textContent = meta.session_type;
    const timeEl = document.createElement("span");
    timeEl.className = "session-time";
    timeEl.textContent = formatTime(meta.start_time);
    li.appendChild(idEl);
    li.appendChild(typeEl);
    li.appendChild(timeEl);
    li.addEventListener("click", () => showDetail(meta.session_id));
    list.appendChild(li);
  }
}

async function showDetail(sessionId) {
  const response = await fetch(`/void/sessions/${encodeURIComponent(sessionId)}`);
  if (!response.ok) {
    alert(`Could not load session ${sessionId}.`);
    return;
  }
  const data = await response.json();
  const meta = data.meta;
  $("detail-summary").textContent = `${meta.session_id} · ${meta.session_type} · ${meta.bit_count} bits · ${formatTime(meta.start_time)}`;
  $("detail-meta").textContent = JSON.stringify(meta, null, 2);
  if (data.notes) {
    $("detail-notes").textContent = data.notes;
    $("detail-notes-wrapper").classList.remove("hidden");
  } else {
    $("detail-notes-wrapper").classList.add("hidden");
  }
  $("detail-png").src = `/void/session/${encodeURIComponent(sessionId)}/visualization-image?ts=${Date.now()}`;
  $("detail-png").alt = `${sessionId} visualization`;
  $("session-detail").classList.remove("hidden");
  $("session-detail").scrollIntoView({ behavior: "smooth", block: "start" });
}

function closeDetail() {
  $("session-detail").classList.add("hidden");
}

async function refreshComparison() {
  const response = await fetch("/void/comparison");
  if (!response.ok) return;
  const data = await response.json();
  const content = $("comparison-content");
  content.innerHTML = "";
  const table = document.createElement("table");
  const thead = document.createElement("thead");
  thead.innerHTML = "<tr><th>Type</th><th class='numeric'>Sessions</th><th class='numeric'>Total bits</th><th class='numeric'>Ones</th><th class='numeric'>Zeros</th><th class='numeric'>Proportion 1s</th></tr>";
  table.appendChild(thead);
  const tbody = document.createElement("tbody");
  for (const [type, stats] of Object.entries(data.by_type)) {
    const tr = document.createElement("tr");
    const propText = stats.proportion_ones !== null ? stats.proportion_ones.toFixed(4) : "—";
    tr.innerHTML = `<td>${type}</td><td class='numeric'>${stats.session_count}</td><td class='numeric'>${stats.total_bits}</td><td class='numeric'>${stats.ones_count}</td><td class='numeric'>${stats.zeros_count}</td><td class='numeric'>${propText}</td>`;
    tbody.appendChild(tr);
  }
  table.appendChild(tbody);
  content.appendChild(table);
}

function formatTime(iso) {
  if (!iso) return "";
  try {
    return new Date(iso).toLocaleString();
  } catch {
    return iso;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  $("start-form").addEventListener("submit", startSession);
  $("stop-form").addEventListener("submit", stopSession);
  $("refresh-sessions").addEventListener("click", refreshSessions);
  $("refresh-comparison").addEventListener("click", refreshComparison);
  $("close-detail").addEventListener("click", closeDetail);
  refreshSessions();
  refreshComparison();
});
```

Notes about the JS:

- Polling is every 2 seconds with `setInterval`. Transient network errors during a poll are swallowed (the interval keeps trying) — the active session is in-memory on the backend, so a missed poll doesn't lose data.
- `encodeURIComponent` is used on session_ids before placing them in URLs. Defensive against ids with spaces or unusual characters.
- A `ts` cache-buster is added to the visualization image URL so browsers don't show a stale PNG when re-opening a session.
- No framework, no build step. The single `app.js` file is loaded directly. Vanilla `fetch` and DOM manipulation.

### 4. Update `void_service/src/data_storage.py`

Add the following function at the end of the file (after `compare_by_type`). Leave the existing functions untouched.

```python
def read_session_from_disk(session_id: str) -> Optional[dict]:
    """Read a session's full state from disk. Returns {meta, bits, notes}
    where notes is None if no notes.md exists. Returns None if the session
    folder or its meta.json doesn't exist."""
    folder = os.path.join("/app/data/sessions", session_id)
    meta_path = os.path.join(folder, "meta.json")
    csv_path = os.path.join(folder, "sequence.csv")
    notes_path = os.path.join(folder, "notes.md")

    if not os.path.exists(meta_path):
        return None

    with open(meta_path) as f:
        meta = json.load(f)

    bits = ""
    if os.path.exists(csv_path):
        with open(csv_path) as f:
            reader = csv.reader(f)
            next(reader, None)  # skip header
            bits = "".join(row[1] for row in reader if len(row) >= 2)

    notes = None
    if os.path.exists(notes_path):
        with open(notes_path) as f:
            notes = f.read()

    return {"meta": meta, "bits": bits, "notes": notes}
```

The function is the disk-read primitive Do has flagged needing across exec-0002, exec-0004, and exec-0005. It reads what's actually on disk, no dependency on `rng_sessions`. Defensive against missing files (returns None for the whole session if meta is missing; empty string for bits if CSV is missing; None for notes if notes.md doesn't exist).

### 5. Update `void_service/main.py`

Multiple changes; replace the file's contents with:

```python
import datetime
import os
import random
import threading
import time
from typing import Literal, Optional

from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src.data_storage import (
    compare_by_type,
    list_sessions_with_meta,
    read_session_from_disk,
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


def _bits_and_type_for(session_id: str) -> Optional[tuple[str, str]]:
    """Return (bits, session_type) for the given session, reading from memory if active
    or from disk if stopped. Returns None if the session doesn't exist anywhere."""
    session = rng_sessions.get(session_id)
    if session is not None:
        return session["bits"], session["session_type"]
    disk = read_session_from_disk(session_id)
    if disk is None:
        return None
    return disk["bits"], disk["meta"]["session_type"]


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
    """Generate the PNG (writing to sessions/<id>/visualization.png) and return its path.
    Reads from memory if the session is active, falls back to disk otherwise."""
    result = _bits_and_type_for(session_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found.")
    bits, session_type = result
    bits_as_ints = [int(b) for b in bits]
    path = plot_binary_distribution(bits_as_ints, session_id, session_type)
    return {"message": f"Visualization for {session_id} generated.", "saved_to": path}


@void_api.get("/session/{session_id}/visualization-image")
def visualization_image(session_id: str):
    """Return the session's visualization.png as an image response. Generates it if missing."""
    png_path = f"/app/data/sessions/{session_id}/visualization.png"
    if not os.path.exists(png_path):
        result = _bits_and_type_for(session_id)
        if result is None:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found.")
        bits, session_type = result
        bits_as_ints = [int(b) for b in bits]
        plot_binary_distribution(bits_as_ints, session_id, session_type)
    return FileResponse(png_path, media_type="image/png")


@void_api.get("/sessions")
def list_sessions():
    """Return the on-disk session inventory, newest first."""
    return {"sessions": list_sessions_with_meta()}


@void_api.get("/sessions/{session_id}")
def get_session(session_id: str):
    """Return full session detail from disk: meta, bits (as a string), notes (or null)."""
    session = read_session_from_disk(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found on disk.")
    return session


@void_api.get("/comparison")
def comparison():
    """Return descriptive stats grouped by session_type plus per-session details.
    Walks the sessions/ folder; no interpretation, no significance labels."""
    return compare_by_type()


app.include_router(void_api)


app.mount("/static", StaticFiles(directory="ui"), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse("ui/index.html")


@app.get("/healthz", tags=["V.O.I.D."])
def healthz():
    return {"message": "V.O.I.D. Service is Running!"}
```

Key changes:

- New imports: `os`, `FileResponse`, `StaticFiles`, `read_session_from_disk`.
- New private helper `_bits_and_type_for(session_id)` that returns `(bits, session_type)` reading from memory-first-then-disk. Used by both visualize endpoints to share the fallback logic.
- `/session/{id}/visualization` extended: reads from memory or disk via the helper. 404 only if absent from both.
- New `/session/{id}/visualization-image` endpoint returning the PNG file directly (for `<img src>` in the UI). Generates if missing.
- New `/sessions/{session_id}` endpoint returning full disk detail.
- New `/healthz` carrying the previous `/` JSON response.
- New `/` returning `ui/index.html` via `FileResponse`. `include_in_schema=False` keeps it out of the auto-generated OpenAPI docs.
- StaticFiles mounted at `/static` pointing at the `ui/` directory.
- Order matters: mount and root must come *after* `app.include_router(void_api)` so the API router takes precedence. (The path patterns don't actually collide here, but the order is the FastAPI-idiomatic shape.)

Don't introduce any other changes (no new endpoints, no removed endpoints, no shape changes to existing endpoints).

### 6. Update `void_service/requirements.txt`

Append `aiofiles` so it becomes:

```
fastapi
pandas
matplotlib
uvicorn
aiofiles
```

Used by Starlette's StaticFiles and FileResponse for async file I/O. The change requires a rebuild (the dependency only gets installed at image-build time).

### 7. Update `instructions/execution-common.md`

After this pack lands, `curl http://localhost:8001/` returns HTML, not the JSON running-message. Future packs that pre-flight against `/` will get a misleading "non-JSON" surprise. Patch the pre-flight section to use `/healthz` instead.

In [../../execution-common.md](../../execution-common.md), find the line in the *Pre-flight: working-tree state* section (or anywhere else) that references `curl -s http://localhost:8001/` as the V.O.I.D.-running health check, and change `/` to `/healthz`. If no such line exists in execution-common (it might be in individual packs only), skip this step — the change has happened in this pack's own pre-flight section. If unsure, search with `grep -n "http://localhost:8001/" instructions/execution-common.md` first.

### 8. Rebuild and restart V.O.I.D.

Because `requirements.txt` changed, a plain `docker-compose restart` is not enough — `aiofiles` only gets installed during image build.

```bash
docker-compose up --build -d
docker-compose ps -a
curl -s http://localhost:8001/healthz
```

Expected:
- `docker-compose up --build` rebuilds the image (you'll see the pip-install step run and aiofiles installed). The previous image layer is cached except for the requirements step, so the rebuild is fast.
- `cri-void` comes back `Up`.
- `curl /healthz` returns `{"message":"V.O.I.D. Service is Running!"}`. (`curl /` returns HTML now.)

If the rebuild fails (e.g., aiofiles install error), surface the error and stop.

### 9. Verify the backend endpoints

```bash
# UI assets
curl -s -I http://localhost:8001/ | head -5
# Expected: HTTP/1.1 200 OK; content-type: text/html

curl -s -I http://localhost:8001/static/app.css | head -5
# Expected: HTTP/1.1 200 OK; content-type: text/css

curl -s -I http://localhost:8001/static/app.js | head -5
# Expected: HTTP/1.1 200 OK; content-type: application/javascript

# Health
curl -s http://localhost:8001/healthz
# Expected: {"message":"V.O.I.D. Service is Running!"}

# Single-session disk read
curl -s http://localhost:8001/void/sessions/verify-0004 | python3 -m json.tool
# Expected: {meta: {...six fields...}, bits: "...", notes: null}
# (verify-0004 from exec-0004 has no notes — the meta should match exec-0004's shape,
# and bits should be a 7-character string of 0s and 1s reconstructed from sequence.csv)

curl -s http://localhost:8001/void/sessions/verify-0005-baseline | python3 -m json.tool
# Expected: meta + bits + notes ("calm and uneventful")

# Visualization-image (disk fallback works for past sessions)
curl -s -I http://localhost:8001/void/session/verify-0004/visualization-image | head -5
# Expected: HTTP/1.1 200 OK; content-type: image/png

# Save the PNG to verify it's a valid image
curl -s http://localhost:8001/void/session/verify-0004/visualization-image -o /tmp/verify-0004.png
file /tmp/verify-0004.png
# Expected: /tmp/verify-0004.png: PNG image data, ...

# 404 paths
curl -s -w "%{http_code}\n" http://localhost:8001/void/sessions/does-not-exist -o /dev/null
# Expected: 404
```

If any expectation fails, **stop**. Do not commit. Surface the failure.

### 10. Manual UI verification (user step)

Do cannot click buttons or visually inspect a browser. Tell the user:

> The backend is verified. Please open **http://localhost:8001/** in a browser and confirm:
> 1. The page loads with header "V.O.I.D.", subtitle "a local instrument", and five visible sections (New session, Past sessions, Comparison; Active session and Session detail are hidden until needed).
> 2. The Past sessions list shows three entries (verify-0004, verify-0005-baseline, verify-0005-meditative) sorted newest first.
> 3. Clicking a past session reveals the Session detail card with meta, notes (when present), and the visualization PNG.
> 4. The Comparison card shows a table with all three session types and their stats.
> 5. Filling the New session form and clicking Start moves to the Active session view with live bit polling. Clicking Stop with notes returns to the New session view and the new session appears at the top of Past sessions.
> 6. The styling looks calm and contemplative — generous whitespace, no garish colors, no animations.

Note the user's confirmation in the *Decisions* section of the thread file. If the user reports any visual or interaction defect, stop and surface — don't try to fix the UI without a follow-up Dialogue.

### 11. Update `handoff/current-state.md`

- *Last updated* → today; reference this thread.
- *What runs*: V.O.I.D. now also serves an HTML UI at `/`, with `/healthz` as the JSON health endpoint. New endpoints: `GET /void/sessions/{session_id}`, `GET /void/session/{session_id}/visualization-image`. The existing `/visualization` JSON endpoint now also reads from disk for stopped sessions.
- *What's planned — phase 1*: strike `exec-0006`.

### 12. Write the thread file

`threads/phase1/exec-0006-local-html-ui.md`, using the template. Breadcrumb names `exec-0007-readme-rewrite` as the next pack. Record in *Decisions*:

- That `/` no longer returns JSON — `/healthz` does. Behavior change.
- That `aiofiles` was added to dependencies (requires rebuild, not just restart).
- That the disk-read primitive (`read_session_from_disk`) is now in place; visualize falls back to disk for stopped sessions.
- That `/session/stream` was not removed (still flagged for a later cleanup pack).
- The user's confirmation (or lack thereof) of the manual UI verification.

### 13. Stage and commit

**Stage by name.**

```bash
git add void_service/ui/index.html
git add void_service/ui/app.css
git add void_service/ui/app.js
git add void_service/main.py
git add void_service/src/data_storage.py
git add void_service/requirements.txt
git add instructions/execution-common.md
git add handoff/current-state.md
git add threads/phase1/exec-0006-local-html-ui.md
git status   # nine files staged; nothing else
```

If the `execution-common.md` change was a no-op (step 7 found nothing to change), drop it from the staging list; eight files instead of nine. Either is acceptable provided it matches what changed.

If `void_service/data/sessions/*` files show as staged, **unstage them** — they're runtime artifacts and `.gitignore` should already cover them.

Then commit:

```bash
git commit -m "$(cat <<'EOF'
phase 1, exec-0006: serve a local HTML UI from V.O.I.D.

Per docs/cri_architectural_design_doctrine.md §4.2, §5.4, §6.1, §6.3,
§6.4, §6.5, §13.2 and instructions/phase1/pruning-plan.md.

- New void_service/ui/ with index.html, app.css, app.js. Single page,
  five sections, vanilla JS. Start, watch, stop, list, detail, compare.
- New data_storage.read_session_from_disk(): disk-read primitive
  returning {meta, bits, notes}.
- New endpoint GET /void/sessions/{session_id}: full session detail
  from disk.
- New endpoint GET /void/session/{session_id}/visualization-image:
  returns the PNG file; generates from disk if missing.
- GET /void/session/{session_id}/visualization extended with the same
  disk-fallback so stopped sessions remain visualizable after a
  container restart.
- GET / now serves ui/index.html; the prior JSON running-message
  moved to GET /healthz.
- StaticFiles mounted at /static for the UI assets.
- aiofiles added to requirements.txt (used by Starlette for async
  file I/O); image rebuilt.
- execution-common.md pre-flight updated to use /healthz.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

Do **not** push `main` without explicit user confirmation.

## What not to do

- Do not remove `/session/stream`. Still deferred to a standalone API-cleanup pack.
- Do not add pre/post session pauses, breathing-room screens, or any contemplative interstitial. Doctrine-aligned but out of scope.
- Do not add CSRF tokens, auth, or rate limiting. Single-user local.
- Do not introduce a frontend framework (Vue, React, Svelte, HTMX, Alpine). Vanilla only.
- Do not add a build step (no webpack, no esbuild). Files served as-is.
- Do not add fonts, icons, emojis, or external image URLs to the UI. System fonts only; no external CDN.
- Do not change the doctrine document, pruning-plan.md, or storage-decision.md.
- Do not modify any endpoint not listed in this pack.
- Do not push `main`.
- Do not use `git add -A` or `git add -u`.

## Definition of done

All of these must be observably true:

- [ ] `void_service/ui/index.html`, `app.css`, `app.js` exist with the contents in steps 1–3.
- [ ] `void_service/src/data_storage.py` has `read_session_from_disk` at the end; other functions unchanged.
- [ ] `void_service/main.py` matches step 5: imports `os`, `FileResponse`, `StaticFiles`, `read_session_from_disk`; new `_bits_and_type_for` helper; visualize endpoints use it; new `/sessions/{session_id}`, `/session/{session_id}/visualization-image`, `/healthz` endpoints; `/` returns `FileResponse("ui/index.html")`; StaticFiles mounted at `/static`.
- [ ] `void_service/requirements.txt` contains `aiofiles`.
- [ ] `docker-compose up --build -d` succeeded and `cri-void` is `Up`.
- [ ] All curl checks in step 9 pass.
- [ ] User has confirmed the manual UI verification in step 10 (or, if not yet, the thread file says so explicitly).
- [ ] `handoff/current-state.md` updated.
- [ ] `threads/phase1/exec-0006-local-html-ui.md` exists with a real breadcrumb naming `exec-0007-readme-rewrite` as the next pack.
- [ ] One commit on `main` with the message in step 13, staging only the files in scope (eight or nine depending on whether step 7 found anything to update).
- [ ] `main` not pushed without explicit user confirmation.

## What to write at the end

Per [../../execution-common.md](../../execution-common.md):

1. Thread file: `threads/phase1/exec-0006-local-html-ui.md`
2. Updated: [../../../handoff/current-state.md](../../../handoff/current-state.md)
3. No `output/phase1/` artifacts expected from this pack (the UI itself is the artifact)
