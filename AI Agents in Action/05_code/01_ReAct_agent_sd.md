```mermaid
sequenceDiagram
    autonumber
    participant Main as __main__
    participant Runner as Runner
    participant Agent as TimeTravelerReAct Agent
    participant LLM as Azure OpenAI (gpt-4.1)
    participant Tools as Function Tools

    Note over Main,Tools: Init: load_dotenv(), create AsyncAzureOpenAI & OpenAIChatCompletionsModel,<br/>define travel_back / travel_forward tools, cot_agent (unused), and react_agent

    Main->>Runner: asyncio.run(Runner.run(react_agent, input=problem))
    activate Runner

    Runner->>Agent: Load instructions, tool schemas, and model
    Agent-->>Runner: Agent configuration

    loop ReAct Loop (Think -> Act -> Observe) until final answer
        Runner->>LLM: Send messages, instructions & tool definitions
        activate LLM
        LLM-->>Runner: Response (tool call or final answer)
        deactivate LLM

        alt LLM requests travel_back(year, years)
            Runner->>Tools: travel_back(year, years)
            activate Tools
            Tools-->>Runner: year - years
            deactivate Tools
            Note right of Runner: Append tool result to conversation history
        else LLM requests travel_forward(year, years)
            Runner->>Tools: travel_forward(year, years)
            activate Tools
            Tools-->>Runner: year + years
            deactivate Tools
            Note right of Runner: Append tool result to conversation history
        else LLM returns final text (no tool calls)
            Note right of Runner: Exit ReAct loop
        end
    end

    Runner-->>Main: RunResult (final_output)
    deactivate Runner

    Main->>Main: print(result.final_output)
```
