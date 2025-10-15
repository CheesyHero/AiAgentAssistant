from google.genai import types
from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.write_file import write_file
from functions.run_python_file import run_python_file

WORKING_DIRECTORY = "./calculator"
FUNCTION_MAP = {
    "get_file_content" : get_file_content, 
    "get_files_info" : get_files_info, 
    "write_file" : write_file,
    "run_python_file" : run_python_file, 
    }

def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")

    func_name = function_call_part.name

    if not func_name in FUNCTION_MAP:
        return types.Content(
        role="tool",
        parts=[
        types.Part.from_function_response(
            name=func_name,
            response={"error": f"Unknown function: {func_name}"},
        )
    ],)

    else: 
        working_dict = {"working_directory" : WORKING_DIRECTORY} | function_call_part.args
        return types.Content(
    role="tool",
    parts=[
        types.Part.from_function_response(
            name=func_name,
            response={"result": FUNCTION_MAP[func_name](**working_dict)},
        )
    ],
)
        

    
    