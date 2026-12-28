"""Reusable pipeline for sequential streaming data processing."""

from collections.abc import Callable, Iterable, Iterator

import pandas as pd

from ..exceptions import DataValidationError


class StreamingPipeline:
    """Apply configurable processing functions to streamed batches."""

    def __init__(
        self,
        source: Iterable[pd.DataFrame],
        processors: Iterable[
            Callable[[pd.DataFrame], pd.DataFrame]
        ] | None = None,
    ) -> None:
        """Initialize the pipeline with a batch source and processors."""

        if not isinstance(source, Iterable):
            raise DataValidationError(
                "Pipeline source must be an iterable of DataFrames."
            )

        self.source = source
        self.processors: list[
            Callable[[pd.DataFrame], pd.DataFrame]
        ] = []

        if processors is not None:
            for processor in processors:
                self.add_step(processor)

    def add_step(
        self,
        processor: Callable[[pd.DataFrame], pd.DataFrame],
    ) -> "StreamingPipeline":
        """Add a processing function to the pipeline."""

        if not callable(processor):
            raise DataValidationError(
                "Each pipeline processor must be callable."
            )

        self.processors.append(processor)

        return self

    def run(self) -> Iterator[pd.DataFrame]:
        """Process and yield each streamed batch sequentially."""

        for batch in self.source:
            if not isinstance(batch, pd.DataFrame):
                raise DataValidationError(
                    "Each streamed batch must be a Pandas DataFrame."
                )

            processed_batch = batch

            for processor in self.processors:
                processed_batch = processor(processed_batch)

                if not isinstance(processed_batch, pd.DataFrame):
                    raise DataValidationError(
                        "Each processing function must return a "
                        "Pandas DataFrame."
                    )

            yield processed_batch

    def __iter__(self) -> Iterator[pd.DataFrame]:
        """Allow direct iteration over pipeline results."""

        return self.run()
