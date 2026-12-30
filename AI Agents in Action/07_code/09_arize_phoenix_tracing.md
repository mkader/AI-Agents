```
# docker run -it --rm -p 6006:6006 -p 4317:4317 arizephoenix/phoenix:latest

import os
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI
from agents import Agent, Runner, trace, set_trace_processors, OpenAIChatCompletionsModel
from phoenix.otel import register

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

agent = Agent(name="Assistant", instructions="You are a helpful assistant", model=llm_model)

async def main():
    with trace("Haiku Generator"):
        result = await Runner.run(
            agent, "Write a haiku about recursion in programming."
        )
        print(result.final_output)

if __name__ == "__main__":
    import asyncio

    asyncio.run(main())

'''
OpenTelemetry Tracing Details
|  Phoenix Project: agents
|  Span Processor: SimpleSpanProcessor
|  Collector Endpoint: localhost:4317
|  Transport: gRPC
|  Transport Headers: {'authorization': '****'}
|  
|  Using a default SpanProcessor. `add_span_processor` will overwrite this default.
|  
|  WARNING: It is strongly advised to use a BatchSpanProcessor in production environments.
|  
|  `register` has set this TracerProvider as the global OpenTelemetry default.
|  To disable this behavior, call `register` with `set_global_tracer_provider=False`.

A call within calls—  
endless mirrors reflecting  
until base case dawns.
```

 <img width="950" height="500" alt="image" src="https://github.com/user-attachments/assets/b00fdeb4-bb6a-4ccf-afa9-c68a6f7d47ce" />
 <img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/8391206c-8943-462f-9114-a1443dc0e6a5" />
 
```mermaid
sequenceDiagram
    autonumber
    participant Script as Python Script
    participant SDK as Agents SDK<br/>(Runner & OpenAIChatCompletionsModel)
    participant OTel as Phoenix OTel / Auto-Instrumentation<br/>(TracerProvider)
    participant Azure as Azure OpenAI<br/>(Chat Completions / gpt-4.1)
    participant Phoenix as Arize Phoenix Docker<br/>(localhost:6006)

    Note over Phoenix: Pre-requisite: docker run -p 6006:6006 -p 4317:4317 arizephoenix/phoenix:latest

    Note over Script,Phoenix: 1. Initialization & Instrumentation Setup
        Script->>SDK: Wrap client in OpenAIChatCompletionsModel(model="gpt-4.1")
    Script->>SDK: set_trace_processors([])<br/>(disable default OpenAI cloud tracing)
    Script->>OTel: register(project_name="agents", auto_instrument=True)<br/>using PHOENIX_COLLECTOR_ENDPOINT="http://localhost:6006"
    OTel-->>SDK: Hook Agents SDK / OpenAI client calls via OpenInference
    Script->>SDK: Create Agent(name="Assistant", model=llm_model)

    Note over Azure: 2. Agent Execution Phase
    Script->>SDK: Enter with trace("Haiku Generator")
    Script->>SDK: await Runner.run(agent, "Write a haiku about recursion...")
    activate SDK
    OTel->>OTel: Start parent agent / trace span

    SDK->>Azure: POST /openai/deployments/{deployment}/chat/completions<br/>?api-version=2025-03-01-preview<br/>(system: instructions, user: haiku prompt)
    activate Azure
    OTel->>OTel: Start LLM / ChatCompletion child span
    Azure-->>SDK: 200 OK (ChatCompletion JSON + haiku + token usage)
    deactivate Azure
    OTel->>OTel: End LLM span (record tokens, latency, prompt/response)

    SDK-->>Script: Return RunResult (final_output)
    OTel->>OTel: End parent span & exit trace("Haiku Generator")
    deactivate SDK

      Note over OTel,Phoenix: 3. Trace Export & Visualization
    OTel->>Phoenix: Export OTLP spans via HTTP<br/>(http://localhost:6006/v1/traces, project="agents")
    Phoenix-->>Script: Traces & LLM spans viewable in Phoenix UI (http://localhost:6006)
```

