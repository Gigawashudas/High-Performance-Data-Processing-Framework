"""Structured logging utilities for the dataproc framework."""

import json
import logging
from datetime import datetime, timezone
from typing import Any

from ..core.config import FrameworkConfig
from ..exceptions import DataConfigurationError


class JSONFormatter(logging.Formatter):
    """Format log records as structured JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        """Convert a log record into a JSON string."""

        log_data: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(
                record.created, tz=timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        context = getattr(record, "context", None)
        if isinstance(context, dict):
            log_data["context"] = context

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data, default=str)


def get_logger(name: str | None = None) -> logging.Logger:
    """Return a logger within the dataproc logger hierarchy."""

    if name:
        return logging.getLogger(f"dataproc.{name}")

    return logging.getLogger("dataproc")


def configure_logging(
    config: FrameworkConfig | None = None,
) -> logging.Logger:
    """Configure the dataproc logger using framework settings."""

    if config is not None and not isinstance(config, FrameworkConfig):
        raise DataConfigurationError(
            "config must be a FrameworkConfig instance."
        )

    settings = config or FrameworkConfig()
    logger = logging.getLogger("dataproc")

    logger.setLevel(settings.log_level.upper())
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler()

        if settings.log_format == "json":
            handler.setFormatter(JSONFormatter())
        else:
            handler.setFormatter(
                logging.Formatter(
                    "%(asctime)s %(levelname)s %(name)s: %(message)s"
                )
            )

        logger.addHandler(handler)
    else:
        formatter = (
            JSONFormatter()
            if settings.log_format == "json"
            else logging.Formatter(
                "%(asctime)s %(levelname)s %(name)s: %(message)s"
            )
        )

        for handler in logger.handlers:
            handler.setFormatter(formatter)

    return logger
