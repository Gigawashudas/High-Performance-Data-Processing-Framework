# Architecture

This document describes the internal architecture, module organization, component responsibilities, and data processing workflows of the High-Performance Data Processing Framework.

## Table of Contents

- [Architectural Overview](#architectural-overview)
- [Design Principles](#design-principles)
- [Project Structure](#project-structure)
- [Core Components](#core-components)
- [Data Loading Architecture](#data-loading-architecture)
- [Schema Validation Architecture](#schema-validation-architecture)
- [Transformation Architecture](#transformation-architecture)
- [Execution Architecture](#execution-architecture)
- [Streaming Pipeline Architecture](#streaming-pipeline-architecture)
- [Configuration Architecture](#configuration-architecture)
- [Logging Architecture](#logging-architecture)
- [Exception Architecture](#exception-architecture)
- [Data Processing Workflows](#data-processing-workflows)
- [Memory Management](#memory-management)
- [Extension Points](#extension-points)
- [Related Documentation](#related-documentation)

---

## Architectural Overview

The framework follows a modular architecture built around Pandas DataFrames.

Its primary objective is to provide reusable components for data loading, schema validation, transformation, batch processing, and incremental streaming.

The `Dataset` class acts as the main interface for standard dataset operations. Specialized components handle individual responsibilities, keeping the implementation modular and reusable.

The architecture consists of the following major layers:

- **Core:** Dataset interface, schema definitions, and framework configuration.
- **Data Loading:** Format-specific CSV, JSON, and Parquet readers.
- **Validation:** Dataset schema validation.
- **Transformations:** Reusable DataFrame operations.
- **Execution:** Batch and incremental streaming processors.
- **Pipeline:** Sequential processing of streamed DataFrame batches.
- **Utilities:** Structured logging utilities.
- **Exceptions:** Framework-specific error hierarchy.

### High-Level Architecture

```text
                 Input Files
                      |
                      v
              Data Loading Layer
                      |
                      v
                Dataset API
                      |
          +-----------+-----------+
          |           |           |
          v           v           v
      Validation  Transformations  Batch Processing
          |           |           |
          +-----------+-----------+
                      |
                      v
               Dataset Operations


                 Input Files
                      |
                      v
             Streaming Processor
                      |
                      v
               DataFrame Batches
                      |
                      v
              Streaming Pipeline
                      |
                      v
               Processed Batches


        Configuration / Logging / Exceptions
                  Support All Components
```

## Design Principles

The framework follows these architectural principles.

### Modularity

Each module has a clearly defined responsibility. Data loading, validation, transformations, and execution are implemented independently.

### Separation of Concerns

The Dataset API coordinates operations without directly implementing every processing algorithm.

### Reusability

Processing components can be used independently or through the unified Dataset interface.

### Memory Efficiency

Streaming components process data incrementally instead of requiring an entire input dataset to be loaded into memory.

### Configurability

`FrameworkConfig` centralizes batch size, chunk size, and logging settings.

### Consistent Error Handling

Custom exceptions provide a predictable error hierarchy for loading, validation, and configuration failures.

### Extensibility

The modular structure allows additional readers, transformations, and processing components to be introduced without redesigning the entire framework.

---

## Project Structure

The repository is organized into the following modules:

```text
High-Performance-Data-Processing-Framework/
|
+-- benchmarks/
|   +-- benchmark_processing.py
|
+-- docs/
|   +-- README.md
|   +-- USER_GUIDE.md
|   +-- API_REFERENCE.md
|   +-- ARCHITECTURE.md
|
+-- examples/
|   +-- 01_basic_data_loading.py
|   +-- 02_schema_validation.py
|   +-- 03_data_transformations.py
|   +-- 04_batch_processing.py
|   +-- 05_streaming_processing.py
|   +-- 06_streaming_pipeline.py
|   +-- 07_structured_logging.py
|   +-- README.md
|
+-- src/
|   +-- dataproc/
|       +-- __init__.py
|       +-- exceptions.py
|       |
|       +-- core/
|       |   +-- __init__.py
|       |   +-- config.py
|       |   +-- dataset.py
|       |   +-- schema.py
|       |
|       +-- io/
|       |   +-- __init__.py
|       |   |
|       |   +-- readers/
|       |   |   +-- __init__.py
|       |   |   +-- csv_reader.py
|       |   |   +-- json_reader.py
|       |   |   +-- parquet_reader.py
|       |   |
|       |   +-- writers/
|       |       +-- __init__.py
|       |
|       +-- validation/
|       |   +-- __init__.py
|       |   +-- schema_validator.py
|       |
|       +-- transformations/
|       |   +-- __init__.py
|       |   +-- filtering.py
|       |   +-- column_selection.py
|       |   +-- sorting.py
|       |   +-- column_transformation.py
|       |
|       +-- execution/
|       |   +-- __init__.py
|       |   +-- batch_processor.py
|       |   +-- streaming_processor.py
|       |
|       +-- pipeline/
|       |   +-- __init__.py
|       |   +-- streaming_pipeline.py
|       |
|       +-- utils/
|       |   +-- __init__.py
|       |   +-- logging.py
|       |
|       +-- monitoring/
|           +-- __init__.py
|
+-- tests/
|
+-- .github/
|   +-- workflows/
|
+-- CHANGELOG.md
+-- README.md
+-- pyproject.toml
```

### Module Responsibilities

| Module             | Responsibility                                 |
| ------------------ | ---------------------------------------------- |
| `core/`            | Dataset, schema, and framework configuration   |
| `io/readers/`      | CSV, JSON, and Parquet reading                 |
| `io/writers/`      | Reserved for future data-writing functionality |
| `validation/`      | Schema validation                              |
| `transformations/` | DataFrame transformation operations            |
| `execution/`       | Batch and streaming processing                 |
| `pipeline/`        | Sequential streaming pipelines                 |
| `utils/`           | Shared utilities, including logging            |
| `monitoring/`      | Reserved for future monitoring functionality   |
| `exceptions.py`    | Framework-specific exceptions                  |
| `benchmarks/`      | Performance measurement                        |
| `examples/`        | Practical usage demonstrations                 |
| `tests/`           | Automated test suite                           |

The `io/writers/` and `monitoring/` directories are reserved for potential future functionality.

---

## Core Components

### Dataset

`Dataset` is the primary interface for working with data.

It manages an underlying Pandas DataFrame and provides methods for:

- Loading CSV, JSON, and Parquet datasets.
- Accessing an independent copy of the underlying DataFrame.
- Validating data against a schema.
- Filtering rows.
- Selecting columns.
- Sorting records.
- Transforming column values.
- Dividing datasets into batches.
- Streaming data from supported file formats.
- Creating streaming pipelines.

The Dataset class delegates specialized operations to the corresponding modules.

### Schema

The schema module defines the expected structure and constraints of a dataset.

It contains:

- `ColumnSchema`: Defines individual column requirements.
- `DataSchema`: Groups column definitions and controls extra-column handling.

The validation module uses these definitions to evaluate DataFrames.

### FrameworkConfig

`FrameworkConfig` provides centralized configuration for:

- Default batch size.
- Default streaming chunk size.
- Logging level.
- Logging format.

It is an immutable configuration object implemented as a frozen dataclass.

---

## Data Loading Architecture

The data loading layer provides format-specific readers that convert supported input files into Pandas DataFrames.

The framework currently supports:

- CSV
- JSON
- Parquet

### Loading Components

| Reader           | Responsibility                                                   |
| ---------------- | ---------------------------------------------------------------- |
| `read_csv()`     | Reads CSV files with configurable delimiters and header handling |
| `read_json()`    | Reads JSON objects and lists of objects                          |
| `read_parquet()` | Reads Parquet files using PyArrow                                |

### CSV Loading

The CSV reader supports:

- Configurable delimiters.
- Files with headers.
- Files without headers.
- Generated column names for headerless files.

When a CSV file has no header, the reader generates column names such as `column_1`, `column_2`, and so on.

### JSON Loading

The JSON reader supports two input structures:

- A single JSON object, converted into a single-row DataFrame.
- A list of JSON objects, converted into a DataFrame containing multiple rows.

### Parquet Loading

The Parquet reader uses PyArrow to read Parquet files and convert their contents into Pandas DataFrames.

### Loading Workflow

```text
Input File
    |
    v
Dataset.from_<format>()
    |
    v
Format-Specific Reader
    |
    v
Read and Parse Input
    |
    v
Pandas DataFrame
    |
    v
Dataset Instance
```

Loading failures are reported through `DataLoadingError`.

---

## Schema Validation Architecture

The validation layer checks whether a DataFrame satisfies the requirements defined by a `DataSchema`.

### Schema Definitions

`ColumnSchema` describes an individual column using:

- Column name.
- Expected data type.
- Whether the column is required.
- Whether null values are allowed.
- Optional minimum numeric value.
- Optional maximum numeric value.

`DataSchema` groups column definitions and controls whether additional columns are permitted.

### Validation Responsibilities

The validation process checks:

**Required Columns**

Verifies that all required columns exist in the DataFrame.

**Data Types**

Compares the actual column data type with the expected data type.

**Nullability**

Checks whether columns that disallow null values contain missing values.

**Extra Columns**

Checks whether additional columns are permitted by the schema.

**Numeric Constraints**

Validates configured minimum and maximum values for numeric columns.

Columns with numeric constraints must contain numeric data.

### Validation Workflow

```text
             Dataset
                |
                v
             DataSchema
                |
                v
       ColumnSchema Definitions
                |
                v
       Required Column Checks
                |
                v
         Data Type Checks
                |
                v
        Nullability Checks
                |
                v
        Extra Column Checks
                |
                v
     Numeric Constraint Checks
                |
                v
       Validation Complete
                |
           +----+----+
           |         |
           v         v
         Success   Failure
           |         |
           v         v
          None  DataValidationError
```

The `validate_schema()` function returns `None` when validation succeeds and raises `DataValidationError` when validation fails.

The public `Dataset.validate()` method returns the Dataset instance after successful validation.

Schema validation checks the existing data. It does not automatically convert columns to their expected data types.

---

## Transformation Architecture

The transformation layer contains reusable operations for manipulating Pandas DataFrames.

The Dataset API delegates transformation operations to this layer.

### Supported Transformations

**Filtering**

Selects rows that satisfy a Boolean condition.

**Column Selection**

Creates a DataFrame containing only the requested columns.

**Sorting**

Sorts records using one or more columns and configurable ascending or descending order.

**Column Transformation**

Applies a transformation to column values.

Two execution modes are supported:

- Scalar transformation: Applies a function to individual values.
- Vectorized transformation: Applies a function to the entire Pandas Series.

### Transformation Modules

| Module                     | Responsibility                                      |
| -------------------------- | --------------------------------------------------- |
| `filtering.py`             | Filters DataFrame rows using a Boolean condition    |
| `column_selection.py`      | Selects requested DataFrame columns                 |
| `sorting.py`               | Sorts DataFrame records                             |
| `column_transformation.py` | Applies scalar or vectorized column transformations |

### Transformation Workflow

```text
          Dataset
              |
              v
      Dataset Operation
              |
              v
     Transformation Module
              |
              v
      Pandas DataFrame
              |
              v
     Process Transformation
              |
              v
      Resulting DataFrame
              |
              v
       New Dataset Instance
```

Dataset transformation methods return new Dataset instances. The original Dataset remains separate from the returned result.

---

## Execution Architecture

The execution layer provides components for processing datasets in batches or incrementally.

It contains two primary components:

- `BatchProcessor`
- `StreamingProcessor`

### Batch Processing

`BatchProcessor` divides an existing Pandas DataFrame into smaller batches.

Its constructor accepts:

- A Pandas DataFrame.
- An optional batch size.
- An optional `FrameworkConfig` instance.

If no batch size is provided, the processor uses `FrameworkConfig.batch_size`. The default configured batch size is `1000`.

The batch size must be a positive integer. Boolean values are not accepted as integers for this setting.

The processor provides:

- `process_batches()` to obtain an iterator over batches.
- Direct iteration through `__iter__()`.

Each yielded batch is an independent copy of the corresponding DataFrame slice.

The processor does not load the original dataset from a file. It operates on the DataFrame supplied during initialization.

Invalid DataFrame input raises `DataValidationError`. An invalid configuration object raises `DataConfigurationError`.

### Batch Processing Workflow

```text
      Existing DataFrame
              |
              v
       BatchProcessor
              |
              v
       Resolve Batch Size
              |
              v
       Divide Into Batches
              |
              v
       Copy Each DataFrame Slice
              |
              v
        Yield Batch Iterator
```

### Streaming Processing

`StreamingProcessor` reads supported files incrementally and yields DataFrames containing a limited number of records.

It accepts:

- Input file path.
- File format.
- Optional chunk size.
- CSV delimiter.
- CSV header configuration.
- Optional `FrameworkConfig` instance.

If no chunk size is provided, the processor uses `FrameworkConfig.chunk_size`. The default configured chunk size is `1000`.

Supported formats:

| Format  | Processing Strategy                                    |
| ------- | ------------------------------------------------------ |
| CSV     | Reads records incrementally using Python CSV utilities |
| JSON    | Reads JSON Lines records incrementally                 |
| Parquet | Reads record batches using PyArrow                     |

For JSON streaming, each non-empty line must contain a JSON object. This is JSON Lines (JSONL) processing, not the same input structure as the standard JSON reader.

The processor provides:

- `stream()` to obtain an iterator over DataFrame chunks.
- Direct iteration through `__iter__()`.

The processor logs the start and successful completion of streaming operations. Loading failures are logged and re-raised as `DataLoadingError`.

### Streaming Processing Workflow

```text
          Input File
               |
               v
      StreamingProcessor
               |
               v
       Resolve Chunk Size
               |
               v
      Format-Specific Reader
               |
               v
      Read Limited Records
               |
               v
       Convert to DataFrame
               |
               v
         Yield Chunk
               |
               v
      Continue Until Complete
```

---

## Streaming Pipeline Architecture

`StreamingPipeline` applies multiple processing functions sequentially to each DataFrame batch from an iterable source.

It separates the creation of a data stream from the processing operations applied to that stream.

### Pipeline Responsibilities

The pipeline:

- Accepts an iterable source of DataFrames.
- Stores processing functions in execution order.
- Allows processing functions to be added using `add_step()`.
- Supports method chaining when adding steps.
- Validates source batches.
- Executes processing functions sequentially.
- Validates the output of each processing function.
- Yields processed batches incrementally.
- Logs processing failures and re-raises exceptions.

Each processing function must accept a Pandas DataFrame and return a Pandas DataFrame.

### Pipeline Execution

```text
          DataFrame Source
                 |
                 v
          StreamingPipeline
                 |
                 v
             Read Batch
                 |
                 v
         Validate Input Batch
                 |
                 v
           Processor 1
                 |
                 v
        Validate Processor Output
                 |
                 v
           Processor 2
                 |
                 v
        Validate Processor Output
                 |
                 v
             More Steps?
                 |
                 v
          Yield Processed Batch
                 |
                 v
         Process Next Batch
```

The `run()` method returns an iterator of processed DataFrames. Direct iteration is also supported.

A non-DataFrame source batch or processor result raises `DataValidationError`.

Exceptions raised during processor execution are logged and re-raised. The pipeline does not silently discard failed batches.

### Pipeline Composition

Processing steps are registered in the order in which they should execute.

For example:

```python
pipeline = (
    StreamingPipeline(source)
    .add_step(filter_records)
    .add_step(transform_records)
    .add_step(sort_records)
)

for batch in pipeline:
    process(batch)
```

The example demonstrates pipeline composition. The actual processing functions must be defined by the application and must accept and return Pandas DataFrames.

---

## Configuration Architecture

The configuration module provides a centralized and immutable configuration object.

### FrameworkConfig

`FrameworkConfig` is implemented as a frozen dataclass.

Its default settings are:

| Setting      |  Default | Description                                    |
| ------------ | -------: | ---------------------------------------------- |
| `batch_size` |   `1000` | Default number of rows in a batch              |
| `chunk_size` |   `1000` | Default number of records in a streaming chunk |
| `log_level`  | `"INFO"` | Logging severity level                         |
| `log_format` | `"json"` | Logging output format                          |

### Configuration Validation

Configuration values are validated when a `FrameworkConfig` instance is created.

**Batch Size and Chunk Size**

Both must be positive integers. Boolean values are rejected.

**Logging Level**

Must be a string representing one of:

- `DEBUG`
- `INFO`
- `WARNING`
- `ERROR`
- `CRITICAL`

Logging levels are validated case-insensitively.

**Logging Format**

Must be one of:

- `json`
- `text`

Invalid configuration values raise `DataConfigurationError`.

Because the dataclass is frozen, its fields cannot be reassigned after initialization.

### Configuration Workflow

```text
       FrameworkConfig
               |
               v
       Validate Settings
               |
               v
      Configuration Instance
               |
      +--------+--------+
      |        |        |
      v        v        v
    Batch  Streaming  Logging
  Processor Processor Configuration
```

Components that accept an optional configuration object use a default `FrameworkConfig` when none is supplied.

---

## Logging Architecture

The logging module provides centralized logging utilities for framework components.

It uses Python's standard `logging` module.

### Logging Components

**get_logger()**

Returns a logger within the `dataproc` logger hierarchy.

For example:

```python
logger = get_logger("execution.batch_processor")
```

This returns the logger named `dataproc.execution.batch_processor`.

Calling `get_logger()` without a name returns the main `dataproc` logger.

**configure_logging()**

Configures the main `dataproc` logger using a `FrameworkConfig` instance.

It:

- Sets the configured logging level.
- Disables propagation to ancestor loggers.
- Adds a stream handler when no handler exists.
- Configures the handler formatter.
- Updates existing handler formatters when handlers are already present.
- Returns the configured logger.

An invalid configuration object raises `DataConfigurationError`.

### JSON Logging

`JSONFormatter` converts log records into JSON-formatted strings.

The generated log record includes:

| Field       | Description                              |
| ----------- | ---------------------------------------- |
| `timestamp` | UTC timestamp in ISO 8601 format         |
| `level`     | Logging severity                         |
| `logger`    | Logger name                              |
| `message`   | Formatted log message                    |
| `module`    | Source module                            |
| `function`  | Function name                            |
| `line`      | Source line number                       |
| `context`   | Optional structured context dictionary   |
| `exception` | Optional formatted exception information |

The `context` field is included only when the log record contains a dictionary in its context attribute. The `exception` field is included when exception information is available.

JSON serialization uses `default=str` to handle values that are not directly JSON serializable.

### Text Logging

When `log_format` is set to `text`, the framework uses a conventional text formatter:

```text
timestamp level logger: message
```

### Logging Workflow

```text
      Framework Component
               |
               v
          get_logger()
               |
               v
       Dataproc Logger
               |
               v
      Configure Logging
               |
          +----+----+
          |         |
          v         v
      JSON Format  Text Format
          |         |
          v         v
      JSON Output  Text Output
```

---

## Exception Architecture

The framework defines a common exception hierarchy to provide consistent error reporting.

### Exception Hierarchy

```text
             Exception
                 |
                 v
             DataProcError
                 |
       +---------+----------+
       |         |          |
       v         v          v
DataLoadingError  DataValidationError  DataConfigurationError
```

`DataConfigurationError` additionally inherits from Python's built-in `ValueError`.

### Exception Responsibilities

| Exception                | Responsibility                                 |
| ------------------------ | ---------------------------------------------- |
| `DataProcError`          | Base exception for framework-specific errors   |
| `DataLoadingError`       | Indicates a dataset loading or reading failure |
| `DataValidationError`    | Indicates invalid data or failed validation    |
| `DataConfigurationError` | Indicates invalid framework configuration      |

### Error Handling Strategy

The framework uses specific exceptions to distinguish between different failure categories.

**Data Loading Errors**

Raised when input files cannot be read or parsed successfully.

**Data Validation Errors**

Raised when input data, schema definitions, or processing results fail required validation.

**Configuration Errors**

Raised when configuration objects or their values are invalid.

Where appropriate, execution components log errors before re-raising exceptions. This allows applications to handle failures without hiding the original problem.

---

## Data Processing Workflows

The framework supports several data processing workflows.

### Standard Dataset Workflow

```text
       Input File
           |
           v
      Dataset.from_*
           |
           v
      Pandas DataFrame
           |
           v
     Schema Validation
           |
           v
      Data Transformation
           |
           v
      Resulting Dataset
           |
           v
     Application Usage
```

### Batch Processing Workflow

```text
      Existing Dataset
             |
             v
       Dataset.iter_batches()
             |
             v
       BatchProcessor
             |
             v
       Divide Into Batches
             |
             v
       Process Each Batch
             |
             v
       Application Usage
```

### Streaming Workflow

```text
          Input File
              |
              v
        Dataset.stream()
              |
              v
      StreamingProcessor
              |
              v
      Incremental Data Chunks
              |
              v
       Application Processing
```

### Streaming Pipeline Workflow

```text
          Input File
              |
              v
        Dataset.stream()
              |
              v
      DataFrame Batch Source
              |
              v
       StreamingPipeline
              |
              v
        Processing Step 1
              |
              v
        Processing Step 2
              |
              v
        Processing Step N
              |
              v
       Processed DataFrame
              |
              v
       Application Usage
```

These workflows can be combined depending on application requirements.

---

## Memory Management

Memory efficiency is an important design consideration, particularly when processing large datasets.

The framework provides different execution strategies depending on the input data and processing requirements.

### Standard Dataset Processing

Standard dataset loading reads the input into a Pandas DataFrame.

The resulting DataFrame remains available through the Dataset instance.

The `dataframe` property returns a copy, allowing callers to work with an independent DataFrame rather than directly modifying the stored object.

Standard loading is suitable when the complete dataset can reasonably fit into available memory.

### Batch Processing

Batch processing divides an existing DataFrame into smaller independent copies.

Its primary benefit is controlling the size of the DataFrame supplied to downstream processing operations.

However, the original DataFrame remains in memory. Batch processing therefore does not eliminate the memory required to hold the complete input dataset.

### Streaming Processing

Streaming processing reads data incrementally and yields DataFrame chunks.

Instead of loading the entire input file into a single DataFrame, it processes a limited number of records at a time.

This approach can reduce peak memory requirements when the application processes and releases chunks incrementally.

The actual memory usage also depends on:

- Configured chunk size.
- Data types and record sizes.
- Processing operations.
- Whether the application retains previously processed chunks.
- Memory allocated internally by Pandas, PyArrow, and other dependencies.

### Streaming Pipelines

Streaming pipelines apply processing functions to incoming DataFrame batches.

The pipeline yields each processed batch rather than collecting all processed batches into one DataFrame.

Applications should consume batches incrementally to preserve the memory benefits of streaming.

### Memory Strategy Comparison

| Processing Strategy  | Input Handling                                    | Memory Consideration                                           |
| -------------------- | ------------------------------------------------- | -------------------------------------------------------------- |
| Standard Loading     | Loads the complete file into a DataFrame          | Requires memory for the complete DataFrame                     |
| Batch Processing     | Divides an existing DataFrame into smaller copies | Original DataFrame remains in memory                           |
| Streaming Processing | Reads input incrementally                         | Can reduce memory requirements                                 |
| Streaming Pipeline   | Processes streamed batches sequentially           | Supports incremental processing without collecting all outputs |

---

## Extension Points

The modular architecture provides several potential extension points for future development.

### Additional Data Readers

New readers can be introduced in the `io/readers/` module to support additional file formats or data sources.

A new reader should convert its input into a Pandas DataFrame and follow the framework's loading error conventions.

### Data Writers

The reserved `io/writers/` module can support future functionality for exporting DataFrames into different file formats.

### Additional Transformations

New reusable DataFrame operations can be introduced in the `transformations/` module and exposed through the Dataset API when appropriate.

### Execution Strategies

Additional execution components can be introduced in the `execution/` module to support alternative processing strategies.

### Monitoring

The reserved `monitoring/` module can support future performance metrics, execution monitoring, or resource tracking.

These are architectural extension possibilities, not claims about currently implemented functionality.

---

## Related Documentation

- [Documentation Index](README.md)
- [User Guide](USER_GUIDE.md)
- [API Reference](API_REFERENCE.md)
- [Runnable Examples](../examples/README.md)
- [Project README](../README.md)
- [Changelog](../CHANGELOG.md)
