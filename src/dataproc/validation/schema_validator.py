"""Schema validation for structured datasets."""

import pandas as pd
from pandas.api.types import is_numeric_dtype

from ..core.schema import DataSchema
from ..exceptions import DataValidationError


def validate_schema(
    dataframe: pd.DataFrame,
    schema: DataSchema,
) -> None:
    """Validate dataset structure, types, nulls, and value constraints."""

    missing_columns = [
        column.name
        for column in schema.columns
        if column.required and column.name not in dataframe.columns
    ]

    if missing_columns:
        raise DataValidationError(
            f"Missing required columns: {missing_columns}"
        )

    invalid_types = {
        column.name: {
            "expected": column.dtype,
            "actual": str(dataframe[column.name].dtype),
        }
        for column in schema.columns
        if column.name in dataframe.columns
        and str(dataframe[column.name].dtype) != column.dtype
    }

    if invalid_types:
        raise DataValidationError(
            f"Column data type mismatch: {invalid_types}"
        )

    invalid_nulls = {
        column.name: int(dataframe[column.name].isna().sum())
        for column in schema.columns
        if column.name in dataframe.columns
        and not column.nullable
        and dataframe[column.name].isna().any()
    }

    if invalid_nulls:
        raise DataValidationError(
            f"Null values found in non-nullable columns: {invalid_nulls}"
        )

    expected_columns = {
        column.name for column in schema.columns
    }

    extra_columns = [
        column
        for column in dataframe.columns
        if column not in expected_columns
    ]

    if extra_columns and not schema.allow_extra_columns:
        raise DataValidationError(
            f"Unexpected columns found: {extra_columns}"
        )

    constrained_columns = [
        column
        for column in schema.columns
        if column.name in dataframe.columns
        and (
            column.min_value is not None
            or column.max_value is not None
        )
    ]

    non_numeric_columns = [
        column.name
        for column in constrained_columns
        if not is_numeric_dtype(dataframe[column.name].dtype)
    ]

    if non_numeric_columns:
        raise DataValidationError(
            f"Numeric constraints require numeric columns: "
            f"{non_numeric_columns}"
        )

    below_minimum = {
        column.name: dataframe.loc[
            dataframe[column.name] < column.min_value,
            column.name,
        ].tolist()
        for column in constrained_columns
        if column.min_value is not None
        and (dataframe[column.name] < column.min_value).any()
    }

    above_maximum = {
        column.name: dataframe.loc[
            dataframe[column.name] > column.max_value,
            column.name,
        ].tolist()
        for column in constrained_columns
        if column.max_value is not None
        and (dataframe[column.name] > column.max_value).any()
    }

    if below_minimum:
        raise DataValidationError(
            f"Values below minimum constraints: {below_minimum}"
        )

    if above_maximum:
        raise DataValidationError(
            f"Values above maximum constraints: {above_maximum}"
        )
