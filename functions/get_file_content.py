import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Prints the first 10000 characters in a specified file within the correct file directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path we want to take in order to load our desired file.",
            ),
        },
    ),
) 


MAX_CHARS = 10000

def get_file_content(working_directory, file_path):
    joined_path = os.path.join(working_directory, file_path) 
    base = os.path.abspath(working_directory)
    target = os.path.abspath(joined_path)

    base_with_sep = base if base.endswith(os.sep) else base + os.sep
    inside = target.startswith(base_with_sep) or target == base

    if not inside:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(target):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    try:
        file_length = os.path.getsize(target)
        with open(target, "r") as f:
            if file_length > MAX_CHARS:
                file_content_string = f.read(MAX_CHARS)
                return file_content_string + f'[...File "{file_path}" truncated at 10000 characters]'
            else:
                return f.read()
    except Exception:
        return "Error: there was an issue with reading the file"

