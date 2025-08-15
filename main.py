
import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from call_function import call_function, available_functions
from prompts import system_prompt

def get_env_var(key, default=None):
    return os.environ.get(key, default)

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("prompt", type=str, help="prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    return parser.parse_args()

def validate_prompt(prompt):
    if not prompt.strip():
        print("Error: Prompt cannot be empty.", file=sys.stderr)
        sys.exit(1)
    return prompt

def build_messages(user_prompt):
    return [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

def generate_response(client, model_name, messages):
    return client.models.generate_content(
        model=model_name,
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        )
    )

def handle_function_calls(function_calls, verbose):
    def process_call(call):
        result = call_function(call, verbose=verbose)
        response = result.parts[0].function_response.response
        if not response:
            raise Exception("Function call failed")
        return response
    return [process_call(call) for call in function_calls]

def print_verbose_info(user_prompt, response):
    print(f"User prompt: {user_prompt}")
    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

def main():
    load_dotenv()
    api_key = get_env_var("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    args = parse_args()
    user_prompt = validate_prompt(args.prompt)
    model_name = "gemini-2.0-flash-001"
    messages = build_messages(user_prompt)
    response = generate_response(client, model_name, messages)
    results = handle_function_calls(response.function_calls, args.verbose)
    for r in results:
        print(f"-> {r}")
    if args.verbose:
        print_verbose_info(user_prompt, response)

if __name__ == "__main__":
    main()
