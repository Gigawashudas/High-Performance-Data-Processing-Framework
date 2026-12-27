"""CSV dataset reader."""

import csv
from pathlib import Path

import pandas as pd

from ...exceptions import DataLoadingError


def read_csv(
    path: str | Path,
    delimiter: str = ",",
    has_header: bool = True,
) -> pd.DataFrame:
    """Load a CSV file into a Pandas DataFrame."""

    try:
        if len(delimiter) != 1:
            raise DataLoadingError(
                "Delimiter must be exactly one character."
            )
        with Path(path).open("r", encoding="utf-8", newline="") as file:
            if has_header:
                reader = csv.DictReader(file, delimiter=delimiter)
                dataframe = pd.DataFrame.from_records(reader)

            else:
                reader = csv.reader(file, delimiter=delimiter)
                rows = list(reader)

                if rows:
                    columns = [
                        f"column_{i + 1}"
                        for i in range(len(rows[0]))
                    ]

                    dataframe = pd.DataFrame(rows, columns=columns)
                else:
                    dataframe = pd.DataFrame()

        return dataframe

    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        raise DataLoadingError(
            f"Unable to load CSV file: {exc}"
        ) from exc