```mermaid
sequenceDiagram
    autonumber
    actor Main as main.py
    participant OrchRunner as Runner<br/>(Orchestration Agent)
    participant LLM as Azure OpenAI<br/>(gpt-4.1)
    participant ThinkMCP as MCP: sequential-thinking<br/>(npx stdio)
    participant ResTool as @function_tool:<br/>research_agent
    participant ResMCP as MCP: Research Tools<br/>(mcp_server.py)
    participant FSTool as @function_tool:<br/>filesystem_agent
    participant FSMCP as MCP: filesystem<br/>(npx stdio)

    %% Startup (only thinking_srv stays open for main())
    Main->>ThinkMCP: Start stdio ("npx ...sequential-thinking") & initialize
    Main->>OrchRunner: Runner.run(orchestration_agent, goal, max_turns=25)

    OrchRunner->>ThinkMCP: list_tools()
    ThinkMCP-->>OrchRunner: [sequentialthinking, ...]

    %% Phase 1: Orchestrator calls research_agent tool
    OrchRunner->>LLM: Chat completion (instructions, goal,<br/>tools: research_agent, filesystem_agent, sequentialthinking)
    LLM-->>OrchRunner: Tool call: research_agent(instructions)

    rect
        OrchRunner->>+ResTool: Invoke research_agent(instructions)
        ResTool->>ResMCP: Start stdio ("mcp run mcp_server.py") & initialize
        Note right of ResTool: Runner.run(Research Agent)
        ResTool->>ResMCP: list_tools()
        ResMCP-->>ResTool: [get_research_sources]

        ResTool->>LLM: Chat completion (Research Agent instructions, get_research_sources)
        LLM-->>ResTool: Tool call: get_research_sources()
        ResTool->>ResMCP: call_tool("get_research_sources")
        ResMCP-->>ResTool: ["Wikipedia", "Google", "YouTube"]

        ResTool->>LLM: Chat completion (with sources)
        LLM-->>ResTool: Structured output: ResearchSourcesModel
        ResTool->>ResMCP: Close stdio session & terminate
        ResTool-->>-OrchRunner: Return ResearchSourcesModel
    end

    %% Phase 2: Orchestrator calls filesystem_agent tool to find existing research
    OrchRunner->>LLM: Chat completion (with research_sources)
    LLM-->>OrchRunner: Tool call: filesystem_agent(instructions="find existing research...")

    rect 
        OrchRunner->>+FSTool: Invoke filesystem_agent(instructions)
        FSTool->>FSMCP: Start stdio ("npx ...filesystem SANDBOX") & initialize
        Note right of FSTool: Runner.run(Filesystem Agent)
        FSTool->>FSMCP: list_tools()
        FSMCP-->>FSTool: [list_directory, read_file, write_file, ...]

        FSTool->>LLM: Chat completion (Filesystem Agent instructions, fs tools)
        LLM-->>FSTool: Tool call: list_directory / read_file(...)
        FSTool->>FSMCP: call_tool("list_directory" / "read_file", ...)
        FSMCP-->>FSTool: Directory listing / existing file content

        FSTool->>LLM: Chat completion (with file content)
        LLM-->>FSTool: Existing research summary (str)
        FSTool->>FSMCP: Close stdio session & terminate
        FSTool-->>-OrchRunner: Return existing research summary (str)
    end

    %% Phase 3: Orchestrator uses sequentialThinking MCP directly
    loop Multi-step research planning
        OrchRunner->>LLM: Chat completion (with sources & existing research)
        LLM-->>OrchRunner: Tool call: sequentialthinking(...)
        OrchRunner->>ThinkMCP: call_tool("sequentialthinking", ...)
        ThinkMCP-->>OrchRunner: Thought step result
    end

    %% Phase 4: Orchestrator calls filesystem_agent tool to write/update file
    OrchRunner->>LLM: Chat completion (with completed plan)
    LLM-->>OrchRunner: Tool call: filesystem_agent(instructions="write/update plan...")

    rect 
        OrchRunner->>+FSTool: Invoke filesystem_agent(instructions)
        FSTool->>FSMCP: Start stdio ("npx ...filesystem SANDBOX") & initialize
        Note right of FSTool: Runner.run(Filesystem Agent)
        FSTool->>FSMCP: list_tools()
        FSMCP-->>FSTool: [list_directory, read_file, write_file, ...]

        FSTool->>LLM: Chat completion (Filesystem Agent instructions, fs tools)
        LLM-->>FSTool: Tool call: write_file(path, content)
        FSTool->>FSMCP: call_tool("write_file", ...)
        Note right of FSMCP: Writes/updates file in SANDBOX
        FSMCP-->>FSTool: File written confirmation

        FSTool->>LLM: Chat completion (with write confirmation)
        LLM-->>FSTool: Write confirmation text (str)
        FSTool->>FSMCP: Close stdio session & terminate
        FSTool-->>-OrchRunner: Return confirmation (str)
    end

    %% Final Response & Teardown
    OrchRunner->>LLM: Chat completion (with final tool result)
    LLM-->>OrchRunner: Final response text
    OrchRunner-->>Main: result (result.final_output)
    Note right of Main: Prints result.final_output

    Main->>ThinkMCP: Close stdio session & terminate
```
