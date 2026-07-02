import json

from crewai import Task


def create_workflow_analysis_task(agent, workflow_tree_path, workflow_content, site_url=None):
    site_url_instruction = (
        f"The website URL override provided by the user is: {site_url}. "
        "Use it as the site_url for generated workflows."
        if site_url else
        "Use the site_url from the workflow tree unless a generated test case clearly requires the same base URL."
    )

    return Task(
        description=(
            f"Read and analyze the workflow tree located at {workflow_tree_path}. "
            f"{site_url_instruction} "
            "The workflow content is already provided below, so do not answer with a tool call. "
            "Return the actual workflow analysis directly.\n\n"
            "Workflow tree JSON:\n"
            f"```json\n{json.dumps(workflow_content, indent=2, ensure_ascii=False)}\n```\n\n"
            "Explain the workflow purpose, website under test, user journey, actions, selectors, "
            "expected results, and possible missing or unclear steps. "
            "Do not return JSON tool-call syntax. Return a clear QA analysis in text."
        ),
        expected_output=(
            "A clear workflow analysis including: workflow purpose, site URL, user journey, "
            "list of actions, important selectors, expected results, risks, and missing or unclear details."
        ),
        agent=agent
    )


def create_test_strategy_task(agent, context_tasks):
    return Task(
        description=(
            "Using the workflow analysis, create a QA test strategy. "
            "Include positive tests, negative tests, edge cases, validation tests, navigation checks, "
            "data variation tests, and risk-based testing ideas. "
            "Focus on tests that can realistically be converted into executable workflow tree JSON files."
        ),
        expected_output=(
            "A structured QA test strategy listing the types of tests that should be created, "
            "with a short explanation for each test idea and its priority."
        ),
        agent=agent,
        context=context_tasks
    )


def create_test_case_design_task(agent, context_tasks):
    return Task(
        description=(
            "Using the QA test strategy, create detailed test cases. "
            "Each test case must include: test name, priority, objective, test data, steps, and expected result. "
            "The test cases should be clear enough for another agent to convert them into executable workflow JSON."
        ),
        expected_output=(
            "A list of structured test cases ready to be converted into executable workflow JSON files. "
            "Each test case must include name, priority, objective, test data, steps, and expected result."
        ),
        agent=agent,
        context=context_tasks
    )


def create_automation_workflow_task(
    agent,
    workflow_tree_path,
    workflow_content,
    credentials_path,
    config_path,
    site_url=None,
    context_tasks=None,
):
    site_url_instruction = (
        f"Use {site_url} as the website base URL in generated workflows. "
        if site_url else
        "Keep the same website base URL found in the analyzed workflow. "
    )

    return Task(
        description=(
            "Convert the designed test cases into executable workflow tree JSON files compatible with the existing "
            "Playwright workflow executor. "
            f"The original workflow path is {workflow_tree_path}. "
            f"The credentials/test data path is {credentials_path}. "
            f"The config path is {config_path}. "
            f"{site_url_instruction}"
            "\n\nOriginal workflow JSON to preserve and execute:\n"
            f"```json\n{json.dumps(workflow_content, indent=2, ensure_ascii=False)}\n```\n\n"
            "Important execution rule: if the original workflow already contains executable steps, preserve every "
            "original step and execute the complete workflow. Do not reduce it to only a navigation check. "
            "The generated workflow should have the same step count as the original workflow unless a step is "
            "unsupported or impossible, and any skipped/changed step must be explained. "
            "Each generated workflow must contain workflow_name, description, site_url, and steps. "
            "Each step must contain step_id, name, action, and the required fields for that action. "
            "Required fields by common action: navigate requires url; click/fill/wait_for_selector/verify_visible "
            "require selector; fill requires value or value_from; verify_text requires selector and expected_text; "
            "screenshot requires path. "
            "Use only supported actions from the Playwright action registry: "
            "navigate, click, double_click, right_click, fill, type, clear, press, select_option, "
            "check, uncheck, hover, upload_file, wait, wait_for_selector, verify_text, verify_url, "
            "verify_visible, verify_hidden, verify_enabled, verify_disabled, verify_value, "
            "verify_attribute, verify_count, screenshot, scroll, drag_and_drop, go_back, go_forward, "
            "reload, click_and_wait_for_new_page, switch_page, iframe_click, iframe_fill, "
            "iframe_verify_text, iframe_wait_for_selector, click_and_wait_for_download. "
            "Prefer selectors and values from the original workflow when possible. "
            "Save at least one generated workflow using the Workflow Writer Tool inside the generated_workflows folder. "
            "If you call Workflow Writer Tool, pass file_path like generated_workflows/generated_workflow.json. "
            "Then execute the generated workflow using the Playwright Executor Tool. "
            "When executing, pass the generated workflow file path as workflow_path, "
            f"{credentials_path} as credentials_path, and {config_path} as config_path."
        ),
        expected_output=(
            "Generated executable workflow JSON file paths and the Playwright execution summary. "
            "The output must clearly mention which workflow file was generated and whether execution passed or failed."
        ),
        agent=agent,
        context=context_tasks or []
    )

