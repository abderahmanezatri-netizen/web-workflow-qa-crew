# Web Workflow QA Crew

This is my internship project for testing web workflows with CrewAI and Playwright.

The idea is simple: I give the program a workflow tree, test data/credentials, model configuration, and a website URL. CrewAI agents read the workflow, prepare test ideas, and generate executable workflow JSON. Playwright is then used to open the browser, execute the steps, and produce a QA report with the result.

The project can be used on different websites, but the workflow must use the supported actions listed in this README, and the selectors must match the target website.

## Project Structure

```text
agents/                 CrewAI agent definitions
inputs/                 Example workflows, credentials, and config
src/core/               Supported Playwright actions
src/tools/              Executor, report generation, workflow tools, edge cases
tasks/                  CrewAI task definitions
test_site/              Small local website used for testing
learningfolder/         Learning/prototype files, not used by the main app
crew.py                 CrewAI setup
main.py                 Main command-line file
test_all_tools.py       Unit tests
```

When the project runs, it can create these folders:

```text
generated_workflows/
reports/
screenshots/
downloads/
```

These are output folders. They are ignored by Git.

## Requirements

- Python 3.10 or newer
- Playwright Chromium browser
- Ollama for the default local LLM setup, or another LLM provider with an API key

Install the dependencies:

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
```

For the default local model:

```powershell
ollama pull qwen2.5:3b
```

The model configuration is in:

```text
inputs/config.json
```

If an online LLM provider is used, create a `.env` file from `.env.example` and put the needed API key there. Do not commit or share the real `.env` file.

## How The Project Works

The normal run uses CrewAI and Playwright together:

1. The workflow analyst agent reads the workflow tree.
2. The strategy agent suggests positive tests, negative tests, validations, and edge cases.
3. The test-case designer makes those ideas more structured.
4. The automation agent converts them into executable workflow JSON.
5. Playwright executes the workflow in the browser.
6. A final QA report is saved in the `reports/` folder.

The project also does a verified Playwright run of the original workflow. This is useful because a small local LLM can sometimes generate incomplete JSON or bad selectors.

## Running The Project

Start Ollama first when using the default local model:

```powershell
ollama serve
```

Run the default workflow with CrewAI:

```powershell
python main.py
```

Run a specific workflow with CrewAI:

```powershell
python main.py --workflow-tree inputs/saucedemo_checkout_workflow.json
```

Run with explicit workflow, credentials, and config files:

```powershell
python main.py --workflow-tree inputs/workflow_tree.json --credentials inputs/credentials.json --config inputs/config.json
```

## Smoke Test Mode

Smoke test mode skips CrewAI and the LLM. It only runs the workflow directly with Playwright.

This is useful when I want to quickly check if the URL, selectors, credentials, and actions are correct.

```powershell
python main.py --smoke-test --workflow-tree inputs/saucedemo_checkout_workflow.json
```

Other useful options:

```powershell
python main.py --site-url https://example.com
python main.py --no-edge-cases
python main.py --no-fallback
```

`--no-edge-cases` disables the extra deterministic edge-case runs.

`--no-fallback` disables the direct Playwright fallback if CrewAI fails.

## Local Test Site

The project includes a small local website so the browser execution can be tested without depending on an external website.

Start the local site in one terminal:

```powershell
cd test_site
python -m http.server 8000
```

Then run this from the project root in another terminal:

```powershell
python main.py --workflow-tree inputs/local_test_site_workflow.json
```

For a faster check without CrewAI:

```powershell
python main.py --smoke-test --workflow-tree inputs/local_test_site_workflow.json
```

## Testing Another Website

To test another website, the important files to change are:

```text
inputs/my_site_workflow.json
inputs/my_site_credentials.json
inputs/config.json
```

Usually, only the workflow file and credentials/test-data file need to change.

Steps:

1. Create a new workflow JSON file in `inputs/`.
2. Put the website URL in `site_url`.
3. Add the steps of the user journey.
4. Use only supported actions from the tables below.
5. Use real CSS selectors from the target website.
6. Put test data in a credentials JSON file.
7. Run smoke test first, then run the full CrewAI version.

Example:

```json
{
  "workflow_name": "my_site_login",
  "description": "Verify that a test user can sign in.",
  "site_url": "https://my-site.example",
  "steps": [
    {
      "step_id": 1,
      "name": "open_login_page",
      "action": "navigate",
      "url": "https://my-site.example/login"
    },
    {
      "step_id": 2,
      "name": "enter_email",
      "action": "fill",
      "selector": "#email",
      "value_from": "credentials.email"
    },
    {
      "step_id": 3,
      "name": "enter_password",
      "action": "fill",
      "selector": "#password",
      "value_from": "credentials.password"
    },
    {
      "step_id": 4,
      "name": "submit_login",
      "action": "click",
      "selector": "button[type='submit']"
    },
    {
      "step_id": 5,
      "name": "verify_dashboard",
      "action": "verify_text",
      "selector": "h1",
      "expected_text": "Dashboard"
    }
  ]
}
```

Matching credentials file:

```json
{
  "email": "qa-user@example.com",
  "password": "test-password"
}
```

First check it without CrewAI:

```powershell
python main.py --smoke-test --workflow-tree inputs/my_site_workflow.json --credentials inputs/my_site_credentials.json
```

Then run the full version:

```powershell
python main.py --workflow-tree inputs/my_site_workflow.json --credentials inputs/my_site_credentials.json
```

The main workflow can target any reachable website if:

- the workflow JSON follows the expected format
- the actions are supported
- the selectors are correct
- the credentials/test data are valid
- the site allows browser automation

CAPTCHA, MFA, anti-bot protection, broken selectors, or unavailable environments can block the test.

## Workflow Step Format

Each step should contain:

| Field | Required | Description |
| --- | --- | --- |
| `step_id` | Yes | Unique number or identifier for the step. |
| `name` | Yes | Step name used in reports. |
| `action` | Yes | One of the supported actions listed below. |
| `optional` | No | If `true`, a failed step is recorded as skipped and does not fail the workflow. |

Some actions need extra fields like `selector`, `value`, `expected_text`, or `url`.

## Supported Actions

### Navigation And Mouse

| Action | Required fields | Description |
| --- | --- | --- |
| `navigate` | `url`, or workflow-level `site_url` | Open a URL. |
| `click` | `selector` | Click an element. |
| `double_click` | `selector` | Double-click an element. |
| `right_click` | `selector` | Right-click an element. |
| `hover` | `selector` | Move the pointer over an element. |
| `scroll` | `selector`, or optional `x` and `y` | Scroll an element into view or scroll the page. |
| `drag_and_drop` | `source_selector`, `target_selector` | Drag one element onto another. |
| `go_back` | None | Go to the previous page. |
| `go_forward` | None | Go to the next page. |
| `reload` | None | Reload the page. |

### Form And Keyboard

| Action | Required fields | Description |
| --- | --- | --- |
| `fill` | `selector`, plus `value` or `value_from` | Replace an input value. |
| `type` | `selector`, plus `value` or `value_from` | Type text into an input. |
| `clear` | `selector` | Clear an input. |
| `press` | `key`; `selector` is optional | Press a keyboard key. |
| `select_option` | `selector`, plus `value` or `value_from` | Select an option. |
| `check` | `selector` | Check a checkbox or radio button. |
| `uncheck` | `selector` | Uncheck a checkbox. |
| `upload_file` | `selector`, plus `file_path` or `file_path_from` | Upload a file. |

### Waiting And Verification

| Action | Required fields | Description |
| --- | --- | --- |
| `wait` | Optional `milliseconds` | Wait for a fixed time. |
| `wait_for_selector` | `selector` | Wait until an element exists. |
| `verify_text` | `expected_text` or `expected_text_from`; optional `selector` | Check text. Default selector is `body`. |
| `verify_url` | `expected_url` or `expected_url_from` | Check the current URL using a regular expression. |
| `verify_visible` | `selector` | Check that an element is visible. |
| `verify_hidden` | `selector` | Check that an element is hidden. |
| `verify_enabled` | `selector` | Check that an element is enabled. |
| `verify_disabled` | `selector` | Check that an element is disabled. |
| `verify_value` | `selector`, plus `expected_value` or `expected_value_from` | Check an input value. |
| `verify_attribute` | `selector`, `attribute`, plus `expected_value` or `expected_value_from` | Check an HTML attribute. |
| `verify_count` | `selector`, `expected_count` | Check the number of matching elements. |

### Screenshots, Pages, And Downloads

| Action | Required fields | Description |
| --- | --- | --- |
| `screenshot` | Optional `path` and `full_page` | Save a screenshot. |
| `click_and_wait_for_new_page` | `selector` | Click and switch to a new page or popup. |
| `switch_page` | `page_index` | Switch to an opened page. First page is `0`. |
| `click_and_wait_for_download` | `selector`; optional `download_dir` | Click and save a downloaded file. |

### Iframes

| Action | Required fields | Description |
| --- | --- | --- |
| `iframe_click` | `iframe_selector`, `selector` | Click inside an iframe. |
| `iframe_fill` | `iframe_selector`, `selector`, plus `value` or `value_from` | Fill an input inside an iframe. |
| `iframe_verify_text` | `iframe_selector`, `selector`, plus `expected_text` or `expected_text_from` | Check text inside an iframe. |
| `iframe_wait_for_selector` | `iframe_selector`, `selector` | Wait for an element inside an iframe. |

The implementation of these actions is in:

```text
src/core/action_registry.py
```

## Using Credentials And Test Data

For simple public values, put the value directly in the workflow:

```json
{
  "step_id": 2,
  "name": "enter_search",
  "action": "fill",
  "selector": "#search",
  "value": "laptop"
}
```

For values stored in the credentials file, use `value_from`:

```json
{
  "step_id": 3,
  "name": "enter_username",
  "action": "fill",
  "selector": "#username",
  "value_from": "credentials.username"
}
```

Other fields can also use the same idea:

```text
expected_text_from
expected_url_from
expected_value_from
file_path_from
```

## Edge Cases

CrewAI is asked to suggest edge cases during the test design part. This depends on the workflow tree and on the model output.

The project also has deterministic edge cases in code. These are more stable and are executed only when the workflow matches a known pattern. The current deterministic patterns cover:

- the local test site form
- the SauceDemo login and checkout flow

For a new website, the main workflow still runs normally. If project-specific deterministic edge cases are needed, they can be added in:

```text
src/tools/edge_case_generator.py
```

and tested in:

```text
test_all_tools.py
```

## Outputs

After execution, the main outputs are:

| Path | Meaning |
| --- | --- |
| `generated_workflows/*.json` | Workflows generated by the automation agent. |
| `reports/execution_result.json` | Detailed Playwright execution result. |
| `reports/qa_report.md` | Final readable QA report. |
| `screenshots/*.png` | Screenshots from successful or failed steps. |
| `downloads/` | Downloaded files, if the workflow downloads something. |

## Tests

Run the unit tests:

```powershell
python -m pytest -q -p no:cacheprovider
```

For a browser-level test, use the local test site commands shown above.

## Current Limitations

- The quality of generated workflows depends on the LLM.
- A small local model can generate incomplete output on complex workflows.
- Selectors must be correct for the target website.
- CAPTCHA, MFA, and anti-bot systems can stop browser automation.
- Deterministic edge cases are not universal; they need known workflow patterns.
