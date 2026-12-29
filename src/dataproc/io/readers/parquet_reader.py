"""Parquet dataset reader."""

from pathlib import Path

import pandas as pd

from ...exceptions import DataLoadingError
from ...utils.logging import get_logger

logger = get_logger("io.readers.parquet_reader")


def read_parquet(path: str | Path) -> pd.DataFrame:
    """Load a Parquet file into a Pandas DataFrame."""

    logger.info(
        "Parquet loading started",
        extra={"context": {"path": str(path)}},
    )

    try:
        dataframe = pd.read_parquet(path, engine="pyarrow")

        logger.info(
            "Parquet loading completed",
            extra={
                "context": {
                    "path": str(path),
                    "rows": len(dataframe),
                    "columns": len(dataframe.columns),
                }
            },
        )

        return dataframe

    except Exception as exc:
        logger.exception(
            "Parquet loading failed",
            extra={"context": {"path": str(path)}},
        )

        if isinstance(exc, DataLoadingError):
            raise

        raise DataLoadingError(
            f"Unable to load Parquet file: {exc}"
        ) from exc
