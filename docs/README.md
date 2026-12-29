# Technical Documentation

## Overview

The High-Performance Data Processing Framework is a modular Python package designed to provide reusable dataset operations and incremental data processing.

Its current implementation includes:

- Dataset loading from CSV, JSON, and Parquet files.
- Data schema definitions and validation.
- Common DataFrame transformations.
- Configurable in-memory batch processing.
- Incremental streaming for CSV, JSON Lines, and Parquet files.
- Sequential processing pipelines for streamed batches.
- A unified Dataset interface.

## Architecture

The framework follows a modular, source-based package architecture.

```text
src/dataproc/
├── __init__.py
├── core/
│   ├── __init__.py
│   ├── config.py
│   ├── dataset.py
│   └── schema.py
├── execution/
│   ├── __init__.py
│   ├── batch_processor.py
│   └── streaming_processor.py
├── io/
│   ├── __init__.py
│   ├── readers/
│   │   ├── __init__.py
│   │   ├── csv_reader.py
│   │   ├── json_reader.py
│   │   └── parquet_reader.py
│   └── writers/
│       └── __init__.py
├── monitoring/
│   └── __init__.py
├── pipeline/
│   ├── __init__.py
│   └── streaming_pipeline.py
├── transformations/
│   ├── __init__.py
│   ├── filtering.py
│   ├── column_selection.py
│   ├── sorting.py
│   └── column_transformation.py
├── utils/
│   └── __init__.py
├── validation/
│   ├── __init__.py
│   └── schema_validator.py
└── exceptions.py
```

## Public Package Interface

The root package, `dataproc`, exposes the primary processing components.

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

The public exports are:

| Component | Purpose |
|---|---|
| `Dataset` | Unified dataset interface |
| `ColumnSchema` | Definition of an individual column schema |
| `DataSchema` | Definition of a dataset schema |
| `BatchProcessor` | Divides an in-memory DataFrame into batches |
| `StreamingProcessor` | Reads supported files incrementally |
| `StreamingPipeline` | Applies processing functions to streamed batches |
| `__version__` | Package version |

## Dataset API

The Dataset class provides a common interface for dataset operations.

### Initialization

A Dataset can be initialized using a Pandas DataFrame.

```python
import pandas as pd
from dataproc import Dataset

dataframe = pd.DataFrame(
    {
        "name": ["Alice", "Bob"],
        "age": [24, 30],
    }
)

dataset = Dataset(dataframe)
```

The constructor validates that the input is a Pandas DataFrame and stores an independent copy.

### Loading Data

The following class methods are available:

| Method | Description |
|---|---|
| `Dataset.from_csv(path, delimiter=",", has_header=True)` | Loads a CSV file |
| `Dataset.from_json(path)` | Loads a standard JSON object or array |
| `Dataset.from_parquet(path)` | Loads a Parquet file |

The loading operations use the corresponding reader modules in `dataproc.io.readers`.

### Accessing Data

The `dataframe` property returns a copy of the stored DataFrame.

```python
dataframe = dataset.dataframe
```

Changes made to the returned DataFrame do not directly modify the Dataset's internal DataFrame.

### Validation

The `validate(schema)` method validates the stored DataFrame against a DataSchema.

```python
dataset.validate(schema)
```

The method returns the Dataset instance when validation succeeds. Schema validation logic is implemented in `dataproc.validation.schema_validator`.

### Transformations

The Dataset API provides the following operations:

| Method | Description |
|---|---|
| `filter(condition)` | Filters rows using a Boolean Series |
| `select(columns)` | Selects specified columns |
| `sort(columns, ascending=True)` | Sorts records by one or more columns |
| `transform(column, transformation, new_column=None)` | Applies a callable transformation to column values |

Each transformation delegates to its corresponding function in `dataproc.transformations` and returns a new Dataset instance.

Example:

```python
dataset = Dataset.from_csv("data.csv")

result = (
    dataset.filter(dataset.dataframe["age"] >= 18)
    .select(["name", "age"])
    .sort(["age"], ascending=False)
)
```

## Batch Processing

