"""Demonstrate structured JSON logging."""

import pandas as pd

from dataproc import Dataset, FrameworkConfig
from dataproc.utils import configure_logging, get_logger


def main() -> None:
    """Configure structured logging and process a dataset."""

    config = FrameworkConfig(
        log_level="INFO",
        log_format="json",
        batch_size=2,
    )

    configure_logging(config)

    logger = get_logger("examples")

    logger.info(
        "Starting dataset processing",
        extra={"context": {"workflow": "batch_processing"}},
    )

    dataframe = pd.DataFrame(
        {
            "id": [1, 2, 3, 4],
            "value": [100, 200, 300, 400],
        }
    )

    dataset = Dataset(dataframe)

    for batch_number, batch in enumerate(
        dataset.iter_batches(config=config),
        start=1,
    ):
        logger.info(
            "Processed dataset batch",
            extra={
                "context": {
                    "batch_number": batch_number,
                    "rows": len(batch),
                }
            },
        )

        print(batch)

    logger.info("Dataset processing completed")


if __name__ == "__main__":
    main()
