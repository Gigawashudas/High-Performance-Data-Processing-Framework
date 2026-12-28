"""Custom exceptions for the dataproc framework."""


class DataLoadingError(Exception):
    """Raised when a dataset cannot be loaded."""


class DataValidationError(Exception):
    """Raised when a dataset fails validation."""