import asyncio, os
from pathlib import Path

from agents import Agent, Runner, set_tracing_disabled
'''
MCPServerStdio starts tools as subprocesses. 
A subprocess is a separate program that your Python program starts and communicates with.
MCPServerStdio starts programs such as mcp and npx as subprocesses. 
They run separately from the Python(agent.py) script, and the script communicates with them through standard input and output.
'''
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

llm_model = OpenAIChatCompletionsModel(
    model=os.environ["AZURE_OPENAI_MODEL_LLM"],
    openai_client=azure_client,
)

# Tracing exports to OpenAI's platform and needs OPENAI_API_KEY; not available with Azure
set_tracing_disabled(True)

SANDBOX = os.path.dirname(os.path.abspath(__file__))
SCRIPT = Path(__file__).with_name("mcp_server.py").resolve()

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

    instructions = """
You are a research assistant who can use tools to perform and plan research.
Given a research goal, use the research tools to find research sources.
Then, use the sequential thinking tool to plan the research.
Finally, use the filesystem tool to write the research plan as a text file.
    """
    '''
    The async with block enters each server’s context, making them available during the run and allowing their contexts to clean up afterward. 
    The async with block has started the research, sequential-thinking, and filesystem servers and connected them to the agent.

    When a server starts, it tells the agent which tools it offers and what information each tool needs. 
    The model can then request a particular tool with the required inputs; the runner sends that request to the right server and returns its result. 
    The server itself is not a single tool—it can offer several.
    '''
    # …then open them all at once
    async with (
        servers[0] as research_srv,
        servers[1] as thinking_srv,
        servers[2] as fs_srv,
    ):
        agent = Agent(
            name="Assistant",
            instructions=instructions,
            mcp_servers=[research_srv, thinking_srv, fs_srv],
            model=llm_model,
        )
        goal = """
Produce a research plan to find the book 'The Hitchhiker's Guide to the Galaxy'
"""
        print("Running...", goal)
        
        '''
        The runner sends the task to the model. 
            It sends the goal along with the agent’s instructions and the tools available from those servers.
            The model decides what to do. It may answer directly or request a tool. 
            It chooses tools based on their descriptions; it does not automatically call every server in a fixed order.
        The runner routes a requested tool call. 
            If the model asks for a research tool, the runner sends that request to the research server. 
            If it asks for sequential thinking or file writing, the runner sends it to the corresponding server. 
            The MCP server performs the requested operation and returns a result.
        The result goes back to the model. 
            The model can use that result to decide what to do next, including requesting another tool call. 
            This repeats as needed.
        The runner returns the final answer. 
            When the model finishes without requesting another tool, Runner.run returns a result, and print(result.final_output) displays its final text.
        So, the runner coordinates the conversation and tool routing; each MCP server only handles the tool requests directed to it. 
            The sequence depends on the model’s decisions and the task instructions in agent.py.

        Runner.run(agent, goal) is called once. But during that call, the runner may repeat an internal cycle:
            Send the task and context to the model.
            If the model requests a tool, run it and return its result.
            Send the updated context back to the model.
            Repeat until the model gives a final answer.
        While the model-and-tool cycle may happen multiple times.

        Question: 
            Does runner controls internally - 
                1) 1st calling model with goal, instructions and tool list. 2) 2nd excute tool and get tool result, calling again model with goal, instructions, tool list and tool output. 
                OR 1) execute tool 1st and get result, then calling model with goal, instructions, tool list and tool output?
        Answer
            The first sequence is right:
                Before Runner.run, the async with block starts and connects to the MCP servers. They make their tool lists available, but this doesn’t mean a research or filesystem tool has run.
                Runner.run sends the model the goal, the agent instructions, and descriptions of the available tools.
                The model decides whether to respond directly or request a tool.
                If it requests one, the runner executes it and gets the result.
                The runner sends the model the conversation so far—including the original task and the tool result—so the model can decide what to do next.
            That cycle repeats until the model gives a final answer. So the runner doesn’t execute a task tool first; the model chooses a tool, and then the runner executes it.
        '''

        result = await Runner.run(agent, goal)
        print(result.final_output)
        
if __name__ == "__main__":
    asyncio.run(main())
