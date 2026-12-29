"""Schema definitions for structured datasets."""

from dataclasses import dataclass
from math import isfinite

from ..exceptions import DataConfigurationError


@dataclass
class ColumnSchema:
    """Define the expected structure and constraints of a dataset column."""

    name: str
    dtype: str
    required: bool = True
    nullable: bool = False
    min_value: int | float | None = None
    max_value: int | float | None = None

    def __post_init__(self) -> None:
        """Validate column schema configuration."""

        if not isinstance(self.name, str) or not self.name.strip():
            raise DataConfigurationError(
                "Column name must be a non-empty string."
            )

        if not isinstance(self.dtype, str) or not self.dtype.strip():
            raise DataConfigurationError(
                "Column dtype must be a non-empty string."
            )

        if not isinstance(self.required, bool):
            raise DataConfigurationError("Column required must be a boolean.")

        if not isinstance(self.nullable, bool):
            raise DataConfigurationError("Column nullable must be a boolean.")

        for constraint_name, constraint_value in (
            ("min_value", self.min_value),
            ("max_value", self.max_value),
        ):
            if constraint_value is not None:
                if (
                    isinstance(constraint_value, bool)
                    or not isinstance(constraint_value, (int, float))
                ):
                    raise DataConfigurationError(
                        f"{constraint_name} must be a numeric value."
                    )

                if not isfinite(constraint_value):
                    raise DataConfigurationError(
                        f"{constraint_name} must be a finite number."
                    )

        if (
            self.min_value is not None
            and self.max_value is not None
            and self.min_value > self.max_value
        ):
            raise DataConfigurationError(
                f"Minimum value cannot exceed maximum value "
                f"for column '{self.name}'."
            )


@dataclass
class DataSchema:
    """Define the expected structure of a dataset."""

    columns: list[ColumnSchema]
    allow_extra_columns: bool = True

    def __post_init__(self) -> None:
        """Validate dataset schema configuration."""

        if not isinstance(self.columns, list):
            raise DataConfigurationError(
                "Schema columns must be provided as a list."
            )

        if not all(
            isinstance(column, ColumnSchema)
            for column in self.columns
        ):
            raise DataConfigurationError(
                "Every schema column must be a ColumnSchema instance."
            )

        if not isinstance(self.allow_extra_columns, bool):
            raise DataConfigurationError(
                "allow_extra_columns must be a boolean."
            )

        column_names = [
            column.name for column in self.columns
        ]

        if len(column_names) != len(set(column_names)):
            raise DataConfigurationError(
                "Schema cannot contain duplicate column names."
            )
