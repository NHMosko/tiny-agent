import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import sys
from functions import schemas, write_file, run_python_file, get_file_content, get_files_info
import config

def call_function(function_to_call, verbose=False):
    if not isinstance(function_to_call, types.FunctionCall):
        raise Exception("Error: not a function type")
    
    function_map = {
        "write_file": write_file.write_file,
        "get_file_content": get_file_content.get_file_content,
        "run_python_file": run_python_file.run_python_file,
        "get_files_info": get_files_info.get_files_info
    }

    function_name = function_to_call.name
    if not function_name in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        ) 

    if verbose:
        print(f"Calling function: {function_name}({function_to_call.args})")
    else:
        print(f" - Calling function: {function_name}")
    
    try:
        function_result = function_map[function_name]("./calculator", **function_to_call.args)
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"result": function_result},
                )
            ],
        )
    except Exception as e:
        return f"Failed for some reason: {e}"




load_dotenv("api-key.env")
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

system_prompt = """ 
You are a helpful AI coding agent.
When a user asks a question or makes a request, make a function call plan. You can perform the following operations:
- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files
All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

def main():
    if len(sys.argv) < 2:
        print("Error: please provide a prompt")
        sys.exit(1)
    Prompt = sys.argv[1]
    verbose = len(sys.argv) > 2 and sys.argv[2] == "--verbose"

    messages = [
        types.Content(role="user", parts=[types.Part(text=Prompt)])
    ]

    available_functions = types.Tool(
        function_declarations=[
            schemas.schema_get_files_info,
            schemas.schema_get_file_content,
            schemas.schema_run_python_file,
            schemas.schema_write_file
        ]
)

    iterations = 0
    while True:
        if iterations >= config.MAX_ITERATIONS:
            break

        try:
            # generating the content here
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents = messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt
                    )
                )

            if response.candidates:
                for candidate in response.candidates:
                    messages.append(candidate.content)
            
            if response.function_calls:
                for call in response.function_calls:
                    function_call_result = call_function(types.FunctionCall(name=call.name, args=call.args), verbose)
                    messages.append(
                        types.Content(
                            role="user", 
                            parts=[
                                types.Part(
                                    function_response=types.FunctionResponse(
                                        name=call.name,
                                        response=function_call_result.parts[0].function_response.response
                                            )
                                        )
                                    ]
                                )
                            )
            elif response.text:
                print(response.text)
                break

        except Exception as e:
            print(f"didnt work because: {e}")
            return f"didnt work because: {e}"

        iterations += 1

    #if verbose:
     #   print(f"User prompt: {Prompt}")
      #  if response.function_calls:
       #     for call in response.function_calls:
        #        function_call_result = call_function(types.FunctionCall(name=call.name, args=call.args), True)
         #       print(f"-> {function_call_result.parts[0].function_response.response}")
    #    else:
     #       print(response.text)
      #  print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
       # print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
    #else:
     #   print(f"User prompt: {Prompt}")
      #  if response.function_calls:
       #     for call in response.function_calls:
        #        function_call_result = call_function(types.FunctionCall(name=call.name, args=call.args), False)
        #else:
         #   print(response.text)

if __name__ == "__main__":
    main()
