import re
from pathlib import Path
from playwright.sync_api import expect
from src.tools.value_resolver import resolve_value


def get_locator(page, step: dict):
    """
    Return a Playwright locator from a workflow step.
    """

    selector = step.get("selector")

    if not selector:
        raise ValueError("This action requires a selector.")

    return page.locator(selector)


def action_navigate(page, step: dict, context: dict):
    url = resolve_value(step, context, key="url")

    if not url:
        url = context.get("workflow", {}).get("site_url")

    if not url:
        raise ValueError("navigate action requires url or workflow.site_url.")

    page.goto(url)


def action_click(page, step: dict, context: dict):
    get_locator(page, step).click()


def action_double_click(page, step: dict, context: dict):
    get_locator(page, step).dblclick()


def action_right_click(page, step: dict, context: dict):
    get_locator(page, step).click(button="right")


def action_fill(page, step: dict, context: dict):
    value = resolve_value(step, context)
    get_locator(page, step).fill("" if value is None else str(value))


def action_type(page, step: dict, context: dict):
    value = resolve_value(step, context)
    get_locator(page, step).type("" if value is None else str(value))


def action_clear(page, step: dict, context: dict):
    get_locator(page, step).clear()


def action_press(page, step: dict, context: dict):
    key = resolve_value(step, context, key="key")

    if not key:
        raise ValueError("press action requires key.")

    if step.get("selector"):
        get_locator(page, step).press(str(key))
    else:
        page.keyboard.press(str(key))


def action_select_option(page, step: dict, context: dict):
    value = resolve_value(step, context)

    if value is None:
        raise ValueError("select_option action requires value or value_from.")

    get_locator(page, step).select_option(str(value))


def action_check(page, step: dict, context: dict):
    get_locator(page, step).check()


def action_uncheck(page, step: dict, context: dict):
    get_locator(page, step).uncheck()


def action_hover(page, step: dict, context: dict):
    get_locator(page, step).hover()


def action_upload_file(page, step: dict, context: dict):
    file_path = resolve_value(step, context, key="file_path")

    if not file_path:
        raise ValueError("upload_file action requires file_path.")

    get_locator(page, step).set_input_files(str(file_path))


def action_wait(page, step: dict, context: dict):
    milliseconds = step.get("milliseconds", 1000)
    page.wait_for_timeout(int(milliseconds))


def action_wait_for_selector(page, step: dict, context: dict):
    selector = step.get("selector")

    if not selector:
        raise ValueError("wait_for_selector action requires selector.")

    page.wait_for_selector(selector)


def action_verify_text(page, step: dict, context: dict):
    expected_text = resolve_value(step, context, key="expected_text")

    if expected_text is None:
        expected_text = resolve_value(step, context, key="expected_value")

    if expected_text is None:
        raise ValueError("verify_text action requires expected_text or expected_value.")

    selector = step.get("selector", "body")
    expect(page.locator(selector)).to_contain_text(str(expected_text))


def action_verify_url(page, step: dict, context: dict):
    expected_url = resolve_value(step, context, key="expected_url")

    if not expected_url:
        raise ValueError("verify_url action requires expected_url.")

    expect(page).to_have_url(re.compile(str(expected_url)))


def action_verify_visible(page, step: dict, context: dict):
    expect(get_locator(page, step)).to_be_visible()


def action_verify_hidden(page, step: dict, context: dict):
    expect(get_locator(page, step)).to_be_hidden()


def action_verify_enabled(page, step: dict, context: dict):
    expect(get_locator(page, step)).to_be_enabled()


def action_verify_disabled(page, step: dict, context: dict):
    expect(get_locator(page, step)).to_be_disabled()


def action_verify_value(page, step: dict, context: dict):
    expected_value = resolve_value(step, context, key="expected_value")

    if expected_value is None:
        raise ValueError("verify_value action requires expected_value.")

    expect(get_locator(page, step)).to_have_value(str(expected_value))


def action_verify_attribute(page, step: dict, context: dict):
    attribute = step.get("attribute")
    expected_value = resolve_value(step, context, key="expected_value")

    if not attribute:
        raise ValueError("verify_attribute action requires attribute.")

    if expected_value is None:
        raise ValueError("verify_attribute action requires expected_value.")

    expect(get_locator(page, step)).to_have_attribute(str(attribute), str(expected_value))


def action_verify_count(page, step: dict, context: dict):
    expected_count = step.get("expected_count")

    if expected_count is None:
        raise ValueError("verify_count action requires expected_count.")

    expect(get_locator(page, step)).to_have_count(int(expected_count))


def action_screenshot(page, step: dict, context: dict):
    path = step.get("path", "screenshots/screenshot.png")
    full_page = step.get("full_page", True)

    Path(path).parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=path, full_page=bool(full_page))


