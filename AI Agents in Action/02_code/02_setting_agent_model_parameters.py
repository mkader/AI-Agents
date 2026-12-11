import os

from agents import Agent, ModelSettings, Runner
from agents import OpenAIChatCompletionsModel
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI

# Load environment variables from .env file
load_dotenv()

azure_client = AsyncAzureOpenAI(
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

# Agent Instructions
instructions = """
You are a research planning assistant.

**TASK INSTRUCTIONS**
- You will be given a research topic.
- Your task is to provide a plan on how to research this topic.
- Output 5 concise tasks (5 words or less) to your plan.
"""

agent = Agent(
    name="Research Planner",
    instructions=instructions,
    model=OpenAIChatCompletionsModel(
        model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
        openai_client=azure_client,
    ),
    model_settings=ModelSettings(
        temperature=0.0,  # Set the temperature for repeatability
        max_tokens=150,  # Set the maximum number of tokens in the response
        top_p=1.0,  # Set the top-p sampling parameter
        frequency_penalty=0.5,  # Set the frequency penalty
        presence_penalty=0.5,  # Set the presence penalty
    )
)

input = "learn about AI agents"

result = Runner.run_sync(
    agent,
    input=input,
)

print(result.final_output)

#Open AI

agent = Agent(
    name="Research Planner", 
    instructions=instructions,
    model="gpt-4.1",  # Specify the model to use
    model_settings=ModelSettings(
        temperature=0.0,  # Set the temperature for repeatability
        max_tokens=150,  # Set the maximum number of tokens in the response
        top_p=1.0,  # Set the top-p sampling parameter
        frequency_penalty=0.5,  # Set the frequency penalty
        presence_penalty=0.5,  # Set the presence penalty
    )
)
