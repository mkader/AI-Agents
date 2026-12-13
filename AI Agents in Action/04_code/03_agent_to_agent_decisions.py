'''
#server.py
import random

from mcp.server.mcpserver import MCPServer, Context

mcp = MCPServer("Research Tools")

@mcp.tool()
def get_research_sources() -> list[str]:
    """Provides 0 to 3 random research sources."""
    search_sources = [
        "Wikipedia",
        "Google",
        "YouTube",
    ]
    num_sources = random.randint(0, 3)
    if num_sources == 0:
        return []
    return random.sample(search_sources, num_sources)
'''

import asyncio, os
from pathlib import Path
from typing import List
from pydantic import BaseModel

from agents import Agent, Runner
from agents.mcp import MCPServerStdio, MCPServerStdioParams
from agents import OpenAIChatCompletionsModel
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI

load_dotenv()

azure_client = AsyncAzureOpenAI(
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

SANDBOX = os.path.dirname(os.path.abspath(__file__))
SCRIPT = Path(__file__).with_name("server.py").resolve()

async def main():
    class ResearchSourcesModel(BaseModel):
        research_sources: List[str]
        """A list of research sources to use for research."""

    # Instantiate the servers first…
    servers = [
        MCPServerStdio(
            name="Research Tools",
            params=MCPServerStdioParams(
                command="mcp",
                args=["run", str(SCRIPT)],
            ),
        ),
        MCPServerStdio(
            name="sequential-thinking",
            params={
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-sequential-thinking@2026.8.31"],
            },
            client_session_timeout_seconds=60,
        ),
        MCPServerStdio(
            name="filesystem",
            params={
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem@2026.8.31", SANDBOX],
            },
            client_session_timeout_seconds=60,
        ),
    ]

# Instantiate the agents first…
    research_agent = Agent(
        name="Research Agent",
        instructions="You are a research assistant. Your role is to find research sources. Do not make up or invent any research sources.",
        output_type=ResearchSourcesModel,
        model=OpenAIChatCompletionsModel(
            model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
            openai_client=azure_client,
        ),
    )

    thinking_agent = Agent(
        name="Thinking Agent",
        instructions="You are a research planning assistant. Your role is to plan the research.",
        model=OpenAIChatCompletionsModel(
            model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
            openai_client=azure_client,
        ),    
    )

    filesystem_agent = Agent(
        name="Filesystem Agent",
        instructions="You are a filesystem assistant. Your role is to write the output as a text file.. Never make up or invent any output.",
        model=OpenAIChatCompletionsModel(
            model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
            openai_client=azure_client,
        ),    
    )

    async with (
        servers[0] as research_srv,
        servers[1] as thinking_srv,
        servers[2] as fs_srv,
    ):
        
        goal = "Produce a research plan to find the book 'The Hitchhiker's Guide to the Galaxy'"
        print("Running...", goal)
        research_agent.mcp_servers = [research_srv]
        result = await Runner.run(research_agent, goal)
        # Extract the research sources from the result
        research_sources = result.final_output.research_sources
        if research_sources and len(research_sources) > 0:
            # if there are any research sources, use them to plan the research
            thinking_agent.mcp_servers = [thinking_srv]
            agent_input = dict(
                research_sources=research_sources,
                goal=goal,
            )
            result = await Runner.run(thinking_agent, str(agent_input))
            research_plan = result.final_output
        else:
            research_plan = "No research sources found and no plan was created."
        filesystem_agent.mcp_servers = [fs_srv]
        agent_input = dict(
            output=research_plan,
            goal=goal,
        )
        result = await Runner.run(filesystem_agent, str(agent_input))
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
