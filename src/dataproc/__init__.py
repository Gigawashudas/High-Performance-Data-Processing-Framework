"""High-Performance Data Processing Framework."""

from .core import ColumnSchema, DataSchema, Dataset, FrameworkConfig
from .exceptions import (
    DataConfigurationError,
    DataLoadingError,
    DataProcError,
    DataValidationError,
)
from .execution import BatchProcessor, StreamingProcessor
from .pipeline import StreamingPipeline
from .utils import JSONFormatter, configure_logging, get_logger

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "FrameworkConfig",
    "DataProcError",
    "DataLoadingError",
    "DataValidationError",
    "DataConfigurationError",
    "JSONFormatter",
    "configure_logging",
    "get_logger",
    "ColumnSchema",
    "DataSchema",
    "Dataset",
    "BatchProcessor",
    "StreamingProcessor",
    "StreamingPipeline",
]
