"""Unit tests for the streaming pipeline."""

import pandas as pd
import pytest

from dataproc import DataValidationError
from dataproc.pipeline.streaming_pipeline import StreamingPipeline


@pytest.fixture
def sample_batches():
    return [
        pd.DataFrame({"value": [1, 2]}),
        pd.DataFrame({"value": [3, 4]}),
        pd.DataFrame({"value": [5]}),
    ]


def test_pipeline_accepts_iterable_source(sample_batches):
    pipeline = StreamingPipeline(sample_batches)

    assert pipeline.source is sample_batches


def test_pipeline_rejects_non_iterable_source():
    with pytest.raises(DataValidationError, match="iterable"):
        StreamingPipeline(None)


def test_pipeline_accepts_initial_processors(sample_batches):
    def processor(batch):
        return batch.copy()

    pipeline = StreamingPipeline(sample_batches, [processor])

    assert pipeline.processors == [processor]


def test_pipeline_rejects_non_callable_processor(sample_batches):
    with pytest.raises(DataValidationError, match="callable"):
        StreamingPipeline(sample_batches, [123])


def test_add_step_returns_pipeline_instance(sample_batches):
    pipeline = StreamingPipeline(sample_batches)
    result = pipeline.add_step(lambda batch: batch.copy())

    assert result is pipeline
    assert len(pipeline.processors) == 1


def test_add_step_rejects_non_callable(sample_batches):
    pipeline = StreamingPipeline(sample_batches)

    with pytest.raises(DataValidationError, match="callable"):
        pipeline.add_step("invalid")


def test_pipeline_processes_batches_without_processors(sample_batches):
    pipeline = StreamingPipeline(sample_batches)

    results = list(pipeline)

    assert [len(batch) for batch in results] == [2, 2, 1]


def test_pipeline_applies_processors_sequentially(sample_batches):
    pipeline = StreamingPipeline(
        sample_batches,
        processors=[
            lambda batch: batch.assign(value=batch["value"] * 2),
            lambda batch: batch.assign(value=batch["value"] + 1),
        ],
    )

    results = list(pipeline)

    assert [batch["value"].tolist() for batch in results] == [
        [3, 5],
        [7, 9],
        [11],
    ]


def test_pipeline_preserves_all_processed_rows(sample_batches):
    pipeline = StreamingPipeline(
        sample_batches,
        processors=[
            lambda batch: batch.assign(value=batch["value"] * 10),
        ],
    )

    combined = pd.concat(list(pipeline), ignore_index=True)

    assert combined["value"].tolist() == [10, 20, 30, 40, 50]


def test_pipeline_rejects_non_dataframe_batch():
    pipeline = StreamingPipeline([[1, 2, 3]])

    with pytest.raises(DataValidationError, match="streamed batch"):
        list(pipeline)


def test_pipeline_rejects_non_dataframe_processor_output(sample_batches):
    pipeline = StreamingPipeline(
        sample_batches,
        processors=[lambda batch: batch["value"].tolist()],
    )

    with pytest.raises(DataValidationError, match="must return"):
        list(pipeline)


def test_pipeline_propagates_processor_exception(sample_batches):
    def failing_processor(batch):
        raise ValueError("Processing failed")

    pipeline = StreamingPipeline(
        sample_batches,
        processors=[failing_processor],
    )

    with pytest.raises(ValueError, match="Processing failed"):
        list(pipeline)


def test_pipeline_supports_direct_iteration(sample_batches):
    pipeline = StreamingPipeline(
        sample_batches,
        processors=[lambda batch: batch.copy()],
    )

    results = list(iter(pipeline))

    assert len(results) == 3
