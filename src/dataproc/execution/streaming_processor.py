"""Memory-efficient streaming operations for datasets."""

import csv
import json
from collections.abc import Iterator
from itertools import chain, islice
from pathlib import Path

import pandas as pd

from ..core.config import FrameworkConfig
from ..exceptions import (
    DataConfigurationError,
    DataLoadingError,
    DataValidationError,
)
from ..utils.logging import get_logger

logger = get_logger("execution.streaming_processor")


class StreamingProcessor:
    """Stream datasets incrementally from supported file formats."""

    def __init__(
        self,
        path: str | Path,
        file_format: str,
        chunk_size: int | None = None,
        delimiter: str = ",",
        has_header: bool = True,
        config: FrameworkConfig | None = None,
    ) -> None:
        """Initialize the streaming processor."""

        if config is not None and not isinstance(config, FrameworkConfig):
            raise DataConfigurationError(
                "config must be a FrameworkConfig instance."
            )

        settings = config or FrameworkConfig()
        resolved_chunk_size = (
            settings.chunk_size if chunk_size is None else chunk_size
        )

        if not isinstance(path, (str, Path)) or not str(path).strip():
            raise DataValidationError(
                "File path must be a non-empty string or Path."
            )

        if file_format not in {"csv", "json", "parquet"}:
            raise DataValidationError(
                "File format must be csv, json, or parquet."
            )

        if (
            isinstance(resolved_chunk_size, bool)
            or not isinstance(resolved_chunk_size, int)
            or resolved_chunk_size <= 0
        ):
            raise DataValidationError(
                "Chunk size must be a positive integer."
            )

        if not isinstance(delimiter, str) or len(delimiter) != 1:
            raise DataValidationError(
                "Delimiter must be exactly one character."
            )

        if not isinstance(has_header, bool):
            raise DataValidationError(
                "has_header must be a boolean."
            )

        self.path = Path(path)
        self.file_format = file_format
        self.chunk_size = resolved_chunk_size
        self.delimiter = delimiter
        self.has_header = has_header

    def stream(self) -> Iterator[pd.DataFrame]:
        """Yield dataset chunks from the selected file format."""

        logger.info(
            "Streaming started",
            extra={
                "context": {
                    "path": str(self.path),
                    "file_format": self.file_format,
                    "chunk_size": self.chunk_size,
                }
            },
        )

        try:
            if self.file_format == "csv":
                yield from self._stream_csv()
            elif self.file_format == "json":
                yield from self._stream_json()
            else:
                yield from self._stream_parquet()

        except DataLoadingError:
            logger.exception(
                "Streaming failed",
                extra={"context": {"path": str(self.path)}},
            )
            raise

        logger.info(
            "Streaming completed",
            extra={"context": {"path": str(self.path)}},
        )

    def _stream_csv(self) -> Iterator[pd.DataFrame]:
        """Stream CSV records in configurable chunks."""

        try:
            with self.path.open(
                "r",
                encoding="utf-8",
                newline="",
            ) as file:
                reader = csv.reader(file, delimiter=self.delimiter)

                if self.has_header:
                    columns = next(reader, None)
                    rows = reader
                else:
                    first_row = next(reader, None)

                    if first_row is None:
                        return

                    columns = [
                        f"column_{index + 1}"
                        for index in range(len(first_row))
                    ]
                    rows = chain([first_row], reader)

                chunk_number = 0

                while True:
                    batch = list(islice(rows, self.chunk_size))

                    if not batch:
                        break

                    chunk_number += 1
                    dataframe = pd.DataFrame(batch, columns=columns)

                    logger.debug(
                        "CSV chunk processed",
                        extra={
                            "context": {
                                "chunk_number": chunk_number,
                                "rows": len(dataframe),
                            }
                        },
                    )

                    yield dataframe

        except (OSError, UnicodeError, csv.Error, ValueError) as exc:
            raise DataLoadingError(
                f"Unable to stream CSV file: {exc}"
            ) from exc

    def _stream_json(self) -> Iterator[pd.DataFrame]:
        """Stream JSON Lines records in configurable chunks."""

        try:
            with self.path.open("r", encoding="utf-8") as file:
                records = []
                chunk_number = 0

                for line_number, line in enumerate(file, start=1):
                    if not line.strip():
                        continue

                    try:
                        record = json.loads(line)
                    except json.JSONDecodeError as exc:
                        raise DataLoadingError(
                            f"Invalid JSON at line {line_number}: {exc}"
                        ) from exc

                    if not isinstance(record, dict):
                        raise DataLoadingError(
                            "Each JSON Lines record must be an object."
                        )

                    records.append(record)

                    if len(records) == self.chunk_size:
                        chunk_number += 1
                        dataframe = pd.DataFrame(records)

                        logger.debug(
                            "JSON chunk processed",
                            extra={
                                "context": {
                                    "chunk_number": chunk_number,
                                    "rows": len(dataframe),
                                }
                            },
                        )

                        yield dataframe
                        records = []

                if records:
                    chunk_number += 1
                    dataframe = pd.DataFrame(records)

                    logger.debug(
                        "JSON chunk processed",
                        extra={
                            "context": {
                                "chunk_number": chunk_number,
                                "rows": len(dataframe),
                            }
                        },
                    )

                    yield dataframe

        except (OSError, UnicodeError) as exc:
            raise DataLoadingError(
                f"Unable to stream JSON file: {exc}"
            ) from exc

    def _stream_parquet(self) -> Iterator[pd.DataFrame]:
        """Stream Parquet records using PyArrow record batches."""

        try:
            import pyarrow.parquet as parquet

            parquet_file = parquet.ParquetFile(self.path)
            chunk_number = 0

            for batch in parquet_file.iter_batches(
                batch_size=self.chunk_size
            ):
                chunk_number += 1
                dataframe = batch.to_pandas()

                logger.debug(
                    "Parquet chunk processed",
                    extra={
                        "context": {
                            "chunk_number": chunk_number,
                            "rows": len(dataframe),
                        }
                    },
                )

                yield dataframe

        except Exception as exc:
            if isinstance(exc, DataLoadingError):
                raise

            raise DataLoadingError(
                f"Unable to stream Parquet file: {exc}"
            ) from exc

    def __iter__(self) -> Iterator[pd.DataFrame]:
        """Allow direct iteration over streamed dataset chunks."""

        return self.stream()
