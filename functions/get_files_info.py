import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    # assume working directory is a valid path i guess
    try:
        full_absolute_path = os.path.abspath(working_directory)
        full_directory_path = os.path.normpath(os.path.join(full_absolute_path, directory))
        valid_target_dir = os.path.commonpath([full_absolute_path, full_directory_path]) == full_absolute_path
        # v also serves as a way to limit LLM from performing work outside directory
        if not valid_target_dir:
            raise Exception(f'Error: Cannot list "{directory}" as it is outside the permitted working directory')
        if not os.path.isdir(full_directory_path):
            raise Exception(f'Error: "{directory}" is not a directory')

        res = ""
        for file_name in os.listdir(full_directory_path):
            full_file_path = os.path.join(full_directory_path, file_name)
            file_size = os.path.getsize(full_file_path)
            is_dir = os.path.isdir(full_file_path)
            res += f"\n- {file_name}: file_size={file_size} bytes, is_dir={is_dir}"
        return res
    except Exception as err:
        return err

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