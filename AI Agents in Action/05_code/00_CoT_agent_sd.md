```mermaid
sequenceDiagram
    autonumber
    participant Main as __main__
    participant Runner as Runner
    participant Agent as TimeTravelerCoT Agent
    participant LLM as Azure OpenAI (gpt-4.1)

    Note over Main,LLM: Init: create AzureOpenAI, cot_agent, and question

    Main->>Runner: asyncio.run(Runner.run(cot_agent, input=question))
    activate Runner

    Runner->>Agent: Load instructions and model (no tools)
    Agent-->>Runner: Agent configuration

    Runner->>LLM: Send CoT instructions + question
    activate LLM
    Note over LLM: Internal step-by-step reasoning (single turn):<br/>2025 - 10 = 2015<br/>2015 + 5 = 2020
    LLM-->>Runner: Step-by-step explanation + final answer
    deactivate LLM

    Runner-->>Main: RunResult (final_output)
    deactivate Runner

    Main->>Main: print(result.final_output)
  ```
