"""Unit tests for the Dataset interface."""

import pandas as pd
import pytest

from dataproc import (
    ColumnSchema,
    DataSchema,
    Dataset,
    DataValidationError,
    FrameworkConfig,
)


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame(
        {
            "name": ["Alice", "Bob", "Charlie"],
            "age": [25, 30, 35],
            "score": [85.5, 90.0, 78.5],
        }
    )


def test_dataset_initialization_creates_independent_copy(sample_dataframe):
    dataset = Dataset(sample_dataframe)
    sample_dataframe.loc[0, "age"] = 99

    assert dataset.dataframe.loc[0, "age"] == 25


def test_dataset_rejects_non_dataframe_input():
    with pytest.raises(DataValidationError):
        Dataset([1, 2, 3])


def test_dataframe_property_returns_independent_copy(sample_dataframe):
    dataset = Dataset(sample_dataframe)
    returned_dataframe = dataset.dataframe
    returned_dataframe.loc[0, "age"] = 99

    assert dataset.dataframe.loc[0, "age"] == 25


def test_validate_returns_same_dataset(sample_dataframe):
    dataset = Dataset(sample_dataframe)
    schema = DataSchema(
        columns=[
            ColumnSchema(
                name="age",
                dtype="int64",
                min_value=0,
                max_value=100,
            )
        ]
    )

    assert dataset.validate(schema) is dataset


def test_filter_returns_filtered_dataset(sample_dataframe):
    dataset = Dataset(sample_dataframe)
    result = dataset.filter(dataset.dataframe["age"] > 25)

    assert len(result.dataframe) == 2
    assert result.dataframe["name"].tolist() == ["Bob", "Charlie"]


def test_select_returns_selected_columns(sample_dataframe):
    dataset = Dataset(sample_dataframe)
    result = dataset.select(["name", "age"])

    assert result.dataframe.columns.tolist() == ["name", "age"]


def test_sort_returns_sorted_dataset(sample_dataframe):
    dataset = Dataset(sample_dataframe)
    result = dataset.sort(["age"], ascending=False)

    assert result.dataframe["age"].tolist() == [35, 30, 25]


def test_scalar_transform_creates_new_column(sample_dataframe):
    dataset = Dataset(sample_dataframe)
    result = dataset.transform(
        "age",
        lambda value: value * 2,
        new_column="double_age",
    )

    assert result.dataframe["double_age"].tolist() == [50, 60, 70]


def test_vectorized_transform_creates_new_column(sample_dataframe):
    dataset = Dataset(sample_dataframe)
    result = dataset.transform(
        "age",
        lambda values: values * 2,
        new_column="double_age",
        vectorized=True,
    )

    assert result.dataframe["double_age"].tolist() == [50, 60, 70]


def test_iter_batches_respects_batch_size(sample_dataframe):
    dataset = Dataset(sample_dataframe)
    batches = list(dataset.iter_batches(batch_size=2))

    assert [len(batch) for batch in batches] == [2, 1]


def test_iter_batches_respects_framework_config(sample_dataframe):
    dataset = Dataset(sample_dataframe)
    config = FrameworkConfig(batch_size=1)

    batches = list(dataset.iter_batches(config=config))

    assert [len(batch) for batch in batches] == [1, 1, 1]


def test_validate_rejects_missing_required_column(sample_dataframe):
    dataset = Dataset(sample_dataframe)
    schema = DataSchema(
        columns=[
            ColumnSchema(name="salary", dtype="int64"),
        ]
    )

    with pytest.raises(DataValidationError, match="Missing required columns"):
        dataset.validate(schema)


def test_validate_rejects_incorrect_column_type(sample_dataframe):
    dataset = Dataset(sample_dataframe)
    schema = DataSchema(
        columns=[
            ColumnSchema(name="age", dtype="float64"),
        ]
    )

    with pytest.raises(DataValidationError, match="data type mismatch"):
        dataset.validate(schema)
