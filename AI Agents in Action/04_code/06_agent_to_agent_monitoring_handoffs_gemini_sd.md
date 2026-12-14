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

    App->>Gemini: Create AsyncOpenAI Gemini client
    App->>Gemini: Configure gemini-3.8-flash model
    App->>ResearchTools: Start MCP server
    App->>Sequential: Start sequential-thinking MCP server
    App->>FS: Start filesystem MCP server

    App->>Research: Create Research Agent
    App->>Thinking: Create Thinking Agent
    App->>Filesystem: Create Filesystem Agent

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
