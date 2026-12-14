```mermaid
sequenceDiagram
    autonumber
    participant App as agent.py
    participant Assistant as Assistant Agent
    participant InputGuard as Input Guardrail
    participant Gemini as Gemini API
    participant ResearchTools as Research Tools MCP
    participant Sequential as Sequential Thinking MCP
    participant FS as Filesystem MCP
    participant OutputGuard as Output Guardrail

    App->>Gemini: Create AsyncOpenAI Gemini client
    App->>Gemini: Configure gemini-3.8-flash model
    App->>ResearchTools: Start MCP server
    App->>Sequential: Start sequential-thinking MCP server
    App->>FS: Start filesystem MCP server

    App->>Assistant: Create Agent with instructions
    App->>Assistant: Attach ResearchTools, Sequential Thinking, and Filesystem MCP servers
    App->>Assistant: Configure ResearchOutputModel
    App->>Assistant: Configure input and output guardrails

    App->>Assistant: Runner.run(goal)
    Assistant->>InputGuard: Check goal
    InputGuard->>InputGuard: Search for forbidden title
    alt Forbidden title found
        InputGuard-->>Assistant: tripwire_triggered=true
        Assistant-->>App: InputGuardrailTripwireTriggered
        App-->>App: Print guardrail message
    else Forbidden title not found
        InputGuard-->>Assistant: tripwire_triggered=false
        Assistant->>Gemini: Send instructions and allowed goal
        Gemini-->>Assistant: Generated response

        Assistant->>ResearchTools: get_research_sources()
        ResearchTools-->>Assistant: [Wikipedia, Google, YouTube]

        Assistant->>Sequential: sequentialThinking
        Sequential-->>Assistant: Research plan

        Assistant->>FS: Write research plan text file
        FS-->>Assistant: research_plan_file path

        Assistant->>OutputGuard: Validate ResearchOutputModel
        OutputGuard->>OutputGuard: Check research_plan length >= 100
        alt Plan is shorter than 100 characters
            OutputGuard-->>Assistant: tripwire_triggered=true
            Assistant-->>App: OutputGuardrailTripwireTriggered
            App-->>App: Print plan length and guardrail message
        else Plan is sufficient
            OutputGuard-->>Assistant: tripwire_triggered=false
            Assistant-->>App: Final ResearchOutputModel
            App-->>App: Print result
        end
    end

    App-->>App: Print Done for output guardrail path
```
