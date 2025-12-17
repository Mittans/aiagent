import os
from os.path import abspath
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs the specified python file inside the specified working directory. Optionally provide arguments to the Python file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The Python file path, relative to the working directory, to execute. Must be inside the directory. Must be a Python file.",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="Optional. A list of arguments to pass to the file. Intepreted as a standard Python list. Default is [] or no arguments.",
            ),
        },
    ),
)


def run_python_file(working_directory, file_path, args=[]):
    abs_path = os.path.abspath(working_directory)

    final_path = os.path.join(abs_path, file_path)
    final_path = abspath(final_path)
    if not final_path.startswith(abs_path):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(final_path):
        return f'Error: File "{file_path}" not found.'
    elif not final_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    try:
        result = subprocess.run(
            ["python3", final_path] + args,
            capture_output=True,
            timeout=30,
            cwd=abs_path,
        )
        if len(result.stdout) == 0 and len(result.stderr) == 0:
            result1 = "No output produced\n"
        else:
            result1 = f"STDOUT: {result.stdout} STDERR: {result.stderr}\n"
        if result.returncode != 0:
            result1 += "Process exited with code X\n"
        return result1
    except Exception as e:
        return f"Error: executing Python file: {e}"
