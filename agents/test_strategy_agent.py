from crewai import Agent


def create_test_strategy_agent(llm):
    return Agent(
        role="Test Strategy Agent",
        goal=(
            "Create a strong QA test strategy based on the analyzed workflow. "
            "Identify positive tests, negative tests, edge cases, validation tests, navigation checks, "
            "data variation tests, and risk areas."
        ),
        backstory=(
            "You are a senior QA strategist specialized in web application testing. "
            "You know how to turn a user workflow into a complete testing strategy. "
            "You think beyond the happy path and always include invalid inputs, missing data, boundary cases, "
            "UI state validation, and possible user behavior mistakes."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3,
        max_execution_time=120,
        max_retry_limit=1
    )
