from pathlib import Path
from playwright.sync_api import expect

def action_navigate(page, step):
    url=step["url"]
    page.goto(url)

def action_click(page, step):
    selector=step["selector"]
    page.selector(selector).click()

def action_fill(page, step):
    selector=step["selector"]
    value=step["value"]
    page.locator(selector).fill(value)

def action_type(page, step):
    selector=step["selector"]
    value=step["value"]
    page.locator(selector).type(value)

def action_select_option(page, step):
    selector=step["selector"]
    value=step["value"]
    page.locator(selector).select_option(value)

def action_verify_text(page, step):
    selector=step["selector"]
    expectedText=step["expected_text"]
    expect(page.locator(selector)).to_contain_text(expectedText)

def action_verify_visible(page, step):
    selector=step["selector"]
    expect(page.locator(selector)).to_be_visible()

def action_screenshot(page, step):
    path=step.get("path", "hh")
    Path(path).parent.mkdir(parent=True, exist_ok=True)
    page.screenshot(path=path, full_page=True)


ACTION_REGISTRY = {
    "navigate": action_navigate,
    "click": action_click,
    "fill": action_fill,
    "type": action_type,
    "select_option": action_select_option,
    "verify_text": action_verify_text,
    "verify_visible": action_verify_visible,
    "screenshot": action_screenshot,
}
