import os
from google.genai import types

def write_file(working_directory, file_path, content):
    try:
        full_absolute_path = os.path.abspath(working_directory)
        full_file_path = os.path.normpath(os.path.join(full_absolute_path, file_path))
        valid_target_path = os.path.commonpath([full_absolute_path, full_file_path]) == full_absolute_path
        # v also serves as a way to limit LLM from performing work outside file
        if not valid_target_path:
            raise Exception(f'Error: Cannot list "{file_path}" as it is outside the permitted working directory')
        if os.path.isdir(full_file_path):
            raise Exception(f'Error: "{file_path}" is already an existing directory')
        os.makedirs(name=os.path.dirname(full_file_path), exist_ok=True)

        with open(full_file_path, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as err:
        return err
    
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes text content to a specified file within the working directory (overwriting if the file exists)",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to write, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Text content to write to the file",
            ),
        },
        required=["file_path", "content"]
    ),
)