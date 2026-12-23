```mermaid
sequenceDiagram
    autonumber
    participant App as agent.py
    participant Azure as Azure OpenAI
    participant Research as Research Agent
    participant ResearchTools as Research Tools MCP
    participant Thinking as Thinking Agent
    participant Sequential as Sequential Thinking MCP
    participant Filesystem as Filesystem Agent
    participant FS as Filesystem MCP

    App->>Azure: Create AsyncAzureOpenAI client
    App->>ResearchTools: Start MCP server
    App->>Sequential: Start sequential-thinking MCP server
    App->>FS: Start filesystem MCP server

    App->>Research: Create agent and Azure model
    App->>Thinking: Create agent and Azure model
    App->>Filesystem: Create agent and Azure model

    App->>Research: Attach research MCP server
    App->>Research: Configure handoff to Thinking Agent
    App->>Thinking: Attach sequential-thinking MCP server
    App->>Thinking: Configure handoff to Filesystem Agent
    App->>Filesystem: Attach filesystem MCP server

    App->>Research: Runner.run(goal, max_turns=25)
    Research->>Azure: Request research response
    Azure-->>Research: Generated research-source result
    Research->>ResearchTools: get_research_sources()
    ResearchTools-->>Research: [Wikipedia, Google, YouTube]

    Research->>Thinking: Hand off ResearchSourcesModel
    Thinking->>Azure: Request research-plan response
    Azure-->>Thinking: Generated planning response
    Thinking->>Sequential: sequentialThinking(tool)
    Sequential-->>Thinking: Research plan

    Thinking->>Filesystem: Hand off research plan
    Filesystem->>Azure: Request filesystem operation
    Azure-->>Filesystem: Generated response
    Filesystem->>FS: Write output text file
    FS-->>Filesystem: Write result

    Filesystem-->>App: Return final output
```

```mermaid
sequenceDiagram
    autonumber
    participant App as agent.py (main)
    participant Runner as Runner (Agents SDK)
    participant LLM as Azure OpenAI (LLM)
    participant ResMCP as Research Tools MCP
    participant ThinkMCP as Sequential Thinking MCP
    participant FsMCP as Filesystem MCP

    App->>Runner: await Runner.run(research_agent, goal, max_turns=25)

    rect
        Note over Runner, ResMCP: 2. Active Agent: research_agent
        Runner->>ResMCP: list_tools()
        ResMCP-->>Runner: [get_research_sources]
        Runner->>LLM: research_agent.instructions + goal +<br/>[get_research_sources, transfer_to_thinking_agent]<br/>(+ ResearchSourcesModel schema)
        LLM-->>Runner: Tool call: get_research_sources()
        Runner->>ResMCP: call_tool("get_research_sources")
        ResMCP-->>Runner: ["Wikipedia", "Google", "YouTube"]
        Runner->>LLM: Conversation + tool result
        LLM-->>Runner: Handoff tool call: transfer_to_thinking_agent()
        Runner->>Runner: Switch current_agent = thinking_agent<br/>(keep full conversation history)
    end

    rect
        Note over Runner, ThinkMCP: 3. Active Agent: thinking_agent (via Handoff)
        Runner->>ThinkMCP: list_tools()
        ThinkMCP-->>Runner: [sequentialthinking]
        Runner->>LLM: thinking_agent.instructions + full conversation +<br/>[sequentialthinking, transfer_to_filesystem_agent]
        loop Planning steps (while LLM calls sequentialthinking)
            LLM-->>Runner: Tool call: sequentialthinking(thought, ...)
            Runner->>ThinkMCP: call_tool("sequentialthinking", args)
            ThinkMCP-->>Runner: Thinking step result
            Runner->>LLM: Updated conversation + thinking step result
        end
        LLM-->>Runner: Handoff tool call: transfer_to_filesystem_agent()
        Runner->>Runner: Switch current_agent = filesystem_agent<br/>(keep full conversation history)
    end

    rect
        Note over Runner, FsMCP: 4. Active Agent: filesystem_agent (via Handoff)
        Runner->>FsMCP: list_tools()
        FsMCP-->>Runner: [write_file, read_file, ...]
        Runner->>LLM: filesystem_agent.instructions + full conversation + fs tools
        LLM-->>Runner: Tool call: write_file(path, research_plan)
        Runner->>FsMCP: call_tool("write_file", args)
        FsMCP-->>Runner: File written confirmation in SANDBOX
        Runner->>LLM: Updated conversation + write confirmation
        LLM-->>Runner: Final text response (no tool/handoff calls)
    end

    Runner-->>App: Return result (result.final_output from filesystem_agent)
```
