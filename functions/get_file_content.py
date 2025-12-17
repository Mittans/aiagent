import os
from os.path import abspath
from typing import final


from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Lists file content in the specified directory for the specified file path, constrained to the working directory and 10000 chars of content.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path, relative to the working directory, to print the content of. Must be inside the directory.",
            ),
        },
    ),
)


def get_file_content(working_directory, file_path):
    abs_path = os.path.abspath(working_directory)

    final_path = os.path.join(abs_path, file_path)
    final_path = os.path.abspath(final_path)

    if not final_path.startswith(abs_path):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    elif not os.path.isfile(final_path):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    MAX_CHARS = 10000

    with open(final_path, "r") as f:
        file_content_string = f.read()
        if len(file_content_string) > MAX_CHARS:
            file_content_string = file_content_string[:MAX_CHARS] + (
                f'[...File "{file_path}" truncated at 10000 characters].'
            )
        return file_content_string
