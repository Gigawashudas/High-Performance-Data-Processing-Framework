"""Unit tests for framework exceptions."""

from dataproc import (
    DataConfigurationError,
    DataLoadingError,
    DataProcError,
    DataValidationError,
)


def test_data_loading_error_inherits_from_base_exception():
    assert issubclass(DataLoadingError, DataProcError)


def test_data_validation_error_inherits_from_base_exception():
    assert issubclass(DataValidationError, DataProcError)


def test_data_configuration_error_inherits_from_base_and_value_error():
    assert issubclass(DataConfigurationError, DataProcError)
    assert issubclass(DataConfigurationError, ValueError)


def test_framework_exceptions_preserve_error_messages():
    message = "Invalid dataset configuration."

    error = DataConfigurationError(message)

    assert str(error) == message
