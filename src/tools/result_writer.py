import json
from pathlib import Path
from datetime import datetime


def write_execution_result(result: dict, output_path: str) -> None:
    """
    Save execution result as a JSON file.
    """

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    result["saved_at"] = datetime.now().isoformat(timespec="seconds")

    with path.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=2, ensure_ascii=False)