### BatchProcessor

`BatchProcessor` divides an in-memory Pandas DataFrame into smaller DataFrame batches.

Constructor:

```python
BatchProcessor(
    dataframe,
    batch_size=1000,
)
```

Parameters:

- `dataframe`: Source Pandas DataFrame.
- `batch_size`: Maximum number of rows in each batch. Must be a positive integer.

The `process_batches()` method returns an iterator that yields independent DataFrame copies.

```python
from dataproc import BatchProcessor

processor = BatchProcessor(
    dataframe,
    batch_size=500,
)

for batch in processor.process_batches():
    process(batch)
```

The class also supports direct iteration:

```python
for batch in processor:
    process(batch)
```

### Dataset Batch Interface

The Dataset class provides `iter_batches(batch_size=1000)`.

```python
for batch in dataset.iter_batches(batch_size=500):
    process(batch)
```

This interface uses BatchProcessor internally.

Batch processing divides an already-loaded DataFrame into smaller units. It does not reduce the memory required to load the original DataFrame.

## Memory-Efficient Streaming

### StreamingProcessor

StreamingProcessor reads supported files incrementally and yields DataFrame chunks.

Constructor:

```python
StreamingProcessor(
    path,
    file_format,
    chunk_size=1000,
    delimiter=",",
    has_header=True,
)
```

Parameters:

- `path`: Input file path.
- `file_format`: Supported format: `csv`, `json`, or `parquet`.
- `chunk_size`: Number of records requested per chunk.
- `delimiter`: Single-character CSV delimiter.
- `has_header`: Whether the CSV file contains a header row.

The `stream()` method returns an iterator of DataFrames. Direct iteration is also supported.

### CSV Streaming

CSV streaming reads rows incrementally and groups them into chunks.

```python
processor = StreamingProcessor(
    path="data.csv",
    file_format="csv",
    chunk_size=1000,
    delimiter=",",
    has_header=True,
)

for chunk in processor.stream():
    process(chunk)
```

When the CSV file does not contain a header, generated column names follow the `column_1`, `column_2` naming pattern.

### JSON Lines Streaming

The streaming implementation supports JSON Lines records.

Each non-empty line must contain a JSON object.

```text
{"name": "Alice", "age": 24}
{"name": "Bob", "age": 30}
{"name": "Charlie", "age": 28}
```

Usage:

```python
processor = StreamingProcessor(
    path="data.jsonl",
    file_format="json",
    chunk_size=1000,
)

for chunk in processor:
    process(chunk)
```

The processor validates that each record is a JSON object.

Standard JSON arrays and objects are supported by the regular JSON reader, but are not the format handled by the current streaming JSON implementation.

### Parquet Streaming

Parquet streaming uses PyArrow's ParquetFile interface and its record-batch iterator.

```python
processor = StreamingProcessor(
    path="data.parquet",
    file_format="parquet",
    chunk_size=1000,
)

for chunk in processor:
    process(chunk)
```

Each PyArrow record batch is converted into a Pandas DataFrame before being yielded.

### Dataset Streaming Interface

The Dataset class provides a class method for direct file streaming.

```python
for chunk in Dataset.stream(
    path="data.csv",
    file_format="csv",
    chunk_size=1000,
):
    process(chunk)
```

The method creates a StreamingProcessor and yields its output chunks.

## Streaming Pipeline

### Overview

StreamingPipeline applies a sequence of callable processing functions to each DataFrame batch from an iterable source.

The pipeline processes one batch at a time and yields the processed result.

### Initialization

```python
pipeline = StreamingPipeline(
    source=source,
    processors=[
        processor_one,
        processor_two,
    ],
)
```

Parameters:

- `source`: Iterable that provides Pandas DataFrame batches.
- `processors`: Optional iterable of callable DataFrame processing functions.

### Adding Processing Steps

The `add_step()` method registers another processing function.

```python
pipeline.add_step(processor_three)
```

It returns the pipeline instance, allowing method chaining.

### Running the Pipeline

The `run()` method returns an iterator of processed DataFrames.

