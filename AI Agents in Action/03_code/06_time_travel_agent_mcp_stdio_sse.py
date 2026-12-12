import os, asyncio, sys
from pathlib import Path
from agents import Agent, Runner, set_tracing_disabled
from agents import OpenAIChatCompletionsModel
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI
from agents.mcp import MCPServerSse, MCPServerStdio, MCPServerStdioParams

load_dotenv()

# Tracing exports to OpenAI's platform and needs OPENAI_API_KEY; not available with Azure
set_tracing_disabled(True)

azure_client = AsyncAzureOpenAI(
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

SCRIPT = Path(__file__).with_name("06_time_travel_mcp_server.py").resolve()

# Simulate a series of historical travel events
travel_events = [
    "Traveled to Ancient Rome and watched a gladiator fight",
    "Visited the signing of the Declaration of Independence in 1776",
    "Witnessed the moon landing in 1969",
]

async def main():
    async with MCPServerStdio(
        name="Time Tracker Server",
        params=MCPServerStdioParams(
            command="mcp",
            args=["run", str(SCRIPT)],
        ),
      
    #async with MCPServerSse(
    #    name="Time Tracker Server",
    #    params={
    #        "url": "http://localhost:8000/sse",
    #    },
    ) as time_tracker_server:
        agent = Agent(
            name="Assistant",
            instructions="""
You are a time-travel journaling agent.
Always use the 'load_journal' tool at the start to get past entries.
For a new event, call 'record_event' to save it.
If asked for a summary or to show the journal, output all recorded events.
            """,
            mcp_servers=[time_tracker_server],
            model=OpenAIChatCompletionsModel(
                model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
                openai_client=azure_client,
            ),
        )

        print("Recording travels:")
        for event in travel_events:
            await Runner.run(agent, event)
        # Ask the agent to summarize the adventures
        result = await Runner.run(agent, "Show my travel history")
        print("\nFinal Journal:")
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())


'''
(venv) PS C:\mak\learn\ai_agents_in_action> python agent.py
Recording travels:
OPENAI_API_KEY is not set, skipping trace export

Final Journal:
Here is your travel history:

1. Ancient Rome: You witnessed a gladiator fight in the Colosseum, experiencing the intense atmosphere and seeing the bravery and skill of the gladiators.

2. July 4th, 1776: You observed the historic signing of the Declaration of Independence in Philadelphia, witnessing figures like Thomas Jefferson, John Adams, and Benjamin Franklin as they shaped the future of the United States.

3. July 20th, 1969: You were present for the moon landing, watching Neil Armstrong and Buzz Aldrin step onto the lunar surface and hearing the iconic words, “That’s one small step for man, one giant leap for mankind.”

Let me know if you'd like to add a new event or revisit any of these!
OPENAI_API_KEY is not set, skipping trace export
'''
