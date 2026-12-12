import os, asyncio, sys

from agents import Agent, Runner
from agents import OpenAIChatCompletionsModel
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI
from agents import function_tool

load_dotenv()

azure_client = AsyncAzureOpenAI(
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

# In-memory journal state (list of entries)
_journal = []

@function_tool
def record_event(entry: str) -> dict:
    """Add a new travel event to the journal."""
    _journal.append(entry)
    print(f"Event recorded: {entry}")
    return {"status": "recorded", "entry": entry}

@function_tool
def load_journal() -> dict:
    """Load the current travel journal entries."""
    print("Loading journal entries...")
    return {"status": "loaded", "journal": "\n".join(_journal)}

agent = Agent(
    name="Time Tracker Agent",
    instructions="""You are a time tracking journaling agent.
    Always use the 'load_journal' tool at the start to get past entries.
    For a new event, call 'record_event' to save it.
    If asked for a summary or to show the journal, output all recorded events.""",
    tools=[record_event, load_journal],
    model=OpenAIChatCompletionsModel(
        model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
        openai_client=azure_client,
    ),
)

# Simulate a series of historical travel events
travel_events = [
    "Traveled to Ancient Rome and watched a gladiator fight",
    "Visited the signing of the Declaration of Independence in 1776",
    "Witnessed the moon landing in 1969",
]

async def main():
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
Loading journal entries...
Event recorded: Traveled to Ancient Rome and watched a gladiator fight.
Loading journal entries...
Event recorded: Visited the signing of the Declaration of Independence in 1776.
Loading journal entries...
Event recorded: Witnessed the moon landing in 1969.
OPENAI_API_KEY is not set, skipping trace export
Loading journal entries...

Final Journal:
Here’s your travel history:

- Traveled to Ancient Rome and watched a gladiator fight.
- Visited the signing of the Declaration of Independence in 1776.
- Witnessed the moon landing in 1969.

Let me know if you want to add new events or need a summary!
OPENAI_API_KEY is not set, skipping trace export
'''
