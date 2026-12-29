# High-Performance Data Processing Framework

A modular Python framework for loading, validating, transforming, and processing datasets efficiently. The framework provides a unified Dataset API, configurable batch processing, memory-efficient file streaming, and reusable streaming pipelines.

## Features

- **Data Loading:** Load CSV, JSON, and Parquet datasets.
- **Schema Validation:** Define data schemas and validate DataFrame structures.
- **Data Transformation:** Filter rows, select columns, sort records, and transform column values.
- **Batch Processing:** Divide in-memory datasets into configurable batches.
- **Memory-Efficient Streaming:** Process CSV, JSON Lines, and Parquet files incrementally.
- **Streaming Pipelines:** Apply multiple processing functions sequentially to streamed batches.
- **Unified Dataset API:** Access common dataset operations through one interface.

## Requirements

- Python 3.12 or later
- Pandas 3.x
- PyArrow 25.x to 27.x

## Installation

Clone the repository:

```bash
git clone https://github.com/Gigawashudas/High-Performance-Data-Processing-Framework.git
cd High-Performance-Data-Processing-Framework
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the framework in editable mode:

```bash
pip install -e .
```

For development dependencies:

```bash
pip install -e ".[dev]"
```

## Public API

The main processing components are available directly from the `dataproc` package:

```python
from dataproc import (
    BatchProcessor,
    ColumnSchema,
    DataSchema,
    Dataset,
    StreamingPipeline,
    StreamingProcessor,
)
```

The package version is available through:

```python
from dataproc import __version__

print(__version__)
```

## Loading Datasets

The Dataset API supports CSV, JSON, and Parquet files.

```python
from dataproc import Dataset

csv_dataset = Dataset.from_csv("data.csv")
json_dataset = Dataset.from_json("data.json")
parquet_dataset = Dataset.from_parquet("data.parquet")
```

CSV loading also supports a custom delimiter and header configuration:

```python
dataset = Dataset.from_csv(
    "data.csv",
    delimiter=",",
    has_header=True,
)
```

Access the underlying data through the DataFrame property:

```python
dataframe = csv_dataset.dataframe
print(dataframe.head())
```

The property returns an independent copy of the dataset DataFrame.

## Data Transformation

Dataset transformations return new Dataset instances.

```python
from dataproc import Dataset

dataset = Dataset.from_csv("data.csv")

filtered = dataset.filter(
    dataset.dataframe["age"] >= 18
)

selected = filtered.select(["name", "age"])

sorted_dataset = selected.sort(
    ["age"],
    ascending=False,
)

transformed = sorted_dataset.transform(
    "age",
    lambda value: value * 2,
    new_column="doubled_age",
)
```

Available operations:

- `filter(condition)` filters rows using a Boolean condition.
- `select(columns)` selects specified columns.
- `sort(columns, ascending=True)` sorts records.
- `transform(column, transformation, new_column=None, vectorized=False)` transforms column values using scalar or vectorized processing.

## Schema Validation

The framework provides `ColumnSchema` and `DataSchema` for defining and validating dataset schemas.

```python
from dataproc import ColumnSchema, DataSchema, Dataset

dataset = Dataset.from_csv("data.csv")

schema = DataSchema(
    columns=[
        ColumnSchema(name="name", dtype="object"),
        ColumnSchema(name="age", dtype="int64"),
    ]
)

dataset.validate(schema)
```

The schema definitions should match the actual column names and data types of the dataset.

## Batch Processing

Batch processing divides an in-memory DataFrame into smaller DataFrame objects.

```python
from dataproc import Dataset

dataset = Dataset.from_csv("data.csv")

for batch in dataset.iter_batches(batch_size=1000):
    print(batch)
```

The standalone BatchProcessor is also available:

```python
from dataproc import BatchProcessor

processor = BatchProcessor(
    dataframe=dataset.dataframe,
    batch_size=1000,
)

for batch in processor:
    print(batch)
```

Each batch is yielded independently instead of returning all batches as one collection.

## Memory-Efficient Streaming

StreamingProcessor reads supported files incrementally and yields DataFrame chunks.

### CSV Streaming

```python
from dataproc import StreamingProcessor

processor = StreamingProcessor(
    path="large_dataset.csv",
    file_format="csv",
    chunk_size=1000,
    delimiter=",",
    has_header=True,
)

for chunk in processor:
    print(chunk)
```

### JSON Lines Streaming

JSON streaming uses the JSON Lines format, where each non-empty line contains one JSON object.

```python
from dataproc import StreamingProcessor

processor = StreamingProcessor(
    path="large_dataset.jsonl",
    file_format="json",
    chunk_size=1000,
)

