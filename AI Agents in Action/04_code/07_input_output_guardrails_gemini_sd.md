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

    App->>Assistant: Create Agent with instructions. Attach 3 MCP servers, Configure ResearchOutputModel, input and output guardrails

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

```mermaid
sequenceDiagram
    autonumber
    actor Main as main.py
    participant Runner as Agents Runner
    participant Guard as Guardrails<br/>(input & output)
    participant LLM as Azure OpenAI<br/>(azure_client)
    participant ResMCP as MCP: Research Tools<br/>(server.py)
    participant ThinkMCP as MCP: sequential-thinking<br/>(npx stdio)
    participant FSMCP as MCP: filesystem<br/>(npx stdio)

    Main->>Runner: Runner.run(agent, goal)

    %% Parallel input guardrail & initial agent turn
    par Input Guardrail (default run_in_parallel=True)
        Runner->>+Guard: research_guardrail(ctx, agent, goal)
        Note right of Guard: Checks if "The Hitchhiker's Guide<br/>to the Galaxy" is in input
        Guard-->>-Runner: GuardrailFunctionOutput(tripwire_triggered)
    and Agent Initialization & First Turn
        Runner->>ResMCP: list_tools()
        Runner->>ThinkMCP: list_tools()
        Runner->>FSMCP: list_tools()
        Runner->>LLM: Chat completion (instructions, goal,<br/>all MCP tools, ResearchOutputModel)
    end

    alt Input tripwire_triggered == True (occurs with current goal)
        Runner--xMain: Raise InputGuardrailTripwireTriggered<br/>(cancels in-flight agent run)
        Note right of Main: Caught by except:<br/>prints output_info
    else Input tripwire_triggered == False (allowed goal)
        %% Tool loop: Research Tools
        LLM-->>Runner: Tool call: get_research_sources()
        Runner->>ResMCP: call_tool("get_research_sources")
        ResMCP-->>Runner: ["Wikipedia", "Google", "YouTube"]
        Runner->>LLM: Chat completion (with sources)

        %% Tool loop: Sequential Thinking
        loop Multi-step planning
            LLM-->>Runner: Tool call: sequentialthinking(...)
            Runner->>ThinkMCP: call_tool("sequentialthinking", ...)
            ThinkMCP-->>Runner: Thought step result
            Runner->>LLM: Chat completion (with thought result)
        end

        %% Tool loop: Filesystem
        LLM-->>Runner: Tool call: write_file(path, content)
        Runner->>FSMCP: call_tool("write_file", ...)
        Note right of FSMCP: Writes research plan<br/>into SANDBOX
        FSMCP-->>Runner: File written confirmation
        Runner->>LLM: Chat completion (with write confirmation)

        %% Final Structured Output
        LLM-->>Runner: Final structured output (ResearchOutputModel:<br/>research_plan, research_plan_file)

        %% Output Guardrail
        Runner->>+Guard: research_output_guardrail(ctx, agent, output)
        Note right of Guard: Checks if len(output.research_plan) < 100
        Guard-->>-Runner: GuardrailFunctionOutput(tripwire_triggered)

        alt Output tripwire_triggered == True
            Runner--xMain: Raise OutputGuardrailTripwireTriggered
            Note right of Main: Caught by except:<br/>prints output_info and "Done"
        else Output tripwire_triggered == False
            Runner-->>Main: Return result (result.final_output)
            Note right of Main: Prints result.final_output
        end
    end

```
