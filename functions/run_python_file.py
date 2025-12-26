import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    try:
        full_absolute_path = os.path.abspath(working_directory)
        full_file_path = os.path.normpath(os.path.join(full_absolute_path, file_path))
        valid_target_path = os.path.commonpath([full_absolute_path, full_file_path]) == full_absolute_path
        # v also serves as a way to limit LLM from performing work outside file
        if not valid_target_path:
            raise Exception(f'Error: Cannot list "{file_path}" as it is outside the permitted working directory')
        if not os.path.isfile(full_file_path):
            raise Exception(f'Error: "{file_path}" is not a valid file')
        if file_path[-3:] != ".py":
            raise Exception(f'Error: "{file_path}" is not a Python file')
        
        command = ["python", full_file_path]
        if args:
            command.extend(args)
        res = subprocess.run(command, capture_output=True, text=True, timeout=30)
        if res.returncode != 0:
            return f"Process exited with code {res.returncode}"
        if len(res.stdout) == 0 and len(res.stderr) == 0:
            return "No output produced"
        return f"STDDOUT: {res.stdout}STDERR: {res.stderr}\n"
    except Exception as err:
        return err
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file within the working directory and returns its output",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to run, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="An optional list of arguments to pass to the Python script",
                items=types.Schema(
                    type=types.Type.STRING
                )
            ),
        },
        required=["file_path"]
    ),
)