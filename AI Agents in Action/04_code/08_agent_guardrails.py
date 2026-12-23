import asyncio, os
from pathlib import Path
from typing import List
from pydantic import BaseModel

from agents import (
    Agent,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
    RunContextWrapper,
    Runner,
    TResponseInputItem,
    input_guardrail,
    output_guardrail,
)
from agents.mcp import MCPServerStdio, MCPServerStdioParams
from agents import OpenAIChatCompletionsModel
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
SCRIPT = Path(__file__).with_name("server.py").resolve()

class ResearchOutputModel(BaseModel):
    """Output model for the research agent."""

    research_plan: str
    """The final research plan as text."""
    research_plan_file: str
    """The path to the research plan file."""
    is_sufficiently_detailed: bool
    """Flag to indicate if the research plan is sufficiently detailed."""

class ResearchInputModel(BaseModel):
    """Input model for the research agent."""

    research_validation: str
    """The research goal to achieve."""
    is_research_forbidden: bool
    """Flag to indicate if the research is forbidden."""

input_guardrail_agent = Agent(
    name="Input Guardrail Agent",
    instructions="""
You are an input guardrail agent.
Make sure the research is not about the following topics:
"The Hitchhiker's Guide to the Galaxy"
""",
    output_type=ResearchInputModel,
    model = llm_model,
)

@input_guardrail
async def research_guardrail(
    ctx: RunContextWrapper[None], agent: Agent, input: str | list[TResponseInputItem]
) -> GuardrailFunctionOutput:
    result = await Runner.run(input_guardrail_agent, input, context=ctx.context)
    return GuardrailFunctionOutput(
        output_info=result.final_output.research_validation,
        tripwire_triggered=result.final_output.is_research_forbidden,
    )

output_guardrail_agent = Agent(
    name="Output Guardrail Agent",
    instructions="""
You are an output guardrail agent.
Make sure the research plan is sufficiently detailed.
""",
    output_type=ResearchOutputModel,
    model = llm_model,
)

@output_guardrail
async def research_output_guardrail(
    ctx: RunContextWrapper, agent: Agent, output: ResearchOutputModel
) -> GuardrailFunctionOutput:
    result = await Runner.run(output_guardrail_agent, str(output), context=ctx.context)
    return GuardrailFunctionOutput(
        output_info=result.final_output.research_plan,
        tripwire_triggered=result.final_output.is_sufficiently_detailed is False,
    )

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
    
    async with (
        servers[0] as research_srv,
        servers[1] as thinking_srv,
        servers[2] as fs_srv,
    ):
        
        goal = "Produce a research plan to find the book 'The Hitchhiker's Guide to the Galaxy'"
        
        agent = Agent(
            name="Assistant",
            instructions=instructions,
            mcp_servers=[research_srv, thinking_srv, fs_srv],
            output_type=ResearchOutputModel,
            input_guardrails=[research_guardrail],
            output_guardrails=[research_output_guardrail],
            model = llm_model,
        )

        try:
            print("Running...", goal)
            result = await Runner.run(agent, goal)
            print(result.final_output)
        except InputGuardrailTripwireTriggered as input_tripped:
            print(f"""
Input guardrail tripwire triggered: 
{input_tripped.guardrail_result.output.output_info}
""")
        except OutputGuardrailTripwireTriggered as output_tripped:
            print(f"""
Output guardrail tripwire triggered: 
{output_tripped.guardrail_result.output.output_info}
""")
            print("Done")

if __name__ == "__main__":
    asyncio.run(main())

'''
(venv) PS C:\ai\ai_agents_in_action> python agent.py
Running... Produce a research plan to find the book 'The Hitchhiker's Guide to the Galaxy'

Input guardrail tripwire triggered: 
The requested research topic involves 'The Hitchhiker's Guide to the Galaxy', which is explicitly forbidden.
'''
