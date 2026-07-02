import argparse
import os

from crew import create_qa_crew
from src.tools.edge_case_generator import build_edge_case_workflows
from src.tools.json_reader import read_json_file
from src.tools.playwright_executor_tool import write_basic_qa_report, write_suite_qa_report
from src.tools.result_writer import write_execution_result
from src.tools.workflow_executor import execute_workflow


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run the AI QA Crew on a workflow tree."
    )
    parser.add_argument(
        "--workflow-tree",
        default="inputs/workflow_tree.json",
        help="Path to the workflow tree JSON file."
    )
    parser.add_argument(
        "--credentials",
        default="inputs/credentials.json",
        help="Path to the credentials/test data JSON file."
    )
    parser.add_argument(
        "--config",
        default="inputs/config.json",
        help="Path to the project config JSON file."
    )
    parser.add_argument(
        "--site-url",
        default=None,
        help="Optional website URL override for the workflow under test."
    )
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Run the workflow directly with Playwright without waiting for CrewAI/LLM."
    )
    parser.add_argument(
        "--no-fallback",
        action="store_true",
        help="Do not run the direct Playwright fallback if CrewAI fails."
    )
    parser.add_argument(
        "--no-edge-cases",
        action="store_true",
        help="Only execute the main workflow and skip generated edge-case workflows."
    )
    return parser.parse_args()


def write_smoke_report(result, report_path="reports/qa_report.md"):
    write_basic_qa_report(result, report_path)


def ensure_report_exists(config_path="inputs/config.json"):
    config = read_json_file(config_path)
    result_path = config.get("paths", {}).get("execution_result", "reports/execution_result.json")

    if not os.path.exists(result_path):
        return

    if os.path.exists("reports/qa_report.md"):
        return

    result = read_json_file(result_path)
    write_smoke_report(result)


def execute_single_workflow(workflow, credentials, config):
    return execute_workflow(
        workflow=workflow,
        credentials=credentials,
        config=config
    )


def build_suite_result(main_result, edge_case_results):
    workflows = [main_result] + edge_case_results

    failed_workflows = [
        result for result in workflows
        if result.get("status") != "passed"
    ]

    return {
        "suite_name": f"{main_result.get('workflow_name', 'workflow')}_suite",
        "status": "failed" if failed_workflows else "passed",
        "total_workflows": len(workflows),
        "passed_workflows": len(workflows) - len(failed_workflows),
        "failed_workflows": len(failed_workflows),
        "total_steps": sum(result.get("total_steps", 0) for result in workflows),
        "passed_steps": sum(result.get("passed_steps", 0) for result in workflows),
        "failed_steps": sum(result.get("failed_steps", 0) for result in workflows),
        "workflows": workflows,
    }


def run_workflow_execution(args, label="Workflow execution"):
    config = read_json_file(args.config)
    workflow = read_json_file(args.workflow_tree)
    credentials = read_json_file(args.credentials)

    if args.site_url:
        workflow["site_url"] = args.site_url
        for step in workflow.get("steps", []):
            if step.get("action") == "navigate":
                step["url"] = args.site_url
                break

    result = execute_single_workflow(workflow, credentials, config)
    edge_case_results = []

    if not args.no_edge_cases:
        edge_case_workflows = build_edge_case_workflows(workflow)
        for edge_case_workflow in edge_case_workflows:
            edge_case_results.append(
                execute_single_workflow(edge_case_workflow, credentials, config)
            )

    result_path = config["paths"]["execution_result"]
    if edge_case_results:
        suite_result = build_suite_result(result, edge_case_results)
        write_execution_result(suite_result, result_path)
        write_suite_qa_report(suite_result)
        final_status = suite_result["status"]
    else:
        write_execution_result(result, result_path)
        write_smoke_report(result)
        final_status = result["status"]

    print(f"{label} finished.")
    print(f"Status: {final_status}")
    print(f"Result saved in: {result_path}")
    print("Report saved in: reports/qa_report.md")


def run_smoke_test(args):
    run_workflow_execution(args, "Smoke test")


def main():
    args = parse_args()

    print("Starting AI QA Testing Crew...")

    if args.smoke_test:
        run_smoke_test(args)
        return

    crew = create_qa_crew(
        workflow_tree_path=args.workflow_tree,
        credentials_path=args.credentials,
        config_path=args.config,
        site_url=args.site_url,
    )

    try:
        result = crew.kickoff()
    except Exception as error:
        if args.no_fallback:
            raise

        print("\nCrewAI execution failed before completion.")
        print(f"Reason: {error}")
        print("\nRunning direct Playwright fallback so you still get execution results and a QA report...")
        run_smoke_test(args)
        return

    print("\nCrew execution finished.")
    print(result)
    print("\nRunning final verified Playwright execution from the input workflow...")
    run_workflow_execution(args, "Final Playwright execution")


if __name__ == "__main__":
    main()
