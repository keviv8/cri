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
