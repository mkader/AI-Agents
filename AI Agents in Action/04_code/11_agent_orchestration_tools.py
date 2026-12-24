import asyncio, os
from pathlib import Path
from typing import List
from pydantic import BaseModel

from agents import Agent, Runner, function_tool, OpenAIChatCompletionsModel
from agents.mcp import MCPServerStdio, MCPServerStdioParams

from dotenv import load_dotenv
from openai import AsyncAzureOpenAI, AsyncOpenAI

load_dotenv()

azure_client = AsyncAzureOpenAI(
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

azure_llm_model = OpenAIChatCompletionsModel(
    model="gpt-4.1",
    openai_client=azure_client,
)

gemini_client = AsyncOpenAI(
    api_key=os.environ["GEMINI_API_KEY"],
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

gemini_llm_model = OpenAIChatCompletionsModel(
    model="gemini-3.8-flash",  # Or another Gemini model like "gemini-2.5-pro"
    openai_client=gemini_client,
)

llm_model = azure_llm_model #gemini_llm_model

SANDBOX = os.path.dirname(os.path.abspath(__file__))
SCRIPT = Path(__file__).with_name("mcp_server.py").resolve()

research_srv = MCPServerStdio(
    name="Research Tools",
    params=MCPServerStdioParams(
        command="mcp",
        args=["run", str(SCRIPT)],
    ),
)

thinking_srv = MCPServerStdio(
    name="sequential-thinking",
    params={
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-sequential-thinking@2026.8.31"],
    },
    client_session_timeout_seconds=60,
)

fs_srv = MCPServerStdio(
    name="filesystem",
    params={
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem@2026.8.31", SANDBOX],
    },
    client_session_timeout_seconds=60,
)

class ResearchSourcesModel(BaseModel):
    research_sources: List[str]
    """A list of research sources to use for research."""

'''
1. Agents-as-Tools Pattern: 
    orchestration_agent keeps full control of the conversation and delegates specialized sub-tasks to research_agent and filesystem_agent via @function_tool wrappers
2. Per-Call vs. Session-Wide MCP Lifecycles:
    thinking_srv is managed by async with thinking_srv: in main(), staying alive across the entire orchestration run.
    research_srv and fs_srv are entered/exited inside each @function_tool call, spawning and tearing down their stdio MCP subprocesses on every invocation of research_agent and filesystem_agent.
'''

'''
6.Create the research helper
    @function_tool exposes research_agent as a callable tool that another agent can use.
    It creates a “Research Agent”
    async with research_srv manages the server’s lifecycle while the agent runs.
    Runner.run(...) sends the supplied instructions to that agent. 
    The helper returns result.final_output, expected to follow ResearchSourcesModel.
'''
@function_tool
async def research_agent(instructions: str) -> ResearchSourcesModel:
    """
    Use the research agent to find research sources.
    """
    agent = Agent(
        name="Research Agent",
        instructions="""
You are a research assistant.
Your role is to find research sources.
Never make up or invent any research sources.
""",
        output_type=ResearchSourcesModel,
        mcp_servers=[research_srv],
        model=llm_model,
    )
    async with research_srv:
        result = await Runner.run(agent, instructions)
        return result.final_output

'''
7. Create the filesystem helper
    @function_tool similarly exposes filesystem_agent as a tool for the orchestrator.
    It creates a “Filesystem Agent,” gives it read/write responsibilities, and connects it to fs_srv.
    While the server is active, Runner.run(...) gives the agent the requested filesystem task.
    The helper returns the agent’s final output as a string.
'''
@function_tool
async def filesystem_agent(instructions: str) -> str:
    """
    Use the filesystem agent to read or write files.
    """
    agent = Agent(
        name="Filesystem Agent",
        instructions="""
You are a filesystem assistant.
Your role is to read and write files.
Never make up or invent any output.
""",
        mcp_servers=[fs_srv],
        model = llm_model
    )
    async with fs_srv:
        result = await Runner.run(agent, instructions)
        return result.final_output

'''
8. Create the orchestration agent
    The “Orchestration Agent” is told to plan research, look for existing work, use research sources, use sequential thinking, and write the output to a text file.
    Its Python-defined tools are research_agent and filesystem_agent.
    Its tools list gives it access to the two sub-agent tools (research_agent and filesystem_agent).
    In main(), the sequential-thinking MCP server is assigned separately to orchestration_agent.mcp_servers, making its MCP tools available to the orchestrator while it runs.
'''
orchestration_agent = Agent(
    name="Orchestration Agent",
    instructions="""
You are a research planning and orchestration assistant.
Your role is to plan the research, find existing research already done and update it.
Use the research agent to find research sources.
Use the sequentialThinking tool to create a research plan based on the sources.
Use the filesystem agent to help find existing research and update it.
Use the filesystem agent to write the output as a text file.
""",
    tools=[research_agent, filesystem_agent],
    model=llm_model
)

'''
async with thinking_srv:: Starts the sequential-thinking MCP server once and keeps it alive for the entire run.
Attach MCP server: Assigns [thinking_srv] to orchestration_agent.mcp_servers so the orchestrator can call sequentialThinking directly without spawning a sub-agent.
'''
async def main():
    async with thinking_srv:
        goal = "Produce a research plan to find the book 'The Hitchhiker's Guide to the Galaxy'"
        orchestration_agent.mcp_servers = [thinking_srv]
        print("Running...", goal)
        result = await Runner.run(
            orchestration_agent,
            goal,
            max_turns=25,
        )
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
