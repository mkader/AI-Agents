
import os

from agents import Agent, ModelSettings, Runner
from agents import OpenAIChatCompletionsModel
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI
from pydantic import BaseModel, ConfigDict
from typing import List
from typing_extensions import TypedDict

load_dotenv()

azure_client = AsyncAzureOpenAI(
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

#Open AI
agent = Agent(
    name="Research Planner", 
    instructions=instructions,
    output_type=ResearchPlanModel,
)

# Basic 
class ResearchPlanModel(BaseModel):
    tasks: List[str]
    """A list of tasks to perform for research."""

# typed dict
class Task(TypedDict):
    id: int
    description: str

class ResearchPlanModelDict(BaseModel):
    tasks: list[Task]
    """Numbered tasks for research."""
    model_config = ConfigDict(extra='forbid')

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
    #output_type=ResearchPlanModel,
    output_type=ResearchPlanModelDict,
)

input = "learn about AI agents"

result = Runner.run_sync(
    agent,
    input=input,
)

print(result.final_output)

'''
OUTPUT

# Basic 
tasks=['Identify key AI agent types', 'Review foundational academic papers', 'Study popular AI agent frameworks', 'Explore real-world agent applications', 'Summarize recent advancements']

# typed dict
tasks=[{'id': 1, 'description': 'Review foundational AI agent literature'}, {'id': 2, 'description': 'Examine types of AI agents'}, {'id': 3, 'description': 'Analyze agent architectures and models'}, {'id': 4, 'description': 'Explore real-world AI agent applications'}, {'id': 5, 'description': 'Identify future trends and challenges'}]
OPENAI_API_KEY is not set, skipping trace export
'''


