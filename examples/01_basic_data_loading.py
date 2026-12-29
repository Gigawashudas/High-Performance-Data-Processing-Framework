"""Demonstrate loading CSV, JSON, and Parquet datasets."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from dataproc import Dataset


def main() -> None:
    """Generate sample files and load them with Dataset."""

    dataframe = pd.DataFrame(
        {
            "name": ["Alice", "Bob", "Charlie"],
            "age": [25, 30, 35],
            "score": [85.5, 90.0, 78.5],
        }
    )

    with TemporaryDirectory() as temporary_directory:
        directory = Path(temporary_directory)

        csv_path = directory / "students.csv"
        dataframe.to_csv(csv_path, index=False)

        json_path = directory / "students.json"
        json_path.write_text(
            json.dumps(dataframe.to_dict(orient="records")),
            encoding="utf-8",
        )

        parquet_path = directory / "students.parquet"
        dataframe.to_parquet(parquet_path, index=False)

        datasets = {
            "CSV": Dataset.from_csv(csv_path),
            "JSON": Dataset.from_json(json_path),
            "Parquet": Dataset.from_parquet(parquet_path),
        }

        for file_format, dataset in datasets.items():
            print(f"\n{file_format} Dataset")
            print(dataset.dataframe)


if __name__ == "__main__":
    main()
