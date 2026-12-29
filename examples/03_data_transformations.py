"""Demonstrate common dataset transformation operations."""

import pandas as pd

from dataproc import Dataset


def main() -> None:
    """Apply filtering, selection, sorting, and transformation."""

    dataframe = pd.DataFrame(
        {
            "name": ["Alice", "Bob", "Charlie", "David"],
            "age": [25, 30, 35, 28],
            "score": [85, 90, 78, 95],
        }
    )

    dataset = Dataset(dataframe)

    filtered = dataset.filter(dataset.dataframe["score"] >= 85)

    selected = filtered.select(["name", "score"])

    sorted_dataset = selected.sort(["score"], ascending=False)

    transformed = sorted_dataset.transform(
        "score",
        lambda values: values * 2,
        new_column="double_score",
        vectorized=True,
    )

    print("Transformed dataset:")
    print(transformed.dataframe)


if __name__ == "__main__":
    main()
