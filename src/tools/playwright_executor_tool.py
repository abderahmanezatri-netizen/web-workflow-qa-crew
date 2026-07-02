from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from pathlib import Path

from src.tools.json_reader import read_json_file
from src.tools.workflow_executor import execute_workflow
from src.tools.result_writer import write_execution_result


def write_basic_qa_report(result: dict, report_path: str = "reports/qa_report.md") -> None:
    failed_steps = [
        step for step in result.get("steps", [])
        if step.get("status") == "failed"
    ]

    lines = [
        f"# QA Report for {result.get('workflow_name', 'unknown_workflow')}",
        "",
        "## Summary",
        f"- Status: {result.get('status')}",
        f"- Site URL: {result.get('site_url')}",
        f"- Total Steps: {result.get('total_steps')}",
        f"- Passed Steps: {result.get('passed_steps')}",
        f"- Failed Steps: {result.get('failed_steps')}",
        "",
        "## Step Results",
        "",
    ]

    for step in result.get("steps", []):
        lines.append(
            f"- Step {step.get('step_id')} `{step.get('name')}` "
            f"({step.get('action')}): {step.get('status')}"
        )
        if step.get("error"):
            lines.append(f"  - Error: {step.get('error')}")
        if step.get("screenshot"):
            lines.append(f"  - Screenshot: {step.get('screenshot')}")

    lines.extend(["", "## Browser And Network Notes", ""])

    console_errors = [
        message for message in result.get("console_messages", [])
        if message.get("type") == "error"
    ]

    if console_errors:
        lines.append(f"- Console errors observed: {len(console_errors)}")

    if result.get("network_failures"):
        lines.append(f"- Network failures observed: {len(result.get('network_failures', []))}")

    if not console_errors and not result.get("network_failures"):
        lines.append("- No browser console or network issues were recorded.")

    lines.extend(["", "## Recommendation", ""])

    if failed_steps:
        lines.append("- Review failed steps, selectors, expected text, and generated workflow fields.")
    else:
        lines.append("- Workflow passed. Review browser/network notes for non-blocking site issues.")

    path = Path(report_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def write_suite_qa_report(suite_result: dict, report_path: str = "reports/qa_report.md") -> None:
    lines = [
        f"# QA Report for {suite_result.get('suite_name', 'qa_suite')}",
        "",
        "## Summary",
        f"- Status: {suite_result.get('status')}",
        f"- Total Workflows: {suite_result.get('total_workflows')}",
        f"- Passed Workflows: {suite_result.get('passed_workflows')}",
        f"- Failed Workflows: {suite_result.get('failed_workflows')}",
        f"- Total Steps: {suite_result.get('total_steps')}",
        f"- Passed Steps: {suite_result.get('passed_steps')}",
        f"- Failed Steps: {suite_result.get('failed_steps')}",
        "",
        "## Workflow Results",
        "",
    ]

    for result in suite_result.get("workflows", []):
        lines.extend([
            f"### {result.get('workflow_name')}",
            "",
            f"- Status: {result.get('status')}",
            f"- Site URL: {result.get('site_url')}",
            f"- Steps: {result.get('passed_steps')} passed / {result.get('failed_steps')} failed / {result.get('total_steps')} total",
            "",
        ])

        for step in result.get("steps", []):
            lines.append(
                f"- Step {step.get('step_id')} `{step.get('name')}` "
                f"({step.get('action')}): {step.get('status')}"
            )
            if step.get("error"):
                lines.append(f"  - Error: {step.get('error')}")
            if step.get("screenshot"):
                lines.append(f"  - Screenshot: {step.get('screenshot')}")

        console_errors = [
            message for message in result.get("console_messages", [])
            if message.get("type") == "error"
        ]
        network_failures = result.get("network_failures", [])

        if console_errors or network_failures:
            lines.extend(["", "Browser/network notes:"])
            if console_errors:
                lines.append(f"- Console errors observed: {len(console_errors)}")
            if network_failures:
                lines.append(f"- Network failures observed: {len(network_failures)}")

        lines.append("")

    lines.extend(["## Recommendation", ""])

    if suite_result.get("failed_workflows"):
        lines.append("- Review failed workflows, selectors, expected text, and validation behavior.")
    else:
        lines.append("- Main workflow and edge cases passed with no blocking issues.")

    path = Path(report_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def resolve_existing_path(requested_path: str, fallback_path: str) -> str:
    if requested_path and Path(requested_path).exists():
        return requested_path
    return fallback_path


class PlaywrightExecutorInput(BaseModel):
    workflow_path: str = Field(
        default="inputs/workflow_tree.json",
        description="Path to the workflow tree JSON file."
    )

    credentials_path: str = Field(
        default="inputs/credentials.json",
        description="Path to the credentials JSON file."
    )

    config_path: str = Field(
        default="inputs/config.json",
        description="Path to the project config JSON file."
    )


class PlaywrightExecutorTool(BaseTool):
    name: str = "Playwright Executor Tool"
    description: str = (
        "Executes a workflow tree on a website using the generic Playwright workflow executor. "
        "It reads workflow_tree.json, credentials.json, and config.json, executes the workflow, "
        "then saves the execution result to the configured result path."
    )
    args_schema: type[BaseModel] = PlaywrightExecutorInput

    def _run(
        self,
        workflow_path: str = "inputs/workflow_tree.json",
        credentials_path: str = "inputs/credentials.json",
        config_path: str = "inputs/config.json"
    ) -> str:
        try:
            workflow_path = resolve_existing_path(workflow_path, "inputs/workflow_tree.json")
            credentials_path = resolve_existing_path(credentials_path, "inputs/credentials.json")
            config_path = resolve_existing_path(config_path, "inputs/config.json")

            config = read_json_file(config_path)
            workflow = read_json_file(workflow_path)
            credentials = read_json_file(credentials_path)

            result = execute_workflow(
                workflow=workflow,
                credentials=credentials,
                config=config
            )

            result_path = config["paths"]["execution_result"]
            write_execution_result(result, result_path)
            write_basic_qa_report(result)

            return (
                "Workflow execution completed.\n"
                f"Workflow: {result['workflow_name']}\n"
                f"Status: {result['status']}\n"
                f"Total steps: {result['total_steps']}\n"
                f"Passed steps: {result['passed_steps']}\n"
                f"Failed steps: {result['failed_steps']}\n"
                f"Result saved in: {result_path}\n"
                "Report saved in: reports/qa_report.md"
            )

        except Exception as error:
            return f"Workflow execution failed: {error}"
