import os
import subprocess
from google.genai import types

schema_get_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a specified python file within the proper file directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path of the desired file to me ran. Must end in '.py' .",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="any arguments that will be passed over to the python executable.",
            ),
        },
    ),
) 

def run_python_file(working_directory, file_path, args=[]):
    joined_path = os.path.join(working_directory, file_path) 
    base = os.path.abspath(working_directory)
    target = os.path.abspath(joined_path)

    base_with_sep = base if base.endswith(os.sep) else base + os.sep
    inside = target.startswith(base_with_sep) or target == base

    if not inside:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory.'
     
    if not os.path.isfile(target): 
        return f'Error: File "{file_path}" not found.'
    
    if not target.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    
    try: 
        result = subprocess.run(
            ["python", target, *args], 
            capture_output=True,      
            text=True,      
            timeout=30,           
            check=False,         
            cwd=working_directory)
          

        result_stdout = result.stdout.strip()
        result_stderr = result.stderr.strip()
        if not result_stdout and not result_stderr:
            return "No output produced."
        
        response = f"STDOUT: {result_stdout}\nSTDERR: {result_stderr}" 
        if result.returncode != 0:
            response += f"\nProcess exited with code {result.returncode}"
        return response

    except Exception as e:
        return f"Error: executing Python file: {e}"