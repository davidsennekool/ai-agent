import os
from config import MAX_CHARS
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))

    valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

    if valid_target_dir == False:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if os.path.isdir(target_dir) == False:
        return f'Error: "{directory}" is not a directory'

    dir_contents = os.listdir(target_dir)

    results = []

    for item in dir_contents:
        path_prefix = target_dir + '/'
        item_size = os.path.getsize(path_prefix + item)
        is_dir = os.path.isdir(path_prefix + item)
        is_file = os.path.isfile(path_prefix + item)

        item_description = f'- {item}: file_size={item_size} bytes, is_dir={is_dir}'
        results.append(item_description)

    dir_name = directory
    if working_dir_abs == target_dir:
        dir_name = 'current'

    return f'Result for {dir_name} directory:' + '\n'.join(results)

def get_file_content(working_directory, file_path):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

        if valid_target_file == False:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        with open(target_file, "r") as f:
            content = f.read(MAX_CHARS)
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'

        return content
    except Exception as e:
        return f'Error reading file "{file_path}": {e}'
