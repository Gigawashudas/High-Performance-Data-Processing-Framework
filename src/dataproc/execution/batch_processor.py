"""Batch processing operations for datasets."""

from collections.abc import Iterator

import pandas as pd

from ..exceptions import DataValidationError


class BatchProcessor:
    """Divide datasets into configurable batches."""

    def __init__(
        self,
        dataframe: pd.DataFrame,
        batch_size: int = 1000,
    ) -> None:
        """Initialize the batch processor."""

        if not isinstance(dataframe, pd.DataFrame):
            raise DataValidationError(
                "Input must be a Pandas DataFrame."
            )

        if (
            isinstance(batch_size, bool)
            or not isinstance(batch_size, int)
            or batch_size <= 0
        ):
            raise DataValidationError(
                "Batch size must be a positive integer."
            )

        self._dataframe = dataframe
        self.batch_size = batch_size

    def process_batches(self) -> Iterator[pd.DataFrame]:
        """Yield dataset batches one at a time."""

        total_rows = len(self._dataframe)

        for start in range(0, total_rows, self.batch_size):
            end = start + self.batch_size

            yield self._dataframe.iloc[start:end].copy()

    def __iter__(self) -> Iterator[pd.DataFrame]:
        """Allow direct iteration over dataset batches."""

        return self.process_batches()
