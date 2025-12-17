from os import path
import os
import subprocess
from google.genai import types
from functions import get_file_content
from functions import write_file
from functions.get_files_info import get_files_info
from functions.write_file import write_file
from functions.run_python_file import run_python_file
from functions.get_file_content import get_file_content


def call_function(function_call_part, verbose=False):
    working_directory = "./calculator/"
    base_direcotry = "./"
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")
    function_name = function_call_part.name
    function_args = function_call_part.args
    abs_path = os.path.abspath(base_direcotry)

    final_path = os.path.join(abs_path, "functions/" + function_name + ".py")
    final_path1 = os.path.abspath(final_path)

    if not os.path.isfile(final_path1):
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    match function_name:
        case "get_file_content":
            function_result = get_file_content(
                working_directory=working_directory, **function_args
            )
        case "write_file":
            function_result = write_file(
                working_directory=working_directory, **function_args
            )
        case "get_files_info":
            function_result = get_files_info(
                working_directory=working_directory, **function_args
            )
        case "run_python_file":
            function_result = run_python_file(
                working_directory=working_directory, **function_args
            )
        case _:
            return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=function_name,
                        response={"error": f"Unknown function: {function_name}"},
                    )
                ],
            )

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )
