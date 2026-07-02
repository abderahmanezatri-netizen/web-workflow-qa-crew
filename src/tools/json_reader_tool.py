import json

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from src.tools.json_reader import read_json_file


class JSONReaderInput(BaseModel):
    file_path: str = Field(
        ...,
        description="Path to the JSON file that should be read."
    )


class JSONReaderTool(BaseTool):
    name: str = "JSON Reader Tool"
    description: str = (
        "Reads a JSON file from the project and returns its content. "
        "Useful for reading workflow trees, credentials, config files, "
        "and execution result files."
    )
    args_schema: type[BaseModel] = JSONReaderInput

    def _run(self, file_path: str) -> str:
        data = read_json_file(file_path)
        return json.dumps(data, indent=2, ensure_ascii=False)
