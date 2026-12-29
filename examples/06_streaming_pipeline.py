"""Demonstrate a streaming pipeline with multiple processing steps."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from dataproc import Dataset, FrameworkConfig


def filter_high_scores(dataframe):
    """Keep records with scores of at least 80."""

    result = dataframe.copy()
    result["score"] = pd.to_numeric(result["score"])
    return result.loc[result["score"] >= 80].copy()


def add_double_score(dataframe):
    """Add a column containing twice the original score."""

    result = dataframe.copy()
    result["double_score"] = result["score"] * 2
    return result


def main() -> None:
    """Stream CSV records through a sequence of transformations."""

    with TemporaryDirectory() as temporary_directory:
        csv_path = Path(temporary_directory) / "students.csv"

        with csv_path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["name", "score"])
            writer.writerows(
                [
                    ["Alice", 85],
                    ["Bob", 72],
                    ["Charlie", 90],
                    ["David", 65],
                    ["Eve", 88],
                ]
            )

        config = FrameworkConfig(chunk_size=2)

        pipeline = Dataset.stream_pipeline(
            csv_path,
            file_format="csv",
            processors=[filter_high_scores, add_double_score],
            config=config,
        )

        total_rows = 0

        for batch_number, batch in enumerate(pipeline, start=1):
            total_rows += len(batch)

            print(f"\nProcessed batch {batch_number}")
            print(batch)

        print(f"\nTotal matching rows: {total_rows}")


if __name__ == "__main__":
    main()
