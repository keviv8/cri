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
