"""Batch processing operations for datasets."""

from collections.abc import Iterator
from math import ceil

import pandas as pd

from ..core.config import FrameworkConfig
from ..exceptions import DataConfigurationError, DataValidationError
from ..utils.logging import get_logger

logger = get_logger("execution.batch_processor")


class BatchProcessor:
    """Divide datasets into configurable batches."""

    def __init__(
        self,
        dataframe: pd.DataFrame,
        batch_size: int | None = None,
        config: FrameworkConfig | None = None,
    ) -> None:
        """Initialize the batch processor."""

        if not isinstance(dataframe, pd.DataFrame):
            raise DataValidationError(
                "Input must be a Pandas DataFrame."
            )

        if config is not None and not isinstance(config, FrameworkConfig):
            raise DataConfigurationError(
                "config must be a FrameworkConfig instance."
            )

        settings = config or FrameworkConfig()
        resolved_batch_size = (
            settings.batch_size if batch_size is None else batch_size
        )

        if (
            isinstance(resolved_batch_size, bool)
            or not isinstance(resolved_batch_size, int)
            or resolved_batch_size <= 0
        ):
            raise DataValidationError(
                "Batch size must be a positive integer."
            )

        self._dataframe = dataframe
        self.batch_size = resolved_batch_size

    def process_batches(self) -> Iterator[pd.DataFrame]:
        """Yield dataset batches one at a time."""

        total_rows = len(self._dataframe)
        total_batches = ceil(total_rows / self.batch_size)

        logger.info(
            "Batch processing started",
            extra={
                "context": {
                    "total_rows": total_rows,
                    "batch_size": self.batch_size,
                    "total_batches": total_batches,
                }
            },
        )

        for batch_number, start in enumerate(
            range(0, total_rows, self.batch_size),
            start=1,
        ):
            end = start + self.batch_size
            batch = self._dataframe.iloc[start:end].copy()

            logger.debug(
                "Batch processed",
                extra={
                    "context": {
                        "batch_number": batch_number,
                        "batch_rows": len(batch),
                    }
                },
            )

            yield batch

        logger.info(
            "Batch processing completed",
            extra={"context": {"total_batches": total_batches}},
        )

    def __iter__(self) -> Iterator[pd.DataFrame]:
        """Allow direct iteration over dataset batches."""

        return self.process_batches()
