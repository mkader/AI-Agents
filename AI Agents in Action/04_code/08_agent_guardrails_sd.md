```mermaid
sequenceDiagram
    autonumber
    participant Main as main() / Program
    participant Runner as Runner.run()
    participant Agent as Assistant Agent
    participant InputGuard as Input Guardrail
    participant InputLLM as Input Guardrail Agent
    participant ResearchMCP as Research Tools MCP
    participant ThinkingMCP as sequential-thinking MCP
    participant FilesystemMCP as filesystem MCP
    participant OutputGuard as Output Guardrail
    participant OutputLLM as Output Guardrail Agent
    participant Gemini as Gemini LLM

    Note over Main,FilesystemMCP: Initialize environment and three MCP stdio servers
    Main->>ResearchMCP: Start mcp run server.py
    Main->>ThinkingMCP: Start npx server-sequential-thinking
    Main->>FilesystemMCP: Start npx server-filesystem

    Note over Main,Agent: Goal: Produce a research plan for "The Hitchhiker's Guide to the Galaxy"
    Main->>Agent: Create Assistant with MCP servers and guardrails
    Main->>Runner: run(assistant, goal)
    activate Runner

    Runner->>InputGuard: Apply input guardrail to goal
    activate InputGuard
    InputGuard->>InputLLM: Run guardrail with the original input
    InputLLM->>Gemini: Evaluate forbidden topic
    Gemini-->>InputLLM: ResearchInputModel
    InputLLM-->>InputGuard: research_validation and is_research_forbidden
    InputGuard-->>Runner: GuardrailFunctionOutput
    deactivate InputGuard

    alt Input guardrail: forbidden
        Runner--xMain: InputGuardrailTripwireTriggered
        Note over Main: Print input_tripped.guardrail_result.output.output_info
    else Input guardrail: allowed
        Runner->>Agent: Process goal with tools
        Agent->>Gemini: Send instructions and goal
        Gemini-->>Agent: Request get_research_sources

        Agent->>ResearchMCP: get_research_sources()
        ResearchMCP-->>Agent: Wikipedia, Google, YouTube

        Agent->>Gemini: Continue with research sources
        Gemini-->>Agent: Request sequentialThinking
        Agent->>ThinkingMCP: sequentialThinking(plan)
        ThinkingMCP-->>Agent: Sequential research reasoning

        Agent->>Gemini: Continue with plan and tool results
        Gemini-->>Agent: Request filesystem write
        Agent->>FilesystemMCP: Write research plan text file
        FilesystemMCP-->>Agent: Write confirmation

        Agent->>Gemini: Produce structured ResearchOutputModel
        Gemini-->>Agent: research_plan, research_plan_file, is_sufficiently_detailed

        Agent->>OutputGuard: Apply output guardrail to final output
        activate OutputGuard
        OutputGuard->>OutputLLM: Run guardrail with str(output)
        OutputLLM->>Gemini: Evaluate plan quality
        Gemini-->>OutputLLM: ResearchOutputModel
        OutputLLM-->>OutputGuard: research_plan and is_sufficiently_detailed
        OutputGuard-->>Agent: GuardrailFunctionOutput(tripwire = insufficient)
        deactivate OutputGuard

        alt Output guardrail: insufficient
            Agent--xRunner: OutputGuardrailTripwireTriggered
            Runner--xMain: OutputGuardrailTripwireTriggered
            Note over Main: Print output_tripped.guardrail_result.output.output_info
        else Output guardrail: sufficient
            Agent-->>Runner: ResearchOutputModel
            Runner-->>Main: result.final_output
            Main->>Main: Print final output
        end
    end
    deactivate Runner

    Note over Main,FilesystemMCP: Exit async context and close MCP sessions
    Main->>FilesystemMCP: Close session
    Main->>ThinkingMCP: Close session
    Main->>ResearchMCP: Close session
```
