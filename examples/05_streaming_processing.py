"""Demonstrate memory-efficient CSV streaming."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from dataproc import Dataset, FrameworkConfig


def main() -> None:
    """Generate a CSV file and process it in chunks."""

    with TemporaryDirectory() as temporary_directory:
        csv_path = Path(temporary_directory) / "records.csv"

        with csv_path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "value"])

            for index in range(1, 11):
                writer.writerow([index, index * 100])

        config = FrameworkConfig(chunk_size=3)

        total_rows = 0

        for chunk_number, chunk in enumerate(
            Dataset.stream(
                csv_path,
                file_format="csv",
                config=config,
            ),
            start=1,
        ):
            total_rows += len(chunk)

            print(f"\nChunk {chunk_number}")
            print(chunk)

        print(f"\nTotal streamed rows: {total_rows}")


if __name__ == "__main__":
    main()
