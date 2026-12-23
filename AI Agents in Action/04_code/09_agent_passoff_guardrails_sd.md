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
```

```mermaid
sequenceDiagram
    autonumber
    actor Main as main.py
    participant Runner as Agents Runner
    participant LLM as Azure OpenAI<br/>(azure_client)
    participant ResMCP as MCP: Research Tools<br/>(server.py)
    participant ThinkMCP as MCP: sequential-thinking<br/>(npx stdio)
    participant Guard as research_plan_guardrail<br/>(Guardrail Agent)
    participant FSMCP as MCP: filesystem<br/>(npx stdio)

    %% Step 1: Research Agent
    rect 
        Note over Main,ResMCP: Step 1: Research Agent (Runner.run #1)
        Main->>Runner: Runner.run(research_agent, goal)
        Runner->>ResMCP: list_tools()
        ResMCP-->>Runner: [get_research_sources]

        Runner->>LLM: Chat completion (instructions, goal, get_research_sources)
        LLM-->>Runner: Tool call: get_research_sources()
        Runner->>ResMCP: call_tool("get_research_sources")
        ResMCP-->>Runner: ["Wikipedia", "Google", "YouTube"]

        Runner->>LLM: Chat completion (with sources)
        LLM-->>Runner: Final response (research sources text)
        Runner-->>Main: result (result.final_output)
    end

    %% Step 2: Thinking Agent + Output Guardrail
    rect 
        Note over Main,Guard: Step 2: Thinking Agent (Runner.run #2 inside try/except)
        Main->>Runner: Runner.run(thinking_agent, result.final_output)
        Runner->>ThinkMCP: list_tools()
        ThinkMCP-->>Runner: [sequentialthinking, ...]

        loop Multi-step planning
            Runner->>LLM: Chat completion (instructions, sources,<br/>sequentialthinking, ResearchPlanModel)
            LLM-->>Runner: Tool call: sequentialthinking(...)
            Runner->>ThinkMCP: call_tool("sequentialthinking", ...)
            ThinkMCP-->>Runner: Thought step result
        end

        Runner->>LLM: Chat completion (with planning thoughts)
        LLM-->>Runner: Structured output: ResearchPlanModel<br/>(research_plan, is_sufficiently_detailed)

        Runner->>+Guard: research_plan_guardrail(ctx, agent, output)
        Note right of Guard: Runner.run(research_plan_guardrail_agent,<br/>output.research_plan, context=ctx.context)
        Guard->>LLM: Chat completion (verify >= 1000 chars,<br/>output_type=ResearchPlanModel)
        LLM-->>Guard: ResearchPlanModel(research_plan,<br/>is_sufficiently_detailed)
        Guard-->>-Runner: GuardrailFunctionOutput(output_info=final_output,<br/>tripwire_triggered=is_sufficiently_detailed)

        alt tripwire_triggered == True
            Runner--xMain: Raise OutputGuardrailTripwireTriggered
            Note right of Main: Caught by except:<br/>final_output = "A research plan was not generated..."
        else tripwire_triggered == False
            Runner-->>Main: Return result
            Note right of Main: final_output = result.final_output.research_plan
        end
    end

    %% Step 3: Filesystem Agent
    rect 
        Note over Main,FSMCP: Step 3: Filesystem Agent (Runner.run #3)
        Main->>Runner: Runner.run(filesystem_agent, final_output)
        Runner->>FSMCP: list_tools()
        FSMCP-->>Runner: [write_file, read_file, list_directory, ...]

        Runner->>LLM: Chat completion (instructions, final_output, filesystem tools)
        LLM-->>Runner: Tool call: write_file(path, content)
        Runner->>FSMCP: call_tool("write_file", ...)
        Note right of FSMCP: Writes final_output (plan or fallback message) into SANDBOX
        FSMCP-->>Runner: File written confirmation

        Runner->>LLM: Chat completion (with write confirmation)
        LLM-->>Runner: Final response text
        Runner-->>Main: result (result.final_output)
    end

```
