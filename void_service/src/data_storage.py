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
