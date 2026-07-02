import json
from pathlib import Path
from datetime import datetime

def sauvegarde(result: dict, outputPath: str):
    path=path(outputPath)
    path.parent.mkdir(parent=True, exist_ok=True)

    with path.open("w",encoding="utf-8") as file:
        json.dump(result, file, indent=2, ensure_ascii=False)