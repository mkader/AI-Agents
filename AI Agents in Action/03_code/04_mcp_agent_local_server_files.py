import os, asyncio, sys

from agents import Agent, Runner
from agents import OpenAIChatCompletionsModel
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI

from pathlib import Path
from agents.mcp import MCPServerStdio

load_dotenv()

azure_client = AsyncAzureOpenAI(
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

async def main():
    # Define path to your sample files
    current_dir = os.path.dirname(os.path.abspath(__file__))

    async with MCPServerStdio(
        name="Filesystem Server, via npx",
        params={
            "command": "npx",
            "args": ["-y", 
                        "@modelcontextprotocol/server-filesystem@2026.8.31", 
                        current_dir],
        },
        client_session_timeout_seconds=60,
    ) as server:
        agent = Agent(
            name="Filesystem Agent",
            instructions="Use the filesystem tools to help the user with their tasks.",
            mcp_servers=[server],
            model=OpenAIChatCompletionsModel(
                model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
                openai_client=azure_client,
            ),
        )

        print("Running: Get the available filess")
        result = await Runner.run(agent, "List all file names in the current directory")
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
