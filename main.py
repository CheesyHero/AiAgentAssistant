import os
import sys
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types 
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_get_write_file
from functions.run_python_file import schema_get_run_python_file 
from functions.call_function import call_function


available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info, schema_get_file_content, schema_get_run_python_file, schema_get_write_file
    ]
)

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

First, before doing anything else, look at and review all the files within the working directory. This way you can reduce the amount of discrepancies, such as filenames not being exact. 

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons. Always try to keep responses between 1 or 2 paragraphs.
"""

def print_a_response(): 
    parser = argparse.ArgumentParser()
    parser.add_argument("prompt", nargs="+")
    parser.add_argument("--verbose", action="store_true", help="Enable detailed output")
    args = parser.parse_args()

    prompt = " ".join(args.prompt) 
    prompt = prompt.strip() 
    if len(prompt) < 1 or not prompt:
        print("INVALID ARGUMENT : You need to enter enough text for a prompt to provide a response")
        sys.exit(1) 
    if args.verbose:
        print(f"User prompt: {prompt}")

    # intialize with user input
    messages = [types.Content( role="user", parts=[types.Part(text=prompt)])]
    MAX_TURNS = 20 # safty net for looping
    for turn in range(MAX_TURNS):
        try:
            response = client.models.generate_content(model="gemini-2.0-flash-001",
            contents=messages, # send messages through for the AI to parse
            config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt),)

            if args.verbose: # only prints out if the verbose flag is added
                # confirm these fields exist first
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)

        # python
        function_calls = []
        for candidate in response.candidates:
            model_content = getattr(candidate, "content", None)
            if model_content is None:
                continue
            messages.append(model_content)
            for part in (getattr(model_content, "parts", []) or []):
                fc = getattr(part, "function_call", None)
                if fc:
                    function_calls.append(fc)
 
        if not response.candidates: # failsafe if no candidates
            print("No candidates returned by model.")
            break

        if not function_calls: # if we produced any function calls
            if response.text and response.text.strip(): # check for clean response text
                print(response.text.strip()) # print the clean response if able
            else:  # create an output if none was available
                print("[No text output from model.]") 
            break  # no need to continue if there is nothing to run
        
        try: # if we do not break, instead continue to try and loop
            for fc in function_calls: 
                tool_result = call_function(fc, args.verbose) 
                if isinstance(tool_result, str): 
                    messages.append(types.Content(role="user", parts=[types.Part(text=tool_result)])) 
                else: 
                    tool_part = types.Part(
                        function_response=types.FunctionResponse(
                            name=getattr(fc, "name", "user"),
                            response=tool_result if isinstance(tool_result, (dict, list))
                                     else {"value": tool_result},))
                    
                    messages.append(types.Content(role="user", parts=[tool_part]))


        except Exception as e:
            print(f"FATAL ERROR: Could not call function or response data did not contain a valid response. {e}")
            sys.exit(1)


load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

print_a_response()

