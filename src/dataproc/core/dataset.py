"""Unified dataset interface."""

from collections.abc import Callable, Iterator
from pathlib import Path

import pandas as pd

from ..core.config import FrameworkConfig
from ..core.schema import DataSchema
from ..exceptions import DataValidationError
from ..execution import BatchProcessor, StreamingProcessor
from ..io.readers import read_csv, read_json, read_parquet
from ..pipeline import StreamingPipeline
from ..transformations import (
    filter_dataframe,
    select_columns,
    sort_dataframe,
    transform_column,
)
from ..validation import validate_schema


class Dataset:
    """Provide a unified interface for dataset operations."""

    def __init__(self, dataframe: pd.DataFrame) -> None:
        """Initialize a Dataset with an independent DataFrame copy."""

        if not isinstance(dataframe, pd.DataFrame):
            raise DataValidationError(
                "Input must be a Pandas DataFrame."
            )

        self._dataframe = dataframe.copy()

    @classmethod
    def _from_owned_dataframe(
        cls,
        dataframe: pd.DataFrame,
    ) -> "Dataset":
        """Create a Dataset from a newly owned internal DataFrame."""

        if not isinstance(dataframe, pd.DataFrame):
            raise DataValidationError(
                "Input must be a Pandas DataFrame."
            )

        dataset = cls.__new__(cls)
        dataset._dataframe = dataframe

        return dataset

    @classmethod
    def from_csv(
        cls,
        path: str | Path,
        delimiter: str = ",",
        has_header: bool = True,
    ) -> "Dataset":
        """Load a CSV file and create a Dataset."""

        dataframe = read_csv(
            path,
            delimiter=delimiter,
            has_header=has_header,
        )

        return cls._from_owned_dataframe(dataframe)

    @classmethod
    def from_json(cls, path: str | Path) -> "Dataset":
        """Load a JSON file and create a Dataset."""

        dataframe = read_json(path)

        return cls._from_owned_dataframe(dataframe)

    @classmethod
    def from_parquet(cls, path: str | Path) -> "Dataset":
        """Load a Parquet file and create a Dataset."""

        dataframe = read_parquet(path)

        return cls._from_owned_dataframe(dataframe)

    @property
    def dataframe(self) -> pd.DataFrame:
        """Return an independent copy of the dataset."""

        return self._dataframe.copy()

    def validate(self, schema: DataSchema) -> "Dataset":
        """Validate the dataset against a schema."""

        validate_schema(self._dataframe, schema)

        return self

    def filter(self, condition: pd.Series) -> "Dataset":
        """Filter dataset rows using a Boolean condition."""

        dataframe = filter_dataframe(
            self._dataframe,
            condition,
        )

        return self._from_owned_dataframe(dataframe)

    def select(self, columns: list[str]) -> "Dataset":
        """Select specified columns from the dataset."""

        dataframe = select_columns(
            self._dataframe,
            columns,
        )

        return self._from_owned_dataframe(dataframe)

    def sort(
        self,
        columns: list[str],
        ascending: bool | list[bool] = True,
    ) -> "Dataset":
        """Sort dataset rows using one or more columns."""

        dataframe = sort_dataframe(
            self._dataframe,
            columns,
            ascending=ascending,
        )

        return self._from_owned_dataframe(dataframe)

    def transform(
        self,
        column: str,
        transformation: Callable,
        new_column: str | None = None,
        vectorized: bool = False,
    ) -> "Dataset":
        """Transform a column using scalar or vectorized processing."""

        dataframe = transform_column(
            self._dataframe,
            column,
            transformation,
            new_column=new_column,
            vectorized=vectorized,
        )

        return self._from_owned_dataframe(dataframe)

    def iter_batches(
        self,
        batch_size: int | None = None,
        config: FrameworkConfig | None = None,
    ) -> Iterator[pd.DataFrame]:
        """Yield the in-memory dataset as configurable batches."""

        processor = BatchProcessor(
            self._dataframe,
            batch_size=batch_size,
            config=config,
        )

        yield from processor.process_batches()

    @classmethod
    def stream(
        cls,
        path: str | Path,
        file_format: str,
        chunk_size: int | None = None,
        delimiter: str = ",",
        has_header: bool = True,
        config: FrameworkConfig | None = None,
    ) -> Iterator[pd.DataFrame]:
        """Stream file data as incremental DataFrame batches."""

        processor = StreamingProcessor(
            path=path,
            file_format=file_format,
            chunk_size=chunk_size,
            delimiter=delimiter,
            has_header=has_header,
            config=config,
        )

        yield from processor.stream()

    @classmethod
    def stream_pipeline(
        cls,
        path: str | Path,
        file_format: str,
        processors: list[
            Callable[[pd.DataFrame], pd.DataFrame]
        ] | None = None,
        chunk_size: int | None = None,
        delimiter: str = ",",
        has_header: bool = True,
        config: FrameworkConfig | None = None,
    ) -> StreamingPipeline:
        """Create a processing pipeline for streamed file batches."""

        source = StreamingProcessor(
            path=path,
            file_format=file_format,
            chunk_size=chunk_size,
            delimiter=delimiter,
            has_header=has_header,
            config=config,
        )

        return StreamingPipeline(
            source=source,
            processors=processors,
        )
