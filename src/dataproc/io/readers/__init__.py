"""Public interface for dataset readers."""

from .csv_reader import read_csv
from .json_reader import read_json
from .parquet_reader import read_parquet

__all__ = [
    "read_csv",
    "read_json",
    "read_parquet",
]
