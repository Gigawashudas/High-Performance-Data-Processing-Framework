"""Centralized configuration for the dataproc framework."""

from dataclasses import dataclass

from ..exceptions import DataConfigurationError


@dataclass(frozen=True)
class FrameworkConfig:
    """Define and validate framework-wide configuration settings."""

    batch_size: int = 1000
    chunk_size: int = 1000
    log_level: str = "INFO"
    log_format: str = "json"

    def __post_init__(self) -> None:
        """Validate configuration values."""

        for name, value in (
            ("batch_size", self.batch_size),
            ("chunk_size", self.chunk_size),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or value <= 0
            ):
                raise DataConfigurationError(
                    f"{name} must be a positive integer."
                )

        if not isinstance(self.log_level, str):
            raise DataConfigurationError(
                "log_level must be a string."
            )

        if self.log_level.upper() not in {
            "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"
        }:
            raise DataConfigurationError(
                "log_level must be DEBUG, INFO, WARNING, ERROR, or CRITICAL."
            )

        if not isinstance(self.log_format, str):
            raise DataConfigurationError(
                "log_format must be a string."
            )

        if self.log_format not in {"json", "text"}:
            raise DataConfigurationError(
                "log_format must be json or text."
            )
