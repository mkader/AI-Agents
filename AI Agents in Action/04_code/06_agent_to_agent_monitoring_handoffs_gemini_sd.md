```mermaid
sequenceDiagram
    autonumber
    participant App as agent.py
    participant Gemini as Gemini API
    participant Research as Research Agent
    participant ResearchTools as Research Tools MCP
    participant Thinking as Thinking Agent
    participant Sequential as Sequential Thinking MCP
    participant Filesystem as Filesystem Agent
    participant FS as Filesystem MCP

    App->>Research: Attach research MCP server
    App->>App: Create handoff callback research_handoff()
    App->>Research: Configure handoff to Thinking Agent with ResearchSourcesModel
    App->>Thinking: Attach sequential-thinking MCP server
    App->>Thinking: Configure handoff to Filesystem Agent
    App->>Filesystem: Attach filesystem MCP server

    App->>Research: Runner.run(goal, max_turns=25)
    Research->>Gemini: Send goal and agent instructions
    Gemini-->>Research: Generated response
    Research->>ResearchTools: get_research_sources()
    ResearchTools-->>Research: [Wikipedia, Google, YouTube]
    Research-->>Research: Build ResearchSourcesModel

    Research->>App: Invoke research_handoff(ctx, sources)
    App-->>App: Print Thinking agent called with sources
    Research->>Thinking: Handoff with research sources
    Thinking->>Gemini: Send sources and planning instructions
    Gemini-->>Thinking: Generated planning response
    Thinking->>Sequential: sequentialThinking
    Sequential-->>Thinking: Research plan

    Thinking->>Filesystem: Handoff research plan
    Filesystem->>Gemini: Send filesystem instructions
    Gemini-->>Filesystem: Generated response
    Filesystem->>FS: Write output text file
    FS-->>Filesystem: Write result

    Filesystem-->>App: Return final output
```

```mermaid
sequenceDiagram
    autonumber
    actor User as main.py
    participant Runner as Agents Runner
    participant LLM as Azure OpenAI
    participant ResMCP as MCP: Research Tools<br/>(server.py)
    participant ThinkMCP as MCP: sequential-thinking<br/>(npx stdio)
    participant FSMCP as MCP: filesystem<br/>(npx stdio)

    User->>+Runner: Runner.run(research_agent, goal, max_turns=25)

    %% Phase 1: Research Agent
    rect
        Note over Runner,ResMCP: Phase 1: Research Agent
        Runner->>ResMCP: list_tools()
        ResMCP-->>Runner: [get_research_sources]

        Runner->>LLM: Chat completion (instructions, goal,<br/>tools: get_research_sources, transfer_to_thinking_agent)
        LLM-->>Runner: Tool call: get_research_sources()

        Runner->>ResMCP: call_tool("get_research_sources")
        ResMCP-->>Runner: ["Wikipedia", "Google", "YouTube"]

        Runner->>LLM: Chat completion (with tool result)
        LLM-->>Runner: Handoff call: transfer_to_thinking_agent(<br/>research_sources=["Wikipedia", "Google", "YouTube"])

        Runner->>User: Invoke on_handoff -> research_handoff(ctx, sources)
        Note right of User: Prints: "Thinking agent called with sources: ..."
    end

    %% Phase 2: Thinking Agent
    rect
        Note over Runner,ThinkMCP: Phase 2: Thinking Agent (Handoff received)
        Runner->>ThinkMCP: list_tools()
        ThinkMCP-->>Runner: [sequentialthinking, ...]

        loop Multi-step research planning
            Runner->>LLM: Chat completion (instructions, sources,<br/>tools: sequentialthinking, transfer_to_filesystem_agent)
            LLM-->>Runner: Tool call: sequentialthinking(thought, ...)
            Runner->>ThinkMCP: call_tool("sequentialthinking", ...)
            ThinkMCP-->>Runner: Thought step result
        end

        Runner->>LLM: Chat completion (with planning thoughts)
        LLM-->>Runner: Handoff call: transfer_to_filesystem_agent()
    end

    %% Phase 3: Filesystem Agent
    rect
        Note over Runner,FSMCP: Phase 3: Filesystem Agent (Handoff received)
        Runner->>FSMCP: list_tools()
        FSMCP-->>Runner: [write_file, read_file, list_directory, ...]

        Runner->>LLM: Chat completion (instructions, research plan,<br/>filesystem tools)
        LLM-->>Runner: Tool call: write_file(path, content)

        Runner->>FSMCP: call_tool("write_file", ...)
        Note right of FSMCP: Writes .txt file inside SANDBOX
        FSMCP-->>Runner: File written confirmation

        Runner->>LLM: Chat completion (with write confirmation)
        LLM-->>Runner: Final response text
    end

    Runner-->>-User: result (result.final_output)
```
