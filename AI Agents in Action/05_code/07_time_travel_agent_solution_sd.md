```mermaid
sequenceDiagram
    autonumber
    participant Main as main()
    participant MCP as MCPServerStdio<br/>(sequential-thinking)
    participant Runner as Runner
    participant Agent as Time Travel Agent
    participant LLM as Azure OpenAI (gpt-4.1)
    participant Tools as Local Function Tools

    Main->>MCP: Enter async with thinking_srv (spawn npx stdio subprocess)
    activate MCP
    MCP-->>Main: MCP stdio session ready

    Main->>Main: print("Running...")
    Main->>Runner: await Runner.run(agent, time_travel_problem, max_turns=25)
    activate Runner

    Runner->>Agent: Load instructions, model & local tool schemas
    Agent-->>Runner: Agent configuration

    Runner->>MCP: Discover available MCP tools (list_tools)
    MCP-->>Runner: Sequential thinking tool schema(s)

    loop Agent Loop (up to max_turns = 25) until final answer
        Runner->>LLM: Send messages, instructions, local & MCP tool schemas
        activate LLM
        LLM-->>Runner: Response (tool call(s) or final answer)
        deactivate LLM

        alt LLM calls sequential-thinking MCP tool
            Runner->>MCP: Invoke MCP tool over stdio (thought / reflection / branch)
            MCP-->>Runner: Updated thought state / metadata
            Note right of Runner: Append MCP tool result to history
        else LLM calls travel_back(year, years)
            Runner->>Tools: travel_back(year, years)
            activate Tools
            Tools-->>Runner: "Current year in time: {year - years}"
            deactivate Tools
            Note right of Runner: Append tool result to history
        else LLM calls travel_forward(year, years)
            Runner->>Tools: travel_forward(year, years)
            activate Tools
            Tools-->>Runner: "Current year in time: {year + years}"
            deactivate Tools
            Note right of Runner: Append tool result to history
        else LLM calls how_correct_is_answer(days_in_the_past)
            Runner->>Tools: how_correct_is_answer(days_in_the_past)
            activate Tools
            Note over Tools: Compare days_in_the_past vs correct_days (26)
            Tools-->>Runner: "Correct answer!" OR "{diff:+d} days away..."
            deactivate Tools
            Note right of Runner: Append feedback to history (retry if diff != 0)
        else LLM returns final text (no tool calls)
            Note right of Runner: Exit agent loop
        end
    end

    Runner-->>Main: RunResult (final_output)
    deactivate Runner

    Main->>Main: print(result.final_output)

    Main->>MCP: Exit async with thinking_srv (close session & terminate subprocess)
    deactivate MCP
```
