"""Dataset filtering operations."""

import pandas as pd

from ..exceptions import DataValidationError


def filter_dataframe(
    dataframe: pd.DataFrame,
    condition: pd.Series,
) -> pd.DataFrame:
    """Filter dataset rows using a Boolean condition."""

    if not isinstance(dataframe, pd.DataFrame):
        raise DataValidationError(
            "Input must be a Pandas DataFrame."
        )

    if not isinstance(condition, pd.Series):
        raise DataValidationError(
            "Filtering condition must be a Pandas Series."
        )

    if not pd.api.types.is_bool_dtype(condition.dtype):
        raise DataValidationError(
            "Filtering condition must contain Boolean values."
        )

    if not condition.index.equals(dataframe.index):
        raise DataValidationError(
            "Filtering condition index must match DataFrame index."
        )

    if condition.isna().any():
        raise DataValidationError(
            "Filtering condition cannot contain missing values."
        )

    return dataframe.loc[condition].copy()
