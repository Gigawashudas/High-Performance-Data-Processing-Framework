"""Unit tests for memory-efficient streaming."""

import json

import pandas as pd
import pytest

from dataproc import (
    DataConfigurationError,
    DataLoadingError,
    DataValidationError,
    FrameworkConfig,
)
from dataproc.execution.streaming_processor import StreamingProcessor


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame(
        {
            "id": [1, 2, 3, 4, 5],
            "name": ["Alice", "Bob", "Charlie", "David", "Eve"],
        }
    )


def test_streaming_processor_uses_explicit_chunk_size(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("id,name\n1,Alice\n", encoding="utf-8")

    processor = StreamingProcessor(path, "csv", chunk_size=5)

    assert processor.chunk_size == 5


def test_streaming_processor_uses_framework_config(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("id,name\n1,Alice\n", encoding="utf-8")
    config = FrameworkConfig(chunk_size=2)

    processor = StreamingProcessor(path, "csv", config=config)

    assert processor.chunk_size == 2


def test_streaming_processor_rejects_invalid_config(tmp_path):
    path = tmp_path / "sample.csv"

    with pytest.raises(DataConfigurationError, match="FrameworkConfig"):
        StreamingProcessor(path, "csv", config="invalid")


@pytest.mark.parametrize("path", ["", "   ", None, 123])
def test_streaming_processor_rejects_invalid_path(path):
    with pytest.raises(DataValidationError, match="File path"):
        StreamingProcessor(path, "csv")


@pytest.mark.parametrize("file_format", ["xml", "txt", "", None])
def test_streaming_processor_rejects_unsupported_format(tmp_path, file_format):
    with pytest.raises(DataValidationError, match="File format"):
        StreamingProcessor(tmp_path / "sample.txt", file_format)


@pytest.mark.parametrize("chunk_size", [0, -1, True, False, 1.5, "2"])
def test_streaming_processor_rejects_invalid_chunk_size(tmp_path, chunk_size):
    with pytest.raises(DataValidationError, match="positive integer"):
        StreamingProcessor(tmp_path / "sample.csv", "csv", chunk_size=chunk_size)


@pytest.mark.parametrize("delimiter", ["", "::", None, 1])
def test_streaming_processor_rejects_invalid_delimiter(tmp_path, delimiter):
    with pytest.raises(DataValidationError, match="one character"):
        StreamingProcessor(tmp_path / "sample.csv", "csv", delimiter=delimiter)


@pytest.mark.parametrize("has_header", ["yes", 1, None])
def test_streaming_processor_rejects_invalid_header_option(tmp_path, has_header):
    with pytest.raises(DataValidationError, match="boolean"):
        StreamingProcessor(tmp_path / "sample.csv", "csv", has_header=has_header)


def test_stream_csv_yields_configured_chunks(tmp_path, sample_dataframe):
    path = tmp_path / "sample.csv"
    sample_dataframe.to_csv(path, index=False)

    processor = StreamingProcessor(path, "csv", chunk_size=2)
    chunks = list(processor)

    assert [len(chunk) for chunk in chunks] == [2, 2, 1]
    assert chunks[0].columns.tolist() == ["id", "name"]


def test_stream_csv_preserves_all_rows(tmp_path, sample_dataframe):
    path = tmp_path / "sample.csv"
    sample_dataframe.to_csv(path, index=False)

    processor = StreamingProcessor(path, "csv", chunk_size=2)
    combined = pd.concat(list(processor), ignore_index=True)

    expected = sample_dataframe.astype({"id": "str"})
    pd.testing.assert_frame_equal(combined, expected)


def test_stream_csv_without_header(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("1,Alice\n2,Bob\n3,Charlie\n", encoding="utf-8")

    processor = StreamingProcessor(
        path,
        "csv",
        chunk_size=2,
        has_header=False,
    )
    chunks = list(processor)

    assert [len(chunk) for chunk in chunks] == [2, 1]
    assert chunks[0].columns.tolist() == ["column_1", "column_2"]


def test_stream_csv_with_custom_delimiter(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("id;name\n1;Alice\n2;Bob\n", encoding="utf-8")

    processor = StreamingProcessor(
        path,
        "csv",
        chunk_size=1,
        delimiter=";",
    )
    chunks = list(processor)

    assert chunks[0].iloc[0].tolist() == ["1", "Alice"]


def test_stream_csv_handles_empty_file_without_header(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")

    processor = StreamingProcessor(path, "csv", has_header=False)

    assert list(processor) == []


def test_stream_csv_rejects_missing_file(tmp_path):
    processor = StreamingProcessor(tmp_path / "missing.csv", "csv")

    with pytest.raises(DataLoadingError, match="Unable to stream CSV"):
        list(processor)


def test_stream_json_yields_configured_chunks(tmp_path, sample_dataframe):
    path = tmp_path / "sample.jsonl"
    records = sample_dataframe.to_dict(orient="records")
    path.write_text(
        "\n".join(json.dumps(record) for record in records),
        encoding="utf-8",
    )

    processor = StreamingProcessor(path, "json", chunk_size=2)
    chunks = list(processor)

    assert [len(chunk) for chunk in chunks] == [2, 2, 1]


def test_stream_json_preserves_all_records(tmp_path, sample_dataframe):
    path = tmp_path / "sample.jsonl"
    records = sample_dataframe.to_dict(orient="records")
    path.write_text(
        "\n".join(json.dumps(record) for record in records),
        encoding="utf-8",
    )

    processor = StreamingProcessor(path, "json", chunk_size=2)
    combined = pd.concat(list(processor), ignore_index=True)

    pd.testing.assert_frame_equal(combined, sample_dataframe)


def test_stream_json_skips_blank_lines(tmp_path):
    path = tmp_path / "sample.jsonl"
    path.write_text(
        '{"id": 1}\n\n  \n{"id": 2}\n',
        encoding="utf-8",
    )

    processor = StreamingProcessor(path, "json", chunk_size=2)
    chunks = list(processor)

    assert len(chunks) == 1
    assert chunks[0]["id"].tolist() == [1, 2]


def test_stream_json_rejects_invalid_json(tmp_path):
    path = tmp_path / "invalid.jsonl"
    path.write_text('{"id": 1}\ninvalid\n', encoding="utf-8")

    processor = StreamingProcessor(path, "json")

    with pytest.raises(DataLoadingError, match="Invalid JSON at line 2"):
        list(processor)


@pytest.mark.parametrize("record", ["[1, 2]", "null", '"text"', "123"])
def test_stream_json_rejects_non_object_records(tmp_path, record):
    path = tmp_path / "invalid.jsonl"
    path.write_text(record + "\n", encoding="utf-8")

    processor = StreamingProcessor(path, "json")

    with pytest.raises(DataLoadingError, match="must be an object"):
        list(processor)


def test_stream_json_rejects_missing_file(tmp_path):
    processor = StreamingProcessor(tmp_path / "missing.jsonl", "json")

    with pytest.raises(DataLoadingError, match="Unable to stream JSON"):
        list(processor)


def test_stream_parquet_yields_configured_chunks(tmp_path, sample_dataframe):
    path = tmp_path / "sample.parquet"
    sample_dataframe.to_parquet(path, index=False)

    processor = StreamingProcessor(path, "parquet", chunk_size=2)
    chunks = list(processor)

    assert [len(chunk) for chunk in chunks] == [2, 2, 1]


def test_stream_parquet_preserves_all_rows(tmp_path, sample_dataframe):
    path = tmp_path / "sample.parquet"
    sample_dataframe.to_parquet(path, index=False)

    processor = StreamingProcessor(path, "parquet", chunk_size=2)
    combined = pd.concat(list(processor), ignore_index=True)

    pd.testing.assert_frame_equal(combined, sample_dataframe)


def test_stream_parquet_rejects_missing_file(tmp_path):
    processor = StreamingProcessor(tmp_path / "missing.parquet", "parquet")

    with pytest.raises(DataLoadingError, match="Unable to stream Parquet"):
        list(processor)
