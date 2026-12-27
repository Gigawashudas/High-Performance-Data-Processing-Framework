"""JSON dataset reader."""

import json
from pathlib import Path

import pandas as pd

from ...exceptions import DataLoadingError


def read_json(path: str | Path) -> pd.DataFrame:
    """Load a JSON file into a Pandas DataFrame."""

    try:
        with Path(path).open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, (dict, list)):
            raise DataLoadingError("Unsupported JSON structure.")

        if isinstance(data, list):
            if not all(isinstance(item, dict) for item in data):
                raise DataLoadingError(
                    "JSON list must contain only dictionaries."
                )

        if isinstance(data, dict):
            dataframe = pd.DataFrame([data])
        else:
            dataframe = pd.DataFrame(data)

        return dataframe

    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        raise DataLoadingError(
            f"Unable to load JSON file: {exc}"
        ) from exc