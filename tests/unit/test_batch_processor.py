"""Unit tests for batch processing."""

import pandas as pd
import pytest

from dataproc import (
    DataConfigurationError,
    DataValidationError,
    FrameworkConfig,
)
from dataproc.execution.batch_processor import BatchProcessor


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame(
        {
            "id": range(1, 8),
            "value": [10, 20, 30, 40, 50, 60, 70],
        }
    )


def test_batch_processor_uses_explicit_batch_size(sample_dataframe):
    processor = BatchProcessor(sample_dataframe, batch_size=3)

    assert processor.batch_size == 3


def test_batch_processor_uses_framework_config(sample_dataframe):
    config = FrameworkConfig(batch_size=2)
    processor = BatchProcessor(sample_dataframe, config=config)

    assert processor.batch_size == 2


def test_batch_processor_splits_dataframe_into_batches(sample_dataframe):
    processor = BatchProcessor(sample_dataframe, batch_size=3)

    batches = list(processor.process_batches())

    assert [len(batch) for batch in batches] == [3, 3, 1]


def test_batch_processor_preserves_all_rows(sample_dataframe):
    processor = BatchProcessor(sample_dataframe, batch_size=2)

    batches = list(processor)

    combined = pd.concat(batches, ignore_index=True)

    pd.testing.assert_frame_equal(combined, sample_dataframe)


def test_batch_processor_returns_independent_batches(sample_dataframe):
    processor = BatchProcessor(sample_dataframe, batch_size=3)

    batch = next(iter(processor))
    batch.loc[0, "value"] = 999

    assert sample_dataframe.loc[0, "value"] == 10


def test_batch_processor_handles_empty_dataframe():
    dataframe = pd.DataFrame(columns=["id", "value"])
    processor = BatchProcessor(dataframe, batch_size=2)

    assert list(processor) == []


def test_batch_processor_rejects_non_dataframe():
    with pytest.raises(DataValidationError, match="Pandas DataFrame"):
        BatchProcessor([1, 2, 3])


@pytest.mark.parametrize("batch_size", [0, -1, True, False, 1.5, "2"])
def test_batch_processor_rejects_invalid_batch_size(
    sample_dataframe,
    batch_size,
):
    with pytest.raises(DataValidationError, match="positive integer"):
        BatchProcessor(sample_dataframe, batch_size=batch_size)


def test_batch_processor_rejects_invalid_config(sample_dataframe):
    with pytest.raises(DataConfigurationError, match="FrameworkConfig"):
        BatchProcessor(sample_dataframe, config="invalid")


def test_explicit_batch_size_overrides_config(sample_dataframe):
    config = FrameworkConfig(batch_size=2)
    processor = BatchProcessor(
        sample_dataframe,
        batch_size=4,
        config=config,
    )

    assert processor.batch_size == 4
    assert [len(batch) for batch in processor] == [4, 3]
