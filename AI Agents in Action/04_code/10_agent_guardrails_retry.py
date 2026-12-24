import asyncio, os
from pathlib import Path
from typing import List
from pydantic import BaseModel

from agents import (
    Agent,
    GuardrailFunctionOutput,
    OutputGuardrailTripwireTriggered,
    RunContextWrapper,
    Runner,
    output_guardrail,
    OpenAIChatCompletionsModel
)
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

class ResearchPlanModel(BaseModel):
    """Output model for the research plan."""

    research_plan: str
    """The final research plan as text."""
    feedback: str
    """Feedback on the research plan."""
    is_sufficiently_detailed: bool
    """Flag to indicate if the research plan is sufficiently detailed."""

research_plan_guardrail_agent = Agent(
    name="Research Plan Guardrail Agent",
    instructions="""
You are an output guardrail agent.
Confirm the research plan is sufficiently detailed, at least 1000 characters in length.
If it is not sufficiently detailed, flag it.
""",
    output_type=ResearchPlanModel,
    model = llm_model,
)

@output_guardrail
async def research_plan_guardrail(ctx: RunContextWrapper, agent: Agent, output: ResearchPlanModel) -> GuardrailFunctionOutput:
    result = await Runner.run(research_plan_guardrail_agent, output.research_plan, context=ctx.context)
    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered=result.final_output.is_sufficiently_detailed,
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

    research_agent = Agent(
        name="Research Agent",
        instructions="""
You are a research assistant.
Your role is to find research sources. 
Do not make up or invent any research sources.
Always hand off to the thinking agent.
""",    
        model = llm_model,
    )

    thinking_agent = Agent(
        name="Thinking Agent",
        instructions="""
You are a research planning assistant.
Your role is to plan the research.
You will receive a list of research sources from the research agent.
Use the sequentialThinking tool to create a research plan based on the sources.
Always hand off to the filesystem agent.
""",
        output_type=ResearchPlanModel,
        output_guardrails=[research_plan_guardrail],
        model = llm_model, 
    )

    filesystem_agent = Agent(
        name="Filesystem Agent",
        instructions="""
You are a filesystem assistant.
Your role is to write the output as a text file.
Never make up or invent any output.
""",
        model = llm_model,
    )
    
    async with (
        servers[0] as research_srv,
        servers[1] as thinking_srv,
        servers[2] as fs_srv,
    ):
        
        goal = "Produce a research plan to find the book 'The Hitchhiker's Guide to the Galaxy'"
        
        print("Running...", goal)
        research_agent.mcp_servers = [research_srv]
        result = await Runner.run(research_agent, goal)
        thinking_agent.mcp_servers = [thinking_srv]
        final_output = result.final_output
        max_retries = 3
        for attempt in range(max_retries):
            try:
                result = await Runner.run(thinking_agent, final_output)
                final_output = result.final_output.research_plan
                break
            except OutputGuardrailTripwireTriggered as output_tripped:
                review = output_tripped.guardrail_result.output.output_info
                final_output = (
                    f"Revise the plan using this feedback:\n{review.feedback}\n\n"
                    f"Current plan:\n{review.research_plan}"
                )
                #final_output = output_tripped.guardrail_result.output.output_info
            if attempt == max_retries - 1:
                final_output = "A research plan was not generated. Please try again with a different goal."
        filesystem_agent.mcp_servers = [fs_srv]
        result = await Runner.run(filesystem_agent, final_output)
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())

'''
it won't create file, it tripwire_triggered=result.final_output.is_sufficiently_detailed  set True direcctly.
'''
