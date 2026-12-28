"""Column transformation operations."""

from collections.abc import Callable

import pandas as pd

from ..exceptions import DataValidationError


def transform_column(
    dataframe: pd.DataFrame,
    column: str,
    transformation: Callable,
    new_column: str | None = None,
    vectorized: bool = False,
) -> pd.DataFrame:
    """Transform a column using scalar or vectorized processing.

    Scalar mode applies the callable to individual values.
    Vectorized mode passes the complete Pandas Series to the callable.
    """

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

    if not isinstance(vectorized, bool):
        raise DataValidationError(
            "Vectorized must be a boolean."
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

    result = dataframe.copy()

    if vectorized:
        transformed = transformation(result[column])

        if not isinstance(transformed, pd.Series):
            raise DataValidationError(
                "Vectorized transformation must return a Pandas Series."
            )

        if not transformed.index.equals(result.index):
            raise DataValidationError(
                "Vectorized transformation must preserve the Series index."
            )
    else:
        transformed = result[column].apply(transformation)

    target_column = new_column if new_column is not None else column
    result[target_column] = transformed

    return result
