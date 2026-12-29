"""Unit tests for dataset readers."""

import pandas as pd
import pytest

from dataproc import DataLoadingError
from dataproc.io.readers.csv_reader import read_csv
from dataproc.io.readers.json_reader import read_json
from dataproc.io.readers.parquet_reader import read_parquet


def test_read_csv_with_header(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("name,age\nAlice,25\nBob,30\n", encoding="utf-8")

    dataframe = read_csv(path)

    assert dataframe.columns.tolist() == ["name", "age"]
    assert dataframe["name"].tolist() == ["Alice", "Bob"]
    assert dataframe["age"].tolist() == ["25", "30"]


def test_read_csv_without_header(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("Alice,25\nBob,30\n", encoding="utf-8")

    dataframe = read_csv(path, has_header=False)

    assert dataframe.columns.tolist() == ["column_1", "column_2"]
    assert dataframe["column_1"].tolist() == ["Alice", "Bob"]


def test_read_csv_with_custom_delimiter(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("name;age\nAlice;25\n", encoding="utf-8")

    dataframe = read_csv(path, delimiter=";")

    assert dataframe.iloc[0].tolist() == ["Alice", "25"]


def test_read_csv_rejects_invalid_delimiter(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("name,age\nAlice,25\n", encoding="utf-8")

    with pytest.raises(DataLoadingError, match="exactly one character"):
        read_csv(path, delimiter="::")


def test_read_csv_rejects_missing_file(tmp_path):
    with pytest.raises(DataLoadingError, match="Unable to load CSV file"):
        read_csv(tmp_path / "missing.csv")


def test_read_json_with_single_dictionary(tmp_path):
    path = tmp_path / "data.json"
    path.write_text('{"name": "Alice", "age": 25}', encoding="utf-8")

    dataframe = read_json(path)

    assert len(dataframe) == 1
    assert dataframe.iloc[0]["name"] == "Alice"
    assert dataframe.iloc[0]["age"] == 25


def test_read_json_with_list_of_dictionaries(tmp_path):
    path = tmp_path / "data.json"
    path.write_text(
        '[{"name": "Alice", "age": 25}, {"name": "Bob", "age": 30}]',
        encoding="utf-8",
    )

    dataframe = read_json(path)

    assert len(dataframe) == 2
    assert dataframe["name"].tolist() == ["Alice", "Bob"]


@pytest.mark.parametrize("content", ["42", '"invalid"', "null", "true"])
def test_read_json_rejects_unsupported_structure(tmp_path, content):
    path = tmp_path / "data.json"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(DataLoadingError, match="Unsupported JSON structure"):
        read_json(path)


def test_read_json_rejects_list_with_non_dictionary_items(tmp_path):
    path = tmp_path / "data.json"
    path.write_text('[{"name": "Alice"}, 42]', encoding="utf-8")

    with pytest.raises(DataLoadingError, match="only dictionaries"):
        read_json(path)


def test_read_json_rejects_malformed_json(tmp_path):
    path = tmp_path / "data.json"
    path.write_text("{invalid json}", encoding="utf-8")

    with pytest.raises(DataLoadingError, match="Unable to load JSON file"):
        read_json(path)


def test_read_json_rejects_missing_file(tmp_path):
    with pytest.raises(DataLoadingError, match="Unable to load JSON file"):
        read_json(tmp_path / "missing.json")


def test_read_parquet_round_trip(tmp_path):
    path = tmp_path / "data.parquet"
    original = pd.DataFrame(
        {
            "name": ["Alice", "Bob"],
            "age": [25, 30],
        }
    )
    original.to_parquet(path, engine="pyarrow", index=False)

    result = read_parquet(path)

    pd.testing.assert_frame_equal(result, original)


def test_read_parquet_rejects_missing_file(tmp_path):
    with pytest.raises(DataLoadingError, match="Unable to load Parquet file"):
        read_parquet(tmp_path / "missing.parquet")
