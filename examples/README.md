# Reproducible Examples

This directory contains standalone examples demonstrating the features of the High-Performance Data Processing Framework.

Each example generates its own sample data. No external datasets or downloads are required.

## Prerequisites

Use Python 3.12 or later.

From the project root, install the framework and its dependencies:

    python -m pip install -e .

Run all examples from the project root directory.

## Running Examples

Use the following command format:

    PYTHONPATH=src python examples/01_basic_data_loading.py

## Available Examples

| Example                      | Description                                                                 |
| ---------------------------- | --------------------------------------------------------------------------- |
| `01_basic_data_loading.py`   | Load CSV, JSON, and Parquet datasets using the unified Dataset API.         |
| `02_schema_validation.py`    | Define schemas and validate dataset structure, data types, and constraints. |
| `03_data_transformations.py` | Apply filtering, column selection, sorting, and vectorized transformations. |
| `04_batch_processing.py`     | Process datasets incrementally using configurable batches.                  |
| `05_streaming_processing.py` | Read CSV files incrementally using memory-efficient streaming.              |
| `06_streaming_pipeline.py`   | Combine streaming with sequential data transformation steps.                |
| `07_structured_logging.py`   | Configure JSON structured logging and observe processing events.            |

## Execution Commands

Run individual examples from the project root:

    PYTHONPATH=src python examples/01_basic_data_loading.py
    PYTHONPATH=src python examples/02_schema_validation.py
    PYTHONPATH=src python examples/03_data_transformations.py
    PYTHONPATH=src python examples/04_batch_processing.py
    PYTHONPATH=src python examples/05_streaming_processing.py
    PYTHONPATH=src python examples/06_streaming_pipeline.py
    PYTHONPATH=src python examples/07_structured_logging.py

## Notes

- Examples use temporary directories where files are required.
- Generated sample data is removed automatically when each example finishes.
- Examples are independent and can be executed separately.
- The examples are intended for learning and demonstrating the public framework API.
