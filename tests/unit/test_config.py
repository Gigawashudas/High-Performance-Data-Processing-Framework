"""Unit tests for framework configuration."""

import pytest

from dataproc import DataConfigurationError, FrameworkConfig


def test_framework_config_default_values():
    config = FrameworkConfig()

    assert config.batch_size == 1000
    assert config.chunk_size == 1000
    assert config.log_level == "INFO"
    assert config.log_format == "json"


def test_framework_config_accepts_custom_values():
    config = FrameworkConfig(
        batch_size=500,
        chunk_size=200,
        log_level="DEBUG",
        log_format="text",
    )

    assert config.batch_size == 500
    assert config.chunk_size == 200
    assert config.log_level == "DEBUG"
    assert config.log_format == "text"


@pytest.mark.parametrize("field", ["batch_size", "chunk_size"])
@pytest.mark.parametrize("value", [0, -1, True, False, 1.5, "100"])
def test_framework_config_rejects_invalid_sizes(field, value):
    with pytest.raises(DataConfigurationError):
        FrameworkConfig(**{field: value})


@pytest.mark.parametrize("value", [None, 123, True])
def test_framework_config_rejects_non_string_log_level(value):
    with pytest.raises(DataConfigurationError, match="log_level must be a string"):
        FrameworkConfig(log_level=value)


@pytest.mark.parametrize("value", ["TRACE", "VERBOSE", "INVALID", ""])
def test_framework_config_rejects_unsupported_log_level(value):
    with pytest.raises(DataConfigurationError, match="log_level must be"):
        FrameworkConfig(log_level=value)


def test_framework_config_accepts_lowercase_log_level():
    config = FrameworkConfig(log_level="debug")

    assert config.log_level == "debug"


@pytest.mark.parametrize("value", [None, 123, True])
def test_framework_config_rejects_non_string_log_format(value):
    with pytest.raises(DataConfigurationError, match="log_format must be a string"):
        FrameworkConfig(log_format=value)


@pytest.mark.parametrize("value", ["xml", "yaml", "JSON", ""])
def test_framework_config_rejects_unsupported_log_format(value):
    with pytest.raises(DataConfigurationError, match="log_format must be json or text"):
        FrameworkConfig(log_format=value)


def test_framework_config_is_immutable():
    config = FrameworkConfig()

    with pytest.raises(AttributeError):
        config.batch_size = 500
