"""Column selection operations."""

import pandas as pd

from ..exceptions import DataValidationError


def select_columns(
    dataframe: pd.DataFrame,
    columns: list[str],
) -> pd.DataFrame:
    """Select specified columns from a dataset."""

    if not isinstance(dataframe, pd.DataFrame):
        raise DataValidationError(
            "Input must be a Pandas DataFrame."
        )

    if not isinstance(columns, list):
        raise DataValidationError(
            "Columns must be provided as a list."
        )

    if not all(
        isinstance(column, str) and column.strip()
        for column in columns
    ):
        raise DataValidationError(
            "Every column name must be a non-empty string."
        )

    if len(columns) != len(set(columns)):
        raise DataValidationError(
            "Duplicate column names are not allowed."
        )

    missing_columns = [
        column
        for column in columns
        if column not in dataframe.columns
    ]

    if missing_columns:
        raise DataValidationError(
            f"Columns not found in dataset: {missing_columns}"
        )

    return dataframe.loc[:, columns].copy()
