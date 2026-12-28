"""
High-Performance Data Processing Framework.

The public package entry point for the dataproc framework.
"""

from .core import ColumnSchema, DataSchema, Dataset

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "ColumnSchema",
    "DataSchema",
    "Dataset",
]
