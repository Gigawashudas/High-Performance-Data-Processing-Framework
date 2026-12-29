# API Reference

This document provides a reference for the public API of the High-Performance Data Processing Framework (`dataproc`), including configuration, exceptions, schema validation, dataset operations, batch processing, streaming, pipelines, and structured logging.

## Table of Contents

- [Package Overview](#package-overview)
- [Public Imports](#public-imports)
- [Framework Configuration](#framework-configuration)
- [Exception Classes](#exception-classes)
- [Schema Definitions](#schema-definitions)
- [Schema Validation](#schema-validation)
- [Dataset](#dataset)
- [Batch Processing](#batch-processing)
- [Streaming Processing](#streaming-processing)
- [Streaming Pipeline](#streaming-pipeline)
- [Structured Logging](#structured-logging)
- [Error Handling](#error-handling)
- [Related Documentation](#related-documentation)

## Package Overview

The framework provides reusable components for loading, validating, transforming, and processing structured datasets.

The package version is:

```python
import dataproc

print(dataproc.__version__)
```

Output:

```text
0.1.0
```

## Public Imports

The following classes, exceptions, and logging utilities are exported from the package root:

```python
from dataproc import (
    __version__,
    FrameworkConfig,
    DataProcError,
    DataLoadingError,
    DataValidationError,
    DataConfigurationError,
    ColumnSchema,
    DataSchema,
    Dataset,
    BatchProcessor,
    StreamingProcessor,
    StreamingPipeline,
    JSONFormatter,
    configure_logging,
    get_logger,
)
```

These are the supported package-level imports.

## Framework Configuration

### FrameworkConfig

`FrameworkConfig` defines centralized settings for batch processing, streaming, and logging.

**Import:**

```python
from dataproc import FrameworkConfig
```

**Constructor:**

```python
FrameworkConfig(
    batch_size=1000,
    chunk_size=1000,
    log_level="INFO",
    log_format="json",
)
```

**Parameters:**

| Parameter    | Type  | Default  | Description                                      |
| ------------ | ----- | -------- | ------------------------------------------------ |
| `batch_size` | `int` | `1000`   | Default number of rows in each processing batch. |
| `chunk_size` | `int` | `1000`   | Default number of rows in each streaming chunk.  |
| `log_level`  | `str` | `"INFO"` | Logging severity level.                          |
| `log_format` | `str` | `"json"` | Logging output format: `json` or `text`.         |

**Example:**

```python
from dataproc import FrameworkConfig

config = FrameworkConfig(
    batch_size=2000,
    chunk_size=5000,
    log_level="DEBUG",
    log_format="json",
)
```

**Validation:**

- `batch_size` must be a positive integer.
- `chunk_size` must be a positive integer.
- Boolean values are not accepted as integers.
- `log_level` must be a string containing `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL`. Level validation is case-insensitive.
- `log_format` must be exactly `json` or `text`.
- Invalid configuration raises `DataConfigurationError`.
- The configuration dataclass is frozen, so its fields cannot be reassigned after initialization.

## Exception Classes

The framework provides a common exception hierarchy for handling loading, validation, and configuration errors.

### DataProcError

Base exception for framework-specific errors.

```python
from dataproc import DataProcError
```

### DataLoadingError

Raised when a dataset cannot be loaded or a streaming reader encounters an input-related error.

```python
from dataproc import DataLoadingError
```

### DataValidationError

Raised when a dataset, processing argument, or processing result fails validation.

```python
from dataproc import DataValidationError
```

### DataConfigurationError

Raised when framework configuration or schema definitions contain invalid values.

```python
from dataproc import DataConfigurationError
```

`DataConfigurationError` inherits from both `DataProcError` and Python's built-in `ValueError`.

**Exception hierarchy:**

```text
Exception
└── DataProcError
    ├── DataLoadingError
    ├── DataValidationError
    └── DataConfigurationError
        └── ValueError (additional base class)
```

## Schema Definitions

The schema module provides `ColumnSchema` and `DataSchema` for defining expected dataset structures and constraints.

### ColumnSchema

Defines the expected properties and constraints of an individual column.

**Import:**

```python
from dataproc import ColumnSchema
```

**Constructor:**

```python
ColumnSchema(
    name,
    dtype,
    required=True,
    nullable=False,
    min_value=None,
    max_value=None,
)
```

**Parameters:**

| Parameter   | Type                   | Default  | Description                                   |
| ----------- | ---------------------- | -------- | --------------------------------------------- |
| `name`      | `str`                  | Required | Column name.                                  |
| `dtype`     | `str`                  | Required | Expected Pandas data type.                    |
| `required`  | `bool`                 | `True`   | Whether the column must exist in the dataset. |
| `nullable`  | `bool`                 | `False`  | Whether the column can contain null values.   |
| `min_value` | `int | float | None` | `None`   | Minimum permitted numeric value.              |
| `max_value` | `int | float | None` | `None`   | Maximum permitted numeric value.              |

**Example:**

```python
from dataproc import ColumnSchema

score_schema = ColumnSchema(
    name="score",
    dtype="int64",
    required=True,
    nullable=False,
    min_value=0,
    max_value=100,
)
```

**Validation:**

- `name` must be a non-empty string.
- `dtype` must be a non-empty string.
- `required` and `nullable` must be Boolean values.
- Numeric constraints must contain finite numeric values.
- Boolean values are not accepted as numeric constraints.
- `min_value` cannot exceed `max_value`.
- Invalid definitions raise `DataConfigurationError`.

### DataSchema

Defines the expected structure of an entire dataset using a list of `ColumnSchema` objects.

**Import:**

```python
from dataproc import DataSchema
```

**Constructor:**

```python
DataSchema(
    columns,
    allow_extra_columns=True,
)
```

**Parameters:**

| Parameter             | Type                 | Default  | Description                                              |
| --------------------- | -------------------- | -------- | -------------------------------------------------------- |
| `columns`             | `list[ColumnSchema]` | Required | Column definitions for the dataset.                      |
| `allow_extra_columns` | `bool`               | `True`   | Whether columns not defined in the schema are permitted. |

**Example:**

```python
from dataproc import ColumnSchema, DataSchema

schema = DataSchema(
    columns=[
        ColumnSchema("name", "str"),
        ColumnSchema("age", "int64", min_value=0),
        ColumnSchema("score", "float64", min_value=0, max_value=100),
    ],
    allow_extra_columns=False,
)
```

**Validation:**

- `columns` must be a Python list.
- Every item must be a `ColumnSchema` instance.
- Duplicate column names are not permitted.
- `allow_extra_columns` must be a Boolean value.
- Invalid definitions raise `DataConfigurationError`.

## Schema Validation

### validate_schema

Validates a Pandas DataFrame against a `DataSchema`.

**Import:**

```python
from dataproc.validation.schema_validator import validate_schema
```

**Signature:**

```python
validate_schema(
    dataframe: pd.DataFrame,
    schema: DataSchema,
) -> None
```

**Validation behavior:**

- Checks that all required columns exist.
- Compares actual column data types with the expected data types.
- Checks null values in non-nullable columns.
- Checks unexpected columns when `allow_extra_columns=False`.
- Validates minimum and maximum numeric constraints.
- Rejects numeric constraints applied to non-numeric columns.

**Important:** Data type validation uses exact string comparison against the Pandas column dtype. The validator does not automatically convert column data types.

**Example:**

```python
import pandas as pd

from dataproc import ColumnSchema, DataSchema
from dataproc.validation.schema_validator import validate_schema

dataframe = pd.DataFrame(
    {
        "name": pd.Series(["Alice", "Bob"], dtype="str"),
        "age": pd.Series([25, 30], dtype="int64"),
    }
)

schema = DataSchema(
    columns=[
        ColumnSchema("name", "str"),
        ColumnSchema("age", "int64", min_value=0),
    ],
    allow_extra_columns=False,
)

validate_schema(dataframe, schema)
```

**Returns:**

- `None` when validation succeeds.
- Raises `DataValidationError` when validation fails.

## Dataset

The `Dataset` class provides a unified interface for loading, validating, transforming, and processing Pandas DataFrames.

**Import:**

```python
from dataproc import Dataset
```

### Constructor

```python
Dataset(dataframe: pd.DataFrame)
```

Creates a Dataset from an existing Pandas DataFrame.

The constructor validates that the input is a Pandas DataFrame and stores a copy of it.

**Example:**

```python
import pandas as pd

from dataproc import Dataset

dataframe = pd.DataFrame(
    {
        "name": ["Alice", "Bob"],
        "score": [85, 92],
    }
)

dataset = Dataset(dataframe)
```

### Loading Methods

#### from_csv

Loads a CSV file and creates a Dataset.

```python
Dataset.from_csv(
    path: str | Path,
    delimiter: str = ",",
    has_header: bool = True,
) -> Dataset
```

**Parameters:**

| Parameter    | Type          | Default  | Description                                  |
| ------------ | ------------- | -------- | -------------------------------------------- |
| `path`       | `str | Path` | Required | CSV file path.                               |
| `delimiter`  | `str`         | `","`    | CSV field delimiter.                         |
| `has_header` | `bool`        | `True`   | Whether the first row contains column names. |

**Example:**

```python
from dataproc import Dataset

dataset = Dataset.from_csv(
    "data.csv",
    delimiter=",",
    has_header=True,
)
```

When `has_header=False`, generated column names follow the `column_1`, `column_2`, and subsequent numbering pattern.

#### from_json

Loads a JSON file and creates a Dataset.

```python
Dataset.from_json(
    path: str | Path,
) -> Dataset
```

**Example:**

```python
from dataproc import Dataset

dataset = Dataset.from_json("data.json")
```

The JSON reader supports a JSON object as a single-row dataset or a list of JSON objects as multiple rows. A list must contain dictionary records.

#### from_parquet

Loads a Parquet file and creates a Dataset.

```python
Dataset.from_parquet(
    path: str | Path,
) -> Dataset
```

**Example:**

```python
from dataproc import Dataset

dataset = Dataset.from_parquet("data.parquet")
```

The Parquet reader uses the PyArrow engine.

### DataFrame Property

#### dataframe

Returns a copy of the Dataset's underlying Pandas DataFrame.

```python
dataset.dataframe
```

**Example:**

```python
dataframe = dataset.dataframe
```

Modifying the returned DataFrame does not directly modify the Dataset's stored DataFrame.

### Validation Method

#### validate

Validates the Dataset against a `DataSchema`.

```python
dataset.validate(
    schema: DataSchema,
) -> Dataset
```

**Example:**

```python
from dataproc import ColumnSchema, DataSchema, Dataset

dataset = Dataset.from_csv("data.csv")

schema = DataSchema(
    columns=[
        ColumnSchema("name", "str"),
        ColumnSchema("score", "int64", min_value=0, max_value=100),
    ]
)

dataset.validate(schema)
```

**Behavior:**

- Validates the stored DataFrame.
- Returns the same Dataset instance after successful validation.
- Raises `DataValidationError` if validation fails.

### Transformation Methods

The Dataset class provides methods for common DataFrame transformations. These methods return new Dataset instances rather than modifying the original Dataset.

#### filter

Filters rows using a Pandas Boolean Series.

```python
dataset.filter(
    condition: pd.Series,
) -> Dataset
```

**Example:**

```python
filtered_dataset = dataset.filter(dataset.dataframe["score"] >= 80)
```

#### select

Selects specific columns.

```python
dataset.select(
    columns: list[str],
) -> Dataset
```

**Example:**

```python
selected_dataset = dataset.select(["name", "score"])
```

#### sort

Sorts the Dataset by one or more columns.

```python
dataset.sort(
    columns: list[str],
    ascending: bool | list[bool] = True,
) -> Dataset
```

**Example:**

```python
sorted_dataset = dataset.sort(
    columns=["score"],
    ascending=False,
)
```

#### transform

Applies a transformation function to a column.

```python
dataset.transform(
    column: str,
    transformation: Callable,
    new_column: str | None = None,
    vectorized: bool = False,
) -> Dataset
```

**Parameters:**

| Parameter        | Type          | Default  | Description                                                  |
| ---------------- | ------------- | -------- | ------------------------------------------------------------ |
| `column`         | `str`         | Required | Source column to transform.                                  |
| `transformation` | `Callable`    | Required | Transformation function.                                     |
| `new_column`     | `str | None` | `None`   | Optional destination column name.                            |
| `vectorized`     | `bool`        | `False`  | Whether to apply the function to the complete Pandas Series. |

**Example — Scalar Transformation:**

```python
def double_score(value):
    return value * 2


transformed_dataset = dataset.transform(
    column="score",
    transformation=double_score,
    new_column="double_score",
)
```

**Example — Vectorized Transformation:**

```python
def normalize_score(series):
    return series / 100


transformed_dataset = dataset.transform(
    column="score",
    transformation=normalize_score,
    new_column="normalized_score",
    vectorized=True,
)
```

In vectorized mode, the function receives the complete Pandas Series and must return a Series with the original index.

### Batch Iteration

#### iter_batches

Iterates over an already-loaded Dataset in smaller DataFrame batches.

```python
dataset.iter_batches(
    batch_size: int | None = None,
    config: FrameworkConfig | None = None,
) -> Iterator[pd.DataFrame]
```

**Parameters:**

| Parameter    | Type                      | Default | Description                       |
| ------------ | ------------------------- | ------- | --------------------------------- |
| `batch_size` | `int | None`             | `None`  | Number of rows per batch.         |
| `config`     | `FrameworkConfig | None` | `None`  | Optional framework configuration. |

If `batch_size` is omitted, the configured `batch_size` is used.

**Example:**

```python
for batch in dataset.iter_batches(batch_size=1000):
    print(batch)
```

Each yielded batch is a DataFrame copy.

### Streaming Methods

#### stream

Reads a supported file incrementally and yields DataFrame chunks.

```python
Dataset.stream(
    path: str | Path,
    file_format: str,
    chunk_size: int | None = None,
    delimiter: str = ",",
    has_header: bool = True,
    config: FrameworkConfig | None = None,
) -> Iterator[pd.DataFrame]
```

**Parameters:**

| Parameter     | Type                      | Default  | Description                                |
| ------------- | ------------------------- | -------- | ------------------------------------------ |
| `path`        | `str | Path`             | Required | Input file path.                           |
| `file_format` | `str`                     | Required | Input format: `csv`, `json`, or `parquet`. |
| `chunk_size`  | `int | None`             | `None`   | Number of rows per chunk.                  |
| `delimiter`   | `str`                     | `","`    | CSV delimiter.                             |
| `has_header`  | `bool`                    | `True`   | Whether the CSV file contains a header.    |
| `config`      | `FrameworkConfig | None` | `None`   | Optional framework configuration.          |

If `chunk_size` is omitted, the configured `chunk_size` is used.

**Example:**

```python
from dataproc import Dataset

for chunk in Dataset.stream(
    path="large_dataset.csv",
    file_format="csv",
    chunk_size=5000,
):
    print(chunk.shape)
```

**Supported formats:**

- `csv`: Reads CSV records incrementally.
- `json`: Reads JSON Lines (JSONL), with one JSON object per non-empty line.
- `parquet`: Reads Parquet record batches using PyArrow.

**Important:** The `json` streaming format expects JSON Lines, not a regular JSON array or a complete JSON document.

#### stream_pipeline

Creates a streaming pipeline from a file source and optional processing functions.

```python
Dataset.stream_pipeline(
    path: str | Path,
    file_format: str,
    processors: list[Callable[[pd.DataFrame], pd.DataFrame]] | None = None,
    chunk_size: int | None = None,
    delimiter: str = ",",
    has_header: bool = True,
    config: FrameworkConfig | None = None,
) -> StreamingPipeline
```

**Parameters:**

| Parameter     | Type                      | Default  | Description                             |
| ------------- | ------------------------- | -------- | --------------------------------------- |
| `path`        | `str | Path`             | Required | Input file path.                        |
| `file_format` | `str`                     | Required | Input format.                           |
| `processors`  | `list[Callable] | None`  | `None`   | Optional processing functions.          |
| `chunk_size`  | `int | None`             | `None`   | Number of rows per streaming chunk.     |
| `delimiter`   | `str`                     | `","`    | CSV delimiter.                          |
| `has_header`  | `bool`                    | `True`   | Whether the CSV file contains a header. |
| `config`      | `FrameworkConfig | None` | `None`   | Optional framework configuration.       |

**Example:**

```python
from dataproc import Dataset


def filter_high_scores(dataframe):
    return dataframe.loc[dataframe["score"] >= 80].copy()


pipeline = Dataset.stream_pipeline(
    path="large_dataset.csv",
    file_format="csv",
    processors=[filter_high_scores],
    chunk_size=5000,
)

for batch in pipeline:
    print(batch)
```

## Batch Processing

### BatchProcessor

`BatchProcessor` divides an already-loaded Pandas DataFrame into smaller batches.

**Import:**

```python
from dataproc import BatchProcessor
```

**Constructor:**

```python
BatchProcessor(
    dataframe: pd.DataFrame,
    batch_size: int | None = None,
    config: FrameworkConfig | None = None,
)
```

**Parameters:**

| Parameter    | Type                      | Default  | Description                       |
| ------------ | ------------------------- | -------- | --------------------------------- |
| `dataframe`  | `pd.DataFrame`            | Required | DataFrame to process.             |
| `batch_size` | `int | None`             | `None`   | Number of rows per batch.         |
| `config`     | `FrameworkConfig | None` | `None`   | Optional framework configuration. |

When `batch_size` is omitted, the processor uses `config.batch_size`. If no configuration is supplied, the default `FrameworkConfig` is used.

### process_batches

Generates DataFrame batches sequentially.

```python
processor.process_batches() -> Iterator[pd.DataFrame]
```

**Example:**

```python
import pandas as pd

from dataproc import BatchProcessor

dataframe = pd.DataFrame(
    {
        "id": range(10000),
        "value": range(10000),
    }
)

processor = BatchProcessor(
    dataframe,
    batch_size=1000,
)

for batch in processor.process_batches():
    print(len(batch))
```

### Iteration Support

`BatchProcessor` also supports direct iteration:

```python
for batch in processor:
    print(batch)
```

**Behavior:**

- Processes an already-loaded DataFrame.
- Produces batches containing up to the configured number of rows.
- Yields copies of the corresponding DataFrame slices.
- An empty DataFrame produces no batches.
- Invalid DataFrame input or batch size raises `DataValidationError`.
- Invalid configuration raises `DataConfigurationError`.

## Streaming Processing

### StreamingProcessor

`StreamingProcessor` reads supported source files incrementally without requiring the complete dataset to be loaded into memory.

**Import:**

```python
from dataproc import StreamingProcessor
```

**Constructor:**

```python
StreamingProcessor(
    path: str | Path,
    file_format: str,
    chunk_size: int | None = None,
    delimiter: str = ",",
    has_header: bool = True,
    config: FrameworkConfig | None = None,
)
```

**Parameters:**

| Parameter     | Type                      | Default  | Description                                |
| ------------- | ------------------------- | -------- | ------------------------------------------ |
| `path`        | `str | Path`             | Required | Input file path.                           |
| `file_format` | `str`                     | Required | Input format: `csv`, `json`, or `parquet`. |
| `chunk_size`  | `int | None`             | `None`   | Number of rows per chunk.                  |
| `delimiter`   | `str`                     | `","`    | CSV field delimiter.                       |
| `has_header`  | `bool`                    | `True`   | Whether the CSV file contains a header.    |
| `config`      | `FrameworkConfig | None` | `None`   | Optional framework configuration.          |

If `chunk_size` is omitted, the configured `chunk_size` is used.

### stream

Reads the source file and yields DataFrame chunks.

```python
processor.stream() -> Iterator[pd.DataFrame]
```

**Example:**

```python
from dataproc import StreamingProcessor

processor = StreamingProcessor(
    path="large_dataset.csv",
    file_format="csv",
    chunk_size=5000,
)

for chunk in processor.stream():
    print(chunk.shape)
```

### Iteration Support

`StreamingProcessor` supports direct iteration:

```python
for chunk in processor:
    print(chunk)
```

**Supported formats:**

| Format    | Streaming behavior                            |
| --------- | --------------------------------------------- |
| `csv`     | Reads CSV records in chunks.                  |
| `json`    | Reads JSON Lines records incrementally.       |
| `parquet` | Reads Parquet record batches through PyArrow. |

**Validation and error handling:**

- The input path must be a non-empty string or `Path`.
- The file format must be `csv`, `json`, or `parquet`.
- `chunk_size` must be a positive integer.
- Boolean values are not accepted as chunk sizes.
- CSV delimiter must contain exactly one character.
- `has_header` must be a Boolean value.
- Invalid configuration raises `DataConfigurationError`.
- Invalid arguments raise `DataValidationError`.
- Input and reading failures raise `DataLoadingError`.

## Streaming Pipeline

### StreamingPipeline

`StreamingPipeline` applies a sequence of processing functions to streamed DataFrame batches.

**Import:**

```python
from dataproc import StreamingPipeline
```

**Constructor:**

```python
StreamingPipeline(
    source: Iterable[pd.DataFrame],
    processors: Iterable[Callable[[pd.DataFrame], pd.DataFrame]] | None = None,
)
```

**Parameters:**

| Parameter    | Type                         | Default  | Description                           |
| ------------ | ---------------------------- | -------- | ------------------------------------- |
| `source`     | `Iterable[pd.DataFrame]`     | Required | Iterable providing DataFrame batches. |
| `processors` | `Iterable[Callable] | None` | `None`   | Optional processing functions.        |

### add_step

Adds a processing function to the pipeline.

```python
pipeline.add_step(
    processor: Callable[[pd.DataFrame], pd.DataFrame],
) -> StreamingPipeline
```

**Example:**

```python
def filter_high_scores(dataframe):
    return dataframe.loc[dataframe["score"] >= 80].copy()


pipeline.add_step(filter_high_scores)
```

The method returns the same pipeline instance, allowing chained calls.

### run

Executes the pipeline and yields processed DataFrame batches.

```python
pipeline.run() -> Iterator[pd.DataFrame]
```

**Example:**

```python
for batch in pipeline.run():
    print(batch)
```

### Iteration Support

A pipeline can also be iterated directly:

```python
for batch in pipeline:
    print(batch)
```

**Processing behavior:**

- Validates that the source is iterable.
- Validates that each source batch is a Pandas DataFrame.
- Executes processing functions sequentially for each batch.
- Passes each processor's output to the next processor.
- Requires each processor to return a Pandas DataFrame.
- Raises `DataValidationError` for invalid source batches, processors, or processor results.
- Logs processing failures and re-raises the original exception.

## Structured Logging

The framework provides reusable logging utilities with JSON and text output formats.

### get_logger

Returns a logger within the `dataproc` logger hierarchy.

**Import:**

```python
from dataproc import get_logger
```

**Signature:**

```python
get_logger(
    name: str | None = None,
) -> logging.Logger
```

**Example:**

```python
from dataproc import get_logger

logger = get_logger("data_loader")

logger.info("Dataset loading started")
```

When a name is provided, the logger name is prefixed with `dataproc.`. Without a name, the function returns the root `dataproc` logger.

### configure_logging

Configures the framework logger using `FrameworkConfig`.

**Import:**

```python
from dataproc import FrameworkConfig, configure_logging
```

**Signature:**

```python
configure_logging(
    config: FrameworkConfig | None = None,
) -> logging.Logger
```

**Example:**

```python
from dataproc import FrameworkConfig, configure_logging

config = FrameworkConfig(
    log_level="DEBUG",
    log_format="json",
)

logger = configure_logging(config)

logger.info("Framework initialized")
```

**Behavior:**

- Uses the default `FrameworkConfig` when no configuration is supplied.
- Sets the `dataproc` logger level.
- Disables propagation to parent loggers.
- Adds a stream handler when no handlers exist.
- Updates existing handler formatters when handlers are already configured.
- Returns the configured logger.
- Raises `DataConfigurationError` if the supplied configuration is not a `FrameworkConfig` instance.

### JSONFormatter

Formats log records as structured JSON.

**Import:**

```python
from dataproc import JSONFormatter
```

**Example:**

```python
import logging

from dataproc import JSONFormatter

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())

logger = logging.getLogger("example")
logger.addHandler(handler)
logger.setLevel(logging.INFO)

logger.info("Processing started")
```

**JSON fields:**

| Field       | Description                                                |
| ----------- | ---------------------------------------------------------- |
| `timestamp` | Log record timestamp in UTC ISO format.                    |
| `level`     | Log severity level.                                        |
| `logger`    | Logger name.                                               |
| `message`   | Formatted log message.                                     |
| `module`    | Source module name.                                        |
| `function`  | Function name.                                             |
| `line`      | Source code line number.                                   |
| `context`   | Optional structured context when provided as a dictionary. |
| `exception` | Optional formatted exception information.                  |

The `context` and `exception` fields are included only when applicable.

## Error Handling

The framework uses specific exception types to make error handling more predictable.

**Example:**

```python
from dataproc import (
    DataConfigurationError,
    DataLoadingError,
    DataValidationError,
    Dataset,
)

try:
    dataset = Dataset.from_csv("data.csv")

except DataLoadingError as error:
    print(f"Loading failed: {error}")

except DataValidationError as error:
    print(f"Validation failed: {error}")

except DataConfigurationError as error:
    print(f"Configuration failed: {error}")
```

For broader framework-level handling, catch `DataProcError`:

```python
from dataproc import DataProcError

try:
    # Framework operations
    pass

except DataProcError as error:
    print(f"Framework error: {error}")
```

## Related Documentation

- [Project README](../README.md)
- [Documentation Overview](README.md)
- [User Guide](USER_GUIDE.md)
- [Architecture Documentation](ARCHITECTURE.md)
- [Changelog](../CHANGELOG.md)
- [Examples](../examples/README.md)
