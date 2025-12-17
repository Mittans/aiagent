import os
from re import VERBOSE
import sys
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import SYSTEM_PROMPT
from functions.get_files_info import schema_get_files_info
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file
from functions.get_file_content import schema_get_file_content
from functions.call_function import call_function


def main():
    parser = argparse.ArgumentParser(description="AI Code Assistant")
    parser.add_argument("user_prompt", type=str, help="Prompt to send to Gemini")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY env var was missing. Fix it idiot.")
    else:
        # print(f"Your API key was: {api_key}")
        pass
    client = genai.Client(api_key=api_key)

    messages = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)]),
    ]
    for i in range(0, 20):
        i += 1
        # try:
        result = generate_content(client, messages, args)
        if not result.function_calls and result.text:
            # Finished
            break
        # except Exception as e:
        #    print(f"GIGA ERROR: {e}")


def generate_content(client, messages, args):
    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_write_file,
            schema_run_python_file,
            schema_get_file_content,
        ],
    )
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=SYSTEM_PROMPT
        ),
    )

    if not response.usage_metadata:
        raise RuntimeError("Didn't get a response from the Gemini server")
        sys.exit(1)

    # print(response.text)

    for candidate in response.candidates:
        messages.append(candidate.content)

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(
            f"Prompt tokens: {response.usage_metadata.prompt_token_count}\nResponse tokens: {response.usage_metadata.candidates_token_count}"
        )

    if response.function_calls and len(response.function_calls) > 0:
        function_responses = []
        for function_call_part in response.function_calls:
            # print(
            #     f"Calling function: {function_call_part.name}({function_call_part.args})"
            # )
            func_response = call_function(
                function_call_part=function_call_part, verbose=args.verbose
            )
            function_responses.append(func_response.parts[0])
            if not func_response.parts[0].function_response.response:
                raise Exception("Function resultn didn't have a response part")
            else:
                message = types.Content(
                    role="user",
                    parts=function_responses,
                )
                messages.append(message)
                if args.verbose:
                    print(f"-> {func_response.parts[0].function_response.response}")

    else:
        print(f"{response.text}")

    return response


if __name__ == "__main__":
    main()
