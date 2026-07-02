from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright

from src.core.action_registry import ACTION_REGISTRY


def normalize_workflow(workflow: dict) -> dict:
    """
    Normalize generated workflow variants into the executor schema.
    """

    normalized = dict(workflow)
    metadata = normalized.get("metadata", {})

    if not normalized.get("workflow_name"):
        normalized["workflow_name"] = (
            metadata.get("workflow_name")
            or metadata.get("project_name")
            or normalized.get("name")
            or "unknown_workflow"
        )

    normalized_steps = []

    action_aliases = {
        "click_button": "click",
        "check_box": "check",
        "check_checkbox": "check",
        "input_value": "fill",
        "assert_text_present": "verify_text",
        "assert_element_contains_text": "verify_text",
        "capture_screenshot": "screenshot",
        "select_option_from_dropdown": "select_option",
    }

    selector_aliases = [
        "button_selector",
        "dropdown_selector",
        "element_selector",
    ]

    for step in normalized.get("steps", []):
        normalized_step = dict(step)
        parameters = normalized_step.pop("parameters", None)

        if isinstance(parameters, dict):
            for key, value in parameters.items():
                normalized_step.setdefault(key, value)

        for key, value in list(normalized_step.items()):
            if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
                normalized_step[key] = value[2:-1]

        action_name = normalized_step.get("action")
        if action_name in action_aliases:
            normalized_step["action"] = action_aliases[action_name]

        if "selector" not in normalized_step:
            for selector_alias in selector_aliases:
                if selector_alias in normalized_step:
                    normalized_step["selector"] = normalized_step[selector_alias]
                    break

        if "expected_text" not in normalized_step and "text" in normalized_step:
            normalized_step["expected_text"] = normalized_step["text"]

        if normalized_step.get("action") == "select_option":
            if "value" not in normalized_step and "value_from" not in normalized_step:
                if "option_text" in normalized_step:
                    normalized_step["value"] = normalized_step["option_text"]
                elif normalized_step.get("selector") == "#country":
                    normalized_step["value_from"] = "credentials.country"

        if normalized_step.get("value") == "SEARCH_TEXT":
            normalized_step["value_from"] = "credentials.search_text"
            normalized_step.pop("value", None)

        if normalized_step.get("action") == "verify_text":
            if "expected_text" not in normalized_step and "expected_value" in normalized_step:
                normalized_step["expected_text"] = normalized_step["expected_value"]

            if "expected_text" not in normalized_step and "expected_result" in normalized_step:
                normalized_step["expected_text"] = normalized_step["expected_result"]

            if normalized_step.get("selector") == "#body":
                normalized_step["selector"] = "body"

        if normalized_step.get("action") == "screenshot":
            path = normalized_step.get("path")
            if isinstance(path, str) and path.startswith("/tmp/"):
                normalized_step["path"] = f"screenshots/{Path(path).name}"

        if normalized_step.get("action") == "navigate":
            url = normalized_step.get("url")
            if url and not normalized.get("site_url"):
                normalized["site_url"] = url

        normalized_steps.append(normalized_step)

    normalized["steps"] = normalized_steps

    if not normalized.get("site_url"):
        for step in normalized_steps:
            if step.get("action") == "navigate" and step.get("url"):
                normalized["site_url"] = step["url"]
                break

    return normalized