for chunk in processor:
    print(chunk)
```

Standard JSON objects and arrays can be loaded through `Dataset.from_json()`. The current streaming implementation specifically supports JSON Lines records.

### Parquet Streaming

```python
from dataproc import StreamingProcessor

processor = StreamingProcessor(
    path="large_dataset.parquet",
    file_format="parquet",
    chunk_size=1000,
)

for chunk in processor:
    print(chunk)
```

Parquet streaming uses PyArrow record batches.

### Dataset Streaming API

The Dataset class also exposes a convenient streaming interface:

```python
from dataproc import Dataset

for chunk in Dataset.stream(
    path="large_dataset.csv",
    file_format="csv",
    chunk_size=1000,
):
    print(chunk)
```

## Streaming Pipelines

StreamingPipeline applies processing functions to each incoming DataFrame batch sequentially.

```python
from dataproc import Dataset

pipeline = Dataset.stream_pipeline(
    path="large_dataset.csv",
    file_format="csv",
    chunk_size=1000,
    processors=[
        lambda dataframe: dataframe.dropna(),
        lambda dataframe: dataframe.sort_values("age"),
    ],
)

for processed_batch in pipeline:
    print(processed_batch)
```

Additional processing steps can be registered with `add_step()`:

```python
pipeline.add_step(
    lambda dataframe: dataframe.reset_index(drop=True)
)
```

Calling `run()` returns an iterator of processed DataFrame batches.

## Error Handling

The framework defines custom exceptions:

- `DataLoadingError`: Raised when a supported dataset cannot be loaded or streamed.
- `DataValidationError`: Raised when input data or processing configuration is invalid.

These exceptions can be imported from the package's exceptions module:

```python
from dataproc.exceptions import (
    DataLoadingError,
    DataValidationError,
)
```

## Project Structure

```text
High-Performance-Data-Processing-Framework/
├── src/
│   └── dataproc/
│       ├── __init__.py
│       ├── core/
│       │   ├── config.py
│       │   ├── dataset.py
│       │   └── schema.py
│       ├── execution/
│       │   ├── batch_processor.py
│       │   └── streaming_processor.py
│       ├── io/
│       │   ├── readers/
│       │   └── writers/
│       ├── monitoring/
│       ├── pipeline/
│       │   └── streaming_pipeline.py
│       ├── transformations/
│       ├── utils/
│       ├── validation/
│       └── exceptions.py
├── docs/
│   └── README.md
├── examples/
├── benchmarks/
├── pyproject.toml
└── README.md
```

## Development

The project uses a `src`-based Python package structure and setuptools as its build backend.

Development dependencies can be installed with:

```bash
pip install -e ".[dev]"
```

Detailed technical documentation is available in [docs/README.md](docs/README.md).

## Current Implementation Scope

The current implementation covers dataset loading, schema validation, transformations, batch processing, memory-efficient streaming, and streaming pipeline integration.

File writer implementations and performance monitoring are not documented as completed features.

## Performance Benchmarking

The benchmark suite evaluates CSV loading, streaming, batch processing, filtering, sorting, and column transformations.

### Benchmark Environment

- Python: 3.13.18
- Pandas: 3.1.2
- Dataset size: 1,000,000 rows
- Chunk size: 10,000 rows

### Running the Benchmark

    source .venv/bin/activate
    PYTHONPATH=src python benchmarks/benchmark_processing.py --rows 1000000 --chunk-size 10000

### Implemented Optimizations

- **Vectorized transformations:** Processes an entire Pandas Series instead of applying a Python callable individually to every value.
- **Reduced DataFrame copying:** Uses an internal owned-DataFrame constructor to avoid redundant copies during Dataset operations while preserving defensive copying in the public constructor.

### Vectorized Transformation Example

    vectorized = dataset.transform(
        "age",
        lambda values: values * 2,
        new_column="doubled_age",
        vectorized=True,
    )

Scalar mode applies the callable to individual values. Vectorized mode passes the complete Series to the callable and requires a Pandas Series with the original index.

### Final Benchmark Results

| Operation | Rows | Time (s) | Rows/sec | Peak Traced Memory (MB) |
|---|---:|---:|---:|---:|
| Full CSV Load | 1,000,000 | 5.6488 | 177,028.22 | 382.65 |
| CSV Streaming | 1,000,000 | 4.1183 | 242,819.67 | 4.62 |
| Batch Processing | 1,000,000 | 0.0071 | 140,715,413.95 | 15.62 |
| Filtering | 500,000 | 0.0078 | 63,906,265.41 | 35.30 |
| Sorting | 1,000,000 | 0.0414 | 24,158,698.13 | 54.37 |
| Scalar Transformation | 1,000,000 | 1.8099 | 552,509.76 | 145.70 |
| Vectorized Transformation | 1,000,000 | 0.0030 | 338,762,911.72 | 38.16 |

### Performance Highlights

- Vectorized transformation achieved approximately 613 times the throughput of scalar transformation in this benchmark.
- Vectorized transformation used approximately 54.5% less peak traced memory than the benchmark before the Dataset copy optimization.
- Filtering execution time decreased by approximately 52.4% after the Dataset copy optimization.
- Batch processing execution time decreased by approximately 38.3%.
- CSV streaming used 4.62 MB of peak traced memory compared with 382.65 MB for full CSV loading.

### Measurement Limitations

Peak memory is measured using Python tracemalloc. It may not capture all memory allocated internally by NumPy, Pandas, or PyArrow.

Benchmark results may vary depending on hardware and system load. These measurements represent the specified benchmark environment and are not universal performance guarantees.

## Structured Logging, Exception Handling and Configuration Validation

### Framework Configuration

The `FrameworkConfig` class provides immutable framework-wide settings:

- `batch_size`: Default batch processing size.
- `chunk_size`: Default streaming chunk size.
- `log_level`: Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`).
- `log_format`: Logging output format (`json` or `text`).

