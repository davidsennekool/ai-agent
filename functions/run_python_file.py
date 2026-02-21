import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Writes content to a specified file in a specified directory relative to the working directory, providing if it successfully wrote to specified file(path) and how many characters it wrote.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the python file that gets executed, relative to the working directory provided.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Array of arguments that are added to the python command.",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Single argument string that is added to the python command",
                ),
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

        if valid_target_file == False:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_file]

        if args != None:
            command.extend(args)

        result = subprocess.run(
                command,
                cwd=working_dir_abs,
                text=True,
                timeout=30,
                capture_output=True
        )

        if result.returncode != 0:
            return f'Process exited with code {result.returncode}'
        elif result.stdout == None and result.stderr == None:
            return 'No output produces'
        else:
            if result.stdout:
                return f'STDOUT: {result.stdout}'
            if result.stderr:
                return f'STDERR: {result.stderr}'

        return process.CompletedProcess
    except Exception as e:
        return f'Error executing Python file: {e}'

