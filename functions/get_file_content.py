import os
from google.genai import types

MAX_CHARS = 1000

def get_file_content(working_directory, file_path):
    try:
        full_absolute_path = os.path.abspath(working_directory)
        full_file_path = os.path.normpath(os.path.join(full_absolute_path, file_path))
        valid_target_path = os.path.commonpath([full_absolute_path, full_file_path]) == full_absolute_path
        # v also serves as a way to limit LLM from performing work outside file
        if not valid_target_path:
            raise Exception(f'Error: Cannot list "{file_path}" as it is outside the permitted working directory')
        if not os.path.isfile(full_file_path):
            raise Exception(f'Error: "{file_path}" is not a valid file')
        
        with open(full_file_path, "r") as f:
            res = f.read(MAX_CHARS)
            if f.read(1):
                res += f"\n[File {file_path} truncated at {MAX_CHARS} characters]"
        return res
    except Exception as err:
        return err
    
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=f"Retrieves the content (at most {MAX_CHARS} characters) of a specified file within the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory",
            ),
        },
        required=["file_path"]
    ),
)