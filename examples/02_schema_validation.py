"""Demonstrate dataset schema definition and validation."""

import pandas as pd

from dataproc import (
    ColumnSchema,
    DataSchema,
    Dataset,
    DataValidationError,
)


def main() -> None:
    """Validate a dataset against a defined schema."""

    dataframe = pd.DataFrame(
        {
            "name": ["Alice", "Bob", "Charlie"],
            "age": [25, 30, 35],
            "score": [85.5, 90.0, 78.5],
        }
    )

    schema = DataSchema(
        columns=[
            ColumnSchema(name="name", dtype="str", nullable=False),
            ColumnSchema(
                name="age",
                dtype="int64",
                min_value=18,
                max_value=100,
            ),
            ColumnSchema(
                name="score",
                dtype="float64",
                min_value=0,
                max_value=100,
            ),
        ],
        allow_extra_columns=False,
    )

    dataset = Dataset(dataframe)

    try:
        dataset.validate(schema)
        print("Dataset validation successful.")
        print(dataset.dataframe)
    except DataValidationError as error:
        print(f"Dataset validation failed: {error}")


if __name__ == "__main__":
    main()