def execute_workflow(workflow: dict, credentials: dict, config: dict) -> dict:
    """
    Execute a workflow tree using Playwright.
    """

    workflow = normalize_workflow(workflow)

    context = {
        "workflow": workflow,
        "credentials": credentials,
        "config": config,
        "pages": [],
        "current_page_index": 0,
    }

    browser_config = config.get("browser", {})
    execution_config = config.get("execution", {})
    paths_config = config.get("paths", {})

    browser_name = browser_config.get("browser_name", "chromium")
    headless = browser_config.get("headless", False)
    timeout = browser_config.get("timeout", 30000)
    slow_mo = browser_config.get("slow_mo", 0)
    viewport = browser_config.get("viewport", {"width": 1280, "height": 720})

    stop_on_failure = execution_config.get("stop_on_failure", True)
    screenshot_on_failure = execution_config.get("screenshot_on_failure", True)

    screenshots_dir = Path(paths_config.get("screenshots", "screenshots"))
    screenshots_dir.mkdir(parents=True, exist_ok=True)

    result = {
        "workflow_name": workflow.get("workflow_name", "unknown_workflow"),
        "site_url": workflow.get("site_url"),
        "status": "passed",
        "started_at": datetime.now().isoformat(timespec="seconds"),
        "finished_at": None,
        "total_steps": len(workflow.get("steps", [])),
        "passed_steps": 0,
        "failed_steps": 0,
        "steps": [],
        "console_messages": [],
        "page_errors": [],
        "network_failures": [],
        "bad_responses": [],
        "optional_skipped_steps": 0,
    }

    with sync_playwright() as playwright:
        browser_launcher = getattr(playwright, browser_name)
        browser = browser_launcher.launch(
            headless=headless,
            slow_mo=slow_mo
        )

        page = browser.new_page(viewport=viewport)
        page.set_default_timeout(timeout)
        console_messages = []
        page_errors = []
        network_failures = []
        bad_responses = []

        page.on(
            "console",
            lambda message: console_messages.append({
                "type": message.type,
                "text": message.text
            })
        )

        page.on(
            "pageerror",
            lambda error: page_errors.append(str(error))
        )
        page.on(
            "requestfailed",
            lambda request: network_failures.append({
                "url": request.url,
                "method": request.method,
                "failure": request.failure
            })
        )

        page.on(
            "response",
            lambda response: bad_responses.append({
                "url": response.url,
                "status": response.status,
                "status_text": response.status_text
            }) if response.status >= 400 else None
        )
        context["pages"].append(page)

        try:
            for index, step in enumerate(workflow.get("steps", []), start=1):
                step_id = step.get("step_id", index)
                step_name = step.get("name", f"step_{step_id}")
                action_name = step.get("action")

                step_result = {
                    "step_id": step_id,
                    "name": step_name,
                    "action": action_name,
                    "status": "passed",
                    "error": None,
                    "screenshot": None,
                    "screenshot_error": None,
                    "download": None,
                    "started_at": datetime.now().isoformat(timespec="seconds"),
                    "finished_at": None,
                }

                try:
                    current_page = context["pages"][context["current_page_index"]]
                    if not action_name:
                        raise ValueError("Step has no action.")

                    if action_name not in ACTION_REGISTRY:
                        raise ValueError(f"Unsupported action: {action_name}")

                    action_function = ACTION_REGISTRY[action_name]
                    
                    action_function(current_page, step, context)
                    if action_name == "screenshot":
                        step_result["screenshot"] = step.get("path", "screenshots/screenshot.png")

                    if action_name == "click_and_wait_for_download":
                        step_result["download"] = context.get("last_download")

                    result["passed_steps"] += 1

                except Exception as error:
                    is_optional = step.get("optional", False)

                    if is_optional:
                        step_result["status"] = "skipped_optional"
                        step_result["error"] = str(error)
                        result["optional_skipped_steps"] += 1
                    else:
                        step_result["status"] = "failed"
                        step_result["error"] = str(error)
                        result["status"] = "failed"
                        result["failed_steps"] += 1

                    if screenshot_on_failure and not is_optional:
                        screenshot_path = screenshots_dir / f"failed_step_{step_id}.png"

                        try:
                            if not current_page.is_closed():
                                current_page.screenshot(path=str(screenshot_path), full_page=True)
                                step_result["screenshot"] = str(screenshot_path)
                            else:
                                step_result["screenshot_error"] = "Could not take screenshot because the current page is closed."

                        except Exception as screenshot_error:
                            step_result["screenshot_error"] = f"Could not take failure screenshot: {screenshot_error}"

                    step_result["finished_at"] = datetime.now().isoformat(timespec="seconds")
                    result["steps"].append(step_result)

                    if stop_on_failure and not is_optional:
                        break

                else:
                    step_result["finished_at"] = datetime.now().isoformat(timespec="seconds")
                    result["steps"].append(step_result)

        finally:
            result["console_messages"] = console_messages
            result["page_errors"] = page_errors
            result["network_failures"] = network_failures
            result["bad_responses"] = bad_responses

            browser.close()
            result["finished_at"] = datetime.now().isoformat(timespec="seconds")
    return result
