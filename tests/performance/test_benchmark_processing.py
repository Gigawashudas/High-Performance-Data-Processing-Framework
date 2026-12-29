"""Performance benchmark functionality tests."""

import pandas as pd

from benchmarks.benchmark_processing import (
    benchmark_batch_processing,
    benchmark_filtering,
    benchmark_full_csv_load,
    benchmark_sorting,
    benchmark_streaming,
    benchmark_transformation,
    create_csv,
    measure,
)


def sample_dataframe():
    return pd.DataFrame(
        {
            "id": range(10),
            "value": [index * 1000 for index in range(10)],
            "category": [f"category_{index % 2}" for index in range(10)],
        }
    )


def test_create_csv_generates_requested_rows(tmp_path):
    path = tmp_path / "sample.csv"

    create_csv(path, rows=10)

    dataframe = pd.read_csv(path)

    assert len(dataframe) == 10
    assert dataframe.columns.tolist() == ["id", "value", "category"]


def test_benchmark_full_csv_load_counts_rows(tmp_path):
    path = tmp_path / "sample.csv"
    create_csv(path, rows=10)

    assert benchmark_full_csv_load(path) == 10


def test_benchmark_streaming_counts_all_rows(tmp_path):
    path = tmp_path / "sample.csv"
    create_csv(path, rows=10)

    assert benchmark_streaming(path, chunk_size=3) == 10


def test_benchmark_batch_processing_counts_all_rows():
    dataframe = sample_dataframe()

    assert benchmark_batch_processing(dataframe, batch_size=3) == 10


def test_benchmark_filtering_returns_filtered_row_count():
    dataframe = sample_dataframe()

    assert benchmark_filtering(dataframe) == 5


def test_benchmark_sorting_preserves_row_count():
    dataframe = sample_dataframe()

    assert benchmark_sorting(dataframe) == 10


def test_benchmark_scalar_transformation_preserves_row_count():
    dataframe = sample_dataframe()

    assert benchmark_transformation(dataframe, vectorized=False) == 10


def test_benchmark_vectorized_transformation_preserves_row_count():
    dataframe = sample_dataframe()

    assert benchmark_transformation(dataframe, vectorized=True) == 10


def test_measure_returns_expected_result_structure():
    result = measure("Sample operation", lambda: 100)

    assert result["name"] == "Sample operation"
    assert result["rows"] == 100
    assert result["seconds"] >= 0
    assert result["rows_per_second"] >= 0
    assert result["peak_memory_mb"] >= 0
