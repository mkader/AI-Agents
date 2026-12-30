import os, asyncio
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI
from agents import Agent, Runner, trace, set_trace_processors, OpenAIChatCompletionsModel
from phoenix.otel import register
from openinference.instrumentation import (
    using_metadata,
    using_session,
)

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

llm_model = azure_llm_model

os.environ["PHOENIX_COLLECTOR_ENDPOINT"] = "http://localhost:6006"

set_trace_processors([])  # Disable default trace processors
# configure the Phoenix tracer
tracer_provider = register(
    project_name="agents",  # Default is 'default'
    auto_instrument=True,  # Auto-instrument your app based on installed dependencies
)

agent = Agent(name="Assistant", instructions="Always answer in a Haiku", model=llm_model)

async def main():
    agent_input = dict(question="why is the sky blue?")
    metadata = dict(run_id="abc123", env="dev", customer_tier="pro", model=llm_model.model)
    with (
        using_session("sess-42"),
        using_metadata(metadata),
    ):
        with trace("Haiku Generator"):
            result = await Runner.run(agent, str(agent_input))
            print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())









