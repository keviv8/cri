import csv
import os
import datetime


def save_to_csv(data: list, filename: str = "rng_data.csv"):
    """
    Saves a list of 0s and 1s with timestamps to a CSV file.

    :param data: List of 0s and 1s.
    :param filename: Filename to save data.
    """
    file_path = os.path.join("/app/data", filename)

    with open(file_path, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["timestamp", "value"])  # Header row
        for value in data:
            writer.writerow([datetime.datetime.now().isoformat(), value])

    print(f"Data successfully saved to {file_path}")