"""Unit tests for structured logging utilities."""

import json
import logging

import pytest

from dataproc import (
    DataConfigurationError,
    FrameworkConfig,
    JSONFormatter,
    configure_logging,
    get_logger,
)


@pytest.fixture
def dataproc_logger():
    logger = logging.getLogger("dataproc")
    previous_level = logger.level
    previous_propagate = logger.propagate
    previous_handlers = logger.handlers[:]
    previous_formatters = {handler: handler.formatter for handler in previous_handlers}

    yield logger

    for handler in logger.handlers[:]:
        if handler not in previous_handlers:
            logger.removeHandler(handler)

    logger.handlers = previous_handlers
    logger.setLevel(previous_level)
    logger.propagate = previous_propagate

    for handler, formatter in previous_formatters.items():
        handler.setFormatter(formatter)


def test_json_formatter_outputs_structured_log():
    record = logging.LogRecord(
        name="dataproc.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=10,
        msg="Dataset loaded",
        args=(),
        exc_info=None,
        func="test_json_formatter_outputs_structured_log",
    )

    result = json.loads(JSONFormatter().format(record))

    assert result["level"] == "INFO"
    assert result["logger"] == "dataproc.test"
    assert result["message"] == "Dataset loaded"
    assert result["module"] == "test_logging"
    assert result["function"] == "test_json_formatter_outputs_structured_log"
    assert result["line"] == 10
    assert "timestamp" in result


def test_json_formatter_includes_context():
    record = logging.LogRecord(
        name="dataproc.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=10,
        msg="Dataset loaded",
        args=(),
        exc_info=None,
    )
    record.context = {"rows": 100, "format": "csv"}

    result = json.loads(JSONFormatter().format(record))

    assert result["context"] == {"rows": 100, "format": "csv"}


def test_json_formatter_omits_invalid_context():
    record = logging.LogRecord(
        name="dataproc.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=10,
        msg="Dataset loaded",
        args=(),
        exc_info=None,
    )
    record.context = "invalid"

    result = json.loads(JSONFormatter().format(record))

    assert "context" not in result


def test_json_formatter_includes_exception_details():
    try:
        raise ValueError("Sample failure")
    except ValueError:
        import sys

        exc_info = sys.exc_info()

    record = logging.LogRecord(
        name="dataproc.test",
        level=logging.ERROR,
        pathname=__file__,
        lineno=20,
        msg="Processing failed",
        args=(),
        exc_info=exc_info,
    )

    result = json.loads(JSONFormatter().format(record))

    assert "exception" in result
    assert "ValueError: Sample failure" in result["exception"]


def test_get_logger_returns_dataproc_child_logger():
    logger = get_logger("unit_test")

    assert logger.name == "dataproc.unit_test"


def test_get_logger_returns_root_dataproc_logger():
    logger = get_logger()

    assert logger.name == "dataproc"


def test_configure_logging_uses_default_configuration(dataproc_logger):
    logger = configure_logging()

    assert logger.name == "dataproc"
    assert logger.level == logging.INFO
    assert logger.propagate is False
    assert len(logger.handlers) >= 1
    assert isinstance(logger.handlers[0].formatter, JSONFormatter)


def test_configure_logging_applies_custom_configuration(dataproc_logger):
    config = FrameworkConfig(log_level="DEBUG", log_format="text")

    logger = configure_logging(config)

    assert logger.level == logging.DEBUG
    assert logger.propagate is False
    assert isinstance(logger.handlers[0].formatter, logging.Formatter)
    assert not isinstance(logger.handlers[0].formatter, JSONFormatter)


def test_configure_logging_rejects_invalid_config(dataproc_logger):
    with pytest.raises(DataConfigurationError, match="FrameworkConfig"):
        configure_logging(config="invalid")


def test_configure_logging_updates_existing_handler_formatter(dataproc_logger):
    logger = configure_logging(FrameworkConfig(log_format="text"))
    handler = logger.handlers[0]

    configure_logging(FrameworkConfig(log_format="json"))

    assert isinstance(handler.formatter, JSONFormatter)
