import json
from pathlib import Path


def read_json_file(file_path: str) -> dict:
    """
    Read a JSON file and return its content as a Python dictionary.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"JSON file not found: {file_path}")

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON format in {file_path}: {error}")