from datetime import datetime
from playwright.sync_api import sync_playwright
from src.core.action_registry import ACTION_REGISTRY

def execute_workflow(workflow: dict, config: dict) -> dict:

    browser_config = config["browser"]

    browser_name = browser_config["browser_name"]
    headless = browser_config["headless"]
    timeout = browser_config["timeout"]

    result={
        "workflow_name": workflow["workflow_name"],
        "status": "passed",
        "started_at": datetime.now().isoformat(timespec="second"),
        "finished_at": None,
        "total_steps": len(workflow["steps"]),
        "passed_steps": 0,
        "failed_steps": 0,
        "steps": []
    }

    with sync_playwright() as playwright:
        browser_launcher=getattr(playwright,browser_name)
        browser=browser_launcher.launch(headless=headless)
        page=browser.new_page()
        page.set_default_timeout(timeout)

        for step in workflow["steps"]:
            step_result={
                "step_id": step["step_id"],
                "name": step["name"],
                "action": step["action"],
                "status": "passed",
                "error": None
            }
            try:

                action_name= step["action"]
                if action_name not in ACTION_REGISTRY:
                    print("this action doesn not exist in action registry")
            
                action_function=ACTION_REGISTRY[action_name]
                action_function(page, step)

                result["passed_steps"]+=1

            except Exception as error:
                step_result["status"]="failed"
                step_result["error"]=str(error)

                result["status"]="failed"
                result["failed_steps"]+=1

                result["steps"].append(step_result)
                break
        result["steps"].append(step_result)
    
    browser.close()

    result["finished_at"]= datetime.now().isoformat(timespec="seconds")

    return result