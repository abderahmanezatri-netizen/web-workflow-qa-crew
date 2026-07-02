import json
from pathlib import Path

from src.tools.edge_case_generator import build_edge_case_workflows
from src.tools.json_reader_tool import JSONReaderTool
from src.tools.workflow_executor import normalize_workflow
from src.tools.workflow_writer_tool import WorkflowWriterTool


def test_json_reader_tool():
    result = JSONReaderTool().run(file_path="inputs/workflow_tree.json")
    workflow = json.loads(result)

    assert workflow["workflow_name"]
    assert workflow["steps"]


def test_workflow_writer_tool():
    output_path = Path("workflow_writer_test.json")
    workflow = {
        "workflow_name": "writer_test",
        "site_url": "https://example.com",
        "steps": [],
    }

    try:
        WorkflowWriterTool().run(
            file_path=str(output_path),
            workflow_content=workflow,
        )

        assert json.loads(output_path.read_text(encoding="utf-8")) == workflow
    finally:
        output_path.unlink(missing_ok=True)


def test_generated_workflow_normalization():
    workflow = {
        "name": "normalization_test",
        "steps": [
            {
                "step_id": 1,
                "action": "click_button",
                "parameters": {"button_selector": "#submit"},
            },
            {
                "step_id": 2,
                "action": "assert_text_present",
                "element_selector": "#result",
                "text": "Done",
            },
        ],
    }

    normalized = normalize_workflow(workflow)

    assert normalized["workflow_name"] == "normalization_test"
    assert normalized["steps"][0]["action"] == "click"
    assert normalized["steps"][0]["selector"] == "#submit"
    assert normalized["steps"][1]["expected_text"] == "Done"


def test_local_workflow_edge_cases():
    with open("inputs/local_test_site_workflow.json", encoding="utf-8") as file:
        workflow = json.load(file)

    edge_cases = build_edge_case_workflows(workflow)

    assert {case["workflow_name"] for case in edge_cases} == {
        "edge_missing_name",
        "edge_missing_country",
        "edge_terms_not_accepted",
    }


def test_saucedemo_workflow_edge_cases():
    with open("inputs/saucedemo_checkout_workflow.json", encoding="utf-8") as file:
        workflow = json.load(file)

    edge_cases = build_edge_case_workflows(workflow)

    assert len(edge_cases) == 4
