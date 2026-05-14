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
