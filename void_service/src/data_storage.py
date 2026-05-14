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