def action_scroll(page, step: dict, context: dict):
    if step.get("selector"):
        get_locator(page, step).scroll_into_view_if_needed()
        return

    x = int(step.get("x", 0))
    y = int(step.get("y", 500))
    page.mouse.wheel(x, y)


def action_drag_and_drop(page, step: dict, context: dict):
    source_selector = step.get("source_selector")
    target_selector = step.get("target_selector")

    if not source_selector or not target_selector:
        raise ValueError("drag_and_drop requires source_selector and target_selector.")

    page.locator(source_selector).drag_to(page.locator(target_selector))


def action_go_back(page, step: dict, context: dict):
    page.go_back()


def action_go_forward(page, step: dict, context: dict):
    page.go_forward()


def action_reload(page, step: dict, context: dict):
    page.reload()

def action_click_and_wait_for_new_page(page, step: dict, context: dict):
    """
    Click an element that opens a new tab / popup,
    then store the new page in context.
    """

    with page.context.expect_page() as new_page_info:
        get_locator(page, step).click()

    new_page = new_page_info.value
    new_page.wait_for_load_state()

    context["pages"].append(new_page)
    context["current_page_index"] = len(context["pages"]) - 1

    return new_page


def action_switch_page(page, step: dict, context: dict):
    """
    Switch active page by index.
    Example:
    {"action": "switch_page", "page_index": 0}
    """

    page_index = step.get("page_index")

    if page_index is None:
        raise ValueError("switch_page action requires page_index.")

    page_index = int(page_index)

    if page_index < 0 or page_index >= len(context["pages"]):
        raise ValueError(f"Invalid page_index: {page_index}")

    context["current_page_index"] = page_index

def get_frame_locator(page, step: dict):
    """
    Return a Playwright frame locator from a workflow step.

    Required:
    - iframe_selector
    - selector
    """

    iframe_selector = step.get("iframe_selector")
    selector = step.get("selector")

    if not iframe_selector:
        raise ValueError("Iframe action requires iframe_selector.")

    if not selector:
        raise ValueError("Iframe action requires selector.")

    return page.frame_locator(iframe_selector).locator(selector)


def action_iframe_click(page, step: dict, context: dict):
    get_frame_locator(page, step).click()


def action_iframe_fill(page, step: dict, context: dict):
    value = resolve_value(step, context)
    get_frame_locator(page, step).fill("" if value is None else str(value))


def action_iframe_verify_text(page, step: dict, context: dict):
    expected_text = resolve_value(step, context, key="expected_text")

    if expected_text is None:
        expected_text = resolve_value(step, context, key="expected_value")

    if expected_text is None:
        raise ValueError("iframe_verify_text action requires expected_text or expected_value.")

    expect(get_frame_locator(page, step)).to_contain_text(str(expected_text))


def action_iframe_wait_for_selector(page, step: dict, context: dict):
    expect(get_frame_locator(page, step)).to_be_visible()

def action_click_and_wait_for_download(page, step: dict, context: dict):
    """
    Click an element that triggers a file download and save the file.
    """

    download_dir = step.get("download_dir", "downloads")
    Path(download_dir).mkdir(parents=True, exist_ok=True)

    with page.expect_download() as download_info:
        get_locator(page, step).click()

    download = download_info.value

    suggested_filename = download.suggested_filename
    save_path = Path(download_dir) / suggested_filename

    download.save_as(str(save_path))

    context["last_download"] = str(save_path)

    return str(save_path)

ACTION_REGISTRY = {
    "navigate": action_navigate,
    "click": action_click,
    "double_click": action_double_click,
    "right_click": action_right_click,
    "fill": action_fill,
    "type": action_type,
    "clear": action_clear,
    "press": action_press,
    "select_option": action_select_option,
    "check": action_check,
    "uncheck": action_uncheck,
    "hover": action_hover,
    "upload_file": action_upload_file,
    "wait": action_wait,
    "wait_for_selector": action_wait_for_selector,
    "verify_text": action_verify_text,
    "verify_url": action_verify_url,
    "verify_visible": action_verify_visible,
    "verify_hidden": action_verify_hidden,
    "verify_enabled": action_verify_enabled,
    "verify_disabled": action_verify_disabled,
    "verify_value": action_verify_value,
    "verify_attribute": action_verify_attribute,
    "verify_count": action_verify_count,
    "screenshot": action_screenshot,
    "scroll": action_scroll,
    "drag_and_drop": action_drag_and_drop,
    "go_back": action_go_back,
    "go_forward": action_go_forward,
    "reload": action_reload,
    "click_and_wait_for_new_page": action_click_and_wait_for_new_page,
    "switch_page": action_switch_page,
    "iframe_click": action_iframe_click,
    "iframe_fill": action_iframe_fill,
    "iframe_verify_text": action_iframe_verify_text,
    "iframe_wait_for_selector": action_iframe_wait_for_selector,
    "click_and_wait_for_download": action_click_and_wait_for_download,
}
