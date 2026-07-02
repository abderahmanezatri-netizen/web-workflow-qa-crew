from crewai import Agent


def create_automation_workflow_agent(llm, tools):
    return Agent(
        role="Automation Workflow Agent",
        goal=(
            "Convert structured QA test cases into executable workflow tree JSON files "
            "that can be executed by the generic Playwright workflow executor. "
            "Use only the supported actions from the project's action registry."
        ),
        backstory=(
            "You are a web automation engineer specialized in Playwright-based workflow automation. "
            "You do not generate random Python code. Instead, you generate clean executable workflow trees "
            "using the supported action names, selectors, test data references, and expected assertions. "
            "You understand how to convert QA test cases into automation-ready JSON scenarios."
        ),
        tools=tools,
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3,
        max_execution_time=180,
        max_retry_limit=1
    )
