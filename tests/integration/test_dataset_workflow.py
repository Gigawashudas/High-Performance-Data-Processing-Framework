"""Integration tests for complete Dataset workflows."""

import json

import pandas as pd

from dataproc import (
    ColumnSchema,
    DataSchema,
    Dataset,
    FrameworkConfig,
)


def create_sample_dataframe():
    return pd.DataFrame(
        {
            "id": [1, 2, 3, 4, 5, 6],
            "name": ["Alice", "Bob", "Charlie", "David", "Eve", "Frank"],
            "score": [85, 90, 78, 92, 88, 95],
        }
    )


def test_csv_loading_validation_transformation_and_batching(tmp_path):
    source = create_sample_dataframe()
    path = tmp_path / "students.csv"
    source.to_csv(path, index=False)

    dataset = Dataset.from_csv(path)
    dataset = dataset.transform("id", pd.to_numeric, vectorized=True)
    dataset = dataset.transform("score", pd.to_numeric, vectorized=True)

    schema = DataSchema(
        columns=[
            ColumnSchema(name="id", dtype="int64", min_value=1),
            ColumnSchema(name="score", dtype="int64", min_value=0, max_value=100),
        ]
    )

    dataset.validate(schema)

    transformed = (
        dataset.filter(dataset.dataframe["score"] > 85)
        .select(["name", "score"])
        .sort(["score"], ascending=False)
    )

    batches = list(transformed.iter_batches(batch_size=2))

    assert [len(batch) for batch in batches] == [2, 2]
    assert pd.concat(batches, ignore_index=True)["name"].tolist() == [
        "Frank",
        "David",
        "Bob",
        "Eve",
    ]


def test_json_loading_and_vectorized_transformation(tmp_path):
    source = create_sample_dataframe()
    path = tmp_path / "students.json"

    path.write_text(
        json.dumps(source.to_dict(orient="records")),
        encoding="utf-8",
    )

    dataset = Dataset.from_json(path)
    transformed = dataset.transform(
        "score",
        lambda values: values * 2,
        new_column="double_score",
        vectorized=True,
    )

    assert transformed.dataframe["double_score"].tolist() == [
        170,
        180,
        156,
        184,
        176,
        190,
    ]


def test_parquet_loading_and_batching(tmp_path):
    source = create_sample_dataframe()
    path = tmp_path / "students.parquet"
    source.to_parquet(path, index=False)

    dataset = Dataset.from_parquet(path)
    config = FrameworkConfig(batch_size=2)

    batches = list(dataset.iter_batches(config=config))

    assert [len(batch) for batch in batches] == [2, 2, 2]
    pd.testing.assert_frame_equal(
        pd.concat(batches, ignore_index=True),
        source,
    )


def test_csv_streaming_with_framework_configuration(tmp_path):
    source = create_sample_dataframe()
    path = tmp_path / "students.csv"
    source.to_csv(path, index=False)

    config = FrameworkConfig(chunk_size=2)
    chunks = list(Dataset.stream(path, "csv", config=config))

    assert [len(chunk) for chunk in chunks] == [2, 2, 2]

    combined = pd.concat(chunks, ignore_index=True)
    expected = source.astype({"id": "str", "score": "str"})
    pd.testing.assert_frame_equal(combined, expected)


def test_jsonl_streaming_and_pipeline_integration(tmp_path):
    source = create_sample_dataframe()
    path = tmp_path / "students.jsonl"

    records = source.to_dict(orient="records")
    path.write_text(
        "\n".join(json.dumps(record) for record in records),
        encoding="utf-8",
    )

    pipeline = Dataset.stream_pipeline(
        path,
        "json",
        processors=[
            lambda batch: batch[batch["score"] >= 85].copy(),
            lambda batch: batch.assign(double_score=batch["score"] * 2),
        ],
        chunk_size=2,
    )

    results = list(pipeline)

    assert len(results) == 3

    combined = pd.concat(results, ignore_index=True)

    assert combined["name"].tolist() == ["Alice", "Bob", "David", "Eve", "Frank"]
    assert combined["double_score"].tolist() == [170, 180, 184, 176, 190]


def test_parquet_streaming_and_pipeline_integration(tmp_path):
    source = create_sample_dataframe()
    path = tmp_path / "students.parquet"
    source.to_parquet(path, index=False)

    pipeline = Dataset.stream_pipeline(
        path,
        "parquet",
        processors=[
            lambda batch: batch[batch["score"] >= 90].copy(),
        ],
        chunk_size=2,
    )

    results = list(pipeline)
    combined = pd.concat(results, ignore_index=True)

    assert combined["name"].tolist() == ["Bob", "David", "Frank"]
    assert combined["score"].tolist() == [90, 92, 95]
