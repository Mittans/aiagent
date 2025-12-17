import os
from os.path import abspath
from typing import final

from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)


def get_files_info(working_directory, directory="."):
    # Ok, so working_directory is the root
    # And then directory is concatted at the end

    abs_path = os.path.abspath(working_directory)

    final_path = os.path.join(abs_path, directory)
    final_path = os.path.abspath(final_path)
    return_val = ""

    if not final_path.startswith(abs_path):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    elif not os.path.isdir(final_path):
        return f'Error: "{directory}" is not a directory'

    file_list = os.listdir(final_path)

    return_val += (
        f'Result for {"current" if directory == "." else directory} directory."\n'
    )

    for item in file_list:
        item_path = os.path.join(final_path, item)
        return_val += f"- {item}: file_size={os.path.getsize(item_path)}, is_dir={os.path.isdir(item_path)}\n"

    return return_val
