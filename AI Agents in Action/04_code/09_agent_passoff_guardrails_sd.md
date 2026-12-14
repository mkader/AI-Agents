```mermaid
sequenceDiagram
    autonumber
    participant Main as main()
    participant Runner as Runner
    participant Research as Research Agent
    participant ResearchMCP as MCP: Research Tools
    participant Thinking as Thinking Agent
    participant ThinkingMCP as MCP: sequential-thinking
    participant Guardrail as Research Plan Guardrail
    participant GuardrailLLM as Guardrail Agent / Gemini
    participant Gemini as Gemini LLM
    participant Filesystem as Filesystem Agent
    participant FilesystemMCP as MCP: filesystem

    Note over Main,FilesystemMCP: Load environment variables and resolve server.py plus the sandbox directory

    Main->>ResearchMCP: Start MCP stdio server (mcp run server.py)
    Main->>ThinkingMCP: Start MCP stdio server (npx sequential-thinking)
    Main->>FilesystemMCP: Start MCP stdio server (npx filesystem)

    Note over Main,Research: Goal: Find the book "The Hitchhiker's Guide to the Galaxy"
    Main->>Research: Attach Research Tools MCP server
    Main->>Runner: run(research_agent, goal)
    Runner->>Gemini: Send goal and research instructions
    Gemini-->>Runner: Request get_research_sources tool
    Runner->>ResearchMCP: Call get_research_sources
    ResearchMCP-->>Runner: Wikipedia, Google, YouTube
    Runner->>Gemini: Send tool results
    Gemini-->>Runner: Final research source output
    Runner-->>Main: result.final_output

    Main->>Thinking: Attach sequential-thinking MCP server
    Main->>Runner: run(thinking_agent, research sources)
    Runner->>Gemini: Send sources and planning instructions
    Gemini-->>Runner: Call sequentialThinking tool
    Runner->>ThinkingMCP: Execute sequentialThinking
    ThinkingMCP-->>Runner: Research reasoning / planning steps
    Runner->>Gemini: Create structured ResearchPlanModel
    Gemini-->>Runner: research_plan and is_sufficiently_detailed

    Runner->>Guardrail: Invoke output guardrail
    Guardrail->>GuardrailLLM: Run guardrail agent with research_plan
    GuardrailLLM-->>Guardrail: Structured ResearchPlanModel
    Guardrail-->>Runner: GuardrailFunctionOutput(tripwire_triggered)

    alt Tripwire triggered
        Runner--xMain: OutputGuardrailTripwireTriggered
        Note over Main: Use fallback message:<br/>A research plan was not generated. Please try again with a different goal.
    else Tripwire not triggered
        Runner-->>Main: result.final_output.research_plan
    end

    Main->>Filesystem: Attach filesystem MCP server
    Main->>Runner: run(filesystem_agent, final_output)
    Runner->>Gemini: Send final output and filesystem instructions
    Gemini-->>Runner: Request filesystem write tool
    Runner->>FilesystemMCP: Write text output in SANDBOX
    FilesystemMCP-->>Runner: Write result
    Runner->>Gemini: Send write confirmation
    Gemini-->>Runner: Final response
    Runner-->>Main: result.final_output
    Main->>Main: Print result.final_output

    Main->>ResearchMCP: Close MCP session
    Main->>ThinkingMCP: Close MCP session
    Main->>FilesystemMCP: Close MCP session
```
