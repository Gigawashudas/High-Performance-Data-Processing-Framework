"""Parquet dataset reader."""

from pathlib import Path

import pandas as pd

from ...exceptions import DataLoadingError


def read_parquet(path: str | Path) -> pd.DataFrame:
    """Load a Parquet file into a Pandas DataFrame."""
    try:
        dataframe = pd.read_parquet(path, engine="pyarrow")

        return dataframe

    except (OSError, ValueError, ImportError) as exc:
        raise DataLoadingError(
            f"Unable to load Parquet file: {exc}"
        ) from exc