from src.tools.json_reader import read_json_file
from src.tools.workflow_executor import execute_workflow
from src.tools.result_writer import write_execution_result

def main():
    config= read_json_file("inputs/config.json")

    workflow_path= config["paths"]["workflow_tree"]
    result_path=config["paths"]["execution_result"]

    workflow=read_json_file(workflow_path)

    result= execute_workflow(workflow, config)

    write_execution_result(result ,result_path)

    print("execution finished")
    print("workflow info:")
    for key,value in result.item():
        print(f"{key},{value}")


    for x in result.item():
        print(x)