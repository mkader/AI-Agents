```mermaid
sequenceDiagram
    autonumber
    participant Main as main
    participant Runner as Runner
    participant Research as Research Agent
    participant Azure as Azure OpenAI
    participant ResearchMCP as MCP: Research Tools
    participant Thinking as Thinking Agent
    participant ThinkingMCP as MCP: sequential-thinking
    participant Filesystem as Filesystem Agent
    participant FilesystemMCP as MCP: filesystem

    Note over Main,Azure: Load environment and configure Azure OpenAI before main starts
    Main->>Research: Create agent with structured output and Azure model
    Main->>Thinking: Create agent with Azure model
    Main->>Filesystem: Create agent with Azure model
    Main->>ResearchMCP: Start configured research stdio server
    Main->>ThinkingMCP: Start sequential-thinking server
    Main->>FilesystemMCP: Start filesystem server with SANDBOX as root

    Note over Main,Research: Goal: Produce a research plan to find "The Hitchhiker's Guide to the Galaxy"
    Main->>Research: Assign Research Tools MCP server
    Main->>Runner: run(research_agent, goal)
    activate Runner
    Runner->>Azure: Send goal and research instructions
    opt Research Agent requests MCP tools
        Azure-->>Runner: Request tool calls
        Runner->>ResearchMCP: Execute requested tool calls
        ResearchMCP-->>Runner: Return tool results
        Runner->>Azure: Send tool results
    end
    Azure-->>Runner: Structured ResearchSourcesModel output
    Runner-->>Main: result.final_output
    deactivate Runner
    Main->>Main: Extract research_sources

    alt research_sources is non-empty
        Main->>Thinking: Assign sequential-thinking MCP server
        Main->>Runner: Run Thinking Agent with sources and goal
        activate Runner
        Runner->>Azure: Send sources and planning instructions
        opt Thinking Agent requests MCP tools
            Azure-->>Runner: Request tool calls
            Runner->>ThinkingMCP: Execute requested tool calls
            ThinkingMCP-->>Runner: Return tool results
            Runner->>Azure: Send tool results
        end
        Azure-->>Runner: Final research plan
        Runner-->>Main: result.final_output
        deactivate Runner
    else research_sources is empty
        Main->>Main: Set "No research sources found and no plan was created."
    end

    Main->>Filesystem: Assign filesystem MCP server
    Main->>Runner: Run Filesystem Agent with plan and goal
    activate Runner
    Runner->>Azure: Send plan and filesystem instructions
    opt Filesystem Agent requests MCP tools
        Azure-->>Runner: Request tool calls
        Runner->>FilesystemMCP: Execute requested tool calls
        FilesystemMCP-->>Runner: Return tool results
        Runner->>Azure: Send tool results
    end
    Azure-->>Runner: Final response
    Runner-->>Main: result.final_output
    deactivate Runner
    Main->>Main: Print result.final_output

    Note over Main,FilesystemMCP: Exit async context and close all three MCP sessions
```
