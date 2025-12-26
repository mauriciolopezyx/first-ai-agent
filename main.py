import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from functions.call_function import call_function

system_prompt = """
You are a helpful AI coding agent. Do not use your own knowledge.

When a user asks a question or makes a request, make a function call plan using any of the provided functions:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
If you think you can't use any given function, verify that no files in the working directory can help you. Look into each file's contents if necessary, especially before creating new files.
As a reminder, do not use your own knowledge. If you're unable to answer, kindly deny their request.
"""

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

available_functions = types.Tool(
    function_declarations=[schema_get_files_info, schema_get_file_content, schema_run_python_file, schema_write_file],
)
MAX_ITERATIONS = 20

def main():
    
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args() # Now we can access `args.user_prompt`
    
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    iterations = 0

    while iterations < MAX_ITERATIONS:
        iterations += 1
        res = client.models.generate_content(
            model="gemini-2.5-flash", 
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt
            )
        )

        try:
            if args.verbose:
                print(f"User prompt: {args.user_prompt}")
                print(f"Prompt tokens: {res.usage_metadata.prompt_token_count}\nResponse tokens: {res.usage_metadata.candidates_token_count}")

            if not res.function_calls and len(res.text) > 0:
                print(f"Final Response: {res.text}")
                break
            
            for response_candidate in res.candidates:
                messages.append(response_candidate.content)

            function_results = []
            if res.function_calls:
                for function_call in res.function_calls:
                    print(f"Calling function: {function_call.name}({function_call.args})")
                    function_call_result = call_function(function_call=function_call, verbose=args.verbose)
                    if len(function_call_result.parts) == 0:
                        raise RuntimeError("Expected non-empty parts list in the function result object, got an empty parts list")
                    if not function_call_result.parts[0].function_response:
                        raise RuntimeError("Expected FunctionResponse object in the parts list, got None")
                    if not function_call_result.parts[0].function_response.response:
                        raise RuntimeError("Expected the actual function result in the parts list, got None")
                    function_results.append(function_call_result.parts[0])
                    if args.verbose:
                        print(f"-> {function_call_result.parts[0].function_response.response}")
            if len(function_results) > 0:
                messages.append(types.Content(role="user", parts=function_results))

        except RuntimeError as err:
            print("Error: {err}")

if __name__ == "__main__":
    main()
