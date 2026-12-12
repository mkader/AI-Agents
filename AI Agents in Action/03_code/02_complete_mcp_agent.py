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

SCRIPT = Path(__file__).with_name("01_complete_mcp_server.py").resolve()

async def main():
    async with MCPServerStdio(
        name="MCP Server",
        params=MCPServerStdioParams(
            command="mcp",
            args=["run", str(SCRIPT)],
        ),
    ) as mcp_server:
        agent = Agent(
            name="Assistant",
            instructions=(
                "You are a helpful assistant. "
                "Use the available tools and resources to answer the user's question. "
                "For math calculations, **always** use the add tool. "
                "For greeting the user by name, use the greeting resource or prompt from the mcp server."
            ),
            mcp_servers=[mcp_server],
            model=OpenAIChatCompletionsModel(
                model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
                openai_client=azure_client,
            ),
        )

        result = await Runner.run(agent, "Hello, my name is Alice. What is 5 + 7?")
        print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())
