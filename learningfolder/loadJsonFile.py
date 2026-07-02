import json
from pathlib import Path

def read(filepath :str) -> dict:
    path=path(filepath)
    if not path.exist():
        print("the file does not exist")
    with path.open("r", encoding="utf-8") as file:
        data=json.load(file)
    return data

