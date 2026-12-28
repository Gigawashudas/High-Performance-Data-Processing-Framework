"""Execution components of the dataproc framework."""

from .batch_processor import BatchProcessor
from .streaming_processor import StreamingProcessor

__all__ = [
    "BatchProcessor",
    "StreamingProcessor",
]
