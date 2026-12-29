"""Unit tests for schema definitions and validation."""

import pandas as pd
import pytest

from dataproc import (
    ColumnSchema,
    DataConfigurationError,
    DataSchema,
    DataValidationError,
)
from dataproc.validation.schema_validator import validate_schema


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame(
        {
            "name": ["Alice", "Bob", "Charlie"],
            "age": [25, 30, 35],
            "score": [85.5, 90.0, 78.5],
        }
    )


def test_column_schema_accepts_valid_configuration():
    column = ColumnSchema(
        name="age",
        dtype="int64",
        required=True,
        nullable=False,
        min_value=0,
        max_value=100,
    )

    assert column.name == "age"
    assert column.dtype == "int64"


@pytest.mark.parametrize(
    "kwargs",
    [
        {"name": "", "dtype": "int64"},
        {"name": "age", "dtype": ""},
        {"name": "age", "dtype": "int64", "required": "yes"},
        {"name": "age", "dtype": "int64", "nullable": 1},
        {"name": "age", "dtype": "int64", "min_value": True},
        {"name": "age", "dtype": "int64", "max_value": float("inf")},
        {"name": "age", "dtype": "int64", "min_value": 10, "max_value": 5},
    ],
)
def test_column_schema_rejects_invalid_configuration(kwargs):
    with pytest.raises(DataConfigurationError):
        ColumnSchema(**kwargs)


def test_data_schema_accepts_valid_configuration():
    schema = DataSchema(
        columns=[ColumnSchema(name="age", dtype="int64")],
        allow_extra_columns=False,
    )

    assert len(schema.columns) == 1
    assert schema.allow_extra_columns is False


@pytest.mark.parametrize(
    "columns",
    [
        "age",
        [1, 2],
        [
            ColumnSchema(name="age", dtype="int64"),
            ColumnSchema(name="age", dtype="int64"),
        ],
    ],
)
def test_data_schema_rejects_invalid_columns(columns):
    with pytest.raises(DataConfigurationError):
        DataSchema(columns=columns)


def test_data_schema_rejects_non_boolean_extra_column_setting():
    with pytest.raises(DataConfigurationError):
        DataSchema(columns=[], allow_extra_columns="yes")


def test_validate_schema_accepts_valid_dataframe(sample_dataframe):
    schema = DataSchema(
        columns=[
            ColumnSchema(name="name", dtype="str"),
            ColumnSchema(name="age", dtype="int64", min_value=0, max_value=100),
            ColumnSchema(name="score", dtype="float64"),
        ]
    )

    validate_schema(sample_dataframe, schema)


def test_validate_schema_allows_extra_columns_by_default(sample_dataframe):
    schema = DataSchema(
        columns=[
            ColumnSchema(name="age", dtype="int64"),
        ]
    )

    validate_schema(sample_dataframe, schema)


def test_validate_schema_rejects_missing_required_column(sample_dataframe):
    schema = DataSchema(
        columns=[
            ColumnSchema(name="salary", dtype="int64"),
        ]
    )

    with pytest.raises(DataValidationError, match="Missing required columns"):
        validate_schema(sample_dataframe, schema)


def test_validate_schema_allows_missing_optional_column(sample_dataframe):
    schema = DataSchema(
        columns=[
            ColumnSchema(name="salary", dtype="int64", required=False),
        ]
    )

    validate_schema(sample_dataframe, schema)


def test_validate_schema_rejects_incorrect_dtype(sample_dataframe):
    schema = DataSchema(
        columns=[
            ColumnSchema(name="age", dtype="float64"),
        ]
    )

    with pytest.raises(DataValidationError, match="data type mismatch"):
        validate_schema(sample_dataframe, schema)


def test_validate_schema_rejects_null_in_non_nullable_column():
    dataframe = pd.DataFrame({"age": pd.Series([25, None], dtype="Int64")})
    schema = DataSchema(
        columns=[
            ColumnSchema(name="age", dtype="Int64", nullable=False),
        ]
    )

    with pytest.raises(DataValidationError, match="Null values"):
        validate_schema(dataframe, schema)


def test_validate_schema_allows_null_in_nullable_column():
    dataframe = pd.DataFrame({"age": pd.Series([25, None], dtype="Int64")})
    schema = DataSchema(
        columns=[
            ColumnSchema(name="age", dtype="Int64", nullable=True),
        ]
    )

    validate_schema(dataframe, schema)


def test_validate_schema_rejects_extra_columns_when_disabled(sample_dataframe):
    schema = DataSchema(
        columns=[ColumnSchema(name="age", dtype="int64")],
        allow_extra_columns=False,
    )

    with pytest.raises(DataValidationError, match="Unexpected columns"):
        validate_schema(sample_dataframe, schema)


def test_validate_schema_rejects_non_numeric_constraint_column():
    dataframe = pd.DataFrame({"age": ["25", "30"]})
    schema = DataSchema(
        columns=[
            ColumnSchema(name="age", dtype="str", min_value=0),
        ]
    )

    with pytest.raises(DataValidationError, match="require numeric columns"):
        validate_schema(dataframe, schema)


def test_validate_schema_rejects_values_below_minimum(sample_dataframe):
    schema = DataSchema(
        columns=[
            ColumnSchema(name="age", dtype="int64", min_value=26),
        ]
    )

    with pytest.raises(DataValidationError, match="below minimum"):
        validate_schema(sample_dataframe, schema)


def test_validate_schema_rejects_values_above_maximum(sample_dataframe):
    schema = DataSchema(
        columns=[
            ColumnSchema(name="age", dtype="int64", max_value=34),
        ]
    )

    with pytest.raises(DataValidationError, match="above maximum"):
        validate_schema(sample_dataframe, schema)
