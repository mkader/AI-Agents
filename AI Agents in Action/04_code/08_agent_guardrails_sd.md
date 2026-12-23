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

```

```mermaid
sequenceDiagram
    autonumber
    actor Main as main.py
    participant Runner as Agents Runner
    participant Guard as Guardrails<br/>(input & output agents)
    participant LLM as Azure OpenAI<br/>(azure_client)
    participant ResMCP as MCP: Research Tools<br/>(server.py)
    participant ThinkMCP as MCP: sequential-thinking<br/>(npx stdio)
    participant FSMCP as MCP: filesystem<br/>(npx stdio)


    Main->>Runner: Runner.run(agent, goal)

    %% Parallel LLM-based input guardrail & initial Assistant turn
    par Input Guardrail (default run_in_parallel=True)
        Runner->>+Guard: research_guardrail(ctx, agent, goal)
        Note right of Guard: Runner.run(input_guardrail_agent,<br/>input, context=ctx.context)
        Guard->>LLM: Chat completion (check for "The Hitchhiker's<br/>Guide to the Galaxy", output_type=ResearchInputModel)
        LLM-->>Guard: ResearchInputModel(research_validation,<br/>is_research_forbidden)
        Guard-->>-Runner: GuardrailFunctionOutput(output_info=research_validation,<br/>tripwire_triggered=is_research_forbidden)
    and Assistant Agent Initialization & First Turn
        Runner->>ResMCP: list_tools()
        Runner->>ThinkMCP: list_tools()
        Runner->>FSMCP: list_tools()
        Runner->>LLM: Chat completion (Assistant instructions, goal,<br/>all MCP tools, ResearchOutputModel)
    end

    alt is_research_forbidden == True (occurs with current goal)
        Runner--xMain: Raise InputGuardrailTripwireTriggered<br/>(cancels in-flight Assistant run)
        Note right of Main: Caught by except:<br/>prints research_validation
    else is_research_forbidden == False (allowed goal)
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
        Note right of FSMCP: Writes research plan into SANDBOX
        FSMCP-->>Runner: File written confirmation
        Runner->>LLM: Chat completion (with write confirmation)

        %% Assistant Final Structured Output
        LLM-->>Runner: Final output (ResearchOutputModel:<br/>research_plan, research_plan_file, is_sufficiently_detailed)

        %% LLM-based Output Guardrail
        Runner->>+Guard: research_output_guardrail(ctx, agent, output)
        Note right of Guard: Runner.run(output_guardrail_agent,<br/>str(output), context=ctx.context)
        Guard->>LLM: Chat completion (judge if sufficiently detailed,<br/>output_type=ResearchOutputModel)
        LLM-->>Guard: ResearchOutputModel(research_plan,<br/>research_plan_file, is_sufficiently_detailed)
        Guard-->>-Runner: GuardrailFunctionOutput(output_info=research_plan,<br/>tripwire_triggered = is_sufficiently_detailed is False)

        alt tripwire_triggered == True (is_sufficiently_detailed is False)
            Runner--xMain: Raise OutputGuardrailTripwireTriggered
            Note right of Main: Caught by except:<br/>prints research_plan and "Done"
        else tripwire_triggered == False (is_sufficiently_detailed is True)
            Runner-->>Main: Return result (result.final_output)
            Note right of Main: Prints result.final_output
        end
    end

```
