import os
from google.genai import types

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

def get_files_info(working_directory, directory="."):
    joined_path = os.path.join(working_directory, directory) 
    base = os.path.abspath(working_directory)
    target = os.path.abspath(joined_path)

    base_with_sep = base if base.endswith(os.sep) else base + os.sep
    inside = target.startswith(base_with_sep) or target == base

    if not inside:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
 
    if not os.path.isdir(target):
        return f'Error: "{directory}" is not a directory'
    
    try:
        lines = []
        for name in os.listdir(target):
           child = os.path.join(target, name)
           size = os.path.getsize(child)
           is_dir = os.path.isdir(child)
           lines.append(f"- {name}: file_size={size} bytes, is_dir={is_dir}")
        return "\n".join(lines)
    except Exception as e:
        return f"Error: {e}"
 