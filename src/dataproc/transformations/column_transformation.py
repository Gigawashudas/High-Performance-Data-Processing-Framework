"""Column transformation operations."""

from collections.abc import Callable

import pandas as pd

from ..exceptions import DataValidationError


def transform_column(
    dataframe: pd.DataFrame,
    column: str,
    transformation: Callable,
    new_column: str | None = None,
) -> pd.DataFrame:
    """Transform an existing column or create a new column."""

    if not isinstance(dataframe, pd.DataFrame):
        raise DataValidationError(
            "Input must be a Pandas DataFrame."
        )

    if not isinstance(column, str) or not column.strip():
        raise DataValidationError(
            "Column name must be a non-empty string."
        )

    if column not in dataframe.columns:
        raise DataValidationError(
            f"Column '{column}' not found in dataset."
        )

    if not callable(transformation):
        raise DataValidationError(
            "Transformation must be a callable function."
        )

    if new_column is not None:
        if not isinstance(new_column, str) or not new_column.strip():
            raise DataValidationError(
                "New column name must be a non-empty string."
            )

        if new_column in dataframe.columns:
            raise DataValidationError(
                f"Column '{new_column}' already exists in dataset."
            )

    dataframe = dataframe.copy()

    if new_column is not None:
        dataframe[new_column] = dataframe[column].apply(
            transformation
        )
    else:
        dataframe[column] = dataframe[column].apply(
            transformation
        )

    return dataframe