import os, asyncio

from agents import Agent, Runner
from agents import OpenAIChatCompletionsModel
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI

from pathlib import Path
from agents.mcp import MCPServerStdio, MCPServerStdioParams

load_dotenv()

azure_client = AsyncAzureOpenAI(
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

SCRIPT = Path(__file__).with_name("01_mcp_server.py").resolve()

async def main():
    async with MCPServerStdio(
        name="Research Tools",
        params=MCPServerStdioParams(
            command="mcp",
            args=["run", str(SCRIPT)],
        ),
    ) as research_server:
        agent = Agent(
            name="Assistant",
           instructions="Use the research tools to perform research.",
            mcp_servers=[research_server],
            model=OpenAIChatCompletionsModel(
                model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
                openai_client=azure_client,
            ),
        )

        print("Running: Get the available research sources")
        result = await Runner.run(agent, "Get the available research sources")
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())

'''
python 02_mcp_agent_stdio_server.py
Running: Get the available research sources
The available research sources are:

- Wikipedia
- Google
- YouTube

Let me know which source you would like to use or what specific topic you want to research!
'''
