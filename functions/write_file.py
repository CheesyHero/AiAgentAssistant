import os
from google.genai import types

schema_get_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes to a desired file within the proper directory. If no file currently exists with same name as the path, a new file will be created",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to the file we want to write. If no file name is found, wille create a new file to write to.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The actual content of text that will be writted onto the desired file."
            )
        },
    ),
) 


def write_file(working_directory, file_path, content): 
    joined_path = os.path.join(working_directory, file_path) 
    base = os.path.abspath(working_directory)
    target = os.path.abspath(joined_path)

    base_with_sep = base if base.endswith(os.sep) else base + os.sep
    inside = target.startswith(base_with_sep) or target == base

    if not inside:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    
    try:
        if os.path.isfile(target):
            # File exists — overwrite it
            with open(target, 'w') as f:
                f.write(content)  
        else:
            # File doesn’t exist — create and write
            with open(target, 'w') as f:
                f.write(content) 
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    
    except Exception as e:
        print(f"Error: {e}. Unable to wrtie to file.")
    
