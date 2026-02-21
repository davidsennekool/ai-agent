import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_function import call_function, available_functions

def generate_genai_content(client, messages):
    return client.models.generate_content(
        model='gemini-2.5-flash',
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0,
            tools=[available_functions]
        )
    )

def main():
    load_dotenv()
    api_key = os.environ.get('GEMINI_API_KEY')

    if api_key == None:
        raise RuntimeError('Gemini API key wasn\'t found in the .env, please check if it is set.')
    
    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description='Chatbot')
    parser.add_argument('user_prompt', type=str, help='User prompt')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose output')
    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    
    for _ in range(20):
        response = generate_genai_content(client, messages)
    
        for candidate in response.candidates:
            if candidate.content:
                messages.append(candidate.content)

        if response.usage_metadata == None:
            raise RuntimeError('There seems to have been an error trying to generate a response from Gemini... Please try again later.')

        prompt_tokens = response.usage_metadata.prompt_token_count
        response_tokens = response.usage_metadata.candidates_token_count

        if args.verbose == True:
            print(
                f"""
    User prompt: {args.user_prompt}
    Prompt tokens: {prompt_tokens}
    Response tokens: {response_tokens}
            """
        )

        if response.function_calls == None:
            if not response.text:
                sys.exit("The agent couldn't generate a valid answer. Please try again with a slightly different prompt.")
            else:
                print(response.text)
                break
        else:
            function_responses = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call)

                if not function_call_result.parts:
                    raise Exception('Error: No parts')
                
                if function_call_result.parts[0].function_response == None:
                    raise Exception('Error: No function response')

                if function_call_result.parts[0].function_response.response == None:
                    raise Exception('Error: No response in function response')
                
                function_responses.append(function_call_result.parts[0])

                if args.verbose == True:
                    print(f'-> {function_call_result.parts[0].function_response.response}')


            messages.append(types.Content(role="user", parts=function_responses))

if __name__ == "__main__":
    main()
