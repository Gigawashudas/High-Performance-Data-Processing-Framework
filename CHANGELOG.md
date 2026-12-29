# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-29

### Added

- CSV, JSON, and Parquet dataset loading.
- Unified `Dataset` API for common data operations.
- Schema definitions using `ColumnSchema` and `DataSchema`.
- Dataset schema validation, including data types, nullability, required columns, and numeric constraints.
- Data transformations for filtering, column selection, sorting, and column value transformation.
- Configurable batch processing through `BatchProcessor`.
- Memory-efficient incremental processing through `StreamingProcessor`.
- CSV, JSON Lines, and Parquet streaming support.
- Reusable sequential processing pipelines through `StreamingPipeline`.
- Configurable framework behavior using `FrameworkConfig`.
- Structured JSON and text logging utilities.
- Custom framework exceptions for loading, validation, and configuration errors.
- Practical examples demonstrating framework functionality.
- Unit tests covering core framework components.
- Benchmarking tools for evaluating processing performance.
- Continuous integration workflow for automated quality checks.
- Documentation covering installation, usage, public APIs, and internal architecture.

### Technical Details

- Requires Python 3.12 or later.
- Supports Pandas 3.x.
- Supports PyArrow 25.x to 27.x.

[0.1.0]: https://github.com/Gigawashudas/High-Performance-Data-Processing-Framework/releases/tag/v0.1.0
