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
    Runner-->>Main: result.final_output.research_sources
    deactivate Runner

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

```mermaid
sequenceDiagram
    autonumber
    actor Main as main() (asyncio)
    participant Runner as Agents SDK (Runner)
    participant LLM as Azure OpenAI (AsyncAzureOpenAI)
    participant ResearchSrv as MCP: Research Tools<br/>(mcp_server.py)
    participant ThinkingSrv as MCP: sequential-thinking<br/>(npx)
    participant FSSrv as MCP: filesystem<br/>(npx / SANDBOX)

    %% Stage 1: Research Agent (Structured Output)
    rect
        Note over Main,ResearchSrv: Stage 1: Research Agent (output_type=ResearchSourcesModel)
        Main->>+Runner: Runner.run(research_agent, goal)
        Runner->>ResearchSrv: list_tools()
        ResearchSrv-->>Runner: [get_research_sources]
        Runner->>LLM: Chat Completions (instructions + goal + tool + ResearchSourcesModel schema)
        LLM-->>Runner: Tool call -> get_research_sources()
        Runner->>ResearchSrv: call_tool("get_research_sources")
        ResearchSrv-->>Runner: ["Wikipedia", "Google", "YouTube"]
        Runner->>LLM: Chat Completions (+ tool result)
        LLM-->>Runner: Structured JSON -> ResearchSourcesModel(research_sources=[...])
        Runner-->>-Main: result (final_output.research_sources)
    end

    %% Conditional Branch based on research_sources
    alt research_sources and len(research_sources) > 0
        rect
            Note over Main,ThinkingSrv: Stage 2: Thinking Agent (receives str({research_sources, goal}))
            Main->>+Runner: Runner.run(thinking_agent, str(agent_input))
            Runner->>ThinkingSrv: list_tools()
            ThinkingSrv-->>Runner: sequential-thinking tool schemas
            Runner->>LLM: Chat Completions (Thinking instructions + agent_input + thinking tools)
            loop Planning Steps
                LLM-->>Runner: Tool call -> sequentialthinking
                Runner->>ThinkingSrv: call_tool(...)
                ThinkingSrv-->>Runner: thought / step response
                Runner->>LLM: Chat Completions (+ thought output)
            end
            LLM-->>Runner: final_output (research_plan)
            Runner-->>-Main: result -> research_plan
        end
    else research_sources is empty
        Note over Main: Skip Thinking Agent, <br/>research_plan = "No research sources found and no plan was created."
    end

    %% Stage 3: Filesystem Agent
    rect
        Note over Main,FSSrv: Stage 3: Filesystem Agent (receives str({output: research_plan, goal}))
        Main->>+Runner: Runner.run(filesystem_agent, str(agent_input))
        Runner->>FSSrv: list_tools()
        FSSrv-->>Runner: filesystem tool schemas
        Runner->>LLM: Chat Completions (Filesystem instructions + agent_input + fs tools)
        LLM-->>Runner: Tool call -> write file in SANDBOX
        Runner->>FSSrv: call_tool(...)
        FSSrv-->>Runner: file written confirmation
        Runner->>LLM: Chat Completions (+ tool output)
        LLM-->>Runner: final_output (completion summary)
        Runner-->>-Main: result
    end

    Note over Main: print(result.final_output)

```
