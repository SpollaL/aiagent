import os
from google.genai import types


def get_files_info(working_directory, directory="."):
    
    full_path = os.path.join(working_directory, directory)
    
    if working_directory not in os.path.abspath(full_path):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(full_path):
        return f'Error: "{directory}" is not a directory'
    
    try:
        return "\n".join(list(map(
            lambda x: f"- {x}: \
                file_size={os.path.getsize(os.path.join(full_path, x))} \
                is_dir={os.path.isdir(os.path.join(full_path, x))}",
            os.listdir(full_path)
        )))
    except Exception as e:
        return f"Error: {e}"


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