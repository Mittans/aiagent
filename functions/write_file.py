import os
from os.path import abspath

from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes the specified file to disk. Takes in the working_directory, file_path, as well as the text content to write.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The Python file path, relative to the working directory, to write. Must be inside the directory. May be any text file.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The text content to write to the file. The file will be overwritten, not appended to.",
            ),
        },
    ),
)


def write_file(working_directory, file_path, content):
    abs_path = os.path.abspath(working_directory)

    final_path = os.path.join(abs_path, file_path)
    final_path = os.path.abspath(final_path)

    if not final_path.startswith(abs_path):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    if not os.path.exists(os.path.dirname(final_path)):
        os.makedirs(os.path.dirname(final_path))

    with open(final_path, "w") as f:
        f.write(content)

    return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
