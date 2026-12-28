"""Dataset sorting operations."""

import pandas as pd

from ..exceptions import DataValidationError


def sort_dataframe(
    dataframe: pd.DataFrame,
    columns: list[str],
    ascending: bool | list[bool] = True,
) -> pd.DataFrame:
    """Sort dataset rows using one or more columns."""

    if not isinstance(dataframe, pd.DataFrame):
        raise DataValidationError(
            "Input must be a Pandas DataFrame."
        )

    if not isinstance(columns, list) or not columns:
        raise DataValidationError(
            "Columns must be provided as a non-empty list."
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

    if isinstance(ascending, bool):
        pass

    elif isinstance(ascending, list):
        if len(ascending) != len(columns):
            raise DataValidationError(
                "Ascending list length must match the number of columns."
            )

        if not all(isinstance(order, bool) for order in ascending):
            raise DataValidationError(
                "Every sorting direction must be a boolean."
            )

    else:
        raise DataValidationError(
            "Ascending must be a boolean or a list of booleans."
        )

    return dataframe.sort_values(
        by=columns,
        ascending=ascending,
    ).copy()
