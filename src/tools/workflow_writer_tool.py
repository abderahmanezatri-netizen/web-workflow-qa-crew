import json
import re
from pathlib import Path

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class WorkflowWriterInput(BaseModel):
    file_path: str = Field(
        default="",
        description="Path where the generated workflow JSON should be saved."
    )

    workflow_content: dict = Field(
        ...,
        description="Workflow JSON content to save."
    )


class WorkflowWriterTool(BaseTool):
    name: str = "Workflow Writer Tool"
    description: str = (
        "Writes a generated executable workflow tree to a JSON file. "
        "Useful when an agent creates new workflow scenarios that must be executed by Playwright."
    )
    args_schema: type[BaseModel] = WorkflowWriterInput

    def _run(self, workflow_content: dict, file_path: str = "") -> str:
        if not file_path:
            workflow_name = (
                workflow_content.get("workflow_name")
                or workflow_content.get("name")
                or workflow_content.get("metadata", {}).get("project_name")
                or "generated_workflow"
            )
            safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(workflow_name)).strip("_")
            file_path = f"generated_workflows/{safe_name or 'generated_workflow'}.json"

        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:
            json.dump(workflow_content, file, indent=2, ensure_ascii=False)

        return f"Workflow saved successfully in: {file_path}"
