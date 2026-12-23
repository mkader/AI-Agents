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
        try:
            result = await Runner.run(thinking_agent, result.final_output)
            print("result2:", result.final_output);
            final_output = result.final_output.research_plan
        except OutputGuardrailTripwireTriggered:
            final_output = "A research plan was not generated. Please try again with a different goal."
        filesystem_agent.mcp_servers = [fs_srv]
        result = await Runner.run(filesystem_agent, final_output)
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())

'''
azure error
    Running... Produce a research plan to find the book 'The Hitchhiker's Guide to the Galaxy'
    A research plan was not generated. Please try again with a different goal.

gemini error
    raise self._make_status_error_from_response(err.response) from None
    openai.RateLimitError: Error code: 429

Error Explnation
* is_sufficiently_detailed is generated by the guardrail model, not hard-coded to True.
  * But the fallback you saw means it returned True in that run, because the code passes that value directly to tripwire_triggered.
  * A long plan can be judged sufficient whether the prompt (instructions) says 10 or 1,000 characters.
  * The guardrail agent’s instruction says the plan should be at least 1,000 characters.
    * But it asks the AI model to check that; your Python code doesn’t count the characters, so the result isn’t guaranteed.
* is_sufficiently_detailed is True when the plan passes the check.
    * But that value is assigned directly to tripwire_triggered, where True means “the guardrail failed.”
    * So a sufficiently detailed plan triggers OutputGuardrailTripwireTriggered, and your except block replaces it with the fallback message at line 155.
    * A plan marked insufficient would incorrectly pass instead.
    * Invert the condition: ``` tripwire_triggered=not result.final_output.is_sufficiently_detailed, ```
      * The fallback is then passed to the filesystem agent, which likely explains why that’s the text you see printed. 
'''
