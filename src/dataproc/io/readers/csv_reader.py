"""CSV dataset reader."""

import csv
from pathlib import Path

import pandas as pd

from ...exceptions import DataLoadingError
from ...utils.logging import get_logger

logger = get_logger("io.readers.csv_reader")


def read_csv(
    path: str | Path,
    delimiter: str = ",",
    has_header: bool = True,
) -> pd.DataFrame:
    """Load a CSV file into a Pandas DataFrame."""

    logger.info(
        "CSV loading started",
        extra={"context": {"path": str(path)}},
    )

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

        logger.info(
            "CSV loading completed",
            extra={
                "context": {
                    "path": str(path),
                    "rows": len(dataframe),
                    "columns": len(dataframe.columns),
                }
            },
        )

        return dataframe

    except DataLoadingError:
        logger.exception(
            "CSV loading failed",
            extra={"context": {"path": str(path)}},
        )
        raise

    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        logger.exception(
            "CSV loading failed",
            extra={"context": {"path": str(path)}},
        )
        raise DataLoadingError(
            f"Unable to load CSV file: {exc}"
        ) from exc
