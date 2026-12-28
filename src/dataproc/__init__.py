"""
High-Performance Data Processing Framework.

The public package entry point for the dataproc framework.
"""

from .core import ColumnSchema, DataSchema, Dataset
from .execution import BatchProcessor, StreamingProcessor
from .pipeline import StreamingPipeline

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "ColumnSchema",
    "DataSchema",
    "Dataset",
    "BatchProcessor",
    "StreamingProcessor",
    "StreamingPipeline",
]
