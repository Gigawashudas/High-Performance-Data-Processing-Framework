# High-Performance Data Processing Framework

A modular Python framework for loading, validating, transforming, and processing datasets efficiently.

The framework provides a unified Dataset API, configurable batch processing, memory-efficient file streaming, and reusable streaming pipelines.

## Start Here

New to the framework? Begin with the [User Guide](docs/USER_GUIDE.md) for installation instructions, quick-start examples, and practical guidance.

For detailed technical information, explore:

- [API Reference](docs/API_REFERENCE.md)
- [Architecture Documentation](docs/ARCHITECTURE.md)
- [Documentation Index](docs/README.md)

## Features

- **Data Loading:** Load CSV, JSON, and Parquet datasets.
- **Schema Validation:** Define data schemas and validate DataFrame structures.
- **Data Transformation:** Filter rows, select columns, sort records, and transform column values.
- **Batch Processing:** Divide in-memory datasets into configurable batches.
- **Memory-Efficient Streaming:** Process CSV, JSON Lines, and Parquet files incrementally.
- **Streaming Pipelines:** Apply multiple processing functions sequentially to streamed batches.
- **Unified Dataset API:** Access common dataset operations through one interface.
- **Structured Logging:** Configure JSON or text logging.
- **Centralized Configuration:** Manage batch, streaming, and logging settings through an immutable configuration object.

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

Framework configuration and logging utilities are available from their respective modules:

```python
from dataproc.core.config import FrameworkConfig
from dataproc.utils.logging import configure_logging, get_logger
```

Framework exceptions are available from:

```python
from dataproc.exceptions import (
    DataConfigurationError,
    DataLoadingError,
    DataProcError,
    DataValidationError,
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

For CSV files without headers, the reader generates column names such as `column_1` and `column_2`.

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

filtered = dataset.filter(dataset.dataframe["age"] >= 18)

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

validated_dataset = dataset.validate(schema)
```

Schema definitions support required columns, data types, nullability, and optional numeric constraints.

The schema definitions should match the actual column names and data types of the dataset. Validation checks existing data; it does not automatically convert columns to the expected types.

## Batch Processing

Batch processing divides an in-memory DataFrame into smaller DataFrame objects.

```python
from dataproc import Dataset

dataset = Dataset.from_csv("data.csv")

for batch in dataset.iter_batches(batch_size=1000):
    print(batch)
```

The standalone `BatchProcessor` is also available:

```python
from dataproc import BatchProcessor, Dataset

dataset = Dataset.from_csv("data.csv")

processor = BatchProcessor(
    dataframe=dataset.dataframe,
    batch_size=1000,
)

for batch in processor:
    print(batch)
```

Each batch is yielded independently as a DataFrame copy. The original DataFrame remains in memory, so batch processing does not eliminate the memory required to hold the complete input dataset.

## Memory-Efficient Streaming

`StreamingProcessor` reads supported files incrementally and yields DataFrame chunks.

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

Streaming can reduce memory requirements because the entire input file does not need to be loaded into one DataFrame. Actual memory usage depends on chunk size and how the application processes and retains chunks.

## Streaming Pipelines

`StreamingPipeline` applies processing functions to each incoming DataFrame batch sequentially.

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
pipeline.add_step(lambda dataframe: dataframe.reset_index(drop=True))
```

Calling `run()` returns an iterator of processed DataFrame batches. Direct iteration is also supported.

Each processing function must accept and return a Pandas DataFrame. Invalid input batches or processor outputs raise `DataValidationError`.

## Configuration

The `FrameworkConfig` class provides immutable framework-wide settings.

```python
from dataproc.core.config import FrameworkConfig

config = FrameworkConfig(
    batch_size=2000,
    chunk_size=5000,
    log_level="INFO",
    log_format="json",
)
```

Available settings:

| Setting      | Default  | Description                              |
| ------------ | -------- | ---------------------------------------- |
| `batch_size` | `1000`   | Default batch processing size            |
| `chunk_size` | `1000`   | Default streaming chunk size             |
| `log_level`  | `"INFO"` | Logging severity level                   |
| `log_format` | `"json"` | Logging output format (`json` or `text`) |

Configuration values are validated during initialization. Invalid settings raise `DataConfigurationError`.

The configuration object is frozen and cannot be modified after initialization.

## Structured Logging

The logging module provides:

- `JSONFormatter`: Formats log records as structured JSON.
- `get_logger()`: Returns a logger within the framework logger hierarchy.
- `configure_logging()`: Configures logging using framework settings.

Example:

```python
from dataproc.core.config import FrameworkConfig
from dataproc.utils.logging import configure_logging

config = FrameworkConfig(
    log_level="INFO",
    log_format="json",
)

