from os import path, listdir, makedirs
from config import MAX_CHARS
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a specified file in a specified directory relative to the working directory, providing if it successfully wrote to specified file(path) and how many characters it wrote.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the python file that gets content written to, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content that will be written to the file that is specified.",
            ),
        },
    ),
)

def write_file(working_directory, file_path, content):
    try:
        abs_working_dir = path.abspath(working_directory)
        abs_file_path = path.normpath(path.join(abs_working_dir, file_path))

        if path.commonpath([abs_working_dir, abs_file_path]) != abs_working_dir:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        if path.isdir(abs_file_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'
            
        makedirs(path.dirname(abs_file_path), exist_ok=True)

        with open(abs_file_path, "w") as f:
            f.write(content)

        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error writing to file "{file_path}": {e}'

