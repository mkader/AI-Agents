import os

from agents import Agent, ModelSettings, Runner, trace, function_tool
from agents import OpenAIChatCompletionsModel
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI
from pydantic import BaseModel, ConfigDict
from typing import List
from typing_extensions import TypedDict

# Load environment variables from .env file
load_dotenv()

azure_client = AsyncAzureOpenAI(
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

class Task(TypedDict):
    step: int
    """Task Step."""
    research_source: str
    """The source to search."""
    description: str
    """Task description."""

class ResearchPlanModel(BaseModel):
    tasks: list[Task]
    """Numbered tasks for research."""
    model_config = ConfigDict(extra='forbid')

# Agent Instructions
instructions = """
You are a research planning assistant.

**TASK INSTRUCTIONS**
- You will be given a research topic.
- Begin by using the tool get_research_sources() to get a list of available research sources. 
- Constrain your research plan only to use the available research sources.
- Your task is to provide a plan for researching this topic.
- Output 5 concise tasks and specify which of the available research sources will be used for each task.
"""
@function_tool
def get_research_sources() -> list[str]:
    """Provides a list of research sources."""
    search_sources = [
        "Wikipedia",
        "Google",
        "YouTube",
    ]
    return search_sources    

agent = Agent(
    name="Research Planner",
    instructions=instructions,
    model=OpenAIChatCompletionsModel(
        model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
        openai_client=azure_client,
    ),
    output_type=ResearchPlanModel,
    tools=[get_research_sources],  # Register the tool with the agent
)

input = "learn about AI agents"

with trace("Deep Research Workflow"):
    result = Runner.run_sync(
        agent,
        input=input,
    )

print(result.final_output)

'''
tasks=[{'step': 1, 'research_source': 'Wikipedia', 'description': 'Read the Wikipedia page on AI agents to get a foundational overview and key concepts.'}, {'step': 2, 'research_source': 'Google', 'description': 'Search for recent articles or academic papers on AI agents to understand current trends and research directions.'}, {'step': 3, 'research_source': 'YouTube', 'description': 'Watch introductory videos on YouTube about AI agents for visual explanations and practical examples.'}, {'step': 4, 'research_source': 'Wikipedia', 'description': 'Look up related concepts such as intelligent agents and multi-agent systems for broader context and foundational theories.'}, {'step': 5, 'research_source': 'Google', 'description': 'Identify case studies or real-world applications of AI agents via Google to see how they are used in practice.'}]
'''

class ResearchSource(TypedDict):
    name: str
    """Name of the search source."""

class Task(TypedDict):
    step: int
    """Task Step."""
    research_source: ResearchSource
    """The source to search."""
    description: str
    """Task description."""

@function_tool
def get_research_sources() -> list[ResearchSource]:
    """Provides a list of research sources."""
    search_sources = [
        ResearchSource(name="Wikipedia"),
        ResearchSource(name="Google"),
        ResearchSource(name="YouTube"),       
    ]
    return search_sources  

'''
tasks=[{'step': 1, 'research_source': {'name': 'Wikipedia'}, 'description': 'Read the Wikipedia article on AI agents to understand definitions, basic concepts, and historical context.'}, {'step': 2, 'research_source': {'name': 'Google'}, 'description': 'Search recent articles and resources on Google to learn about the latest developments and applications of AI agents.'}, {'step': 3, 'research_source': {'name': 'YouTube'}, 'description': 'Watch YouTube videos explaining how AI agents work, focusing on visual demonstrations and real-world examples.'}, {'step': 4, 'research_source': {'name': 'Wikipedia'}, 'description': "Explore related topics on Wikipedia, such as 'multi-agent systems' and 'intelligent agents,' for a broader understanding."}, {'step': 5, 'research_source': {'name': 'Google'}, 'description': 'Look for academic papers or technical blogs through Google search to delve into the technical architecture and challenges of AI agents.'}]
'''

# 08_agent_with_tools_tracing.py
with trace("Deep Research Workflow (Tools)"):
    result = Runner.run_sync(
        agent, 
        input=input,
        )
