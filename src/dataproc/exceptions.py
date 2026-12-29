"""Custom exceptions for the dataproc framework."""


class DataProcError(Exception):
    """Base exception for all dataproc framework errors."""


class DataLoadingError(DataProcError):
    """Raised when a dataset cannot be loaded."""


class DataValidationError(DataProcError):
    """Raised when a dataset fails validation."""


class DataConfigurationError(DataProcError, ValueError):
    """Raised when framework configuration is invalid."""
