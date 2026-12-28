"""Benchmark core data processing operations."""

import argparse
import csv
import platform
import tempfile
import time
import tracemalloc
from pathlib import Path
from typing import Callable

import pandas as pd

from dataproc import Dataset


def create_csv(path: Path, rows: int) -> None:
    """Generate a CSV dataset without building it in memory."""

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["id", "value", "category"])

        for index in range(rows):
            writer.writerow(
                [
                    index,
                    index % 10000,
                    f"category_{index % 10}",
                ]
            )


def measure(
    name: str,
    operation: Callable[[], int],
) -> dict[str, float | int | str]:
    """Measure execution time and peak traced memory."""

    tracemalloc.start()
    tracemalloc.reset_peak()

    start_time = time.perf_counter()
    processed_rows = operation()
    elapsed_time = time.perf_counter() - start_time

    _, peak_memory = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    rows_per_second = (
        processed_rows / elapsed_time if elapsed_time > 0 else 0
    )

    return {
        "name": name,
        "rows": processed_rows,
        "seconds": elapsed_time,
        "rows_per_second": rows_per_second,
        "peak_memory_mb": peak_memory / (1024 * 1024),
    }


def benchmark_full_csv_load(path: Path) -> int:
    """Measure loading the complete CSV file."""

    dataset = Dataset.from_csv(path)
    return len(dataset._dataframe)


def benchmark_streaming(path: Path, chunk_size: int) -> int:
    """Measure incremental CSV processing."""

    total_rows = 0

    for batch in Dataset.stream(
        path,
        file_format="csv",
        chunk_size=chunk_size,
    ):
        total_rows += len(batch)

    return total_rows


def benchmark_batch_processing(
    dataframe: pd.DataFrame,
    batch_size: int,
) -> int:
    """Measure in-memory batch iteration."""

    dataset = Dataset(dataframe)
    total_rows = 0

    for batch in dataset.iter_batches(batch_size=batch_size):
        total_rows += len(batch)

    return total_rows


def benchmark_filtering(dataframe: pd.DataFrame) -> int:
    """Measure dataset filtering."""

    dataset = Dataset(dataframe)
    filtered = dataset.filter(dataset._dataframe["value"] >= 5000)

    return len(filtered._dataframe)


def benchmark_sorting(dataframe: pd.DataFrame) -> int:
    """Measure dataset sorting."""

    dataset = Dataset(dataframe)
    sorted_dataset = dataset.sort(["value"])

    return len(sorted_dataset._dataframe)


def benchmark_transformation(
    dataframe: pd.DataFrame,
    vectorized: bool = False,
) -> int:
    """Measure scalar or vectorized column transformation."""

    dataset = Dataset(dataframe)
    transformed = dataset.transform(
        "value",
        lambda values: values * 2,
        new_column="doubled_value",
        vectorized=vectorized,
    )

    return len(transformed._dataframe)


def print_results(results: list[dict[str, float | int | str]]) -> None:
    """Display benchmark results in a readable table."""

    print("\nBENCHMARK RESULTS")
    print("-" * 100)
    print(
        f"{'Operation':<25}"
        f"{'Rows':>12}"
        f"{'Time (s)':>14}"
        f"{'Rows/sec':>18}"
        f"{'Peak traced MB':>20}"
    )
    print("-" * 100)

    for result in results:
        print(
            f"{result['name']:<25}"
            f"{result['rows']:>12,}"
            f"{result['seconds']:>14.4f}"
            f"{result['rows_per_second']:>18,.2f}"
            f"{result['peak_memory_mb']:>20.2f}"
        )

    print("-" * 100)


def main() -> None:
    """Run the processing benchmarks."""

    parser = argparse.ArgumentParser(
        description="Benchmark dataproc processing performance."
    )
    parser.add_argument(
        "--rows",
        type=int,
        default=100_000,
        help="Number of rows to benchmark (default: 100000).",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=5_000,
        help="Streaming and batch chunk size (default: 5000).",
    )
    args = parser.parse_args()

    if args.rows <= 0 or args.chunk_size <= 0:
        parser.error("--rows and --chunk-size must be positive integers.")

    print("HIGH-PERFORMANCE DATA PROCESSING FRAMEWORK")
    print(f"Python: {platform.python_version()}")
    print(f"Pandas: {pd.__version__}")
    print(f"Rows: {args.rows:,}")
    print(f"Chunk size: {args.chunk_size:,}")

    dataframe = pd.DataFrame(
        {
            "id": range(args.rows),
            "value": [index % 10000 for index in range(args.rows)],
            "category": [
                f"category_{index % 10}"
                for index in range(args.rows)
            ],
        }
    )

    results = []

    with tempfile.TemporaryDirectory() as temporary_directory:
        csv_path = Path(temporary_directory) / "benchmark_data.csv"
        create_csv(csv_path, args.rows)

        operations = [
            (
                "Full CSV Load",
                lambda: benchmark_full_csv_load(csv_path),
            ),
            (
                "CSV Streaming",
                lambda: benchmark_streaming(
                    csv_path,
                    args.chunk_size,
                ),
            ),
            (
                "Batch Processing",
                lambda: benchmark_batch_processing(
                    dataframe,
                    args.chunk_size,
                ),
            ),
            (
                "Filtering",
                lambda: benchmark_filtering(dataframe),
            ),
            (
                "Sorting",
                lambda: benchmark_sorting(dataframe),
            ),
            (
                "Scalar Transformation",
                lambda: benchmark_transformation(
                    dataframe,
                    vectorized=False,
                ),
            ),
            (
                "Vectorized Transformation",
                lambda: benchmark_transformation(
                    dataframe,
                    vectorized=True,
                ),
            ),
        ]

        for name, operation in operations:
            print(f"\nBenchmarking: {name}")
            results.append(measure(name, operation))

    print_results(results)

    print(
        "\nNote: Peak traced memory is measured with Python tracemalloc. "
        "It may not include all memory allocated internally by "
        "NumPy, Pandas, or PyArrow."
    )


if __name__ == "__main__":
    main()