```python
for batch in pipeline.run():
    process(batch)
```

Direct iteration is also supported:

```python
for batch in pipeline:
    process(batch)
```

Each processing function receives the output of the previous function for the current batch.

Processing functions must return Pandas DataFrames.

### Dataset Pipeline Interface

The Dataset class provides `stream_pipeline()` to create a streaming pipeline directly from a file.

```python
pipeline = Dataset.stream_pipeline(
    path="data.csv",
    file_format="csv",
    chunk_size=1000,
    processors=[
        lambda dataframe: dataframe.dropna(),
        lambda dataframe: dataframe.reset_index(drop=True),
    ],
)

for batch in pipeline:
    process(batch)
```

This interface combines StreamingProcessor and StreamingPipeline.

## Integrated Processing Workflow

The main processing workflow can be represented as:

```text
Input File
    |
    v
StreamingProcessor
    |
    v
DataFrame Batch
    |
    v
StreamingPipeline
    |
    +--> Processing Function 1
    |
    +--> Processing Function 2
    |
    +--> Additional Processing Functions
    |
    v
Processed DataFrame Batch
    |
    v
Consumer
```

For in-memory datasets, BatchProcessor provides a separate batch iteration workflow:

```text
Loaded Dataset
    |
    v
BatchProcessor
    |
    v
DataFrame Batches
    |
    v
Batch Consumer
```

## Error Handling

The framework defines custom exceptions in `dataproc.exceptions`.

### DataLoadingError

Raised when a supported dataset cannot be loaded or streamed.

Examples include file access problems, invalid input data, and unsupported data structures.

### DataValidationError

Raised when an input or processing configuration does not meet the required conditions.

Examples include:

- Invalid DataFrame input.
- Invalid batch or chunk size.
- Unsupported streaming file format.
- Invalid streaming configuration.
- Invalid pipeline source or processing function output.

Example:

```python
from dataproc.exceptions import (
    DataLoadingError,
    DataValidationError,
)

try:
    dataset = Dataset.from_csv("data.csv")
except DataLoadingError as error:
    print(error)
```

## Memory Considerations

Batch processing and streaming address different processing scenarios.

**Batch processing:**

- Operates on a DataFrame already loaded into memory.
- Produces smaller independent DataFrame copies.
- Supports incremental downstream handling of the in-memory dataset.
- Does not avoid the initial full dataset load.

**Streaming processing:**

- Reads supported files incrementally.
- Yields DataFrame chunks instead of loading the entire input into one DataFrame.
- Allows downstream pipeline processing one chunk at a time.
- Helps limit the amount of input data held in memory at once.

Actual memory usage also depends on the size and structure of individual records and the operations applied to each batch.

## Implementation Modules

| Module | Responsibility |
|---|---|
| `core/dataset.py` | Unified Dataset interface |
| `core/schema.py` | Column and dataset schema definitions |
| `execution/batch_processor.py` | In-memory batch processing |
| `execution/streaming_processor.py` | Incremental file streaming |
| `pipeline/streaming_pipeline.py` | Sequential streamed batch processing |
| `io/readers/` | CSV, JSON, and Parquet readers |
| `transformations/` | DataFrame transformation functions |
| `validation/schema_validator.py` | Dataset schema validation |
| `exceptions.py` | Custom framework exceptions |
| `__init__.py` | Public package exports |

## Development Configuration

Project metadata and dependencies are maintained in `pyproject.toml`.

The project uses:

- Python 3.12 or later.
- setuptools as the build backend.
- Pandas for DataFrame operations.
- PyArrow for Parquet operations.
- pytest as a development dependency.
- Ruff as a development dependency and code-formatting/linting tool.

Install development dependencies with:

```bash
pip install -e ".[dev]"
```

## Current Implementation Scope

The current implementation includes dataset loading, schema validation, transformations, batch processing, streaming processing, and streaming pipeline integration.

The following areas are not represented as completed functionality:

- File writer implementations.
- Performance monitoring.
- Completed benchmark infrastructure.

These areas may be developed separately without changing the documented scope of the current processing components.
