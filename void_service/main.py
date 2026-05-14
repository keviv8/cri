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
