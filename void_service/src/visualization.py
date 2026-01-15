import matplotlib.pyplot as plt
import os


def plot_binary_distribution(data: list, filename: str = "binary_chart.png"):
    """
    Plots a bar chart of 0s vs. 1s and saves it.

    :param data: List of 0s and 1s.
    :param filename: Filename for saving the image.
    """
    ones_count = sum(data)
    zeros_count = len(data) - ones_count

    plt.figure(figsize=(6, 4))
    plt.bar(["0s (Random)", "1s (Intended)"], [zeros_count, ones_count], color=["red", "blue"])
    plt.xlabel("Outcome")
    plt.ylabel("Count")
    plt.title("Intentional Influence on RNG")

    file_path = os.path.join("/app/data", filename)
    plt.savefig(file_path)
    plt.close()

    print(f"Visualization saved to {file_path}")