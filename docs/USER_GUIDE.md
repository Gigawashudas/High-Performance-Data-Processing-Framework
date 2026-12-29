# User Guide

A practical guide to installing and using the High-Performance Data Processing Framework.

## Table of Contents

- [Introduction](#introduction)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Framework Configuration](#framework-configuration)
- [Loading Data](#loading-data)
- [Schema Validation](#schema-validation)
- [Data Transformations](#data-transformations)
- [Batch Processing](#batch-processing)
- [Memory-Efficient Streaming](#memory-efficient-streaming)
- [Streaming Pipelines](#streaming-pipelines)
- [Structured Logging](#structured-logging)
- [Error Handling](#error-handling)
- [Recommended Workflow](#recommended-workflow)

## Introduction

The High-Performance Data Processing Framework is a Python library for loading, validating, transforming, and processing structured datasets.

Its main capabilities include:

- CSV, JSON, and Parquet data loading.
- Configurable schema validation.
- Reusable data transformations.
- Batch processing.
- Memory-efficient streaming.
- Sequential streaming pipelines.
- Structured logging.
- Centralized framework configuration.

The framework uses Pandas for DataFrame operations and PyArrow for Parquet support.

## Installation

### Requirements

- Python 3.12 or newer.
- Pandas >=3.0,<4.0.
- PyArrow >=25.0,<28.0.

### Install from the source repository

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

Install the framework:

```bash
pip install -e .
```

Install development dependencies:

```bash
pip install -e ".[dev]"
```

## Quick Start

The `Dataset` class provides a unified interface for working with datasets.

```python
from dataproc.core.dataset import Dataset

dataset = Dataset.from_csv("data.csv")

print(dataset.dataframe)
```

You can apply transformations:

```python
result = (
    dataset.filter(dataset.dataframe["age"] >= 18).select(["name", "age"]).sort(["age"])
)

print(result.dataframe)
```

Each transformation returns a new `Dataset` instance. The `dataframe` property returns an independent copy of the underlying DataFrame.

## Framework Configuration

Use `FrameworkConfig` to centralize processing and logging settings.

```python
from dataproc.core.config import FrameworkConfig

config = FrameworkConfig(
    batch_size=500,
    chunk_size=2000,
    log_level="INFO",
    log_format="json",
)
```

Configuration options:

| Option       | Default | Description                       |
| ------------ | ------: | --------------------------------- |
| `batch_size` |  `1000` | Default batch size.               |
| `chunk_size` |  `1000` | Default streaming chunk size.     |
| `log_level`  |  `INFO` | Logging level.                    |
| `log_format` |  `json` | Logging format: `json` or `text`. |

Batch and chunk sizes must be positive integers.

Supported logging levels are `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL`.

Invalid configuration values raise `DataConfigurationError`.

## Loading Data

### CSV

```python
from dataproc.core.dataset import Dataset

dataset = Dataset.from_csv(
    "data/students.csv",
    delimiter=",",
    has_header=True,
)
```

For files without headers:

```python
dataset = Dataset.from_csv(
    "data/students.csv",
    has_header=False,
)
```

Columns without headers are named `column_1`, `column_2`, and so on.

### JSON

```python
dataset = Dataset.from_json("data/students.json")
```

The JSON reader supports a JSON object or a list of JSON objects.

### Parquet

```python
dataset = Dataset.from_parquet("data/students.parquet")
```

Parquet loading uses PyArrow.

### Accessing the DataFrame

```python
dataframe = dataset.dataframe

print(dataframe.head())
print(dataframe.shape)
print(dataframe.columns)
```

The `dataframe` property returns an independent copy. Modifying that copy does not directly modify the Dataset's internal data.

## Schema Validation

Use `ColumnSchema` and `DataSchema` to define the expected structure and constraints.

```python
from dataproc.core.dataset import Dataset
from dataproc.core.schema import ColumnSchema, DataSchema

dataset = Dataset.from_csv("data/students.csv")

schema = DataSchema(
    columns=[
        ColumnSchema(
            name="name",
            dtype="str",
            required=True,
            nullable=False,
        ),
        ColumnSchema(
            name="age",
            dtype="int64",
            required=True,
            nullable=False,
            min_value=1,
            max_value=120,
        ),
    ],
    allow_extra_columns=False,
)

validated_dataset = dataset.validate(schema)
```

### ColumnSchema options

| Option      | Description                      |
| ----------- | -------------------------------- |
| `name`      | Expected column name.            |
| `dtype`     | Expected Pandas dtype.           |
| `required`  | Whether the column must exist.   |
| `nullable`  | Whether null values are allowed. |
| `min_value` | Optional minimum numeric value.  |
| `max_value` | Optional maximum numeric value.  |

### DataSchema options

- `columns`: List of `ColumnSchema` definitions.
- `allow_extra_columns`: Whether undefined columns are permitted. Defaults to `True`.

### Validation behavior

- Missing required columns raise `DataValidationError`.
- Data types are checked against the expected dtype.
- Values are not automatically converted to the expected dtype.
- Null values are rejected when `nullable=False`.
- Extra columns are accepted by default.
- Numeric constraints are checked for numeric columns.
- Optional columns may be absent but are validated if present.

Use actual Pandas dtypes when defining schemas. String columns in Pandas 3.x commonly use `str`.

## Data Transformations

### Filter rows

```python
filtered = dataset.filter(dataset.dataframe["score"] >= 80)
```

### Select columns

```python
selected = dataset.select(["name", "score"])
```

### Sort rows

```python
sorted_dataset = dataset.sort(
    columns=["score"],
    ascending=False,
)
```

### Transform a column

```python
def normalize_score(value):
    return value / 100


transformed = dataset.transform(
    column="score",
    transformation=normalize_score,
    new_column="normalized_score",
)
```

For vectorized operations:

```python
transformed = dataset.transform(
    column="score",
    transformation=lambda values: values / 100,
    new_column="normalized_score",
    vectorized=True,
)
```

A vectorized transformation receives the complete Pandas Series and must return a Series with the original index.

## Batch Processing

Batch processing divides an already loaded DataFrame into smaller pieces.

```python
from dataproc.core.config import FrameworkConfig
from dataproc.core.dataset import Dataset
from dataproc.execution.batch_processor import BatchProcessor

dataset = Dataset.from_csv("data/large_dataset.csv")

config = FrameworkConfig(batch_size=500)

processor = BatchProcessor(
    dataset.dataframe,
    config=config,
)

for batch in processor:
    print(batch)
```

You can override the batch size:

```python
processor = BatchProcessor(
    dataset.dataframe,
    batch_size=1000,
)
```

Alternatively:

```python
for batch in dataset.iter_batches(batch_size=500):
    print(batch)
```

Each yielded batch is an independent DataFrame copy. Batch processing operates on an already loaded DataFrame; the original DataFrame remains in memory.

For incremental source-file reading, use streaming instead.

## Memory-Efficient Streaming

Streaming reads a dataset incrementally and yields smaller DataFrames.

### CSV streaming

```python
from dataproc.execution.streaming_processor import StreamingProcessor

processor = StreamingProcessor(
    path="data/large_dataset.csv",
    file_format="csv",
    chunk_size=1000,
)

for chunk in processor:
    print(chunk)
```

CSV streaming supports custom delimiters and files with or without headers.

CSV values are initially read as strings. Convert columns to numeric types before numeric operations.

### JSON Lines streaming

```python
processor = StreamingProcessor(
    path="data/large_dataset.jsonl",
    file_format="json",
    chunk_size=1000,
)

for chunk in processor:
    print(chunk)
```

JSON streaming expects JSON Lines: one JSON object per non-empty line. It does not expect a regular JSON array or a single JSON document.

### Parquet streaming

```python
processor = StreamingProcessor(
    path="data/large_dataset.parquet",
    file_format="parquet",
    chunk_size=1000,
)

for chunk in processor:
    print(chunk)
```

Parquet streaming uses PyArrow's `ParquetFile.iter_batches()`.

### Dataset streaming API

```python
from dataproc.core.config import FrameworkConfig
from dataproc.core.dataset import Dataset

config = FrameworkConfig(chunk_size=2000)

for chunk in Dataset.stream(
    path="data/large_dataset.csv",
    file_format="csv",
    config=config,
):
    print(chunk)
```

Supported formats are `csv`, `json`, and `parquet`.

## Streaming Pipelines

A `StreamingPipeline` applies multiple processing functions sequentially to each streamed batch.

Each function must accept and return a Pandas DataFrame.

### Define processing functions

```python
import pandas as pd


def filter_high_scores(dataframe):
    result = dataframe.copy()
    result["score"] = pd.to_numeric(result["score"])
    return result.loc[result["score"] >= 80].copy()


def add_double_score(dataframe):
    result = dataframe.copy()
    result["double_score"] = result["score"] * 2
    return result
```

### Create a pipeline

```python
from dataproc.core.config import FrameworkConfig
from dataproc.core.dataset import Dataset

config = FrameworkConfig(chunk_size=500)

pipeline = Dataset.stream_pipeline(
    path="data/students.csv",
    file_format="csv",
    processors=[
        filter_high_scores,
        add_double_score,
    ],
    config=config,
)

for batch in pipeline:
    print(batch)
```

Each batch passes through the processing functions in the order they were added.

### Create a pipeline directly

```python
from dataproc.execution.streaming_processor import StreamingProcessor
from dataproc.pipeline.streaming_pipeline import StreamingPipeline

source = StreamingProcessor(
    path="data/students.csv",
    file_format="csv",
    chunk_size=500,
)

pipeline = (
    StreamingPipeline(source).add_step(filter_high_scores).add_step(add_double_score)
)

for batch in pipeline:
    print(batch)
```

The pipeline validates source batches and processor results. Processing failures are logged and re-raised.

## Structured Logging

The framework provides reusable logging utilities.

```python
from dataproc.core.config import FrameworkConfig
from dataproc.utils.logging import configure_logging, get_logger

config = FrameworkConfig(
    log_level="INFO",
    log_format="json",
)

configure_logging(config)

logger = get_logger("my_application")
logger.info("Data processing started")
```

JSON is the default logging format.

`JSONFormatter` includes timestamp, level, logger, message, module, function, line number, and optional context and exception details.

For text logging:

```python
config = FrameworkConfig(
    log_level="DEBUG",
    log_format="text",
)

configure_logging(config)
```

You can also import `JSONFormatter` directly:

```python
from dataproc.utils.logging import JSONFormatter
```

## Error Handling

The framework provides a common exception hierarchy.

```python
from dataproc.exceptions import (
    DataProcError,
    DataLoadingError,
    DataValidationError,
    DataConfigurationError,
)
```

| Exception                | Purpose                                            |
| ------------------------ | -------------------------------------------------- |
| `DataProcError`          | Base exception for framework errors.               |
| `DataLoadingError`       | Data loading and streaming errors.                 |
| `DataValidationError`    | Dataset, schema, and processing validation errors. |
| `DataConfigurationError` | Invalid framework configuration.                   |

Example:

```python
from dataproc.core.dataset import Dataset
from dataproc.exceptions import DataLoadingError

try:
    dataset = Dataset.from_csv("data/students.csv")
except DataLoadingError as error:
    print(f"Could not load the dataset: {error}")
```

Catch `DataProcError` to handle all framework-specific exceptions.

## Recommended Workflow

For a typical data processing task:

1. Configure the framework.
2. Load the dataset.
3. Validate its structure.
4. Apply the required transformations.
5. Use batch processing for an already loaded DataFrame.
6. Use streaming for incremental source-file processing.
7. Use a `StreamingPipeline` to organize multiple operations.
8. Configure logging and handle framework exceptions.

| Requirement                               | Recommended API                           |
| ----------------------------------------- | ----------------------------------------- |
| Load a complete dataset                   | `Dataset`                                 |
| Validate dataset structure                | `DataSchema` and `ColumnSchema`           |
| Transform data                            | `Dataset`                                 |
| Process an in-memory DataFrame in batches | `BatchProcessor`                          |
| Read a large file incrementally           | `StreamingProcessor`                      |
| Apply multiple streaming operations       | `StreamingPipeline`                       |
| Configure logging                         | `FrameworkConfig` and `configure_logging` |

For runnable examples, see the [Examples Guide](../examples/README.md).

For technical documentation, see the [Technical Documentation](README.md).
