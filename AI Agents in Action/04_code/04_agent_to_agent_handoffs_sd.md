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
