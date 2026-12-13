import asyncio, os
from pathlib import Path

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
SCRIPT = Path(__file__).with_name("01_research_tools_mcp_server.py").resolve()

async def main():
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
        instructions="You are a research assistant. Your role is to find research sources.",
        model=OpenAIChatCompletionsModel(
            model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
            openai_client=azure_client,
        ),
    )

    thinking_agent = Agent(
        name="Thinking Agent",
        instructions="You are a research assistant. Your role is to plan the research.",
        model=OpenAIChatCompletionsModel(
            model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
            openai_client=azure_client,
        ),    
    )

    filesystem_agent = Agent(
        name="Filesystem Agent",
        instructions="You are a research assistant. Your role is to write the research plan as a text file.",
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
        thinking_agent.mcp_servers = [thinking_srv]
        result = await Runner.run(thinking_agent, result.final_output)
        filesystem_agent.mcp_servers = [fs_srv]
        result = await Runner.run(filesystem_agent, result.final_output)
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
