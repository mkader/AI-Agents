 ```mermaid
 sequenceDiagram
     autonumber
     participant Main as agent.py / main()
     participant Research as Research Agent
     participant Thinking as Thinking Agent
     participant Filesystem as Filesystem Agent
     participant Azure as Azure OpenAI
     participant ResearchMCP as Research Tools MCP
     participant ThinkingMCP as Sequential Thinking MCP
     participant FilesystemMCP as Filesystem MCP
 
     Main->>ResearchMCP: Start server.py via mcp run
     Main->>ThinkingMCP: Start sequential-thinking via npx
     Main->>FilesystemMCP: Start filesystem via npx (SANDBOX)
     Main->>Main: Create agents and connect MCP servers
     Main->>Research: Runner.run(goal)
     Research->>Azure: Generate response using research instructions
     Azure-->>Research: Response or tool request
     opt Research tool requested
         Research->>ResearchMCP: Execute requested tool
         ResearchMCP-->>Research: Tool result
         Research->>Azure: Continue with tool result
         Azure-->>Research: Final research output
     end
     Research-->>Main: result.final_output
 
     Main->>Thinking: Runner.run(research output)
     Thinking->>Azure: Generate response using planning instructions
     Azure-->>Thinking: Response or tool request
     opt Sequential-thinking tool requested
         Thinking->>ThinkingMCP: Execute requested tool
         ThinkingMCP-->>Thinking: Tool result
         Thinking->>Azure: Continue with tool result
         Azure-->>Thinking: Final plan
     end
     Thinking-->>Main: result.final_output
 
     Main->>Filesystem: Runner.run(plan)
     Filesystem->>Azure: Generate response using file-writing instructions
     Azure-->>Filesystem: Response or tool request
     opt Filesystem tool requested
         Filesystem->>FilesystemMCP: Write research plan in SANDBOX
         FilesystemMCP-->>Filesystem: Tool result
         Filesystem->>Azure: Continue with tool result
         Azure-->>Filesystem: Final response
     end
     Filesystem-->>Main: result.final_output
     Main->>Main: Print final response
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

    %% Open all MCP servers
    Main->>+ResearchSrv: initialize
    ResearchSrv-->>Main: research_srv ready
    Main->>+ThinkingSrv: initialize
    ThinkingSrv-->>Main: thinking_srv ready
    Main->>+FSSrv: initialize
    FSSrv-->>Main: fs_srv ready

    %% Stage 1: Research Agent
    rect
        Note over Main,ResearchSrv: Stage 1: Research Agent (research_agent.mcp_servers = [research_srv])
        Main->>+Runner: Runner.run(research_agent, goal)
        Runner->>ResearchSrv: list_tools()
        ResearchSrv-->>Runner: research tool schemas
        Runner->>LLM: Chat Completions (Research instructions + goal + research tools)
        LLM-->>Runner: Tool call(s) -> Research Tools
        Runner->>ResearchSrv: call_tool(...)
        ResearchSrv-->>Runner: research sources
        Runner->>LLM: Chat Completions (+ tool outputs)
        LLM-->>Runner: final_output (research sources)
        Runner-->>-Main: result (Stage 1)
    end

    %% Stage 2: Thinking Agent
    rect
        Note over Main,ThinkingSrv: Stage 2: Thinking Agent (thinking_agent.mcp_servers = [thinking_srv])
        Main->>+Runner: Runner.run(thinking_agent, result.final_output)
        Runner->>ThinkingSrv: list_tools()
        ThinkingSrv-->>Runner: sequential-thinking tool schemas
        Runner->>LLM: Chat Completions (Thinking instructions + Stage 1 output + thinking tools)
        loop Planning Steps
            LLM-->>Runner: Tool call -> sequentialthinking
            Runner->>ThinkingSrv: call_tool(...)
            ThinkingSrv-->>Runner: thought / step response
            Runner->>LLM: Chat Completions (+ thought output)
        end
        LLM-->>Runner: final_output (research plan)
        Runner-->>-Main: result (Stage 2)
    end

    %% Stage 3: Filesystem Agent
    rect
        Note over Main,FSSrv: Stage 3: Filesystem Agent (filesystem_agent.mcp_servers = [fs_srv])
        Main->>+Runner: Runner.run(filesystem_agent, result.final_output)
        Runner->>FSSrv: list_tools()
        FSSrv-->>Runner: filesystem tool schemas
        Runner->>LLM: Chat Completions (Filesystem instructions + Stage 2 plan + filesystem tools)
        LLM-->>Runner: Tool call -> write file in SANDBOX
        Runner->>FSSrv: call_tool(...)
        FSSrv-->>Runner: file write confirmation
        Runner->>LLM: Chat Completions (+ tool output)
        LLM-->>Runner: final_output (completion summary)
        Runner-->>-Main: result (Stage 3)
    end

    Note over Main: print(result.final_output)

    %% Close all MCP servers
    Main->>+FSSrv: __aexit__() -> close session & terminate
    Main->>+ThinkingSrv: __aexit__() -> close session & terminate
    Main->>+ResearchSrv: __aexit__() -> close session & terminate
```