logger = configure_logging(config)
logger.info("Framework initialized")
```

JSON logs include timestamps, severity levels, logger names, messages, source locations, optional context, and exception details.

Human-readable text logging is also supported by setting `log_format="text"`.

## Error Handling

The framework defines a centralized exception hierarchy:

| Exception                | Description                                     |
| ------------------------ | ----------------------------------------------- |
| `DataProcError`          | Base exception for framework errors             |
| `DataLoadingError`       | Raised when dataset loading or reading fails    |
| `DataValidationError`    | Raised when data or processing validation fails |
| `DataConfigurationError` | Raised when framework configuration is invalid  |

`DataConfigurationError` also inherits from Python's built-in `ValueError`.

Import exceptions using:

```python
from dataproc.exceptions import (
    DataConfigurationError,
    DataLoadingError,
    DataProcError,
    DataValidationError,
)
```

Applications can catch specific exceptions or use `DataProcError` to handle framework errors more generally.

## Project Structure

The project follows a `src`-based Python package structure.

```text
High-Performance-Data-Processing-Framework/
├── benchmarks/
│   └── benchmark_processing.py
├── docs/
│   ├── README.md
│   ├── USER_GUIDE.md
│   ├── API_REFERENCE.md
│   └── ARCHITECTURE.md
├── examples/
├── src/
│   └── dataproc/
│       ├── __init__.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── config.py
│       │   ├── dataset.py
│       │   └── schema.py
│       ├── exceptions.py
│       ├── execution/
│       │   ├── __init__.py
│       │   ├── batch_processor.py
│       │   └── streaming_processor.py
│       ├── io/
│       │   ├── readers/
│       │   └── writers/
│       ├── monitoring/
│       ├── pipeline/
│       │   ├── __init__.py
│       │   └── streaming_pipeline.py
│       ├── transformations/
│       │   ├── __init__.py
│       │   ├── column_selection.py
│       │   ├── column_transformation.py
│       │   ├── filtering.py
│       │   └── sorting.py
│       ├── utils/
│       │   ├── __init__.py
│       │   └── logging.py
│       └── validation/
│           ├── __init__.py
│           └── schema_validator.py
├── tests/
├── .github/
│   └── workflows/
├── CHANGELOG.md
├── pyproject.toml
└── README.md
```

The `io/writers/` and `monitoring/` directories are reserved for potential future functionality.

## Development

The project uses a `src`-based Python package structure and setuptools as its build backend.

Install development dependencies:

```bash
pip install -e ".[dev]"
```

### Automated Testing

Run the complete test suite:

```bash
python -m pytest
```

### Code Quality

Run Ruff to check code quality and common Python issues:

```bash
python -m ruff check .
```

These commands are provided as development instructions; they are not executed as part of the documentation update.

## Performance Benchmarking

The benchmark suite evaluates:

- Full CSV loading.
- Incremental CSV streaming.
- In-memory batch processing.
- Filtering.
- Sorting.
- Scalar column transformation.
- Vectorized column transformation.

### Running the Benchmark

Activate the project virtual environment:

```bash
source .venv/bin/activate
```

Run the benchmark:

```bash
PYTHONPATH=src python benchmarks/benchmark_processing.py --rows 100000 --chunk-size 5000
```

To benchmark a larger dataset:

```bash
PYTHONPATH=src python benchmarks/benchmark_processing.py --rows 1000000 --chunk-size 10000
```

### Benchmark Measurements

The benchmark reports:

| Metric             | Description                                       |
| ------------------ | ------------------------------------------------- |
| Processed rows     | Number of rows processed by the operation         |
| Execution time     | Elapsed time measured with `time.perf_counter()`  |
| Throughput         | Processed rows per second                         |
| Peak traced memory | Peak Python memory traced by `tracemalloc`, in MB |

### Implemented Optimization

The framework supports scalar and vectorized column transformations.

Vectorized mode applies a function to an entire Pandas Series rather than invoking it separately for every value.

Example:

```python
vectorized = dataset.transform(
    "age",
    lambda values: values * 2,
    new_column="doubled_age",
    vectorized=True,
)
```

Scalar mode applies the callable to individual values. Vectorized mode passes the complete Series to the callable and requires a Pandas Series with the original index.

### Measurement Limitations

Peak memory is measured using Python `tracemalloc`. It may not capture all memory allocated internally by NumPy, Pandas, or PyArrow.

Benchmark results vary depending on hardware, Python version, dependency versions, and system load. Measurements should be interpreted in the context of the benchmark environment and should not be treated as universal performance guarantees.

## Reproducible Examples

The `examples/` directory contains standalone workflows demonstrating the framework API.

Each example generates its own sample data and can be executed independently.

Run examples from the project root:

```bash
PYTHONPATH=src python examples/01_basic_data_loading.py
PYTHONPATH=src python examples/02_schema_validation.py
PYTHONPATH=src python examples/03_data_transformations.py
PYTHONPATH=src python examples/04_batch_processing.py
PYTHONPATH=src python examples/05_streaming_processing.py
PYTHONPATH=src python examples/06_streaming_pipeline.py
PYTHONPATH=src python examples/07_structured_logging.py
```

See [examples/README.md](examples/README.md) for descriptions and execution instructions.

## Documentation

The complete documentation is organized into the following guides:

| Document                                | Description                                         |
| --------------------------------------- | --------------------------------------------------- |
| [Documentation Index](docs/README.md)   | Overview of all documentation                       |
| [User Guide](docs/USER_GUIDE.md)        | Installation, setup, and practical usage            |
| [API Reference](docs/API_REFERENCE.md)  | Public classes, methods, parameters, and exceptions |
| [Architecture](docs/ARCHITECTURE.md)    | Internal design and component responsibilities      |
| [Runnable Examples](examples/README.md) | Practical examples and execution instructions       |
| [Changelog](CHANGELOG.md)               | Project changes and release history                 |
