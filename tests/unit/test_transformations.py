"""Unit tests for dataset transformations."""

import pandas as pd
import pytest

from dataproc import DataValidationError
from dataproc.transformations.column_selection import select_columns
from dataproc.transformations.column_transformation import transform_column
from dataproc.transformations.filtering import filter_dataframe
from dataproc.transformations.sorting import sort_dataframe


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame(
        {
            "name": ["Alice", "Bob", "Charlie"],
            "age": [25, 30, 35],
            "score": [85.5, 90.0, 78.5],
        }
    )


def test_filter_dataframe_returns_matching_rows(sample_dataframe):
    result = filter_dataframe(
        sample_dataframe,
        sample_dataframe["age"] > 25,
    )

    assert result["name"].tolist() == ["Bob", "Charlie"]


def test_filter_dataframe_returns_independent_copy(sample_dataframe):
    result = filter_dataframe(sample_dataframe, sample_dataframe["age"] > 25)
    result.loc[1, "age"] = 99

    assert sample_dataframe.loc[1, "age"] == 30


def test_filter_dataframe_rejects_non_dataframe():
    with pytest.raises(DataValidationError, match="Pandas DataFrame"):
        filter_dataframe([1, 2], pd.Series([True, False]))


def test_filter_dataframe_rejects_non_series_condition(sample_dataframe):
    with pytest.raises(DataValidationError, match="Pandas Series"):
        filter_dataframe(sample_dataframe, [True, False, True])


def test_filter_dataframe_rejects_non_boolean_condition(sample_dataframe):
    with pytest.raises(DataValidationError, match="Boolean values"):
        filter_dataframe(sample_dataframe, sample_dataframe["age"])


def test_filter_dataframe_rejects_mismatched_condition_index(sample_dataframe):
    condition = pd.Series(
        [True, False, True],
        index=[10, 11, 12],
    )

    with pytest.raises(DataValidationError, match="index must match"):
        filter_dataframe(sample_dataframe, condition)


def test_filter_dataframe_rejects_missing_condition_values(sample_dataframe):
    condition = pd.Series([True, None, False], dtype="boolean")

    with pytest.raises(DataValidationError, match="missing values"):
        filter_dataframe(sample_dataframe, condition)


def test_select_columns_returns_requested_columns(sample_dataframe):
    result = select_columns(sample_dataframe, ["name", "age"])

    assert result.columns.tolist() == ["name", "age"]


def test_select_columns_returns_independent_copy(sample_dataframe):
    result = select_columns(sample_dataframe, ["age"])
    result.loc[0, "age"] = 99

    assert sample_dataframe.loc[0, "age"] == 25


@pytest.mark.parametrize(
    "columns",
    ["age", [], ["age", "age"], [""]],
)
def test_select_columns_rejects_invalid_column_lists(sample_dataframe, columns):
    with pytest.raises(DataValidationError):
        select_columns(sample_dataframe, columns)


def test_select_columns_rejects_missing_column(sample_dataframe):
    with pytest.raises(DataValidationError, match="not found"):
        select_columns(sample_dataframe, ["salary"])


def test_sort_dataframe_ascending(sample_dataframe):
    result = sort_dataframe(sample_dataframe, ["age"])

    assert result["age"].tolist() == [25, 30, 35]


def test_sort_dataframe_descending(sample_dataframe):
    result = sort_dataframe(sample_dataframe, ["age"], ascending=False)

    assert result["age"].tolist() == [35, 30, 25]


def test_sort_dataframe_supports_multiple_sorting_directions(sample_dataframe):
    dataframe = pd.DataFrame(
        {
            "group": ["A", "A", "B", "B"],
            "score": [80, 90, 70, 60],
        }
    )

    result = sort_dataframe(
        dataframe,
        ["group", "score"],
        ascending=[True, False],
    )

    assert result["score"].tolist() == [90, 80, 70, 60]


def test_sort_dataframe_rejects_empty_columns(sample_dataframe):
    with pytest.raises(DataValidationError, match="non-empty list"):
        sort_dataframe(sample_dataframe, [])


def test_sort_dataframe_rejects_duplicate_columns(sample_dataframe):
    with pytest.raises(DataValidationError, match="Duplicate"):
        sort_dataframe(sample_dataframe, ["age", "age"])


def test_sort_dataframe_rejects_missing_column(sample_dataframe):
    with pytest.raises(DataValidationError, match="not found"):
        sort_dataframe(sample_dataframe, ["salary"])


def test_sort_dataframe_rejects_invalid_ascending_list(sample_dataframe):
    with pytest.raises(DataValidationError, match="length must match"):
        sort_dataframe(sample_dataframe, ["age", "score"], ascending=[True])


def test_sort_dataframe_rejects_non_boolean_sorting_direction(sample_dataframe):
    with pytest.raises(DataValidationError, match="must be a boolean"):
        sort_dataframe(sample_dataframe, ["age"], ascending=[1])


def test_sort_dataframe_rejects_invalid_ascending_type(sample_dataframe):
    with pytest.raises(DataValidationError, match="Ascending must be"):
        sort_dataframe(sample_dataframe, ["age"], ascending="yes")


def test_scalar_transform_updates_existing_column(sample_dataframe):
    result = transform_column(
        sample_dataframe,
        "age",
        lambda value: value * 2,
    )

    assert result["age"].tolist() == [50, 60, 70]


def test_scalar_transform_creates_new_column(sample_dataframe):
    result = transform_column(
        sample_dataframe,
        "age",
        lambda value: value * 2,
        new_column="double_age",
    )

    assert result["double_age"].tolist() == [50, 60, 70]
    assert "double_age" not in sample_dataframe.columns


def test_vectorized_transform_creates_new_column(sample_dataframe):
    result = transform_column(
        sample_dataframe,
        "age",
        lambda values: values * 2,
        new_column="double_age",
        vectorized=True,
    )

    assert result["double_age"].tolist() == [50, 60, 70]


def test_transform_column_rejects_missing_column(sample_dataframe):
    with pytest.raises(DataValidationError, match="not found"):
        transform_column(sample_dataframe, "salary", lambda value: value)


def test_transform_column_rejects_non_callable(sample_dataframe):
    with pytest.raises(DataValidationError, match="callable"):
        transform_column(sample_dataframe, "age", 123)


def test_transform_column_rejects_invalid_vectorized_type(sample_dataframe):
    with pytest.raises(DataValidationError, match="must be a boolean"):
        transform_column(
            sample_dataframe,
            "age",
            lambda value: value,
            vectorized="yes",
        )


def test_transform_column_rejects_existing_new_column(sample_dataframe):
    with pytest.raises(DataValidationError, match="already exists"):
        transform_column(
            sample_dataframe,
            "age",
            lambda value: value,
            new_column="name",
        )


def test_vectorized_transform_rejects_non_series_result(sample_dataframe):
    with pytest.raises(DataValidationError, match="Pandas Series"):
        transform_column(
            sample_dataframe,
            "age",
            lambda values: values.tolist(),
            vectorized=True,
        )


def test_vectorized_transform_rejects_changed_index(sample_dataframe):
    with pytest.raises(DataValidationError, match="preserve the Series index"):
        transform_column(
            sample_dataframe,
            "age",
            lambda values: pd.Series(values.to_numpy(), index=[10, 11, 12]),
            vectorized=True,
        )
