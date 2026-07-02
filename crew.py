import os
from pathlib import Path

from crewai import Crew, Process, LLM
from dotenv import load_dotenv

from src.tools.json_reader import read_json_file

from src.tools.json_reader_tool import JSONReaderTool
from src.tools.workflow_writer_tool import WorkflowWriterTool
from src.tools.playwright_executor_tool import PlaywrightExecutorTool

from agents.workflow_analyst_agent import create_workflow_analyst_agent
from agents.test_strategy_agent import create_test_strategy_agent
from agents.test_case_designer_agent import create_test_case_designer_agent
from agents.automation_workflow_agent import create_automation_workflow_agent

from tasks.qa_tasks import (
    create_workflow_analysis_task,
    create_test_strategy_task,
    create_test_case_design_task,
    create_automation_workflow_task,
)


def create_llm(config_path="inputs/config.json"):
    load_dotenv()

    config = read_json_file(config_path)
    llm_config = config.get("llm", {})

    provider = llm_config.get("provider", "ollama")
    model_name = llm_config.get("model", "llama3")
    model_prefix = llm_config.get("model_prefix", "ollama_chat")
    base_url = llm_config.get("base_url", "http://localhost:11434")
    timeout = llm_config.get("timeout", 120)
    max_tokens = llm_config.get("max_tokens", 800)
    temperature = llm_config.get("temperature", 0.2)

    if provider == "ollama":
        return LLM(
            model=f"{model_prefix}/{model_name}",
            base_url=base_url,
            timeout=timeout,
            max_tokens=max_tokens,
            temperature=temperature
        )

    return LLM(
        model=model_name,
        timeout=timeout,
        max_tokens=max_tokens,
        temperature=temperature
    )


def create_qa_crew(
    workflow_tree_path="inputs/workflow_tree.json",
    credentials_path="inputs/credentials.json",
    config_path="inputs/config.json",
    site_url=None,
):
    storage_dir = Path(".crewai_storage")
    storage_dir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("CREWAI_STORAGE_DIR", str(storage_dir.resolve()))
    os.environ.setdefault("CREWAI_TRACING_ENABLED", "false")

    workflow_content = read_json_file(workflow_tree_path)
    llm = create_llm(config_path)

    json_reader_tool = JSONReaderTool()
    workflow_writer_tool = WorkflowWriterTool()
    playwright_executor_tool = PlaywrightExecutorTool()

    workflow_analyst_agent = create_workflow_analyst_agent(
        llm=llm,
        tools=[]
    )

    test_strategy_agent = create_test_strategy_agent(llm)

    test_case_designer_agent = create_test_case_designer_agent(llm)

    automation_workflow_agent = create_automation_workflow_agent(
        llm=llm,
        tools=[
            json_reader_tool,
            workflow_writer_tool,
            playwright_executor_tool
        ]
    )

    workflow_analysis_task = create_workflow_analysis_task(
        agent=workflow_analyst_agent,
        workflow_tree_path=workflow_tree_path,
        workflow_content=workflow_content,
        site_url=site_url,
    )

    test_strategy_task = create_test_strategy_task(
        agent=test_strategy_agent,
        context_tasks=[workflow_analysis_task]
    )

    test_case_design_task = create_test_case_design_task(
        agent=test_case_designer_agent,
        context_tasks=[workflow_analysis_task, test_strategy_task]
    )

    automation_workflow_task = create_automation_workflow_task(
        agent=automation_workflow_agent,
        workflow_tree_path=workflow_tree_path,
        workflow_content=workflow_content,
        credentials_path=credentials_path,
        config_path=config_path,
        site_url=site_url,
        context_tasks=[
            workflow_analysis_task,
            test_strategy_task,
            test_case_design_task
        ]
    )

    crew = Crew(
        agents=[
            workflow_analyst_agent,
            test_strategy_agent,
            test_case_designer_agent,
            automation_workflow_agent,
        ],
        tasks=[
            workflow_analysis_task,
            test_strategy_task,
            test_case_design_task,
            automation_workflow_task,
        ],
        process=Process.sequential,
        verbose=False
    )

    return crew
