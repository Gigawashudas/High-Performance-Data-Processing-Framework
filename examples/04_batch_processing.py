"""Demonstrate processing a dataset in batches."""

import pandas as pd

from dataproc import Dataset, FrameworkConfig


def main() -> None:
    """Process a dataset incrementally using batches."""

    dataframe = pd.DataFrame(
        {
            "id": range(1, 11),
            "value": [index * 10 for index in range(1, 11)],
        }
    )

    dataset = Dataset(dataframe)

    config = FrameworkConfig(batch_size=3)

    total_rows = 0

    for batch_number, batch in enumerate(
        dataset.iter_batches(config=config),
        start=1,
    ):
        total_rows += len(batch)

        print(f"\nBatch {batch_number}")
        print(batch)

    print(f"\nTotal processed rows: {total_rows}")


if __name__ == "__main__":
    main()
