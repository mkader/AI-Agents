import asyncio, os

from agents import Agent, Runner, OpenAIChatCompletionsModel, function_tool
from agents.mcp import MCPServerStdio

from dotenv import load_dotenv
from openai import AsyncAzureOpenAI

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

llm_model = azure_llm_model #gemini_llm_model

@function_tool
def travel_back(year: int, years: int) -> str:
    """
    Travel back in time by a given number of years from the start year.
    """
    print(f"Time travel back by {years} years")
    return f"Current year in time: {year - years}"

@function_tool
def travel_forward(year: int, years: int) -> str:
    """Travel forward in time by a given number of years from the start year."""
    print(f"Time travel forward by {years} years")
    return f"Current year in time: {year + years}"

async def main():
    thinking_srv = MCPServerStdio(
        name="sequential-thinking",
        params={
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-sequential-thinking@2026.8.31"],
        },
        client_session_timeout_seconds=60,
    )

    instructions = """
You are a time travel assistant. 
You have tools 'travel_back' and 'travel_forward' to perform time jumps. 
First, think step-by-step about the problem. 
You must use the tools to calculate dates. 
After using a tool, reflect on the result and continue reasoning. 
After gathering information, provide the final answer.
    """
    agent = Agent(
        model=llm_model,
        name="Time Travel Agent",
        instructions=instructions,
        tools=[travel_back, travel_forward],
        mcp_servers=[thinking_srv],
    )
    async with thinking_srv:
        time_travel_problem = """
In a sci-fi film, Alex is a time traveler who decides to go back in time
to witness a famous historical event that took place 125 years ago,
which lasted for 10 days. He arrives three days before the event starts.
However, after spending six days in the past, he jumps forward in time
by 50 years and stays there for 20 days. Then, he travels back to
witness the end of the event. Alex current year is 2050.
How many days does Alex spend in the past before he sees the end of the event?
"""
        print("Running...")
        result = await Runner.run(
            agent,
            time_travel_problem,
            max_turns=25,
        )
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())

'''
Running...
Time travel back by 125 years
Time travel forward by 50 years
Time travel back by 50 years
Alex spends 6 days in the past before he sees the end of the event. 

Here's the breakdown:
- He arrives 3 days before the event starts.
- He stays for 6 days total before jumping forward (so 3 days before the event + 3 days of the event).
- He then jumps 50 years into the future and spends 20 days there, which does not count toward his days in the past.
- He returns just in time to witness the end of the event.

Total days spent in the past before seeing the end of the event: 6 days.
'''
