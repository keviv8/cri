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
