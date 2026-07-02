from crewai import Agent


def create_workflow_analyst_agent(llm, tools):
    return Agent(
        role="Workflow Analyst Agent",
        goal=(
            "Analyze the provided workflow tree and understand the website user journey. "
            "Identify the workflow purpose, actions, selectors, expected results, and possible missing steps."
        ),
        backstory=(
            "You are an expert QA workflow analyst. "
            "You specialize in reading structured workflow trees for web applications and translating them into clear QA understanding. "
            "You know how to inspect navigation steps, form interactions, assertions, selectors, and expected outcomes. "
            "You also check whether the workflow uses supported automation actions."
        ),
        tools=tools,
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3,
        max_execution_time=120,
        max_retry_limit=1
    )