Configuration values are validated during initialization. Invalid settings raise `DataConfigurationError`.

Example:

    from dataproc import FrameworkConfig

    config = FrameworkConfig(
        batch_size=2000,
        chunk_size=5000,
        log_level="INFO",
        log_format="json",
    )

### Exception Handling

The framework provides a centralized exception hierarchy:

- `DataProcError`: Base exception for framework errors.
- `DataLoadingError`: Raised when dataset loading fails.
- `DataValidationError`: Raised when data validation fails.
- `DataConfigurationError`: Raised when configuration values are invalid.

`DataConfigurationError` also inherits from Python `ValueError` for compatibility.

### Structured Logging

The logging module provides:

- `JSONFormatter`: Formats log records as structured JSON.
- `get_logger()`: Creates loggers within the framework logger hierarchy.
- `configure_logging()`: Configures logging using framework settings.

JSON logs include timestamps, severity levels, logger names, messages, source locations, optional context, and exception details. Human-readable text logging is also supported.

Example:

    from dataproc import FrameworkConfig, configure_logging

    config = FrameworkConfig(
        log_level="INFO",
        log_format="json",
    )

    logger = configure_logging(config)
    logger.info("Framework initialized")

### Logging Integration

Logging is integrated into the main processing components:

- CSV, JSON, and Parquet readers.
- Batch processing.
- Streaming processing.
- Streaming pipelines.

The components record processing activity, successful operations, failures, and relevant execution context.

### Configuration Integration

Framework configuration can be supplied to:

- `BatchProcessor`
- `StreamingProcessor`
- `Dataset.iter_batches()`
- `Dataset.stream()`
- `Dataset.stream_pipeline()`

Explicit batch or chunk size arguments take precedence over configuration defaults.

### Reliability Improvements

These improvements provide consistent error reporting, centralized configuration validation, structured diagnostic information, and better visibility into data processing operations.

## Automated Testing and Code Quality

The project includes automated unit, integration, and performance-related tests.

### Test Organization

- `tests/unit/`: Tests individual framework components, including readers, schemas, transformations, configuration, logging, batch processing, and streaming.
- `tests/integration/`: Tests complete data processing workflows across framework components.
- `tests/performance/`: Tests benchmark functionality and performance measurement utilities.

### Running Tests

Run the complete test suite:

    python -m pytest

### Code Quality Checks

Run Ruff to check code quality and common Python issues:

    python -m ruff check .

### Continuous Integration

GitHub Actions automatically runs the test suite and Ruff checks when changes are pushed to the `main` branch or a pull request targets `main`.

Workflow configuration:

    .github/workflows/quality.yml

## Reproducible Examples

The `examples/` directory contains standalone workflows demonstrating the framework API.

Each example generates its own sample data and can be executed independently.

Run examples from the project root:

    PYTHONPATH=src python examples/01_basic_data_loading.py
    PYTHONPATH=src python examples/02_schema_validation.py
    PYTHONPATH=src python examples/03_data_transformations.py
    PYTHONPATH=src python examples/04_batch_processing.py
    PYTHONPATH=src python examples/05_streaming_processing.py
    PYTHONPATH=src python examples/06_streaming_pipeline.py
    PYTHONPATH=src python examples/07_structured_logging.py

See [examples/README.md](examples/README.md) for descriptions and execution instructions.
