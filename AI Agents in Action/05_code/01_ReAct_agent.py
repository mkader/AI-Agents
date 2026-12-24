import asyncio, os

from agents import Agent, Runner, OpenAIChatCompletionsModel, function_tool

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

# Define two tools for time calculations
@function_tool
def travel_back(year: int, years: int) -> int:
    """Travel back in time by a given number of years from the start year."""
    return year - years


@function_tool
def travel_forward(year: int, years: int) -> int:
    """Travel forward in time by a given number of years from the start year."""
    return year + years

# Define an agent that always explains its reasoning step by step
cot_agent = Agent(
    name="TimeTravelerCoT",
    instructions=(
        "You are a time travel problem solver. "
        "Work out the solution step by step, then give the final answer."
    ),
    model=llm_model
)


# Create an agent equipped with the tools
react_agent = Agent(
    name="TimeTravelerReAct",
    instructions=(
        "You are a time travel assistant. You have tools 'travel_back' and 'travel_forward' to perform time jumps. "
        "First, think step-by-step about the problem. If needed, use the tools to calculate dates. "
        "After using a tool, reflect on the result and continue reasoning. "
        "After gathering information, provide the final answer."
    ),
    tools=[travel_back, travel_forward],
    model=llm_model
)

# A time travel problem that requires using the tools
problem = (
    "I am in the year 2050. "
    "I travel 25 years back in time, then travel 10 years forward, "
    "and finally go 5 years back again. What year is it now?"
)

result = asyncio.run(Runner.run(react_agent, input=problem))
print(result.final_output)

'''
(venv) PS C:\mak\learn\ai_agents_in_action> python ai_agent.py
Let's break it down step by step:
1. Starting in 2050, you travel 25 years back: 2050 - 25 = 2025.
2. From 2025, you go 10 years forward: 2025 + 10 = 2035.
3. Finally, from 2035, you go 5 years back: 2035 - 5 = 2030.

So, after all your time jumps, it is now the year 2030.
'''
